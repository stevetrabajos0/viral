-- Schema PostgreSQL híbrido para base-ejemplos-virales
-- Fork #1 resuelto: arrays nativos + JSONB + generated columns
-- SOURCE: plan 1-probar-pipeline-e2e.md Task 1.1

-- Habilitar extensión pgvector para embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- Tabla principal de videos virales
CREATE TABLE IF NOT EXISTS videos (
    -- Primary key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Core fields (relacional)
    url TEXT NOT NULL,
    plataforma TEXT NOT NULL CHECK (plataforma IN ('TikTok', 'Instagram', 'YouTube')),
    creator_username TEXT,
    creator_followers BIGINT,

    -- Métricas de engagement
    views BIGINT NOT NULL DEFAULT 0,
    likes BIGINT NOT NULL DEFAULT 0,
    shares BIGINT NOT NULL DEFAULT 0,
    comments BIGINT NOT NULL DEFAULT 0,
    saves BIGINT DEFAULT 0,

    -- Generated columns para engagement rate
    -- engagement_rate = (likes + comments + shares) / views * 100
    engagement_rate NUMERIC GENERATED ALWAYS AS (
        CASE
            WHEN views > 0 THEN ROUND(((likes + comments + shares)::NUMERIC / views) * 100, 2)
            ELSE 0
        END
    ) STORED,

    -- Generated column para shares_per_view
    shares_per_view NUMERIC GENERATED ALWAYS AS (
        CASE
            WHEN views > 0 THEN ROUND((shares::NUMERIC / views) * 1000, 2)
            ELSE 0
        END
    ) STORED,

    -- Formato del video (derivado de metadata o análisis)
    formato TEXT GENERATED ALWAYS AS (
        CASE
            WHEN duration_sec < 60 THEN 'short'
            WHEN duration_sec < 180 THEN 'medium'
            ELSE 'long'
        END
    ) STORED,

    -- Duración (en segundos, nullable hasta que se analice)
    duration_sec INTEGER,

    -- Arrays nativos para clasificación
    nichos TEXT[] DEFAULT '{}',
    tags_emotional TEXT[] DEFAULT '{}',
    frameworks_virales TEXT[] DEFAULT '{}',

    -- JSONB para metadata variable (flexibilidad para datos nuevos)
    metadata JSONB DEFAULT '{}',

    -- Campos derivados del análisis (del contenido)
    transcript TEXT,
    transcript_summary TEXT,

    -- Análisis de contenido
    hook_text TEXT,
    hold_technique TEXT,
    payoff_technique TEXT,

    -- Principios del nicho derivados
    principios_nicho JSONB DEFAULT '{}', -- {principio: strength_score}

    -- RAG: Embedding del summary (para búsqueda semántica)
    embedding vector(1536), -- text-embedding-3-large

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    analyzed_at TIMESTAMP,

    -- Índices
    CONSTRAINT unique_video_per_platform UNIQUE (url, plataforma)
);

-- Índice GIN para JSONB metadata (jsonb_path_ops es más performante)
CREATE INDEX idx_videos_metadata_gin ON videos USING GIN (metadata jsonb_path_ops);

-- Índice GIN para arrays
CREATE INDEX idx_videos_nichos_gin ON videos USING GIN (nichos);
CREATE INDEX idx_videos_tags_emotional_gin ON videos USING GIN (tags_emotional);
CREATE INDEX idx_videos_frameworks_gin ON videos USING GIN (frameworks_virales);

-- Índice para búsquedas por nicho
CREATE INDEX idx_videos_nicho ON videos USING GIN (nichos) WHERE nichos != '{}';

-- Índice para búsquedas semánticas (cosine similarity)
CREATE INDEX idx_videos_embedding_ivfflat ON videos USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Índices compuestos para queries comunes
CREATE INDEX idx_videos_engagement ON videos (engagement_rate DESC, created_at DESC)
WHERE engagement_rate >= 7.5;

-- Trigger para updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_videos_updated_at
    BEFORE UPDATE ON videos
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Tabla para orquestador_sessions (state store - Fork #2)
CREATE TABLE IF NOT EXISTS orquestador_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id TEXT UNIQUE NOT NULL,

    -- Estado de la sesión (JSONB para flexibilidad)
    state JSONB NOT NULL DEFAULT '{}',

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,

    -- TTL index para cleanup
    CONSTRAINT valid_session CHECK (expires_at > created_at)
);

CREATE INDEX idx_sessions_session_id ON orquestador_sessions (session_id);
CREATE INDEX idx_sessions_expires_at ON orquestador_sessions (expires_at);

CREATE TRIGGER update_sessions_updated_at
    BEFORE UPDATE ON orquestador_sessions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Tabla de análisis de principios del nicho (agregados)
CREATE TABLE IF NOT EXISTS principios_nicho (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nicho TEXT NOT NULL,
    principio TEXT NOT NULL,
    descripcion TEXT,
    strength_score NUMERIC DEFAULT 0,
    video_count INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    CONSTRAINT unique_nicho_principio UNIQUE (nicho, principio)
);

CREATE INDEX idx_principios_nicho ON principios_nicho (nicho);
CREATE INDEX idx_principios_strength ON principios_nicho (strength_score DESC);

CREATE TRIGGER update_principios_updated_at
    BEFORE UPDATE ON principios_nicho
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Vista materializada para rankings virales (refrescable)
CREATE MATERIALIZED VIEW IF NOT EXISTS viral_rankings AS
SELECT
    id,
    url,
    plataforma,
    nichos,
    engagement_rate,
    shares_per_view,
    views,
    likes,
    shares,
    frameworks_virales,
    principios_nicho,
    created_at
FROM videos
WHERE engagement_rate >= 7.5
    AND shares_per_view >= 5
ORDER BY engagement_rate DESC, shares_per_view DESC;

CREATE INDEX idx_viral_rankings_engagement ON viral_rankings (engagement_rate DESC);
CREATE INDEX idx_viral_rankings_nichos ON viral_rankings USING GIN (nichos);

-- Función para refrescar la vista
CREATE OR REPLACE FUNCTION refresh_viral_rankings()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY viral_rankings;
END;
$$ LANGUAGE plpgsql;

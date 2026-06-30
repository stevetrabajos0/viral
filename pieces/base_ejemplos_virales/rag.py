"""
Búsqueda semántica RAG con pgvector
SOURCE: plan 1-probar-pipeline-e2e.md Task 1.4
Fork #3 resuelto: Hierarchical (summary primary + chunks secondary)
"""

import os
from typing import List, Optional, Dict, Any
import logging

from openai import OpenAI
import psycopg2
from psycopg2.extras import RealDictCursor
import psycopg2.sql as sql

from .models import SearchResult, VideoResponse, EmbeddingRequest, EmbeddingResponse
from .errors import EmbeddingError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Constantes
EMBEDDING_MODEL = "text-embedding-3-large"
EMBEDDING_DIMENSIONS = 1536


def get_openai_client() -> OpenAI:
    """Obtener cliente OpenAI desde API key"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")
    return OpenAI(api_key=api_key)


def get_db_connection():
    """Obtener conexión a PostgreSQL desde env var"""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL environment variable not set")
    return psycopg2.connect(db_url)


def create_embedding(text: str, openai_client: Optional[OpenAI] = None) -> List[float]:
    """
    Crea embedding usando OpenAI text-embedding-3-large

    Args:
        text: Texto a embeddear
        openai_client: Cliente OpenAI (opcional, crea uno si no se provee)

    Returns:
        Lista de floats (embedding vector)

    Raises:
        EmbeddingError: Si falla la creación del embedding
    """
    if not text or not text.strip():
        raise EmbeddingError("EMPTY_TEXT", "Cannot create embedding of empty text")

    if openai_client is None:
        openai_client = get_openai_client()

    try:
        response = openai_client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text,
            dimensions=EMBEDDING_DIMENSIONS
        )

        embedding = response.data[0].embedding
        logger.info(f"Created embedding for text (len={len(text)})")
        return embedding

    except Exception as e:
        logger.error(f"Failed to create embedding: {e}")
        raise EmbeddingError("EMBEDDING_FAILED", f"Failed to create embedding: {e}")


def store_embedding(video_id: str, embedding: List[float], db_conn) -> None:
    """
    Almacena embedding en pgvector

    Args:
        video_id: ID del video (UUID)
        embedding: Vector de embedding
        db_conn: Conexión a DB
    """
    cursor = db_conn.cursor()

    try:
        # Actualizar video con embedding
        update_query = """
            UPDATE videos
            SET embedding = %s,
                analyzed_at = NOW()
            WHERE id = %s
        """

        cursor.execute(update_query, (embedding, video_id))
        db_conn.commit()

        logger.info(f"Stored embedding for video {video_id}")

    except Exception as e:
        db_conn.rollback()
        logger.error(f"Failed to store embedding: {e}")
        raise EmbeddingError("EMBEDDING_STORE_FAILED", f"Failed to store embedding: {e}")


def search_similar(
    query: str,
    top_k: int = 5,
    db_conn=None,
    openai_client: Optional[OpenAI] = None,
    niche_filter: Optional[str] = None
) -> List[SearchResult]:
    """
    Hybrid search: dense (vector) + BM25 (keyword)

    Args:
        query: Query de búsqueda
        top_k: Cantidad de resultados
        db_conn: Conexión a DB (opcional)
        openai_client: Cliente OpenAI (opcional)
        niche_filter: Filtrar por nicho específico (opcional)

    Returns:
        Lista de SearchResult ordenados por relevancia
    """
    if db_conn is None:
        db_conn = get_db_connection()

    if openai_client is None:
        openai_client = get_openai_client()

    try:
        # Crear embedding de la query
        query_embedding = create_embedding(query, openai_client)

        cursor = db_conn.cursor(cursor_factory=RealDictCursor)

        # Hybrid search: vector similarity + BM25
        # Para v1 walking skeleton, usamos principalmente vector search
        # BM25 se puede agregar con postgres Full Text Search

        search_query = """
            SELECT
                id, url, plataforma, creator_username,
                views, likes, shares, comments,
                nichos, tags_emotional, frameworks_virales,
                transcript_summary, hook_text, principios_nicho,
                engagement_rate, shares_per_view, created_at,
                1 - (embedding <=> %s::vector) as similarity_score
            FROM videos
            WHERE embedding IS NOT NULL
                AND engagement_rate >= 7.5
                AND shares_per_view >= 5.0
        """

        params = [query_embedding]

        # Agregar filtro de nicho si se especifica
        if niche_filter:
            search_query += " AND %s = ANY(nichos)"
            params.append(niche_filter)

        # Ordenar por similitud y limitar
        search_query += " ORDER BY similarity_score DESC LIMIT %s"
        params.append(top_k)

        cursor.execute(search_query, params)

        results = []
        for row in cursor.fetchall():
            result = SearchResult(
                video_id=row["id"],
                url=row["url"],
                plataforma=row["plataforma"],
                similarity_score=float(row["similarity_score"]),
                video_data=VideoResponse(
                    id=row["id"],
                    url=row["url"],
                    plataforma=row["plataforma"],
                    creator_username=row["creator_username"],
                    views=row["views"],
                    likes=row["likes"],
                    shares=row["shares"],
                    comments=row["comments"],
                    nichos=row["nichos"] or [],
                    tags_emotional=row["tags_emotional"] or [],
                    frameworks_virales=row["frameworks_virales"] or [],
                    transcript_summary=row["transcript_summary"],
                    hook_text=row["hook_text"],
                    principios_nicho=row["principios_nicho"] or {},
                    engagement_rate=float(row["engagement_rate"]),
                    shares_per_view=float(row["shares_per_view"]),
                    created_at=row["created_at"]
                )
            )
            results.append(result)

        logger.info(f"Found {len(results)} similar videos for query: {query[:50]}...")
        return results

    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise


def rerank_results(results: List[SearchResult], query: str, openai_client: Optional[OpenaiClient] = None) -> List[SearchResult]:
    """
    Reranking usando cross-encoder (más preciso pero más lento)

    NOTA: Para v1 walking skeleton, implementación simplificada
    En producción usar modelo de reranking (Cohere Rerank, etc.)

    Args:
        results: Resultados a rerankear
        query: Query original
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Resultados rerankeados
    """
    # Para v1, simplemente re-ordenamos por una combinación de scores
    # Podríamos agregar lógica más compleja aquí

    # Simple rerank: darle más peso a videos con shares_per_view alto
    for result in results:
        # Combinar similarity_score con shares_per_view normalizado
        engagement_boost = min(result.video_data.shares_per_view / 100.0, 0.2)
        result.similarity_score = min(result.similarity_score + engagement_boost, 1.0)

    # Re-ordenar
    results.sort(key=lambda x: x.similarity_score, reverse=True)

    logger.info(f"Reranked {len(results)} results")
    return results


def get_examples_by_nicho(
    nicho: str,
    filters: Dict[str, Any],
    db_conn=None,
    top_k: int = 10
) -> List[SearchResult]:
    """
    Obtiene ejemplos virales de un nicho específico

    Args:
        nicho: Nicho a buscar
        filters: Filtros adicionales (ej. min_engagement, min_shares)
        db_conn: Conexión a DB (opcional)
        top_k: Cantidad de resultados

    Returns:
        Lista de ejemplos del nicho
    """
    if db_conn is None:
        db_conn = get_db_connection()

    cursor = db_conn.cursor(cursor_factory=RealDictCursor)

    # Query base
    query = """
        SELECT
            id, url, plataforma, creator_username,
            views, likes, shares, comments,
            nichos, tags_emotional, frameworks_virales,
            transcript_summary, hook_text, principios_nicho,
            engagement_rate, shares_per_view, created_at,
            0.0 as similarity_score
        FROM videos
        WHERE %s = ANY(nichos)
            AND engagement_rate >= 7.5
            AND shares_per_view >= 5.0
    """

    params = [nicho]

    # Agregar filtros opcionales
    if "min_engagement_rate" in filters:
        query += " AND engagement_rate >= %s"
        params.append(filters["min_engagement_rate"])

    if "framework" in filters:
        query += " AND %s = ANY(frameworks_virales)"
        params.append(filters["framework"])

    # Ordenar por engagement
    query += " ORDER BY engagement_rate DESC, shares_per_view DESC LIMIT %s"
    params.append(top_k)

    cursor.execute(query, params)

    results = []
    for row in cursor.fetchall():
        result = SearchResult(
            video_id=row["id"],
            url=row["url"],
            plataforma=row["plataforma"],
            similarity_score=float(row["similarity_score"]),
            video_data=VideoResponse(
                id=row["id"],
                url=row["url"],
                plataforma=row["plataforma"],
                creator_username=row["creator_username"],
                views=row["views"],
                likes=row["likes"],
                shares=row["shares"],
                comments=row["comments"],
                nichos=row["nichos"] or [],
                tags_emotional=row["tags_emotional"] or [],
                frameworks_virales=row["frameworks_virales"] or [],
                transcript_summary=row["transcript_summary"],
                hook_text=row["hook_text"],
                principios_nicho=row["principios_nicho"] or {},
                engagement_rate=float(row["engagement_rate"]),
                shares_per_view=float(row["shares_per_view"]),
                created_at=row["created_at"]
            )
        )
        results.append(result)

    logger.info(f"Found {len(results)} examples for niche: {nicho}")
    return results


def index_video_for_search(video_id: str, db_conn=None, openai_client: Optional[OpenaiClient] = None) -> None:
    """
    Indexa un video para búsqueda (crea embedding)

    Args:
        video_id: ID del video a indexar
        db_conn: Conexión a DB (opcional)
        openai_client: Cliente OpenAI (opcional)
    """
    if db_conn is None:
        db_conn = get_db_connection()

    if openai_client is None:
        openai_client = get_openai_client()

    cursor = db_conn.cursor(cursor_factory=RealDictCursor)

    # Obtener video
    cursor.execute("SELECT * FROM videos WHERE id = %s", (video_id,))
    row = cursor.fetchone()

    if not row:
        logger.warning(f"Video {video_id} not found for indexing")
        return

    # Crear embedding del summary (o transcript si no hay summary)
    text_to_embed = row.get("transcript_summary") or row.get("transcript") or ""

    if not text_to_embed:
        logger.warning(f"No text to embed for video {video_id}")
        return

    # Crear y guardar embedding
    embedding = create_embedding(text_to_embed, openai_client)
    store_embedding(video_id, embedding, db_conn)

    logger.info(f"Indexed video {video_id} for search")


def batch_index_videos(db_conn=None, openai_client: Optional[OpenaiClient] = None) -> int:
    """
    Indexa todos los videos sin embedding (batch job)

    Args:
        db_conn: Conexión a DB (opcional)
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Cantidad de videos indexados
    """
    if db_conn is None:
        db_conn = get_db_connection()

    if openai_client is None:
        openai_client = get_openai_client()

    cursor = db_conn.cursor()

    # Encontrar videos sin embedding
    cursor.execute("""
        SELECT id FROM videos
        WHERE embedding IS NULL
        AND (transcript_summary IS NOT NULL OR transcript IS NOT NULL)
        LIMIT 100
    """)

    video_ids = [row[0] for row in cursor.fetchall()]

    logger.info(f"Batch indexing {len(video_ids)} videos")

    indexed_count = 0
    for video_id in video_ids:
        try:
            index_video_for_search(video_id, db_conn, openai_client)
            indexed_count += 1
        except Exception as e:
            logger.error(f"Failed to index video {video_id}: {e}")
            continue

    logger.info(f"Batch indexing completed: {indexed_count}/{len(video_ids)}")
    return indexed_count

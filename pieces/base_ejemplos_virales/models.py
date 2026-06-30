"""
Tipos y contratos para base-ejemplos-virales
SOURCE: plan 1-probar-pipeline-e2e.md Task 1.2
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field


class Plataforma(str, Enum):
    """Plataformas soportadas"""
    TIKTOK = "TikTok"
    INSTAGRAM = "Instagram"
    YOUTUBE = "YouTube"


class VideoMetadata(BaseModel):
    """Schema único de verdad para metadata de video
    One source of truth - derive otros tipos desde este
    """
    url: str
    plataforma: Plataforma
    creator_username: Optional[str] = None
    creator_followers: Optional[int] = None

    # Métricas
    views: int = Field(default=0, ge=0)
    likes: int = Field(default=0, ge=0)
    shares: int = Field(default=0, ge=0)
    comments: int = Field(default=0, ge=0)
    saves: int = Field(default=0, ge=0)

    # Duración
    duration_sec: Optional[int] = Field(default=None, ge=0)

    # Arrays de clasificación
    nichos: List[str] = Field(default_factory=list)
    tags_emotional: List[str] = Field(default_factory=list)
    frameworks_virales: List[str] = Field(default_factory=list)

    # Metadata variable (JSONB)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    # Análisis de contenido
    transcript: Optional[str] = None
    transcript_summary: Optional[str] = None
    hook_text: Optional[str] = None
    hold_technique: Optional[str] = None
    payoff_technique: Optional[str] = None

    # Principios del nicho
    principios_nicho: Dict[str, float] = Field(default_factory=dict)  # {principio: strength}

    @property
    def engagement_rate(self) -> float:
        """Calculate engagement rate"""
        if self.views == 0:
            return 0.0
        return round(((self.likes + self.comments + self.shares) / self.views) * 100, 2)

    @property
    def shares_per_view(self) -> float:
        """Calculate shares per view (per 1000)"""
        if self.views == 0:
            return 0.0
        return round((self.shares / self.views) * 1000, 2)

    @property
    def formato(self) -> Optional[str]:
        """Derivado de duration_sec"""
        if self.duration_sec is None:
            return None
        if self.duration_sec < 60:
            return "short"
        elif self.duration_sec < 180:
            return "medium"
        return "long"


class Performance(BaseModel):
    """Invariantes de calidad (ADR-9, ADR-10)
    Filtros que un video DEBE cumplir para ser considerado viral-quality
    """
    engagement_rate_min: float = 7.5  # >= 7.5%
    completion_rate_min: float = 80.0  # >= 80%
    shares_per_view_min: float = 5.0  # >= 5 per 1000 views
    ratio_5x_min: float = 5.0  # >= 5.0 (shares vs baseline)

    def passes(self, video: VideoMetadata) -> bool:
        """Check if video passes all quality filters"""
        er = video.engagement_rate
        spv = video.shares_per_view

        return (
            er >= self.engagement_rate_min
            and spv >= self.shares_per_view_min
        )


class VideoCreate(VideoMetadata):
    """Para crear video (same as metadata, explicit)"""
    pass


class VideoResponse(VideoMetadata):
    """Para respuesta API"""
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    analyzed_at: Optional[datetime] = None

    # Valores calculados (from DB generated columns)
    engagement_rate: float
    shares_per_view: float
    formato: Optional[str] = None


class VideoAnalysis(BaseModel):
    """Resultado del análisis de un video"""
    video_id: UUID
    nichos: List[str]
    tags_emotional: List[str]
    frameworks_virales: List[str]
    hook_text: Optional[str] = None
    hold_technique: Optional[str] = None
    payoff_technique: Optional[str] = None
    principios_nicho: Dict[str, float] = Field(default_factory=dict)

    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class SearchResult(BaseModel):
    """Resultado de búsqueda semántica (RAG)"""
    video_id: UUID
    url: str
    plataforma: Plataforma
    similarity_score: float
    video_data: VideoResponse


class NichoPrinciple(BaseModel):
    """Principio del nicho agregado"""
    nicho: str
    principio: str
    descripcion: Optional[str] = None
    strength_score: float = Field(default=0.0, ge=0.0, le=1.0)
    video_count: int = Field(default=0, ge=0)


class PipelineResult(BaseModel):
    """Resultado del pipeline ETL"""
    processed: int  # Videos procesados
    passed_filters: int  # Videos que pasaron filtros de calidad
    failed: int  # Videos que fallaron
    videos: List[VideoResponse]  # Videos que pasaron

    @property
    def pass_rate(self) -> float:
        """Porcentaje de videos que pasaron"""
        if self.processed == 0:
            return 0.0
        return round((self.passed_filters / self.processed) * 100, 2)


class EmbeddingRequest(BaseModel):
    """Request para crear embedding"""
    text: str
    model: str = "text-embedding-3-large"


class EmbeddingResponse(BaseModel):
    """Response de embedding"""
    embedding: List[float]
    model: str
    dimensions: int

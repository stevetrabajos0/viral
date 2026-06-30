"""
Pipeline ETL: Apify → Supadata → Análisis → Base de ejemplos
SOURCE: plan 1-probar-pipeline-e2e.md Task 1.3
"""

import os
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from apify_client import ApifyClient
from openai import OpenAI
import psycopg2
from psycopg2.extras import execute_values
import psycopg2.sql as sql

from .models import (
    VideoMetadata,
    VideoCreate,
    VideoResponse,
    PipelineResult,
    Performance,
    Plataforma
)
from .errors import (
    VideoNotFoundError,
    AnalysisFailedError,
    QualityFilterError,
    EmbeddingError
)
from .rag import create_embedding

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Constantes
QUALITY_FILTERS = Performance()  # Invariantes ADR-9, ADR-10


def get_db_connection():
    """Obtener conexión a PostgreSQL desde env var"""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL environment variable not set")
    return psycopg2.connect(db_url)


def fetch_videos(apify_client: ApifyClient, keywords: List[str], count: int = 50) -> List[Dict]:
    """
    Scrapea videos de TikTok/Instagram usando Apify

    Args:
        apify_client: Cliente de Apify
        keywords: Keywords para buscar
        count: Cantidad de videos a fetch

    Returns:
        Lista de videos crudos desde Apify
    """
    logger.info(f"Fetching {count} videos for keywords: {keywords}")

    # Actor ID de TikTok scraper
    actor_id = "apify/tiktok-scraper"

    # Preparar input
    run_input = {
        "keywords": keywords,
        "maxItems": count,
        "resultsPerPage": min(count, 20)
    }

    try:
        # Correr actor
        run = apify_client.actor(actor_id).call(run_input=run_input)

        # Fetch items
        items = apify_client.dataset(run["defaultDatasetId"]).list_items().items

        logger.info(f"Fetched {len(items)} videos from Apify")
        return items

    except Exception as e:
        logger.error(f"Failed to fetch videos: {e}")
        raise AnalysisFailedError("APIFY_FETCH_FAILED", f"Failed to fetch videos: {e}")


def enrich_with_supadata(video_url: str, supadata_key: str) -> Dict:
    """
    Enriquece video con transcript + topics + summary via Supadata.ai

    Args:
        video_url: URL del video
        supadata_key: API key de Supadata

    Returns:
        Dict con transcript, topics, summary
    """
    import requests

    logger.info(f"Enriching video with Supadata: {video_url}")

    # Endpoint de Supadata (ajustar según API real)
    api_url = "https://api.supadata.ai/v1/video/analyze"

    try:
        response = requests.post(
            api_url,
            headers={"Authorization": f"Bearer {supadata_key}"},
            json={"url": video_url},
            timeout=60
        )
        response.raise_for_status()

        data = response.json()
        logger.info(f"Supadata enrichment successful for {video_url}")
        return data

    except requests.RequestException as e:
        logger.error(f"Supadata enrichment failed: {e}")
        # No fallamos el pipeline por esto - devolvemos vacío
        return {
            "transcript": None,
            "topics": [],
            "summary": None
        }


def analyze_video(transcript: Optional[str], topics: List[str], video_data: Dict) -> Dict:
    """
    Clasifica y taggea video con nichos, frameworks, principios

    Args:
        transcript: Transcript del video (opcional)
        topics: Topics desde Supadata
        video_data: Datos crudos del video

    Returns:
        Dict con nichos, tags_emotional, frameworks_virales, principios_nicho
    """
    logger.info("Analyzing video content")

    # TODO: En producción, esto usa LLM para clasificar
    # Para walking skeleton, reglas simples basadas en topics

    nichos = []
    tags_emotional = []
    frameworks_virales = []
    principios_nicho = {}

    # Clasificación de nichos basada en topics
    topic_lower = " ".join(topics).lower()

    if any(word in topic_lower for word in ["ecommerce", "retail", "shop", "product", "sell"]):
        nichos.append("ecommerce-retail")
    if any(word in topic_lower for word in ["fitness", "workout", "exercise"]):
        nichos.append("fitness")
    if any(word in topic_lower for word in ["food", "recipe", "cook"]):
        nichos.append("food")
    if any(word in topic_lower for word in ["beauty", "makeup", "skincare"]):
        nichos.append("beauty")

    # Si no se detectó ningún nicho, asignar "general"
    if not nichos:
        nichos = ["general"]

    # Tags emocionales (basados en engagement y contenido)
    if video_data.get("stats", {}).get("shareCount", 0) > 10000:
        tags_emotional.append("highly-shareable")

    if any(word in topic_lower for word in ["funny", "humor", "comedy"]):
        tags_emotional.append("humor")
    if any(word in topic_lower for word in ["surprising", "shocking", "unexpected"]):
        tags_emotional.append("surprise")
    if any(word in topic_lower for word in ["emotional", "touching", "heartwarming"]):
        tags_emotional.append("emotional")

    # Frameworks virales (detectados por patrón)
    transcript_lower = (transcript or "").lower()

    if any(phrase in transcript_lower for phrase in ["wait for it", "until the end", "you won't believe"]):
        frameworks_virales.append("curiosity_gap")
    if any(phrase in transcript_lower for phrase in ["but then", "however", "actually"]):
        frameworks_virales.append("pattern_interrupt")
    if any(phrase in transcript_lower for phrase in ["i used to", "i was", "struggled with"]):
        frameworks_virales.append("vulnerability_to_victory")

    # Si no se detectó framework, asignar "unknown"
    if not frameworks_virales:
        frameworks_virales = ["unknown"]

    # Principios del nicho (para Ecommerce/Retail)
    if "ecommerce-retail" in nichos:
        principios_nicho = {
            "show_dont_tell": 0.8,
            "social_proof": 0.7,
            "urgency": 0.6,
            "before_after": 0.5
        }

    return {
        "nichos": nichos,
        "tags_emotional": tags_emotional,
        "frameworks_virales": frameworks_virales,
        "principios_nicho": principios_nicho
    }


def apply_quality_filters(video: VideoMetadata) -> bool:
    """
    Aplica invariantes de calidad (ADR-9, ADR-10)

    Args:
        video: Video a evaluar

    Returns:
        True si pasa filtros, False si no

    Raises:
        QualityFilterError: Si no pasa filtros
    """
    passes = QUALITY_FILTERS.passes(video)

    if not passes:
        logger.info(f"Video filtered by quality: {video.url} (ER={video.engagement_rate}%, SPV={video.shares_per_view})")
        raise QualityFilterError(
            "QUALITY_FILTER_FAILED",
            f"Video {video.url} does not meet quality thresholds"
        )

    return True


def save_to_db(video: VideoCreate, db_conn) -> VideoResponse:
    """
    Persiste video en PostgreSQL

    Args:
        video: Video a guardar
        db_conn: Conexión a DB

    Returns:
        VideoResponse con ID y timestamps
    """
    cursor = db_conn.cursor()

    try:
        # Insertar video
        insert_query = """
            INSERT INTO videos (
                url, plataforma, creator_username, creator_followers,
                views, likes, shares, comments, saves, duration_sec,
                nichos, tags_emotional, frameworks_virales,
                transcript, transcript_summary,
                hook_text, hold_technique, payoff_technique,
                principios_nicho, metadata
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id, created_at, updated_at, analyzed_at,
                      engagement_rate, shares_per_view, formato
        """

        values = (
            video.url,
            video.plataforma.value,
            video.creator_username,
            video.creator_followers,
            video.views,
            video.likes,
            video.shares,
            video.comments,
            video.saves,
            video.duration_sec,
            video.nichos,
            video.tags_emotional,
            video.frameworks_virales,
            video.transcript,
            video.transcript_summary,
            video.hook_text,
            video.hold_technique,
            video.payoff_technique,
            video.principios_nicho,
            video.metadata
        )

        cursor.execute(insert_query, values)
        result = cursor.fetchone()

        db_conn.commit()

        # Construir response
        video_response = VideoResponse(
            id=result[0],
            url=video.url,
            plataforma=video.plataforma,
            creator_username=video.creator_username,
            creator_followers=video.creator_followers,
            views=video.views,
            likes=video.likes,
            shares=video.shares,
            comments=video.comments,
            saves=video.saves,
            duration_sec=video.duration_sec,
            nichos=video.nichos,
            tags_emotional=video.tags_emotional,
            frameworks_virales=video.frameworks_virales,
            metadata=video.metadata,
            transcript=video.transcript,
            transcript_summary=video.transcript_summary,
            hook_text=video.hook_text,
            hold_technique=video.hold_technique,
            payoff_technique=video.payoff_technique,
            principios_nicho=video.principios_nicho,
            created_at=result[1],
            updated_at=result[2],
            analyzed_at=result[3],
            engagement_rate=float(result[4]),
            shares_per_view=float(result[5]),
            formato=result[6]
        )

        logger.info(f"Video saved to DB: {video_response.id}")
        return video_response

    except Exception as e:
        db_conn.rollback()
        logger.error(f"Failed to save video to DB: {e}")
        raise AnalysisFailedError("DB_SAVE_FAILED", f"Failed to save video: {e}")


def run_pipeline(keywords: List[str], count: int = 50) -> List[VideoResponse]:
    """
    Orquestador principal del pipeline ETL

    Args:
        keywords: Keywords para buscar videos
        count: Cantidad de videos a procesar

    Returns:
        Lista de VideoResponse que pasaron filtros
    """
    logger.info(f"Starting ETL pipeline: keywords={keywords}, count={count}")

    # Inicializar clientes
    apify_token = os.getenv("APIFY_API_TOKEN")
    if not apify_token:
        raise ValueError("APIFY_API_TOKEN not set")

    apify_client = ApifyClient(apify_token)
    supadata_key = os.getenv("SUPADATA_API_KEY", "")

    # Contadores
    processed = 0
    passed_filters = 0
    failed = 0
    videos_passed: List[VideoResponse] = []

    # Conexión a DB (reusable)
    db_conn = get_db_connection()

    try:
        # Fetch videos desde Apify
        raw_videos = fetch_videos(apify_client, keywords, count)

        for raw_video in raw_videos:
            processed += 1

            try:
                # Extraer datos básicos
                video_data = raw_video.get("video", {})

                # Crear VideoMetadata base
                video_metadata = VideoMetadata(
                    url=video_data.get("webVideoUrl", ""),
                    plataforma=Plataforma.TIKTOK,  # Asumimos TikTok por ahora
                    creator_username=video_data.get("authorMeta", {}).get("name"),
                    creator_followers=video_data.get("authorMeta", {}).get("followers"),
                    views=video_data.get("stats", {}).get("playCount", 0),
                    likes=video_data.get("stats", {}).get("diggCount", 0),
                    shares=video_data.get("stats", {}).get("shareCount", 0),
                    comments=video_data.get("stats", {}).get("commentCount", 0),
                    duration_sec=video_data.get("videoDuration"),
                    metadata={"raw_apify": raw_video}
                )

                # Enriquecer con Supadata si hay key
                if supadata_key:
                    enrichment = enrich_with_supadata(video_metadata.url, supadata_key)
                    transcript = enrichment.get("transcript")
                    topics = enrichment.get("topics", [])

                    video_metadata.transcript = transcript
                    video_metadata.transcript_summary = enrichment.get("summary")
                else:
                    # Sin Supadata, usar datos vacíos
                    transcript = None
                    topics = []
                    logger.warning("No SUPADATA_API_KEY set, skipping enrichment")

                # Analizar video (clasificación)
                analysis = analyze_video(transcript, topics, video_data)

                video_metadata.nichos = analysis["nichos"]
                video_metadata.tags_emotional = analysis["tags_emotional"]
                video_metadata.frameworks_virales = analysis["frameworks_virales"]
                video_metadata.principios_nicho = analysis["principios_nicho"]

                # Aplicar filtros de calidad
                if apply_quality_filters(video_metadata):
                    # Pasó filtros - guardar en DB
                    saved = save_to_db(video_metadata, db_conn)
                    videos_passed.append(saved)
                    passed_filters += 1

            except QualityFilterError:
                # Video no pasó filtros - OK, continuar
                failed += 1
                continue

            except Exception as e:
                logger.error(f"Error processing video: {e}")
                failed += 1
                continue

    finally:
        db_conn.close()

    result = PipelineResult(
        processed=processed,
        passed_filters=passed_filters,
        failed=failed,
        videos=videos_passed
    )

    logger.info(f"Pipeline completed: {result.passed_filters}/{result.processed} passed ({result.pass_rate}%)")

    return videos_passed


def cleanup_old_videos(days: int = 30, db_conn=None):
    """
    Cleanup de videos viejos (opcional, para mantenimiento)

    Args:
        days: Días de retención
        db_conn: Conexión a DB (opcional, crea una si no se provee)
    """
    should_close = db_conn is None
    if db_conn is None:
        db_conn = get_db_connection()

    try:
        cursor = db_conn.cursor()

        delete_query = """
            DELETE FROM videos
            WHERE created_at < NOW() - INTERVAL '%s days'
        """

        cursor.execute(delete_query, (days,))
        deleted_count = cursor.rowcount
        db_conn.commit()

        logger.info(f"Cleaned up {deleted_count} videos older than {days} days")

    finally:
        if should_close:
            db_conn.close()

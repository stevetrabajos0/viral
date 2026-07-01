"""
Pipeline ETL: Apify → Supadata → Análisis → Base de ejemplos
SOURCE: plan 1-probar-pipeline-e2e.md Task 1.3
"""

import os
import json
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
from .extractor import extract_video_analysis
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


def fetch_tiktok(apify_client: ApifyClient, hashtags: List[str], count: int = 50) -> List[Dict]:
    """
    Scrapea videos de TikTok usando Apify (clockworks/tiktok-scraper)

    IMPORTANTE: En Free Plan, el dataset devuelve ~1 video por run.
    Para acumular más videos, hacemos 1 run por hashtag.

    Args:
        apify_client: Cliente de Apify
        hashtags: Hashtags para buscar (ej: ["#teethtok", "#veneers"])
        count: Máximo items por run

    Returns:
        Lista de videos crudos acumulados de todos los runs
    """
    logger.info(f"Fetching TikTok videos for {len(hashtags)} hashtags (1 run each)")

    actor_id = "clockworks/tiktok-scraper"
    all_items = []

    # 1 run por hashtag (Free Plan da ~1 video/run, así acumulamos más)
    for hashtag in hashtags:
        clean_tag = hashtag.replace("#", "").strip()
        run_input = {
            "hashtags": [clean_tag],
            "maxItems": count
        }
        try:
            run = apify_client.actor(actor_id).call(run_input=run_input)
            items = apify_client.dataset(run["defaultDatasetId"]).list_items(limit=count + 10).items
            logger.info(f"  [{clean_tag}] → {len(items)} video(s)")
            all_items.extend(items)
        except Exception as e:
            logger.error(f"Failed to fetch TikTok for #{clean_tag}: {e}")

    # Deduplicar por URL (mismo video puede aparecer en múltiples hashtags)
    seen_urls = set()
    unique_items = []
    for item in all_items:
        url = item.get("webVideoUrl", "")
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_items.append(item)

    logger.info(f"Fetched {len(unique_items)} unique TikTok videos from {len(hashtags)} runs")
    return unique_items


def fetch_instagram(apify_client: ApifyClient, hashtags: List[str], count: int = 50) -> List[Dict]:
    """
    Scrapea posts/reels de Instagram usando Apify (apify/instagram-scraper)

    Args:
        apify_client: Cliente de Apify
        hashtags: Hashtags para buscar (ej: ["#dentista", "#dentalclinic"])
        count: Cantidad de posts a fetch

    Returns:
        Lista de posts crudos desde Apify
    """
    logger.info(f"Fetching {count} Instagram posts for hashtags: {hashtags}")

    # Actor ID: apify/instagram-scraper
    actor_id = "apify/instagram-scraper"

    # Convertir hashtags a URLs de Instagram explore/tags/
    # El actor usa directUrls (NO startUrls) con URLs de hashtag
    clean_tags = [h.replace("#", "").strip() for h in hashtags]
    direct_urls = [
        f"https://www.instagram.com/explore/tags/{tag}/"
        for tag in clean_tags
    ]

    # Input correcto: directUrls + resultsType=reels + resultsLimit
    run_input = {
        "directUrls": direct_urls,
        "resultsType": "reels",  # Reels (videos verticales como TikTok)
        "resultsLimit": count
    }

    try:
        run = apify_client.actor(actor_id).call(run_input=run_input)
        # Usar limit alto para recuperar TODOS los items del dataset
        items = apify_client.dataset(run["defaultDatasetId"]).list_items(limit=count + 10).items
        logger.info(f"Fetched {len(items)} Instagram posts from Apify")
        return items

    except Exception as e:
        logger.error(f"Failed to fetch Instagram posts: {e}")
        # Si falla Instagram, no rompemos todo - retornamos vacío
        logger.warning("Instagram fetch failed, continuing with other platforms")
        return []


def fetch_videos(apify_client: ApifyClient, hashtags: List[str], count: int = 50, platforms: List[str] = None) -> List[Dict]:
    """
    Scrapea videos de TikTok/Instagram usando Apify

    Args:
        apify_client: Cliente de Apify
        hashtags: Hashtags para buscar (ej: ["#dentist", "#dentalcare"])
        count: Cantidad de videos a fetch por plataforma
        platforms: Plataformas a scrapear (default: ["tiktok", "instagram"])

    Returns:
        Lista de videos crudos desde Apify
    """
    if platforms is None:
        platforms = ["tiktok", "instagram"]

    all_items = []

    for platform in platforms:
        if platform.lower() == "tiktok":
            all_items.extend(fetch_tiktok(apify_client, hashtags, count))
        elif platform.lower() == "instagram":
            all_items.extend(fetch_instagram(apify_client, hashtags, count))
        else:
            logger.warning(f"Unknown platform: {platform}")

    logger.info(f"Fetched {len(all_items)} total videos from {platforms}")
    return all_items


def enrich_with_supadata(video_url: str, supadata_key: str) -> Dict:
    """
    Enriquece video con transcript via Supadata.ai
    Usa el endpoint oficial: GET /v1/transcript
    Header de auth: x-api-key (NO Authorization Bearer)

    Args:
        video_url: URL del video
        supadata_key: API key de Supadata

    Returns:
        Dict con transcript (en 'transcript'), topics, summary
    """
    import requests
    from urllib.parse import urlencode

    # Normalizar URL de Instagram: /p/ → /reels/ (formato específico de reels)
    # Apify devuelve /p/ (post genérico), pero Supadata transcribe mejor con /reels/
    if "instagram.com/p/" in video_url:
        video_url = video_url.replace("instagram.com/p/", "instagram.com/reels/")
        logger.info(f"Normalized Instagram URL to /reels/: {video_url}")

    logger.info(f"Enriching video with Supadata: {video_url}")

    # Endpoint correcto: GET /v1/transcript
    # text=true → texto plano, mode=auto → native o generate si no hay
    params = urlencode({
        "url": video_url,
        "text": "true",
        "mode": "auto"
    })
    api_url = f"https://api.supadata.ai/v1/transcript?{params}"

    try:
        response = requests.get(
            api_url,
            headers={
                "x-api-key": supadata_key,  # Header CORRECTO
                "Content-Type": "application/json"
            },
            timeout=60
        )
        response.raise_for_status()

        data = response.json()
        transcript = data.get("content", "")

        logger.info(f"Supadata transcript OK for {video_url} ({len(transcript)} chars)")
        return {
            "transcript": transcript,
            "lang": data.get("lang"),
            "topics": [],  # Se derivarán del transcript con LLM después
            "summary": None
        }

    except requests.RequestException as e:
        logger.error(f"Supadata enrichment failed: {e}")
        # No fallamos el pipeline por esto - devolvemos vacío
        return {
            "transcript": None,
            "lang": None,
            "topics": [],
            "summary": None
        }


def analyze_video(transcript: Optional[str], topics: List[str], raw_video: Dict) -> Dict:
    """
    Clasifica y taggea video con nichos, frameworks, principios

    Args:
        transcript: Transcript del video (opcional)
        topics: Topics desde Supadata
        raw_video: Datos crudos del video desde Apify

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

    # Clasificación de nichos basada en topics + transcript + hashtags
    # (Supadata solo devuelve transcript, los topics suelen venir de hashtags)
    topic_lower = " ".join(topics).lower()
    transcript_lower = (transcript or "").lower()

    # Combinar topic + transcript para mejor detección
    combined_text = f"{topic_lower} {transcript_lower}"

    # Nicho: Dentistas/Dental
    if any(word in combined_text for word in ["dental", "dentist", "dentista", "orthodont", "braces", "sonrisa", "smile", "teeth", "tooth", "cavity", "caries", "whitening", "blanqueamiento"]):
        nichos.append("dentistas")

    # Otros nichos (para clasificación general)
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
    # Estructura clockworks: shareCount directo en raíz
    shares_count = raw_video.get("shareCount", 0)
    if shares_count > 10000:
        tags_emotional.append("highly-shareable")

    if any(word in topic_lower for word in ["funny", "humor", "comedy"]):
        tags_emotional.append("humor")
    if any(word in topic_lower for word in ["surprising", "shocking", "unexpected"]):
        tags_emotional.append("surprise")
    if any(word in topic_lower for word in ["emotional", "touching", "heartwarming"]):
        tags_emotional.append("emotional")

    # Frameworks virales (detectados por patrón)
    if any(phrase in transcript_lower for phrase in ["wait for it", "until the end", "you won't believe", "espera", "hasta el final"]):
        frameworks_virales.append("curiosity_gap")
    if any(phrase in transcript_lower for phrase in ["but then", "however", "actually", "pero entonces", "sin embargo"]):
        frameworks_virales.append("pattern_interrupt")
    if any(phrase in transcript_lower for phrase in ["i used to", "i was", "struggled with", "solía", "antes", "luchaba"]):
        frameworks_virales.append("vulnerability_to_victory")
    if any(phrase in transcript_lower for phrase in ["before", "after", "antes", "después", "transformación"]):
        frameworks_virales.append("before_after")

    # Si no se detectó framework, asignar "unknown"
    if not frameworks_virales:
        frameworks_virales = ["unknown"]

    # Principios del nicho (para Dentistas/Dental)
    if "dentistas" in nichos:
        principios_nicho = {
            "visual_transformation": 0.9,  # Before-after de sonrisas
            "social_proof_patient": 0.8,   # Testimonios visuales
            "educational_value": 0.7,      # Tips dentales útiles
            "trust_expert": 0.6            # Autoridad del dentista
        }

    return {
        "nichos": nichos,
        "tags_emotional": tags_emotional,
        "frameworks_virales": frameworks_virales,
        "principios_nicho": principios_nicho
    }


def apply_quality_filters(video: VideoMetadata) -> bool:
    """
    Aplica invariantes de calidad.

    Filtro PRINCIPAL (viralidad): ratio_5x >= 5.0 (regla 5X, ADR-10)
      - Video con 5X+ views que seguidores = outlier viral genuino
      - Independiente del nicho

    Filtro ANTI-SPAM: engagement_rate >= 1.0%
      - Descarta loops/spam con alcance viral pero sin interacción real

    Args:
        video: Video a evaluar

    Returns:
        True si pasa filtros

    Raises:
        QualityFilterError: Si no pasa filtros
    """
    er = video.engagement_rate
    r5x = video.ratio_5x

    # ratio_5x = viralidad real (filtro principal)
    # engagement_rate >= 1% = anti-spam (descarta basura con ER bajísimo)
    passes = (
        r5x >= QUALITY_FILTERS.ratio_5x_min
        and er >= QUALITY_FILTERS.engagement_rate_antispam_min
    )

    if not passes:
        er_ok = "✓" if er >= QUALITY_FILTERS.engagement_rate_antispam_min else "✗"
        r5x_ok = "✓" if r5x >= QUALITY_FILTERS.ratio_5x_min else "✗"
        logger.info(
            f"Video filtered: {video.url} "
            f"(5X={r5x} {r5x_ok}, ER={er}% {er_ok} [anti-spam≥1%], {video.plataforma.value})"
        )
        raise QualityFilterError(
            "QUALITY_FILTER_FAILED",
            f"Video {video.url} does not meet quality thresholds (5X={r5x}, ER={er}%)"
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
            video.nichos,  # PostgreSQL array
            video.tags_emotional,  # PostgreSQL array
            video.frameworks_virales,  # PostgreSQL array
            video.transcript,
            video.transcript_summary,
            video.hook_text,
            video.hold_technique,
            video.payoff_technique,
            json.dumps(video.principios_nicho) if video.principios_nicho else '{}',  # JSONB
            json.dumps(video.metadata) if video.metadata else '{}'  # JSONB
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


def run_pipeline(hashtags: List[str] = None, count: int = 50, platforms: List[str] = None) -> List[VideoResponse]:
    """
    Orquestador principal del pipeline ETL

    Args:
        hashtags: Hashtags para buscar videos (ej: ["#dentist", "#dentalcare"])
                  Si es None, usa defaults del nicho dental
        count: Cantidad de videos a procesar por plataforma
        platforms: Plataformas a scrapear (default: ["tiktok", "instagram"])

    Returns:
        Lista de VideoResponse que pasaron filtros
    """
    # Hashtags default para nicho dental (ESPECÍFICOS, no genéricos)
    # #TeethTok = comunidad dental de TikTok; los demás son procedimientos profesionales
    if hashtags is None:
        hashtags = ["#teethtok", "#cosmeticdentistry", "#smilemakeover", "#veneers"]

    logger.info(f"Starting ETL pipeline: hashtags={hashtags}, platforms={platforms or ['tiktok', 'instagram']}, count={count}")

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
        raw_videos = fetch_videos(apify_client, hashtags, count, platforms)

        for raw_video in raw_videos:
            processed += 1

            try:
                # Detectar plataforma desde los datos crudos
                # TikTok tiene "videoMeta", Instagram tiene estructura diferente
                is_instagram = "instagram" in str(raw_video).lower()
                is_tiktok = "tiktok" in str(raw_video).lower() or "diggCount" in str(raw_video)

                # Extraer datos según plataforma
                if is_tiktok:
                    # Estructura de clockworks/tiktok-scraper
                    url = raw_video.get("webVideoUrl", "")
                    plataforma = Plataforma.TIKTOK
                    author_meta = raw_video.get("authorMeta", {})
                    creator_username = author_meta.get("name", author_meta.get("nickName"))
                    creator_followers = author_meta.get("fans", 0)
                    views = raw_video.get("playCount", 0)
                    likes = raw_video.get("diggCount", 0)
                    shares = raw_video.get("shareCount", 0)
                    comments = raw_video.get("commentCount", 0)
                    video_meta = raw_video.get("videoMeta", {})
                    duration_sec = video_meta.get("duration", raw_video.get("duration"))
                elif is_instagram:
                    # Estructura de apify/instagram-scraper (Reels)
                    url = raw_video.get("url", raw_video.get("inputUrl", ""))
                    plataforma = Plataforma.INSTAGRAM
                    creator_username = raw_video.get("ownerUsername") or raw_video.get("owner", {}).get("username")
                    creator_followers = raw_video.get("owner", {}).get("followers", 0)
                    views = raw_video.get("videoViewCount", raw_video.get("videoPlayCount", 0))
                    # Instagram devuelve likesCount=-1 si el creador oculta likes → normalizar a 0
                    raw_likes = raw_video.get("likesCount", raw_video.get("likes", 0))
                    likes = max(0, raw_likes) if raw_likes is not None else 0
                    shares = raw_video.get("shares", 0)  # Instagram no expone shares público
                    comments = raw_video.get("commentsCount", raw_video.get("comments", 0))
                    # Instagram devuelve duration como float, convertir a int
                    raw_duration = raw_video.get("videoDuration", raw_video.get("duration"))
                    duration_sec = int(raw_duration) if raw_duration is not None else None
                else:
                    # Fallback
                    plataforma = Plataforma.TIKTOK
                    url = raw_video.get("url", "")
                    creator_username = raw_video.get("author", raw_video.get("username", ""))
                    creator_followers = raw_video.get("authorFollowers", raw_video.get("followers", 0))
                    views = raw_video.get("views", raw_video.get("playCount", 0))
                    likes = raw_video.get("likes", raw_video.get("diggCount", 0))
                    shares = raw_video.get("shares", raw_video.get("shareCount", 0))
                    comments = raw_video.get("comments", raw_video.get("commentCount", 0))
                    duration_sec = raw_video.get("duration", raw_video.get("videoDuration"))

                # Crear VideoMetadata base (solo métricas de Apify - GRATIS)
                video_metadata = VideoMetadata(
                    url=url,
                    plataforma=plataforma,
                    creator_username=creator_username,
                    creator_followers=creator_followers,
                    views=views,
                    likes=likes,
                    shares=shares,
                    comments=comments,
                    duration_sec=duration_sec,
                    metadata={"raw_apify": raw_video}
                )

                # ⭐ OPTIMIZACIÓN: Filtrar ANTES de Supadata (ahorra créditos)
                # Usar métricas de Apify (gratis) para descartar videos no-virales
                # ANTES de gastar créditos en transcribir con Supadata
                apply_quality_filters(video_metadata)

                # Solo llegan acá los videos que PASARON filtros
                # → ahora sí gastar créditos en Supadata
                logger.info(f"Video passed filters (ER={video_metadata.engagement_rate}%), transcribing...")

                # Extraer hashtags del video (formato difiere por plataforma)
                hashtags_list = raw_video.get("hashtags", [])
                # TikTok: hashtags son [{"name": "x"}, ...] / Instagram: ["x", "y", ...]
                video_hashtags = []
                for h in hashtags_list:
                    if isinstance(h, dict):
                        video_hashtags.append(h.get("name", ""))
                    elif isinstance(h, str):
                        video_hashtags.append(h)

                if supadata_key:
                    enrichment = enrich_with_supadata(video_metadata.url, supadata_key)
                    transcript = enrichment.get("transcript")
                    # Combinar: topics de Supadata (vacíos) + hashtags del video
                    topics = enrichment.get("topics", []) + video_hashtags

                    video_metadata.transcript = transcript
                    video_metadata.transcript_summary = enrichment.get("summary")
                else:
                    # Sin Supadata, usar solo hashtags del video como topics
                    topics = video_hashtags
                    transcript = None
                    logger.info(f"Using {len(topics)} hashtags as topics (no Supadata)")

                # ⭐ EXTRACTOR LLM: clasifica nicho por CONTENIDO real (no hashtag)
                # y extrae estructura rellenable + hook/hold/payoff + frameworks
                # Si el contenido NO es dental (según LLM), se descarta
                openai_key = os.getenv("OPENAI_API_KEY", "")
                if openai_key and transcript:
                    analysis = extract_video_analysis(transcript, video_hashtags)

                    if analysis is None:
                        # LLM dice que NO es dental, o transcript insuficiente → descartar
                        logger.info(f"Video descartado por extractor (no dental o sin transcript clasificable)")
                        failed += 1
                        continue

                    # Poblar con el análisis del LLM (extraído del contenido real)
                    video_metadata.nichos = ["dentistas"]
                    video_metadata.tags_emotional = analysis.get("tags_emotional", [])
                    video_metadata.frameworks_virales = analysis.get("frameworks_virales", ["unknown"])
                    video_metadata.hook_text = analysis.get("hook_text")
                    video_metadata.hold_technique = analysis.get("hold_technique")
                    video_metadata.payoff_technique = analysis.get("payoff_technique")
                    # Guardar estructura rellenable en metadata (universal, reutilizable)
                    estructura = analysis.get("estructura_rellenable")
                    if estructura:
                        video_metadata.metadata["estructura_rellenable"] = estructura
                else:
                    # Sin OpenAI key o sin transcript → fallback heurístico con hashtags
                    logger.warning("No OPENAI_API_KEY o sin transcript, usando heurístico")
                    analysis = analyze_video(transcript, topics, raw_video)
                    video_metadata.nichos = analysis["nichos"]
                    video_metadata.tags_emotional = analysis["tags_emotional"]
                    video_metadata.frameworks_virales = analysis["frameworks_virales"]
                    video_metadata.principios_nicho = analysis["principios_nicho"]

                # Guardar en DB (pasó filtros + transcript + clasificado por LLM)
                saved = save_to_db(video_metadata, db_conn)
                videos_passed.append(saved)
                passed_filters += 1

            except QualityFilterError:
                # Video no pasó filtros - OK, NO gastar Supadata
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

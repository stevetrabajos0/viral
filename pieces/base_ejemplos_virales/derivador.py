"""
Agente Derivador de Principios del Nicho (cross-video, agregado)
SOURCE: ADR-11 (principios del nicho derivados inductivamente)

Lee TODOS los VideoAnalysis de un nicho y DERIVA principios específicos
del nicho (patrones comunes que explican por qué esos videos funcionaron).

DIFERENCIA con el extractor:
  - Extractor: 1 video → taggeo + estructura rellenable (universal, por video)
  - Derivador:  N videos → principios del nicho (específico, agregado)

Los principios NO son hardcoded: emergen del análisis de los videos reales.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List

import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI

from .extractor import get_openai_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


DERIVACION_PROMPT = """Analizás los análisis de {n} videos virales del nicho "{nicho}". Tu trabajo es DERIVAR (inductivamente) los PRINCIPIOS del nicho: patrones comunes que explican por qué estos videos funcionaron en ESTE nicho específico.

## Datos de los videos analizados

{videos_data}

## Tu tarea

Identificá 3-7 PRINCIPIOS del nicho dental. Un principio es una **guía accionable específica** sobre qué hace funcionar el contenido en este nicho.

**IMPORTANTE - distinción clave:**
- ❌ NO es un framework universal (curiosity_gap, before_after, testimonial son universales, aplican a cualquier nicho)
- ✅ SÍ es un principio: un DESCUBRIMIENTO específico del nicho dental (cómo SE APLICAN los frameworks aquí, qué elementos específicos del nicho generan viralidad)

**Ejemplos de principios válidos del nicho dental:**
- "reaccion_paciente_es_peak_payoff": "Mostrar la reacción emocional del paciente al verse el resultado (no solo el resultado técnico) es el momento más compartible"
- "procedimiento_completo_genera_trust": "Mostrar el procedimiento paso a paso (no solo el antes/después) aumenta confianza y posiciona al dentista como autoridad"
- "problema_relatable_apertura": "Empezar con un problema dental que la audiencia reconozca (dientes chuecos, manchas) capta más que starting con la solución"

**Reglas:**
- Basate SOLO en patrones observables en los videos dados (NO inventes)
- Si un patrón aparece en múltiples videos, es más fuerte (mayor strength_score)
- Sé específico del nicho dental (no genérico)

## Respuesta (SOLO JSON válido)

{{
  "principios": [
    {{
      "principio": "nombre_snake_case_descriptivo",
      "descripcion": "explicación específica de por qué funciona en el nicho dental",
      "strength_score": 0.0,
      "aparece_en": 1
    }}
  ]
}}

strength_score: 0.0-1.0 (qué tan fuerte/común es el patrón en los videos)
aparece_en: en cuántos de los {n} videos se ejemplifica este patrón
"""


def get_videos_para_analisis(nicho: str, db_conn=None) -> List[Dict[str, Any]]:
    """
    Lee los videos de un nicho con su análisis extraído para alimentar el derivador.

    Args:
        nicho: Nicho a analizar (ej: "dentistas")
        db_conn: Conexión a DB (opcional)

    Returns:
        Lista de dicts con hook, frameworks, estructura, emociones de cada video
    """
    should_close = db_conn is None
    if db_conn is None:
        db_url = os.getenv("DATABASE_URL")
        if not db_url:
            raise ValueError("DATABASE_URL not set")
        db_conn = psycopg2.connect(db_url)

    try:
        cursor = db_conn.cursor(cursor_factory=RealDictCursor)
        # Solo videos con análisis extraído (tienen estructura rellenable)
        query = """
            SELECT url, hook_text, hold_technique, payoff_technique,
                   frameworks_virales, tags_emotional,
                   metadata->>'estructura_rellenable' as estructura_rellenable,
                   transcript
            FROM videos
            WHERE %s = ANY(nichos)
              AND metadata->>'estructura_rellenable' IS NOT NULL
            ORDER BY engagement_rate DESC
        """
        cursor.execute(query, (nicho,))
        rows = cursor.fetchall()
        logger.info(f"Loaded {len(rows)} videos con análisis para nicho '{nicho}'")
        return [dict(row) for row in rows]

    finally:
        if should_close:
            db_conn.close()


def derivar_principios(
    nicho: str,
    db_conn=None,
    openai_client: Optional[OpenAI] = None
) -> List[Dict[str, Any]]:
    """
    Deriva principios del nicho analizando los videos acumulados.

    Args:
        nicho: Nicho a analizar (ej: "dentistas")
        db_conn: Conexión a DB (opcional)
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Lista de principios derivados
    """
    # 1. Leer videos con análisis del nicho
    videos = get_videos_para_analisis(nicho, db_conn)

    if len(videos) < 2:
        logger.warning(f"Solo {len(videos)} videos con análisis para '{nicho}'. "
                       f"Necesitamos mínimo 2 para derivar patrones.")
        return []

    # 2. Construir resumen de videos para el LLM
    videos_data_parts = []
    for i, v in enumerate(videos, 1):
        transcript_preview = ""
        if v.get("transcript"):
            transcript_preview = f"\n  transcript_preview: {v['transcript'][:150]}..."

        videos_data_parts.append(
            f"Video {i}:\n"
            f"  hook: {v.get('hook_text', 'N/A')}\n"
            f"  frameworks: {v.get('frameworks_virales', [])}\n"
            f"  emociones: {v.get('tags_emotional', [])}\n"
            f"  estructura: {v.get('estructura_rellenable', 'N/A')}"
            f"{transcript_preview}"
        )
    videos_data = "\n\n".join(videos_data_parts)

    # 3. Llamar al LLM
    if openai_client is None:
        openai_client = get_openai_client()

    prompt = DERIVACION_PROMPT.format(
        n=len(videos),
        nicho=nicho,
        videos_data=videos_data
    )

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.4,
            max_tokens=1500
        )

        result = json.loads(response.choices[0].message.content)
        principios = result.get("principios", [])

        logger.info(f"LLM derivó {len(principios)} principios para nicho '{nicho}'")
        return principios

    except json.JSONDecodeError as e:
        logger.error(f"LLM response not valid JSON: {e}")
        return []
    except Exception as e:
        logger.error(f"LLM derivacion failed: {e}")
        return []


def guardar_principios(
    nicho: str,
    principios: List[Dict[str, Any]],
    total_videos: int,
    db_conn=None
) -> int:
    """
    Guarda los principios derivados en la tabla principios_nicho.

    Args:
        nicho: Nicho al que pertenecen
        principios: Lista de principios derivados
        total_videos: Total de videos analizados (para video_count)
        db_conn: Conexión a DB (opcional)

    Returns:
        Cantidad de principios guardados
    """
    if not principios:
        return 0

    should_close = db_conn is None
    if db_conn is None:
        db_url = os.getenv("DATABASE_URL")
        if not db_url:
            raise ValueError("DATABASE_URL not set")
        db_conn = psycopg2.connect(db_url)

    try:
        cursor = db_conn.cursor()

        saved = 0
        for p in principios:
            nombre = p.get("principio", "").strip()
            if not nombre:
                continue

            # ON CONFLICT: actualizar si el principio ya existe (re-derivación)
            insert_query = """
                INSERT INTO principios_nicho (nicho, principio, descripcion, strength_score, video_count)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (nicho, principio) DO UPDATE
                SET descripcion = EXCLUDED.descripcion,
                    strength_score = EXCLUDED.strength_score,
                    video_count = EXCLUDED.video_count,
                    updated_at = NOW()
            """
            cursor.execute(insert_query, (
                nicho,
                nombre,
                p.get("descripcion"),
                float(p.get("strength_score", 0.0)),
                int(p.get("aparece_en", 0))
            ))
            saved += 1

        db_conn.commit()
        logger.info(f"Guardados {saved} principios para nicho '{nicho}' (de {total_videos} videos)")
        return saved

    finally:
        if should_close:
            db_conn.close()


def run_derivador(nicho: str = "dentistas", db_conn=None) -> List[Dict[str, Any]]:
    """
    Pipeline completo del derivador: lee videos → deriva principios → guarda.

    Args:
        nicho: Nicho a analizar
        db_conn: Conexión a DB (opcional)

    Returns:
        Lista de principios derivados y guardados
    """
    logger.info(f"=== Derivador de principios para nicho '{nicho}' ===")

    videos = get_videos_para_analisis(nicho, db_conn)
    if len(videos) < 2:
        logger.warning(f"Insuficientes videos ({len(videos)}) para derivar principios")
        return []

    principios = derivar_principios(nicho, db_conn)
    guardar_principios(nicho, principios, len(videos), db_conn)

    return principios

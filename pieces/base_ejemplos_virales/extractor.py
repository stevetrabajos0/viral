"""
Agente Extractor de Video (universal, por video)
SOURCE: ADR-11 (estructuras universales vs principios del nicho)

Lee el transcript de un video y extrae:
  1. Clasifica si es del nicho correcto (por CONTENIDO, no hashtag)
  2. Extrae estructura rellenable (universal, sin contenido literal)
  3. Detecta frameworks virales, hook/hold/payoff, tags emocionales

NO deriva principios del nicho (eso es otro agente: el derivador).
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List

from openai import OpenAI

from .errors import AnalysisFailedError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


EXTRACTION_PROMPT = """Analizás el transcript de un video viral de redes sociales. Tu trabajo es extraer la ESTRUCTURA (no el contenido literal) y clasificar el nicho real.

TRANSCRIPT:
{transcript}

HASHTAGS DEL VIDEO: {hashtags}

## Tu tarea

1. **Clasificar nicho por CONTENIDO REAL (no por hashtag):**
   Los hashtags suelen ser engañosos (#dentist puede ser comedia). Basate en el CONTENIDO del transcript.
   ¿Es contenido DENTAL / SALUD BUCAL? (procedimientos, consejos dentales, transformaciones de sonrisa, ortodoncia, blanqueamiento, etc.)

2. **Si SÍ es dental, extraé:**
   - `hook_text`: qué capta la atención en los primeros segundos (1 frase descriptiva)
   - `hold_technique`: qué mantiene al espectador viendo (1 frase)
   - `payoff_technique`: la recompensa emocional/informativa final (1 frase)
   - `frameworks_virales`: cuáles aplican de esta lista: ["curiosity_gap", "pattern_interrupt", "counterintuitive", "vulnerability_to_victory", "personal_result", "my_system_claim", "before_after", "testimonial", "educational", "asmr", "social_proof", "listicle", "storytime"]
   - `tags_emotional`: emociones que genera de esta lista: ["humor", "surprise", "inspiration", "disgust", "curiosity", "satisfaction", "fear", "trust", "cringe", "nostalgia"]
   - `estructura_rellenable`: el patrón narrativo ABSTRACTO con placeholders [entre corchetes]. Ej: "[Establecer problema del paciente] → [Mostrar procedimiento] → [Revelar resultado + reacción]". NO copies contenido literal.

3. **Si NO es dental** (comedia, lifestyle, fitness, etc.): marcá `es_dental: false`.

## Respuesta (SOLO JSON válido, sin markdown)

{{
  "es_dental": true,
  "nicho": "dentistas",
  "hook_text": "...",
  "hold_technique": "...",
  "payoff_technique": "...",
  "frameworks_virales": ["..."],
  "tags_emotional": ["..."],
  "estructura_rellenable": "..."
}}

O si no es dental:
{{
  "es_dental": false,
  "nicho": null
}}
"""


def get_openai_client() -> OpenAI:
    """Obtener cliente OpenAI desde API key"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")
    return OpenAI(api_key=api_key)


def extract_video_analysis(
    transcript: Optional[str],
    hashtags: List[str],
    openai_client: Optional[OpenAI] = None
) -> Optional[Dict[str, Any]]:
    """
    Extrae análisis estructurado de un video usando LLM.

    Args:
        transcript: Transcript del video (de Supadata)
        hashtags: Hashtags del video (de Apify, contextuales)
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Dict con el análisis extraído, o None si:
        - No hay transcript suficiente
        - El contenido NO es del nicho dental (descartar)
        - Falla el LLM
    """
    # Sin transcript o muy corto, no se puede clasificar bien
    if not transcript or len(transcript.strip()) < 50:
        logger.info("Transcript vacío/corto (<50 chars), saltando extracción LLM")
        return None

    if openai_client is None:
        openai_client = get_openai_client()

    prompt = EXTRACTION_PROMPT.format(
        transcript=transcript[:3000],  # Limitar para no exceder tokens
        hashtags=", ".join(hashtags) if hashtags else "(sin hashtags)"
    )

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=800
        )

        result = json.loads(response.choices[0].message.content)

        # Si no es dental, retornar None (descartar)
        if not result.get("es_dental", False):
            logger.info(f"LLM: contenido NO es dental → descartar (nicho real: {result.get('nicho_real', 'desconocido')})")
            return None

        logger.info(
            f"LLM extraction OK: dental ✓ | "
            f"frameworks={result.get('frameworks_virales', [])} | "
            f"emociones={result.get('tags_emotional', [])}"
        )
        return result

    except json.JSONDecodeError as e:
        logger.error(f"LLM response not valid JSON: {e}")
        return None
    except Exception as e:
        logger.error(f"LLM extraction failed: {e}")
        return None

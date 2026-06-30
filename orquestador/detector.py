"""
Detector de intención del orquestador
SOURCE: plan 1-probar-pipeline-e2e.md Task 4.1
"""

import logging
from typing import Dict, Optional, List, Any
from enum import Enum

from openai import OpenAI

from .errors import DetectionError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Intent(str, Enum):
    """Intenciones detectadas"""
    SELECCIONAR_PRODUCTO = "seleccionar_producto"  # Usuario define qué va a vender
    ENTENDER_REQUEST = "entender_request"  # Usuario explica qué necesita
    GENERAR_CONTENIDO = "generar_contenido"  # Solicita generar ideas/guiones
    PEDIR_CHANGES = "pedir_changes"  # Solicita cambios a algo generado
    DESPEDIDA = "despedida"  # Termina la conversación


def get_openai_client() -> OpenAI:
    """Obtener cliente OpenAI desde API key"""
    import os
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")
    return OpenAI(api_key=api_key)


def detect_intent(message: str, estado: Dict[str, Any]) -> Intent:
    """
    Detecta la intención del usuario

    Args:
        message: Mensaje del usuario
        estado: Estado actual de la sesión

    Returns:
        Intent detectado
    """
    logger.info(f"Detecting intent for message: {message[:50]}...")

    message_lower = message.lower()

    # Reglas heurísticas para walking skeleton
    if any(word in message_lower for word in ["chau", "gracias", "listo", "bye"]):
        return Intent.DESPEDIDA

    if any(word in message_lower for word in ["cambiá", "otra", "modificá", "ajustá", "me gusta pero"]):
        return Intent.PEDIR_CHANGES

    if any(word in message_lower for word in ["generá", "creá", "ideas", "guion", "guiones", "script"]):
        return Intent.GENERAR_CONTENIDO

    if any(word in message_lower for word in ["vendo", "mi producto", "es un", "tengo un"]):
        return Intent.SELECCIONAR_PRODUCTO

    # Default: entender request
    return Intent.ENTENDER_REQUEST


def extract_entities(message: str) -> Dict[str, Any]:
    """
    Extrae entidades del mensaje (producto, objetivo, tono, angulo)

    Args:
        message: Mensaje del usuario

    Returns:
        Dict con entidades extraídas
    """
    logger.info(f"Extracting entities from: {message[:50]}...")

    entities = {
        "producto": None,
        "objetivo": None,
        "tono": None,
        "angulo": None,
        "categoria": None
    }

    message_lower = message.lower()

    # Extracción simple con keywords (para walking skeleton)
    if any(word in message_lower for word in ["vendo", "producto", "mi marca"]):
        # Intentar extraer nombre del producto
        words = message_lower.split()
        for i, word in enumerate(words):
            if word in ["vendo", "producto", "es"]:
                if i + 1 < len(words):
                    entities["producto"] = words[i + 1].capitalize()
                    break

    # Detectar objetivo
    if any(word in message_lower for word in ["ventas", "vender", "conversión"]):
        entities["objetivo"] = "ventas"
    elif any(word in message_lower for word in ["awareness", "conocimiento", "alcanzar"]):
        entities["objetivo"] = "awareness"
    elif any(word in message_lower for word in ["engagement", "engagement"]):
        entities["objetivo"] = "engagement"

    # Detectar tono
    if any(word in message_lower for word in ["profesional", "serio", "formal"]):
        entities["tono"] = "professional"
    elif any(word in message_lower for word in ["casual", "relax", "informal"]):
        entities["tono"] = "casual"
    elif any(word in message_lower for word in ["urgente", "ya", "ahora"]):
        entities["tono"] = "urgent"

    # Detectar ángulo
    if "before after" in message_lower or "antes después" in message_lower:
        entities["angulo"] = "before-after"
    elif "tutorial" in message_lower or "cómo" in message_lower:
        entities["angulo"] = "tutorial"
    elif "testimonio" in message_lower or "experiencia" in message_lower:
        entities["angulo"] = "testimonial"

    logger.info(f"Extracted entities: {entities}")
    return entities


def detect_intent_with_llm(message: str, estado: Dict[str, Any], openai_client: Optional[OpenAI] = None) -> Intent:
    """
    Detecta intención usando LLM (más preciso, más lento)

    Args:
        message: Mensaje del usuario
        estado: Estado actual
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Intent detectado
    """
    if openai_client is None:
        openai_client = get_openai_client()

    # Construir contexto del estado
    estado_text = f"""
Estado actual:
- Producto seleccionado: {estado.get('producto_seleccionado', 'Ninguno')}
- Objetivo: {estado.get('objetivo', 'No definido')}
- Variante count: {estado.get('variante_count', 0)}
"""

    prompt = f"""
Clasificá la intención del usuario en UNA de estas categorías:
- seleccionar_producto: El usuario define qué va a vender/promocionar
- entender_request: El usuario explica qué necesita (aún no está claro)
- generar_contenido: Solicita generar ideas o guiones
- pedir_changes: Solicita cambios/modificaciones a algo generado
- despedida: Termina la conversación

{estado_text}

Mensaje del usuario:
{message}

Respondé solo con el nombre de la intención (ej: "generar_contenido").
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0.3
        )

        intent_str = response.choices[0].message.content.strip().lower()

        # Mapear a enum
        for intent in Intent:
            if intent.value in intent_str or intent.value.replace("_", "") in intent_str.replace(" ", "").replace("_", ""):
                logger.info(f"Detected intent (LLM): {intent}")
                return intent

        # Fallback a intent por defecto
        logger.warning(f"Could not parse LLM response '{intent_str}', defaulting to entender_request")
        return Intent.ENTENDER_REQUEST

    except Exception as e:
        logger.error(f"LLM intent detection failed: {e}")
        # Fallback a detección heurística
        return detect_intent(message, estado)

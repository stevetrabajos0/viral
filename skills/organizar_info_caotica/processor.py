"""
Procesador de skill organizar-info-caotica
SOURCE: plan 1-probar-pipeline-e2e.md Task 2.1
"""

import os
import logging
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse

import requests
from openai import OpenAI

from .schemas import (
    InputData,
    BusinessProfile,
    Producto,
    ProcessResult,
    InferenceRequest,
    InferenceResponse
)
from .errors import ValidationError, ProcessingError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_openai_client() -> OpenAI:
    """Obtener cliente OpenAI desde API key"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")
    return OpenAI(api_key=api_key)


def process_url(url: str) -> Dict[str, Any]:
    """
    Scraper web básico para extraer datos de URL

    Args:
        url: URL a procesar

    Returns:
        Dict con datos extraídos de la página

    Raises:
        ProcessingError: Si falla el scraping
    """
    logger.info(f"Processing URL: {url}")

    try:
        # Headers para evitar ser bloqueado
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Para walking skeleton, extracción básica
        # En producción, usar BeautifulSoup o scraper dedicado

        # Extraer título
        title = url.split("/")[-1].replace("-", " ").title()

        result = {
            "url": url,
            "title": title,
            "domain": urlparse(url).netloc,
            "raw_html": response.text[:1000]  # Primeros 1000 chars
        }

        logger.info(f"URL processed: {url}")
        return result

    except requests.RequestException as e:
        logger.error(f"Failed to process URL {url}: {e}")
        raise ProcessingError("URL_PROCESSING_FAILED", f"Failed to process URL: {e}")


def process_text(text: str) -> Dict[str, Any]:
    """
    Extractor NLP básico de texto libre

    Args:
        text: Texto a procesar

    Returns:
        Dict con datos extraídos del texto
    """
    logger.info(f"Processing text (len={len(text)})")

    # Para walking skeleton, extracción básica con keywords
    text_lower = text.lower()

    # Detectar palabras clave de productos
    keywords = {
        "precio": ["price", "cost", "$", "€", "£"],
        "categoria": ["category", "collection", "type"],
        "descripcion": ["description", "about", "features"],
    }

    extracted = {}

    for field, patterns in keywords.items():
        for pattern in patterns:
            if pattern in text_lower:
                # Extraer contexto simple (palabra después del pattern)
                idx = text_lower.find(pattern)
                words_after = text_lower[idx:].split()[:5]
                extracted[field] = " ".join(words_after[1:6])  # Skip el pattern
                break

    result = {
        "text": text,
        "extracted": extracted
    }

    logger.info(f"Text processed: {len(extracted)} fields extracted")
    return result


def infer_with_llm(description: str, openai_client: Optional[OpenAI] = None) -> Dict[str, Any]:
    """
    Completa campos faltantes usando LLM

    Args:
        description: Descripción del producto/negocio
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Dict con campos inferidos
    """
    if openai_client is None:
        openai_client = get_openai_client()

    logger.info("Inferring missing fields with LLM")

    prompt = f"""
A partir de la siguiente descripción de un producto o negocio, extrae:
1. Nombre del producto
2. Categoría
3. Target audience
4. 2-3 beneficios principales
5. Un unique value proposition

Descripción:
{description}

Responde en formato JSON:
{{
    "nombre": "...",
    "categoria": "...",
    "target_audience": "...",
    "beneficios": ["...", "..."],
    "unique_value_prop": "..."
}}
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        import json
        inferred = json.loads(response.choices[0].message.content)

        logger.info(f"LLM inference completed: {list(inferred.keys())}")
        return inferred

    except Exception as e:
        logger.error(f"LLM inference failed: {e}")
        return {}


def validate_coherence(profile: BusinessProfile) -> List[str]:
    """
    Detecta contradicciones en el perfil

    Args:
        profile: Perfil a validar

    Returns:
        Lista de warnings (vacío si no hay problemas)
    """
    warnings = []

    # Validación: si tiene precio, debe tener nombre
    if profile.producto.precio and not profile.producto.nombre:
        warnings.append("Product has price but no name")

    # Validación: si tiene target audience, debe tener categoria
    if profile.producto.target_audience and not profile.producto.categoria:
        warnings.append("Product has target audience but no category")

    # Validación: beneficios no deben estar vacíos si hay descripcion
    if profile.producto.descripcion and not profile.producto.beneficios:
        warnings.append("Product has description but no benefits extracted")

    if warnings:
        logger.warning(f"Coherence warnings: {warnings}")

    return warnings


def generate_profile(input_data: InputData, openai_client: Optional[OpenAI] = None) -> ProcessResult:
    """
    Orquestador principal - genera BusinessProfile desde input caótico

    Args:
        input_data: Input (URL o texto)
        openai_client: Cliente OpenAI (opcional)

    Returns:
        ProcessResult con perfil generado
    """
    logger.info(f"Generating profile from {input_data.source_type}")

    errors = []
    warnings = []
    producto_data: Dict[str, Any] = {}

    try:
        # Procesar según tipo de input
        if input_data.source_type == "url" and input_data.url:
            url_data = process_url(input_data.url)
            producto_data["url"] = input_data.url
            producto_data["nombre"] = url_data.get("title")

            # Inferir con LLM desde el contenido
            inferred = infer_with_llm(url_data.get("title", ""), openai_client)
            producto_data.update(inferred)

        elif input_data.source_type == "text" and input_data.text:
            text_data = process_text(input_data.text)
            producto_data["nombre"] = input_data.text[:50]  # Primeras 50 palabras

            # Inferir con LLM desde el texto completo
            inferred = infer_with_llm(input_data.text, openai_client)
            producto_data.update(inferred)

        elif input_data.raw_data:
            # Datos ya procesados
            producto_data = input_data.raw_data.copy()

        else:
            errors.append("No valid input provided (url, text, or raw_data)")
            return ProcessResult(success=False, errors=errors)

        # Crear producto
        producto = Producto(**producto_data)

        # Crear perfil completo
        profile = BusinessProfile(
            producto=producto,
            industria=producto_data.get("industria"),
            nicho=producto_data.get("nicho"),
            tono=producto_data.get("tono", "professional"),
            objetivos=producto_data.get("objetos", []),
            angulo=producto_data.get("angulo"),
            unique_value_prop=producto_data.get("unique_value_prop")
        )

        # Validar coherencia
        warnings = validate_coherence(profile)

        logger.info(f"Profile generated successfully: {profile.producto.nombre}")

        return ProcessResult(
            success=True,
            profile=profile,
            errors=errors,
            warnings=warnings
        )

    except Exception as e:
        logger.error(f"Profile generation failed: {e}")
        errors.append(str(e))
        return ProcessResult(success=False, errors=errors)


def infer_missing_fields(
    partial_profile: BusinessProfile,
    target_fields: List[str],
    openai_client: Optional[OpenAI] = None
) -> InferenceResponse:
    """
    Infiere campos específicos faltantes

    Args:
        partial_profile: Parfil con campos faltantes
        target_fields: Campos a inferir
        openai_client: Cliente OpenAI (opcional)

    Returns:
        InferenceResponse con campos inferidos y confidence scores
    """
    if openai_client is None:
        openai_client = get_openai_client()

    logger.info(f"Inferring fields: {target_fields}")

    # Construir prompt con contexto disponible
    context_lines = []
    if partial_profile.producto.nombre:
        context_lines.append(f"Producto: {partial_profile.producto.nombre}")
    if partial_profile.producto.descripcion:
        context_lines.append(f"Descripción: {partial_profile.producto.descripcion}")
    if partial_profile.producto.categoria:
        context_lines.append(f"Categoría: {partial_profile.producto.categoria}")

    context = "\n".join(context_lines)

    prompt = f"""
A partir del siguiente contexto de un producto, infiere los campos solicitados:

Contexto:
{context}

Campos a inferir: {", ".join(target_fields)}

Responde en formato JSON con cada campo y su confidence (0-1):
{{
    "campo1": {{"value": "...", "confidence": 0.9}},
    "campo2": {{"value": "...", "confidence": 0.7}}
}}
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        import json
        result = json.loads(response.choices[0].message.content)

        inferred_fields = {}
        confidence_scores = {}

        for field, data in result.items():
            inferred_fields[field] = data.get("value")
            confidence_scores[field] = data.get("confidence", 0.5)

        return InferenceResponse(
            inferred_fields=inferred_fields,
            confidence_scores=confidence_scores
        )

    except Exception as e:
        logger.error(f"Field inference failed: {e}")
        return InferenceResponse(
            inferred_fields={},
            confidence_scores={}
        )

"""
Lógica de aplicación de frameworks virales
SOURCE: plan 1-probar-pipeline-e2e.md Task 3.2
Mirar shard skill-aplicar-frameworks-virales para documentación completa
"""

import os
import logging
from typing import List, Dict, Optional, Any

from openai import OpenAI

from .frameworks import (
    FRAMEWORKS,
    get_frameworks_by_nicho,
    all_framework_ids
)
from .schemas import Idea, GenerateIdeasRequest, GenerateIdeasResponse
from .errors import FrameworkApplicationError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_openai_client() -> OpenAI:
    """Obtener cliente OpenAI desde API key"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")
    return OpenAI(api_key=api_key)


def select_frameworks(contexto: Dict[str, Any], objetivos: List[str]) -> List[str]:
    """
    Selecciona frameworks relevantes según contexto y objetivos

    Args:
        contexto: Dict con nicho, tono, plataforma, etc.
        objetivos: Lista de objetivos (ej. ventas, awareness)

    Returns:
        Lista de framework IDs seleccionados
    """
    nicho = contexto.get("nicho", "general")

    # Para walking skeleton, selección simple basada en nicho
    framework_ids = get_frameworks_by_nicho(nicho)

    # Si no hay suficientes, agregar frameworks general-purpose
    if len(framework_ids) < 5:
        general_ids = get_frameworks_by_nicho("general")
        framework_ids.extend([fw for fw in general_ids if fw not in framework_ids])

    # Limitar a top 8 para no abrumar
    selected = framework_ids[:8]

    logger.info(f"Selected {len(selected)} frameworks for niche {nicho}")
    return selected


def apply_framework(
    framework_id: str,
    producto: Dict[str, Any],
    angulo: Optional[str] = None,
    openai_client: Optional[OpenAI] = None
) -> str:
    """
    Aplica un framework específico a un producto

    Args:
        framework_id: ID del framework
        producto: Dict con datos del producto
        angulo: Ángulo específico (opcional)
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Concepto generado
    """
    framework = FRAMEWORKS.get(framework_id)
    if not framework:
        raise FrameworkApplicationError("UNKNOWN_FRAMEWORK", f"Framework {framework_id} not found")

    if openai_client is None:
        openai_client = get_openai_client()

    logger.info(f"Applying framework {framework_id} to product")

    # Construir prompt
    prompt = f"""
Actuá como experto en contenido viral. Aplicá el framework "{framework['name']}" al siguiente producto.

FRAMEWORK:
{framework['description']}
Patrón: {framework['pattern']}
Ejemplo: {framework['example']}

PRODUCTO:
Nombre: {producto.get('nombre', '')}
Descripción: {producto.get('descripcion', '')}
Categoría: {producto.get('categoria', '')}
Beneficios: {', '.join(producto.get('beneficios', []))}

ÁNGULO: {angulo or 'No especificado'}

Generá un concepto de hook (15-25 segundos) siguiendo el patrón del framework.
Respondé solo con el concepto, sin explicaciones.
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.8
        )

        concepto = response.choices[0].message.content.strip()

        logger.info(f"Generated concept using {framework_id}")
        return concepto

    except Exception as e:
        logger.error(f"Failed to apply framework {framework_id}: {e}")
        raise FrameworkApplicationError("APPLICATION_FAILED", f"Failed to apply framework: {e}")


def generate_ideas(
    producto: Dict[str, Any],
    request: str,
    ejemplos_virales: List[Any],
    openai_client: Optional[OpenAI] = None,
    count: int = 5
) -> List[Idea]:
    """
    Genera 3-5 ideas de guiones aplicando frameworks virales

    Args:
        producto: Dict con datos del producto
        request: Request del usuario
        ejemplos_virales: Lista de ejemplos virales del nicho
        openai_client: Cliente OpenAI (opcional)
        count: Cantidad de ideas a generar (3-5)

    Returns:
        Lista de Idea generadas
    """
    if openai_client is None:
        openai_client = get_openai_client()

    logger.info(f"Generating {count} ideas for product: {producto.get('nombre', 'Unknown')}")

    # Seleccionar frameworks relevantes
    contexto = {
        "nicho": producto.get("categoria", "general"),
        "tono": "casual",  # Default para viral
        "plataforma": "tiktok"  # Default para walking skeleton
    }

    selected_frameworks = select_frameworks(contexto, [])

    # Generar ideas aplicando diferentes frameworks
    ideas: List[Idea] = []

    for i, framework_id in enumerate(selected_frameworks[:count]):
        try:
            concepto = apply_framework(
                framework_id,
                producto,
                angulo=request,
                openai_client=openai_client
            )

            # Crear idea con estructura
            idea = Idea(
                numero=i + 1,
                framework=framework_id,
                framework_name=FRAMEWORKS[framework_id]["name"],
                hook=concepto,
                hold=None,  # Se genera en fase de escritura detallada
                payoff=None,  # Se genera en fase de escritura detallada
                producto=producto.get("nombre"),
                categoria=producto.get("categoria"),
                angulo=request
            )

            ideas.append(idea)

        except Exception as e:
            logger.error(f"Failed to generate idea with framework {framework_id}: {e}")
            continue

    logger.info(f"Generated {len(ideas)} ideas successfully")

    # Validar que tengamos al menos 3 ideas
    if len(ideas) < 3:
        logger.warning(f"Only {len(ideas)} ideas generated, expected at least 3")

    return ideas


def refine_idea(
    idea: Idea,
    feedback: str,
    openai_client: Optional[OpenAI] = None
) -> Idea:
    """
    Ajusta una idea según feedback del usuario

    Args:
        idea: Idea original
        feedback: Feedback del usuario
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Idea refinada
    """
    if openai_client is None:
        openai_client = get_openai_client()

    logger.info(f"Refining idea #{idea.numero} with feedback")

    prompt = f"""
Tenés este concepto de hook viral:

FRAMEWORK: {idea.framework_name}
CONCEPTO ACTUAL:
{idea.hook}

FEEDBACK DEL USUARIO:
{feedback}

Ajustá el concepto siguiendo el feedback pero manteniendo el framework.
Respondé solo con el concepto ajustado.
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.7
        )

        hook_ajustado = response.choices[0].message.content.strip()

        # Retornar idea con hook actualizado
        idea_refinada = idea.model_copy(update={"hook": hook_ajustado})

        logger.info(f"Idea #{idea.numero} refined successfully")
        return idea_refinada

    except Exception as e:
        logger.error(f"Failed to refine idea: {e}")
        raise FrameworkApplicationError("REFINE_FAILED", f"Failed to refine idea: {e}")


def expand_to_full_script(
    idea: Idea,
    ejemplos_virales: List[Any],
    openai_client: Optional[OpenAI] = None
) -> str:
    """
    Expande una idea a un guion completo con estructura HOOK-HOLD-PAYOFF

    Args:
        idea: Idea a expandir
        ejemplos_virales: Ejemplos del nicho para referencia
        openai_client: Cliente OpenAI (opcional)

    Returns:
        Guion completo
    """
    if openai_client is None:
        openai_client = get_openai_client()

    logger.info(f"Expanding idea #{idea.numero} to full script")

    # Preparar ejemplos de referencia
    ejemplos_text = ""
    if ejemplos_virales:
        ejemplos_text = "\n\nEJEMPLOS VIRALES DEL NICHO:\n"
        for i, ejemplo in enumerate(ejemplos_virales[:3]):
            if hasattr(ejemplo, 'video_data'):
                ejemplos_text += f"\n{i+1}. {ejemplo.video_data.transcript_summary or ejemplo.video_data.hook_text or 'Sin summary'}\n"

    prompt = f"""
Actuá como experto en guiones virales. Expandí este concepto a un guion completo.

CONCEPTO (HOOK):
Framework: {idea.framework_name}
Hook: {idea.hook}

PRODUCTO:
{idea.producto} ({idea.categoria})
Ángulo: {idea.angulo}
{ejemplos_text}

Estructurá el guion con:
1. HOOK: El concepto ya dado (10-15 seg)
2. HOLD: Desarrollo que mantiene la atención (20-30 seg)
3. PAYOFF: Cierre satisfactorio con CTA (10-15 seg)

Duración total: 40-60 segundos.

Respondé con el guion completo formateado.
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
            temperature=0.7
        )

        guion = response.choices[0].message.content.strip()

        logger.info(f"Idea #{idea.numero} expanded to full script")

        # Actualizar idea con hold/payoff
        idea_con_estructura = _parse_script_to_idea(guion, idea)

        return guion

    except Exception as e:
        logger.error(f"Failed to expand idea: {e}")
        raise FrameworkApplicationError("EXPANSION_FAILED", f"Failed to expand idea: {e}")


def _parse_script_to_idea(script: str, idea: Idea) -> Idea:
    """
    Parsea un guion completo para extraer HOOK-HOLD-PAYOFF

    Para walking skeleton, parsing simple basado en secciones
    """
    lines = script.split("\n")

    hook_lines = []
    hold_lines = []
    payoff_lines = []

    current_section = "hook"

    for line in lines:
        line_upper = line.strip().upper()

        if "HOOK" in line_upper or "1." in line:
            current_section = "hook"
        elif "HOLD" in line_upper or "2." in line or "DESARROLLO" in line_upper:
            current_section = "hold"
        elif "PAYOFF" in line_upper or "3." in line or "CTA" in line_upper or "CIERRE" in line_upper:
            current_section = "payoff"
        elif line.strip():
            if current_section == "hook":
                hook_lines.append(line)
            elif current_section == "hold":
                hold_lines.append(line)
            elif current_section == "payoff":
                payoff_lines.append(line)

    # Actualizar idea
    return idea.model_copy(update={
        "hook": "\n".join(hook_lines) if hook_lines else idea.hook,
        "hold": "\n".join(hold_lines) if hold_lines else None,
        "payoff": "\n".join(payoff_lines) if payoff_lines else None
    })

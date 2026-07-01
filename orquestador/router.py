"""
Router de skills del orquestador
SOURCE: plan 1-probar-pipeline-e2e.md Task 4.2
"""

import logging
from typing import Dict, Any, Optional, List

from .detector import Intent
from .state_manager import get_session, update_session, SessionState
from .errors import RouterError

# Imports de skills (van a existir cuando se implementen)
# from skills.organizar_info_caotica.processor import generate_profile
# from skills.aplicar_frameworks_virales.applier import generate_ideas

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def route(intent: Intent, estado: SessionState, message: str) -> Dict[str, Any]:
    """
    Routea la intención a la skill correspondiente

    Args:
        intent: Intención detectada
        estado: Estado actual de la sesión
        message: Mensaje del usuario

    Returns:
        Dict con respuesta para el usuario
    """
    logger.info(f"Routing intent: {intent}")

    try:
        if intent == Intent.SELECCIONAR_PRODUCTO:
            return call_skill_seleccionar_producto(estado, message)

        elif intent == Intent.ENTENDER_REQUEST:
            return call_skill_entender_request(estado, message)

        elif intent == Intent.GENERAR_CONTENIDO:
            return call_skill_generar_contenido(estado, message)

        elif intent == Intent.PEDIR_CHANGES:
            return call_skill_pedir_changes(estado, message)

        elif intent == Intent.DESPEDIDA:
            return call_skill_despedida(estado, message)

        else:
            return {
                "response": "No entendí tu pedido. ¿Podés reformular?",
                "next_state": estado
            }

    except Exception as e:
        logger.error(f"Error routing intent {intent}: {e}")
        raise RouterError("ROUTE_FAILED", f"Failed to route intent: {e}")


def call_skill_seleccionar_producto(estado: SessionState, message: str) -> Dict[str, Any]:
    """
    Skill: Seleccionar producto ( REFERENCIA - se construye en otro slice)
    """
    logger.info("Calling skill: seleccionar_producto")

    # Para walking skeleton, extracción simple
    producto = _extract_producto_from_message(message)

    # Actualizar estado
    estado.producto_seleccionado = producto
    estado.objetivo = "ventas"  # Default

    response = f"""
¡Perfecto! Entiendo que querés generar contenido para: {producto}

Para ayudarte mejor, necesito saber:
- ¿Cuál es el objetivo? (ventas, awareness, engagement)
- ¿Qué tono preferís? (profesional, casual, urgente)
- ¿Algún ángulo en particular? (before-after, tutorial, testimonio)
"""

    return {
        "response": response,
        "next_state": estado
    }


def call_skill_entender_request(estado: SessionState, message: str) -> Dict[str, Any]:
    """
    Skill: Entender request ( REFERENCIA - se construye en otro slice)
    """
    logger.info("Calling skill: entender_request")

    response = """
Entiendo. Estoy procesando tu pedido...

Para generar contenido viral, necesito:
1. Qué producto/servicio querés promocionar
2. Cuál es el objetivo principal
3. El tono que buscás

¿Podés darme estos detalles?
"""

    return {
        "response": response,
        "next_state": estado
    }


def call_skill_consultar_ejemplos(nicho: str, filters: Dict[str, Any]) -> List[Any]:
    """
    Skill: Consultar ejemplos virales (REFERENCIA - usa base-ejemplos-virales)
    """
    logger.info(f"Calling skill: consultar_ejemplos (nicho={nicho})")

    # Para walking skeleton, mock simple
    # En producción, esto llama a pieces/base-ejemplos-virales/rag.py

    mock_ejemplos = [
        {
            "url": "https://tiktok.com/@user/video1",
            "transcript_summary": "Ejemplo viral de ecommerce con before-after dramático",
            "engagement_rate": 12.5
        }
    ]

    return mock_ejemplos


def call_skill_aplicar_frameworks(
    producto: Dict[str, Any],
    request: str,
    ejemplos_virales: List[Any]
) -> List[Dict[str, Any]]:
    """
    Skill: Aplicar frameworks virales (IMPLEMENTADO en este slice)
    """
    logger.info("Calling skill: aplicar_frameworks_virales")

    try:
        from skills.aplicar_frameworks_virales.applier import generate_ideas

        ideas = generate_ideas(
            producto=producto,
            request=request,
            ejemplos_virales=ejemplos_virales,
            count=5
        )

        # Convertir a dict para respuesta
        ideas_dict = [
            {
                "numero": idea.numero,
                "framework": idea.framework,
                "framework_name": idea.framework_name,
                "hook": idea.hook,
                "has_complete_structure": idea.has_complete_structure
            }
            for idea in ideas
        ]

        return ideas_dict

    except Exception as e:
        logger.error(f"Failed to apply frameworks: {e}")
        raise RouterError("FRAMEWORKS_FAILED", f"Failed to apply frameworks: {e}")


def call_skill_escribir_guion(idea: Dict[str, Any], ejemplos_virales: List[Any]) -> str:
    """
    Skill: Escribir guion detallado ( REFERENCIA - se construye en otro slice)
    """
    logger.info("Calling skill: escribir_guion (REFERENCE)")

    # Para walking skeleton, placeholder
    return """
[HOOK]
{hook}

[HOLD]
Desarrollo del contenido...

[PAYOFF]
CTA y cierre...
""".format(hook=idea.get("hook", "Tu hook aquí"))


def call_skill_generar_contenido(estado: SessionState, message: str) -> Dict[str, Any]:
    """
    Skill: Generar contenido (orquestra consultar ejemplos + aplicar frameworks)
    """
    logger.info("Calling skill: generar_contenido")

    # Verificar que tengamos producto
    if not estado.producto_seleccionado:
        return {
            "response": "Antes de generar contenido, necesito saber qué producto querés promocionar.",
            "next_state": estado
        }

    # Construir dict del producto
    producto = {
        "nombre": estado.producto_seleccionado,
        "categoria": estado.metadata.get("categoria", "general"),
        "descripcion": estado.metadata.get("descripcion", ""),
        "beneficios": estado.metadata.get("beneficios", [])
    }

    # Consultar ejemplos virales
    nicho = producto.get("categoria", "general")
    ejemplos = call_skill_consultar_ejemplos(nicho, {})

    # Aplicar frameworks
    request = estado.metadata.get("angulo") or message
    ideas = call_skill_aplicar_frameworks(producto, request, ejemplos)

    # Preparar respuesta
    response_lines = [
        f"¡Genial! Generé {len(ideas)} ideas de guiones para **{producto['nombre']}**:\n"
    ]

    for idea in ideas:
        response_lines.append(f"\n**Idea {idea['numero']}** - {idea['framework_name']}")
        response_lines.append(f"{idea['hook']}")

    response_lines.append("\n\n¿Te gustaría que expanda alguna de estas ideas a un guion completo?")
    response_lines.append("Escribí el número de la idea que más te gustó.")

    # Actualizar estado
    estado.variante_count += 1
    estado.last_generated_ideas = ideas

    return {
        "response": "\n".join(response_lines),
        "next_state": estado
    }


def call_skill_pedir_changes(estado: SessionState, message: str) -> Dict[str, Any]:
    """
    Skill: Pedir changes ( REFERENCIA - se construye en otro slice)
    """
    logger.info("Calling skill: pedir_changes")

    response = """
Entiendo que querés ajustar algo. ¿Qué te gustaría modificar?

Podés:
- Cambiar el ángulo
- Probar otro framework
- Ajustar el tono
- Modificar el producto
"""

    return {
        "response": response,
        "next_state": estado
    }


def call_skill_despedida(estado: SessionState, message: str) -> Dict[str, Any]:
    """
    Skill: Despedida
    """
    logger.info("Calling skill: despedida")

    response = """
¡Perfecto! Cuando quieras generar más contenido viral, volvé.

Acá tenés un resumen de lo que generamos:
- Producto: {}
- Ideas generadas: {}

¡Éxito con tus videos! 🚀
""".format(
        estado.producto_seleccionado or "No definido",
        estado.variante_count
    )

    return {
        "response": response,
        "next_state": estado,
        "end_session": True
    }


def _extract_producto_from_message(message: str) -> str:
    """Extrae nombre del producto del mensaje (simple para walking skeleton)"""
    words = message.split()
    for i, word in enumerate(words):
        if word.lower() in ["vendo", "producto", "es", "marca"]:
            if i + 1 < len(words):
                return words[i + 1].capitalize()
    return "Tu Producto"

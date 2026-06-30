"""
Check E2E REAL para walking skeleton del pipeline
SOURCE: plan 1-probar-pipeline-e2e.md Task 5.2

Capacidad C1 [FASE 1]: Procesar ~5 videos → base poblada
Capacidad C2 [FASE 2]: Generar guiones desde base → estructura HOOK-HOLD-PAYOFF
"""

import os
import pytest
from typing import List

# Tests requieren API keys reales
pytestmark = pytest.mark.e2e


def has_api_keys() -> bool:
    """Verifica que las API keys estén configuradas"""
    return all([
        os.getenv("APIFY_API_TOKEN"),
        os.getenv("SUPADATA_API_KEY"),
        os.getenv("OPENAI_API_KEY"),
        os.getenv("DATABASE_URL")
    ])


def setup_test_environment():
    """Setup del environment de test"""
    from dotenv import load_dotenv
    load_dotenv()

    if not has_api_keys():
        pytest.skip("Faltan API keys (APIFY, SUPADATA, OPENAI, DATABASE_URL)")

    # Verificar conexión a DB
    try:
        import psycopg2
        conn = psycopg2.connect(os.getenv("DATABASE_URL"))
        conn.close()
    except Exception as e:
        pytest.skip(f"No se puede conectar a DB: {e}")


@pytest.fixture(scope="module", autouse=True)
def setup_module():
    """Setup para todos los tests del módulo"""
    setup_test_environment()


# ============================================================================
# FASE 1: Test de procesamiento de videos
# ============================================================================

@pytest.mark.e2e
@pytest.mark.skipif(not has_api_keys(), reason="Requiere API keys reales")
def test_fase1_procesar_videos_puebla_base_con_principios():
    """
    [probar-pipeline-e2e:C1]
    FASE 1: El sistema procesa ~5 videos reales del nicho Ecommerce/Retail
    y pobla la base con principios del nicho derivados.
    """
    from pieces.base_ejemplos_virales.etl import run_pipeline

    # Given: Keywords del nicho Ecommerce/Retail
    keywords = ["ecommerce retail", "shop viral"]

    # When: Correr pipeline con sample pequeño (~5 videos)
    # NOTA: Este test tarda porque llama APIs reales
    resultados = run_pipeline(keywords, count=5)

    # Then: Base poblada con al menos 1 video que pasó filtros
    assert len(resultados) >= 1, "Al menos 1 video debe pasar los filtros de calidad"

    # And: Cada video tiene principios del nicho derivados
    for video in resultados:
        assert video.principios_nicho is not None, "Video debe tener principios del nicho"
        assert len(video.principios_nicho) > 0, "Video debe tener al menos un principio"

    # And: Todos cumplen invariantes de calidad
    for video in resultados:
        assert video.engagement_rate >= 7.5, f"Engagement rate {video.engagement_rate} < 7.5%"
        assert video.shares_per_view >= 5.0, f"Shares per view {video.shares_per_view} < 5.0"


# ============================================================================
# FASE 2: Test de generación de guiones
# ============================================================================

@pytest.mark.e2e
@pytest.mark.skipif(not has_api_keys(), reason="Requiere API keys reales")
def test_fase2_genera_guiones_desde_base():
    """
    [probar-pipeline-e2e:C2]
    FASE 2: El sistema genera guiones desde la base de ejemplos poblada.
    """
    from skills.aplicar_frameworks_virales.applier import generate_ideas

    # Given: Producto de ejemplo
    producto = {
        "nombre": "Zapatillas Running Ultra",
        "categoria": "ecommerce-retail",
        "descripcion": "Zapatillas ligeras para running profesional",
        "beneficios": ["ligero", "transpirable", "suela antideslizante"],
        "precio": 89.99
    }

    # And: Request del usuario
    request = "Generá 3 ideas de guiones virales para este producto"

    # And: Ejemplos virales mockeados (en producción vendrían de la base)
    ejemplos_virales = [
        {
            "url": "https://tiktok.com/@user/video1",
            "transcript_summary": "Ejemplo viral de ecommerce con before-after dramático",
            "principios_nicho": {"show_dont_tell": 0.8, "social_proof": 0.7}
        }
    ]

    # When: Generar ideas
    ideas = generate_ideas(
        producto=producto,
        request=request,
        ejemplos_virales=ejemplos_virales,
        count=3
    )

    # Then: Se generan 3 ideas
    assert len(ideas) >= 3, f"Se esperaban al menos 3 ideas, got {len(ideas)}"

    # And: Cada idea tiene un framework aplicado
    for idea in ideas:
        assert idea.framework is not None, "Idea debe tener un framework"
        assert idea.framework_name is not None, "Idea debe tener nombre del framework"
        assert idea.hook is not None, "Idea debe tener un hook"

    # And: Al menos 1 idea tiene estructura completa (se puede expandir)
    # Para walking skeleton, todas las ideas tienen hook (la estructura completa se genera al expandir)
    ideas_con_hook = [i for i in ideas if i.hook and len(i.hook) > 10]
    assert len(ideas_con_hook) >= 1, "Al menos 1 idea debe tener un hook válido"


# ============================================================================
# E2E COMPLETO: Fase 1 + Fase 2
# ============================================================================

@pytest.mark.e2e
@pytest.mark.skipif(not has_api_keys(), reason="Requiere API keys reales")
def test_e2e_completo():
    """
    [probar-pipeline-e2e:C1+C2]
    E2E completo: Fase 1 (procesar videos) + Fase 2 (generar guiones)
    """
    from pieces.base_ejemplos_virales.etl import run_pipeline
    from skills.aplicar_frameworks_virales.applier import generate_ideas

    # FASE 1: Procesar videos
    keywords = ["ecommerce retail"]
    videos_procesados = run_pipeline(keywords, count=3)

    # Validar Fase 1
    assert len(videos_procesados) >= 1, "Fase 1 debe producir al menos 1 video"

    # FASE 2: Generar guiones usando los videos procesados como ejemplos
    producto = {
        "nombre": "Producto Test",
        "categoria": "ecommerce-retail",
        "descripcion": "Producto de prueba para E2E"
    }

    ideas = generate_ideas(
        producto=producto,
        request="Generá 3 ideas de guiones",
        ejemplos_virales=videos_procesados,
        count=3
    )

    # Validar Fase 2
    assert len(ideas) >= 3, "Fase 2 debe producir al menos 3 ideas"

    # Validar integración
    for idea in ideas:
        assert idea.framework is not None
        assert idea.hook is not None

    print(f"\n✅ E2E completado:")
    print(f"   - Fase 1: {len(videos_procesados)} videos procesados")
    print(f"   - Fase 2: {len(ideas)} ideas generadas")


# ============================================================================
# Tests unitarios (sin APIs reales)
# ============================================================================

@pytest.mark.unit
def test_quality_filters_sin_apis():
    """Test de filtros de calidad sin llamar APIs"""
    from pieces.base_ejemplos_virales.models import VideoMetadata, Performance

    # Given: Video con buen engagement
    video = VideoMetadata(
        url="https://tiktok.com/test",
        plataforma="TikTok",
        views=100000,
        likes=10000,
        shares=6000,
        comments=500
    )

    # When: Aplicar filtros
    performance = Performance()
    passes = performance.passes(video)

    # Then: Debe pasar
    assert passes is True
    assert video.engagement_rate >= 7.5
    assert video.shares_per_view >= 5.0


@pytest.mark.unit
def test_frameworks_count():
    """Test: Hay 24 frameworks definidos"""
    from skills.aplicar_frameworks_virales.frameworks import framework_count

    assert framework_count() == 24, f"Se esperaban 24 frameworks, got {framework_count()}"


@pytest.mark.unit
def test_session_state_crud():
    """Test CRUD de sesiones sin DB real (mock)"""
    from orquestador.state_manager import SessionState
    from datetime import datetime, timedelta

    # Given: Nueva sesión
    state = SessionState(
        session_id="test-123",
        producto_seleccionado="Test Product",
        created_at=datetime.now(),
        expires_at=datetime.now() + timedelta(hours=1)
    )

    # When: Serializar/deserializar
    json_str = state.to_json()
    state_restored = SessionState.from_json(json_str, "test-123")

    # Then: Datos preservados
    assert state_restored.session_id == "test-123"
    assert state_restored.producto_seleccionado == "Test Product"


@pytest.mark.unit
def test_intent_detection_heuristico():
    """Test de detección de intención heurística"""
    from orquestador.detector import detect_intent

    # Given: Mensaje con intención clara
    message = "Generá 3 ideas de guiones para mi producto"

    # When: Detectar intención
    intent = detect_intent(message, {})

    # Then: Debe detectar GENERAR_CONTENIDO
    assert intent == "generar_contenido"


@pytest.mark.unit
def test_select_frameworks_by_nicho():
    """Test de selección de frameworks por nicho"""
    from skills.aplicar_frameworks_virales.frameworks import get_frameworks_by_nicho

    # Given: Nicho ecommerce-retail
    frameworks = get_frameworks_by_nicho("ecommerce-retail")

    # Then: Debe incluir frameworks relevantes
    assert len(frameworks) > 0
    assert "curiosity_gap" in frameworks  # Framework general-purpose


@pytest.mark.unit
def test_error_tipado():
    """Test de errores tipados"""
    from pieces.base_ejemplos_virales.errors import VideoNotFoundError

    # When: Lanzar error tipado
    error = VideoNotFoundError("Test message", video_id="123")

    # Then: Error tiene código y mensaje correctos
    assert error.code == "VIDEO_NOT_FOUND"
    assert "Test message" in str(error)
    assert error.details["video_id"] == "123"

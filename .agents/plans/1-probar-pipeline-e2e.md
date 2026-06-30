# Plan: probar-pipeline-e2e · Walking Skeleton E2E del Pipeline

**Tipo:** NEW_CAPABILITY (greenfield) · **Issue:** #1 · **Pieza(s):** base-ejemplos-virales, skill-organizar-info-caotica, skill-aplicar-frameworks-virales, orquestador-generar-contenido · **Outcome:** probar-pipeline-e2e/01 · **Área:** testing

---

## Summary

Walking skeleton end-to-end del pipeline Analizador + Generador con datos reales del nicho Ecommerce/Retail. Construye:
- Schema PostgreSQL híbrido (arrays + JSONB + generated columns) para `base-ejemplos-virales`
- Pipeline ETL Apify → Supadata → Análisis → Base de ejemplos
- Orquestador con state store en PostgreSQL
- Skill de aplicación de frameworks virales
- Skill de organización de info caótica

El walking skeleton valida que el sistema pueda procesar 50-100 videos reales, derivar principios del nicho, y generar guiones útiles (al menos 3 de 5 con estructura HOOK-HOLD-PAYOFF completa).

---

## Fuera de Scope

- **Análisis visual de video** → diferido a v2 (ADR-12) · `consumidor: probar-pipeline-e2e`
- **Multi-nicho** → solo Ecommerce/Retail (ADR-7)
- **Generación de video** → solo guiones, fase 2
- **UI/polishing** → focus en funcionalidad E2E
- **skill-escribir-guion-detallado** → REFERENCIA (no se construye en este slice)
- **catalogo-productos** → REFERENCIA (consumido por skill-organizar-info-caotica, no se construye)

---

## Forks Resueltos

### Fork #1: Schema PostgreSQL para base-ejemplos-virales
**Decisión:** Híbrido (arrays nativos + JSONB + generated columns)
**Dónde quedó:** Realización local → este plan (Task 1.2)
**Evidencia:** JSONB 7x más rápido que joins, TOAST tax evitado con generated columns

### Fork #2: State Store para orquestador
**Decisión:** PostgreSQL (tabla `orquestador_sessions`)
**Dónde quedó:** Realización local → este plan (Task 4.3)
**Evidencia:** Tendencia 2026 consolidación en Postgres, Precision@5 >94%
**Migración vN:** Si latencia >100ms es crítica, patrón write-through a Redis

### Fork #3: Estrategia de Embeddings para RAG
**Decisión:** Hierarchical (summary primary + chunks secondary)
**Dónde quedó:** Realización local → este plan (Task 1.4)
**Evidencia:** Best practice 2025, hybrid search dense+BM25
**Implementación v1:** Summary de Supadata + BM25 sobre hook_text + reranking

---

## Principios Chequeados

| Principio | Veredicto | Notas |
|-----------|-----------|-------|
| **Modularidad** | OK | Cada pieza en su carpeta (vertical slice) |
| **Cohesión** | OK | Cada archivo hace UNA cosa |
| **Separación de Preocupaciones** | OK | Capas en una dirección (datos → lógica → entrada) |
| **Abstracción** | OK | Esperar 3 ocurrencias antes de extraer helper |
| **Bajo Acoplamiento** | OK | Módulos se hablan por contratos (tipos/interfaces) |
| **Testabilidad** | OK | Cada pieza testeable aisladamente |
| **Errores Tipados** | OK | Todo error sale explícito con código |
| **Idempotencia** | OK | Operaciones que escriben son seguras de reintentar |

**Deuda detectada:** Ninguna (greenfield).

---

## Patrones a Seguir

De `code-patterns.md` (universal, no hay código yet):

```python
# Patrón: Vertical Slice
# Cada pieza vive en su propia carpeta con todo su stack
# SOURCE: code-patterns.md §2

# Estructura target:
pieces/
├── base-ejemplos-virales/
│   ├── schema.sql              # Schema PostgreSQL
│   ├── models.py               # Tipos/contratos
│   ├── etl.py                  # Pipeline Apify → Supadata → DB
│   ├── rag.py                  # Búsqueda semántica
│   ├── errors.py               # Errores tipados
│   └── tests/
│       └── test_etl.py
├── skills/
│   ├── organizar-info-caotica/
│   │   ├── processor.py         # Lógica principal
│   │   ├── schemas.py           # Tipos de entrada/salida
│   │   ├── errors.py
│   │   └── tests/
│   ├── aplicar-frameworks-virales/
│   │   ├── frameworks.py        # Los 24 frameworks codificados
│   │   ├── applier.py           # Lógica de aplicación
│   │   ├── schemas.py
│   │   └── tests/
└── orquestador/
    ├── detector.py              # Detector de intención
    ├── router.py                # Router de skills
    ├── state_manager.py         # Gestión de estado
    ├── errors.py
    └── tests/
```

```python
# Patrón: Errores Tipados
# SOURCE: code-patterns.md §4

class Error(Exception):
    """Base error con código"""
    code: str
    message: str

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")

class VideoNotFoundError(Error):
    """Video no encontrado en base"""
    code = "VIDEO_NOT_FOUND"

class AnalysisFailedError(Error):
    """El análisis del video falló"""
    code = "ANALYSIS_FAILED"
```

```python
# Patrón: One Source of Truth
# SOURCE: code-patterns.md §3

# Derivar tipos de un solo schema
from pydantic import BaseModel

class VideoMetadata(BaseModel):
    """Schema único de verdad"""
    url: str
    plataforma: Plataforma
    engagement_rate: float  # >= 7.5%
    completion_rate: float  # >= 80%
    # ...

# Derivar otros tipos desde este
class VideoCreate(VideoMetadata):
    """Para crear video"""
    pass

class VideoResponse(VideoMetadata):
    """Para respuesta API"""
    id: str
    created_at: datetime
```

---

## Archivos a Tocar

| Archivo | Acción | Por qué |
|---------|--------|---------|
| `pieces/base-ejemplos-virales/schema.sql` | CREATE | Schema PostgreSQL híbrido (Fork #1) |
| `pieces/base-ejemplos-virales/models.py` | CREATE | Tipos/contratos de la base |
| `pieces/base-ejemplos-virales/etl.py` | CREATE | Pipeline ETL Apify → Supadata → DB |
| `pieces/base-ejemplos-virales/rag.py` | CREATE | Búsqueda semántica (Fork #3) |
| `pieces/base-ejemplos-virales/errors.py` | CREATE | Errores tipados |
| `skills/organizar-info-caotica/processor.py` | CREATE | Procesador de info caótica |
| `skills/organizar-info-caotica/schemas.py` | CREATE | Tipos de entrada/salida |
| `skills/aplicar-frameworks-virales/frameworks.py` | CREATE | Los 24 frameworks codificados |
| `skills/aplicar-frameworks-virales/applier.py` | CREATE | Lógica de aplicación |
| `orquestador/detector.py` | CREATE | Detector de intención |
| `orquestador/router.py` | CREATE | Router de skills |
| `orquestador/state_manager.py` | CREATE | Gestión de estado (Fork #2) |
| `.env.example` | CREATE | Template de variables de entorno |
| `requirements.txt` | CREATE | Dependencias Python |
| `conformance/test_probar_pipeline_e2e.py` | CREATE | Check E2E (capacidad C1) |

---

## Tasks

### 0. Pre-requisitos [MANUAL]

**0.1. [MANUAL] Configurar Supadata.ai**
- Ir a https://supadata.ai
- Crear cuenta
- Obtener API key
- Agregar a `.env`: `SUPADATA_API_KEY=sk-...`

**0.2. [MANUAL] Configurar Apify**
- Ir a https://apify.com
- Crear cuenta
- Obtener API token
- Agregar a `.env`: `APIFY_API_TOKEN=...`

**0.3. [MANUAL] Configurar OpenAI (para embeddings)**
- Obtener API key
- Agregar a `.env`: `OPENAI_API_KEY=sk-...`

**0.4. [MANUAL] Crear database PostgreSQL**
- Opción A: Docker local
  ```bash
  docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=viral postgres:16
  ```
- Opción B: Cloud (Supabase, Neon, Railway)
- Agregar a `.env`:
  ```
  DATABASE_URL=postgresql://user:pass@host:5432/viral
  ```

**0.5. [MANUAL] Configurar Vector DB**
- Para v1 walking skeleton: usar pgvector extensión de Postgres
- Habilitar extensión:
  ```sql
  CREATE EXTENSION IF NOT EXISTS vector;
  ```

**0.6. [MANUAL] Crear entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install --upgrade pip
```

---

### 1. Base de Ejemplos Virales

**1.1. Crear schema PostgreSQL híbrido**
- **Archivo:** `pieces/base-ejemplos-virales/schema.sql`
- **Hacer:** Crear tabla `videos` con:
  - Columns relacional (id, url, plataforma, views, likes, shares, creator_followers)
  - Arrays nativos (nichos TEXT[], tags_emotional TEXT[])
  - JSONB para metadata variable
  - Generated columns para engagement_rate, nicho, formato
  - Índices GIN jsonb_path_ops
- **Validar:** `psql $DATABASE_URL -f schema.sql` → sin errores

**1.2. Crear tipos/contratos (models.py)**
- **Archivo:** `pieces/base-ejemplos-virales/models.py`
- **Hacer:**
  - Definir `Plataforma` enum (TikTok, Instagram, YouTube)
  - Definir `VideoMetadata` con todos los campos del shard
  - Definir `Performance` con filtros invariantes (engagement_rate >= 7.5, completion_rate >= 80, shares_per_view >= 5, ratio_5x >= 5.0)
  - Definir `VideoCreate`, `VideoResponse`
- **Mirror:** `schema.sql` → los tipos deben mapear 1:1
- **Validar:** `python -c "from models import VideoMetadata; print(VideoMetadata.__fields__)"` → todos los campos presentes

**1.3. Implementar pipeline ETL (Apify → Supadata → DB)**
- **Archivo:** `pieces/base-ejemplos-virales/etl.py`
- **Hacer:**
  - `fetch_videos(apify_client, keywords)` → scraper de TikTok/Instagram
  - `enrich_with_supadata(video_url, supadata_client)` → transcript + topics + summary
  - `analyze_video(transcript, topics)` → clasificación + tagging
  - `apply_quality_filters(video)` → invariantes ADR-9, ADR-10
  - `save_to_db(video, db)` → persistir
  - `run_pipeline(keywords, count=50)` → orquestador del pipeline
- **Mirror:** `schema.sql` → los campos deben coincidir
- **Validar:** `python -m pytest tests/test_etl.py::test_fetch_videos` → mock responses

**1.4. Implementar búsqueda semántica (RAG)**
- **Archivo:** `pieces/base-ejemplos-virales/rag.py`
- **Hacer:**
  - `create_embedding(text, openai_client)` → text-embedding-3-large
  - `store_embedding(video_id, embedding, db)` → pgvector
  - `search_similar(query, top_k=5, db)` → hybrid search (dense + BM25)
  - `rerank_results(results, query)` → cross-encoder
  - `get_examples_by_nicho(nicho, filters)` → búsqueda filtrada
- **Mirror:** Fork #3 → summary primary, chunks secondary
- **Validar:** `python -m pytest tests/test_rag.py::test_hybrid_search` → resultados ordenados por relevancia

**1.5. Crear errores tipados**
- **Archivo:** `pieces/base-ejemplos-virales/errors.py`
- **Hacer:**
  - `VideoNotFoundError` (code: VIDEO_NOT_FOUND)
  - `AnalysisFailedError` (code: ANALYSIS_FAILED)
  - `QualityFilterError` (code: QUALITY_FILTER_FAILED)
  - `EmbeddingError` (code: EMBEDDING_FAILED)
- **Validar:** `python -c "from errors import VideoNotFoundError; raise VideoNotFoundError('test')"` → "[VIDEO_NOT_FOUND] test"

---

### 2. Skill: Organizar Info Caótica

**2.1. Implementar procesador de info caótica**
- **Archivo:** `skills/organizar-info-caotica/processor.py`
- **Hacer:**
  - `process_url(url)` → scraper web
  - `process_text(text)` → extractor NLP
  - `infer_with_llm(description)` → completar campos faltantes
  - `validate_coherence(business_profile)` → detectar contradicciones
  - `generate_profile(input_data)` → orquestador principal
- **Mirror:** `catalogo-productos` → respetar schema Producto
- **Validar:** `python -m pytest tests/test_processor.py::test_process_url` → mock responses

**2.2. Crear schemas de entrada/salida**
- **Archivo:** `skills/organizar-info-caotica/schemas.py`
- **Hacer:**
  - `InputData` (URL o texto libre)
  - `BusinessProfile` (output estructurado)
  - `Producto` (coincide con catalogo-productos)
- **Validar:** `python -c "from schemas import BusinessProfile; print(BusinessProfile.__fields__)"` → todos los campos del shard

---

### 3. Skill: Aplicar Frameworks Virales

**3.1. Codificar los 24 frameworks de hooks**
- **Archivo:** `skills/aplicar-frameworks-virales/frameworks.py`
- **Hacer:**
  - Lista de 24 frameworks con nombre + descripción + ejemplo
  - `curiosity_gap`, `pattern_interrupt`, `counterintuitive`, `vulnerability_to_victory`, `personal_result`, `my_system_claim`, + 18 más
- **Mirror:** Shard `skill-aplicar-frameworks-virales` → frameworks documentados
- **Validar:** `python -c "from frameworks import FRAMEWORKS; print(len(FRAMEWORKS))"` → 24

**3.2. Implementar lógica de aplicación**
- **Archivo:** `skills/aplicar-frameworks-virales/applier.py`
- **Hacer:**
  - `select_frameworks(contexto, objetivos)` → seleccionar frameworks relevantes
  - `apply_framework(framework, producto, angulo)` → generar concepto
  - `generate_ideas(producto, request, ejemplos_virales)` → 3-5 ideas
  - `refine_idea(idea, feedback)` -> ajustar según usuario
- **Mirror:** ADR-11 → ESTRUCTURAS universales + PRINCIPIOS específicos del nicho
- **Validar:** `python -m pytest tests/test_applier.py::test_generate_ideas` → 3-5 ideas con framework aplicado

---

### 4. Orquestador

**4.1. Implementar detector de intención**
- **Archivo:** `orquestador/detector.py`
- **Hacer:**
  - `detect_intent(message, estado)` → seleccionar_producto | entender_request | generar_contenido | pedir_changes
  - `extract_entities(message)` → producto, objetivo, tono, angulo
- **Validar:** `python -m pytest tests/test_detector.py::test_detect_intent` → intención correcta

**4.2. Implementar router de skills**
- **Archivo:** `orquestador/router.py`
- **Hacer:**
  - `route(intent, estado)` → dispatch a skill correspondiente
  - `call_skill_referenciar_producto()`
  - `call_skill_entender_request()`
  - `call_skill_consultar_ejemplos()`
  - `call_skill_aplicar_frameworks()`
  - `call_skill_escribir_guion()`
- **Mirror:** ADR-1 → Orquestador como CAPA SEPARADA
- **Validar:** `python -m pytest tests/test_router.py::test_route` → skill correcta llamada

**4.3. Implementar gestor de estado**
- **Archivo:** `orquestador/state_manager.py`
- **Hacer:**
  - `SessionState` class (producto_seleccionado, objetivo, tono, angulo, variante_count)
  - `create_session(session_id)` → crear en DB
  - `update_session(session_id, updates)` → actualizar
  - `get_session(session_id)` → recuperar
  - `cleanup_expired_sessions()` → TTL cleanup
- **Mirror:** Fork #2 → PostgreSQL como state store
- **Validar:** `python -m pytest tests/test_state_manager.py::test_crud_session` → estado persiste y recupera

**4.4. Crear errores tipados del orquestador**
- **Archivo:** `orquestador/errors.py`
- **Hacer:**
  - `SessionNotFoundError` (code: SESSION_NOT_FOUND)
  - `InvalidStateError` (code: INVALID_STATE)
  - `MaxVariantsError` (code: MAX_VARIANTS) → límite de 3 variantes
- **Validar:** `python -c "from orquestador.errors import MaxVariantsError; raise MaxVariantsError('test')"` → "[MAX_VARIANTS] test"

---

### 5. Integración y Testing

**5.1. Crear tests unitarios**
- **Archivos:** `pieces/*/tests/*.py`, `skills/*/tests/*.py`, `orquestador/tests/*.py`
- **Hacer:**
  - Test de cada función principal con mocks
  - Test de invariantes (filtros de calidad, límites)
  - Test de errores tipados
- **Validar:** `pytest --cov` → >80% cobertura

**5.2. Crear Check E2E REAL (ambas fases)**
- **Archivo:** `conformance/test_probar_pipeline_e2e.py`
- **Hacer:**
  - Test de capacidad C1 - **FASE 1**: Procesar ~5 videos reales con APIs reales
    - Usa Apify + Supadata + OpenAI reales (requere API keys en .env)
    - Valida que base esté poblada con principios del nicho
  - Test de capacidad C2 - **FASE 2**: Generar guiones desde base poblada
    - Simula request de usuario para producto Ecommerce
    - Valida que se generan 3-5 ideas con framework aplicado
    - Valida que al menos 1 idea tiene estructura HOOK-HOLD-PAYOFF
  - Taguear con `[probar-pipeline-e2e:C1]` `[probar-pipeline-e2e:C2]`
- **Validar:** `pytest conformance/test_probar_pipeline_e2e.py -v` → pasa (requiere APIs reales)

**5.3. [OPTIONAL] Validación manual interactiva**
- **Hacer:** (opcional, para demo/verificación visual)
  - Ejecutar CLI del orquestador
  - Simular conversación real con usuario
  - Verificar que el feel/UX es correcto
- **Validar:** Conversación fluye natural, guiones visibles con estructura completa

---

### 6. Dependencias y Configuración

**6.1. Crear requirements.txt**
- **Archivo:** `requirements.txt`
- **Hacer:**
  ```
  # Core
  pydantic>=2.0
  psycopg2-binary>=2.9
  pgvector>=0.2

  # API clients
  apify>=1.0
  openai>=1.0

  # LLM
  langchain>=0.1
  langchain-openai>=0.0

  # Testing
  pytest>=7.0
  pytest-cov>=4.0
  pytest-asyncio>=0.21
  ```

**6.2. Crear .env.example**
- **Archivo:** `.env.example`
- **Hacer:**
  ```
  # Database
  DATABASE_URL=postgresql://user:pass@host:5432/viral

  # APIs
  SUPADATA_API_KEY=sk-...
  APIFY_API_TOKEN=...
  OPENAI_API_KEY=sk-...

  # Config
  MAX_VARIANTS=3
  SESSION_TTL=3600
  ```

**6.3. [MANUAL] Instalar dependencias**
```bash
pip install -r requirements.txt
```

---

## Validation

```bash
# Type check
python -m mypy pieces/ skills/ orquestador/

# Lint
python -m ruff check pieces/ skills/ orquestador/

# Tests
pytest --cov=pieces --cov=skills --cov=orquestador --cov=conformance

# E2E check
pytest conformance/test_probar_pipeline_e2e.py -v
```

---

## Check E2E

**Capacidad C1 [FASE 1]:** El sistema PROCESA ~5 videos del nicho → Base poblada con principios

**Capacidad C2 [FASE 2]:** El sistema GENERA guiones desde la base → Guiones con estructura HOOK-HOLD-PAYOFF

```python
# conformance/test_probar_pipeline_e2e.py
import pytest
from pieces.base_ejemplos_virales.etl import run_pipeline
from pieces.base_ejemplos_virales.models import VideoMetadata
from orquestador.detector import detect_intent
from orquestador.router import route
from skills.aplicar_frameworks_virales.applier import generate_ideas
import os

@pytest.mark.e2e
@pytest.mark.skipif(
    not all([os.getenv("APIFY_API_TOKEN"), os.getenv("SUPADATA_API_KEY"), os.getenv("OPENAI_API_KEY")]),
    reason="Requiere API keys reales (APIFY, SUPADATA, OPENAI)"
)
def test_fase1_procesar_videos_puebla_base_con_principios():
    """
    [probar-pipeline-e2e:C1]
    FASE 1: El sistema procesa ~5 videos reales del nicho Ecommerce/Retail
    y pobla la base con principios del nicho derivados.
    """
    # Given: Keywords del nicho Ecommerce/Retail
    keywords = ["ecommerce retail", "shop viral", "product video"]

    # When: Correr pipeline con sample pequeño (~5 videos)
    resultados = run_pipeline(keywords, count=5)

    # Then: Base poblada con al menos 1 video que pasó filtros
    assert len(resultados) >= 1, "Al menos 1 video debe pasar los filtros de calidad"

    # And: Cada video tiene principios del nicho derivados
    for video in resultados:
        assert video.principios_nicho is not None
        assert len(video.principios_nicho) > 0, "Video debe tener principios del nicho"

    # And: Todos cumplen invariantes de calidad (engagement >= 7.5%, shares >= 5/1000)
    for video in resultados:
        assert video.engagement_rate >= 7.5, f"Engagement rate {video.engagement_rate} < 7.5%"
        assert video.shares_per_view >= 5.0, f"Shares per view {video.shares_per_view} < 5.0"


@pytest.mark.e2e
@pytest.mark.skipif(
    not all([os.getenv("APIFY_API_TOKEN"), os.getenv("SUPADATA_API_KEY"), os.getenv("OPENAI_API_KEY")]),
    reason="Requiere API keys reales (APIFY, SUPADATA, OPENAI)"
)
def test_fase2_genera_guiones_desde_base():
    """
    [probar-pipeline-e2e:C2]
    FASE 2: El sistema genera guiones desde la base de ejemplos poblada.
    """
    # Given: Base poblada con videos del nicho (del test anterior)
    from pieces.base_ejemplos_virales.rag import search_similar
    from pieces.base_ejemplos_virales.models import VideoResponse

    # When: Usuario hace request para producto Ecommerce
    producto = {
        "nombre": "Zapatillas Running",
        "categoria": "Deportes",
        "precio": 89.99,
        "features": ["ligero", "transpirable", "suela antideslizante"]
    }

    # And: Generar ideas de guiones aplicando frameworks virales
    ideas = generate_ideas(
        producto=producto,
        request="Generá 3 ideas de guiones virales para este producto",
        ejemplos_virales=search_similar("zapatillas running viral", top_k=3)
    )

    # Then: Se generan 3-5 ideas
    assert 3 <= len(ideas) <= 5, f"Se esperaban 3-5 ideas, got {len(ideas)}"

    # And: Cada idea tiene un framework aplicado
    for idea in ideas:
        assert idea.framework is not None, "Idea debe tener un framework aplicado"

    # And: Al menos 1 idea tiene estructura HOOK-HOLD-PAYOFF completa
    ideas_con_estructura = [i for i in ideas if i.hook and i.hold and i.payoff]
    assert len(ideas_con_estructura) >= 1, "Al menos 1 idea debe tener estructura completa"


@pytest.mark.e2e
def test_e2e_completo():
    """
    [probar-pipeline-e2e:C1+C2]
    E2E completo: Fase 1 + Fase 2 integradas.
    Este test valida el walking skeleton end-to-end.
    """
    # FASE 1: Procesar videos
    keywords = ["ecommerce retail"]
    resultados = run_pipeline(keywords, count=5)

    # FASE 2: Generar guiones desde la base poblada
    ideas = generate_ideas(
        producto={"nombre": "Producto Test", "categoria": "Retail"},
        request="Generá 3 ideas",
        ejemplos_virales=resultados[:3]
    )

    # Validar integración
    assert len(resultados) >= 1, "Fase 1 debe producir al menos 1 video"
    assert len(ideas) >= 3, "Fase 2 debe producir al menos 3 ideas"
```

**Nota:**
- Tests E2E requieren API keys reales (configurar en .env antes de correr)
- Tests unitarios usan mocks (no requieren APIs)
- Para capacities SUBJETIVAS (UI/feel), veredicto en issue (guion verlo-vos).

---

## Acceptance Criteria

- [ ] Schema PostgreSQL creado (arrays + JSONB + generated columns)
- [ ] Pipeline ETL funciona (Apify → Supadata → DB)
- [ ] Base poblada con ~5 videos reales del nicho Ecommerce/Retail (Fase 1)
- [ ] Filtros de calidad aplicados (engagement >= 7.5%, shares >= 5/1000)
- [ ] Búsqueda semántica RAG funciona (hybrid search dense + BM25)
- [ ] Skill organizar-info-caotica procesa URLs/texto → structured data
- [ ] Skill aplicar-frameworks-virales genera 3-5 ideas con framework aplicado
- [ ] Orquestador coordina el flujo (detector → router → state manager)
- [ ] State store en PostgreSQL persiste y recupera sesiones
- [ ] Check E2E C1 (Fase 1) pasa: procesar ~5 videos → base poblada
- [ ] Check E2E C2 (Fase 2) pasa: generar guiones desde base → estructura HOOK-HOLD-PAYOFF
- [ ] Documentación de pasos manuales completada (.env.example configurado)

---

## Tasks Completados

| # | Task | Archivo(s) | Estado |
|---|------|------------|--------|
| 1 | Crear estructura de directorios | pieces/, skills/, orquestador/, conformance/ | ✅ |
| 2 | Schema + models (base-ejemplos-virales) | schema.sql, models.py | ✅ |
| 3 | Pipeline ETL (etl.py) | etl.py | ✅ |
| 4 | RAG (rag.py) | rag.py | ✅ |
| 5 | Errores tipados (base) | errors.py | ✅ |
| 6 | Skill organizar-info-caotica | processor.py, schemas.py, errors.py | ✅ |
| 7 | Skill aplicar-frameworks-virales | frameworks.py, applier.py, schemas.py, errors.py | ✅ |
| 8 | Orquestador | detector.py, router.py, state_manager.py, errors.py | ✅ |
| 9 | Dependencias y configuración | requirements.txt, .env.example | ✅ |
| 10 | Tests y Check E2E | test_probar_pipeline_e2e.py | ✅ |

**Correcciones aplicadas:**
- Directorios renombrados (guiones → underscores) para compatibilidad Python
- Field validator removido de models.py (engagement_rate es @property)
- Sintaxis corregida en frameworks.py (comillas anidadas)

**Nota:** Tests E2E requieren:
1. API keys reales (APIFY, SUPADATA, OPENAI)
2. Database PostgreSQL configurada
3. Dependencias instaladas (pip install -r requirements.txt)

---
tipo: core
subdominio: contenido-viral
deps_out: []
---
# base-ejemplos-virales

**Propósito:** Almacenar y servir ejemplos virales curados con tagging inteligente para uso en RAG durante la generación de contenido.

## TO-BE — la intención
**Paradigma:** La base es un dataset global con tagging inteligente (NO por nicho, sino por tags multidimensionales). Cada ejemplo tiene: id, url, plataforma, tags (nichos, formato, hook_type, estructura, duracion, performance metrics), y extracted data (hook_text, hook_framework, estructura_narrativa, emotional_trigger). La base se popula con pipeline: Apify (metadata) → Supadata (transcript/topics/structured) → Análisis con agente (clasificación) → Guarda en base. Los filtros de calidad aplican: engagement_rate >= 7.5%, completion_rate >= 80% (para <15s), shares_per_view >= 5%.

**Invariantes:**
- La base SIEMPRE incluye ejemplos con performance metrics verificadas
- La base NUNCA incluye ejemplos con engagement_rate < 7.5% (filtro de basura)
- La base SIEMPRE tiene tags multidimensionales (nichos, formato, hook_type, emotional_trigger, performance tier)

**Field model:**
- **Campos de sistema (built-in, neutros):** id, url, plataforma, fecha_extraccion, performance.engagement_rate, performance.completion_rate, performance.shares_per_view
- **Campos custom (por instancia):** tags.nichos, tags.formato, tags.hook_type, extracted.hook_text, extracted.estructura_narrativa, extracted.emotional_trigger

**UX:** La base NO tiene superficie propia. Es un dataset consultado por `skill-consultar-ejemplos-virales`. El builder accede a través de interfaz admin para curar/manual.

**Anatomía:**
- **Pipeline de curación:** Apify scraping → Supadata processing → Análisis → Guarda
- **Vector DB:** Para búsqueda semántica (RAG)
- **Tagging inteligente:** Multidimensional, permite filtrado flexible
- **Filtros de calidad:** Métricas mínimas para excluir basura

**Flujo de datos:**
- **Viene de:** Apify (URLs virales) → Supadata (transcript/topics) → Análisis (clasificación)
- **Lo transforma:** Tagging + filtros de calidad
- **Donde vive:** PostgreSQL (estructurado) + vector DB ( embeddings)
- **A dónde sale:** A `skill-consultar-ejemplos-virales` (por RAG)

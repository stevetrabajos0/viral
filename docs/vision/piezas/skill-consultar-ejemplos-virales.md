---
tipo: core
subdominio: contenido-viral
deps_out:
  - base-ejemplos-virales
---
# skill-consultar-ejemplos-virales

**Propósito:** Consultar la base de ejemplos virales del nicho para encontrar patrones adaptables al contenido que se está generando.

## TO-BE — la intención
**Paradigma:** La skill acepta filtros (nicho, formato, hook_type, performance_minimo) y retorna ejemplos virales relevantes. Cada ejemplo viene con: transcript, topics, hook_text, formato, estructura_narrativa, emotional_trigger, performance metrics. La skill usa RAG: busca por similitud semántica en el vector DB, no solo por match exacto. Si no hay ejemplos del nicho, la skill retorna empty sin fallback (el orquestador decide qué hacer).

**Invariantes:**
- La skill SIEMPRE retorna ejemplos con metadata mínima: hook_text, formato, performance.engagement_rate
- La skill NUNCA retorna ejemplos con engagement_rate < 7.5% (filtro de calidad según benchmarks)
- La skill SIEMPRE incluye `angulos_virales` si está disponible en el ejemplo

**UX:** La skill NO tiene superficie propia. El resultado se usa internamente en `skill-aplicar-frameworks-virales` para adaptar patrones.

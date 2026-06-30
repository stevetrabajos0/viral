---
tipo: core
subdominio: contenido-viral
deps_out: []
---
# skill-entender-request

**Propósito:** Entender la intención del usuario (qué quiere, para qué) y extraer metadatos del request (objetivo, tono, ángulo único).

## TO-BE — la intención
**Paradigma:** La skill procesa el input del usuario y extrae: (a) intención principal (generar contenido, refinar, pedir cambios), (b) objetivo de la pieza (ventas/awareness/engagement/lanzamiento), (c) tono deseado (audaz/inspirador/educativo/humorístico), (d) ángulo único si se menciona. Si falta información crítica, la skill identifica qué pregunta hacer. La skill NO genera contenido; solo entiende el request.

**Invariantes:**
- La skill SIEMPRE retorna structured data: {intencion, objetivo, tono, angulo, faltante}
- Si el usuario NO especifica objetivo, `faltante.incluye "objetivo"`
- La skill NUNCA asume valores por defecto para objetivo/tono; los pregunta explícitamente

**UX:** La skill NO tiene superficie propia. Se manifiesta en el chat como preguntas de seguimiento: "¿Qué objetivo tiene?", "¿Qué tono querés?", "¿Hay algún ángulo único?".

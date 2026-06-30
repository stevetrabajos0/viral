---
tipo: core
subdominio: contenido-viral
deps_out:
  - skill-referenciar-producto
  - skill-entender-request
  - skill-consultar-ejemplos-virales
  - skill-aplicar-frameworks-virales
  - skill-escribir-guion-detallado
---
# orquestador-generar-contenido

**Propósito:** Coordinar el flujo de generación de contenido viral, decidiendo QUÉ skill llamar y CUÁNDO, gestionando el contexto conversacional y el estado del request.

## TO-BE — la intención
**Paradigma:** El orquestador es una CAPA SEPARADA del harness (NO un skill). Coordina skills en secuencia determinística con puntos de decisión. Decide qué skill invocar basándose en el estado del request y del contexto del usuario. Siempre sabe qué hacer porque no existe bifurcación sin regla; la regla es: input vago → preguntas de seguimiento; input específico → generación directa. El orquestador NO ejecuta lógica de dominio; solo COORDINA.

**Invariantes:**
- El orquestador SIEMPRE valida que haya contexto suficiente (producto seleccionado + respuestas a preguntas) antes de generar
- El orquestador SIEMPRE limita a 3 variantes por request (evitar loop infinito)
- El orquestador NUNCA llama a `skill-escribir-guion-detallado` sin haber llamado antes a `skill-consultar-ejemplos-virales` y `skill-aplicar-frameworks-virales`

**Fronteras:**
- **Incluye:** Coordinación de skills, gestión de estado conversacional, decisión de qué skill llamar, manejo de errores y fallbacks
- **NO incluye:** Lógica de dominio (cada skill), conocimiento viral (`skill-aplicar-frameworks-virales`), catálogo (`catalogo-productos`), ejemplos (`base-ejemplos-virales`)

**UX (componente):** El orquestador NO tiene superficie propia. Su UX se materializa en el chat de `generar-contenido-viral`: `/productos` dispara el modal, las preguntas de seguimiento aparecen en el chat, el guion se entrega en el chat.

**Anatomía:**
- **Detector de intención:** Identifica si el usuario quiere: (a) seleccionar producto, (b) refinar request, (c) generar contenido, (d) pedir cambios
- **Gestor de estado:** Mantiene: {producto_seleccionado, objetivo, tono, angulo, variante_count}
- **Router de skills:** Decide qué skill llamar basándose en el estado:
  - `producto_seleccionado == null` → `skill-referenciar-producto`
  - `objetivo == null` → `skill-entender-request` (preguntar objetivo)
  - `contexto_suficiente == true` → `skill-consultar-ejemplos-virales` → `skill-aplicar-frameworks-virales` → `skill-escribir-guion-detallado`
  - `variante_count < 3` → permitir regeneración
- **Gestor de errores:** Si un skill falla, decide: (a) reintentar, (b) pedir info al usuario, (c) fallback a modo degradado

**Flujo de datos:**
- **Viene de:** Chat del usuario (input text + comando `/productos`)
- **Lo transforma:** Router de skills + gestor de estado
- **Donde vive:** Estado en memoria durante la sesión (producto, objetivo, tono, angulo, variante_count)
- **A dónde sale:** A los skills (como llamadas) + al chat (respuestas al usuario) + al guion (output final)

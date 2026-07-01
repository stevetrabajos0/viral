---
tipo: core
subdominio: contenido-viral
deps_out: []
---
# skill-escribir-guion-detallado

**Propósito:** Escribir el guion completo escena por escena con specs técnicas (shots, transiciones, broll, audio, texto overlay) listo para producir.

## TO-BE — la intención
**Paradigma:** La skill toma el concepto de `skill-aplicar-frameworks-virales` (framework + producto + contexto) y genera el guion completo en formato estructurado. Cada escena tiene: número, duración (segundos), qué se dice (audio/dialogo), qué se ve (visual/descripción), shot type (close-up/medium/wide), camera movement (static/handheld/pan), lighting (natural/studio), transición (quick cut/dissolve/wipe), b-roll sugerido, text overlay con timing, y audio cues (music bed trending, sound effects). La skill sigue la estructura HOOK-HOLD-PAYOFF: Escena 1 = Hook (0-3s), Escena 2 = Hold (3-10s), Escena 3+ = Payoff (restante). **En v1, las specs técnicas (shot type, camera movement, lighting, transiciones) se generan con PLANTILLAS**, no desde análisis visual de videos específicos (ver ADR-12).

**Invariantes:**
- La skill SIEMPRE genera escenas con specs técnicas mínimas: duracion, audio, visual, shot, transicion
- La skill NUNCA genera una escena sin especificar shot type y transición
- La skill SIEMPRE incluye b-roll sugerido para escenas Hold y Payoff
- La skill SIEMPRE respeta el formato del producto (ej. 15-60s para videos cortos)

**UX:** La skill NO tiene superficie propia. El output se entrega en el chat de `generar-contenido-viral` como guion formateado.

**Anatomía:**
- **Generador de estructura:** Crea el esqueleto de escenas basado en HOOK-HOLD-PAYOFF
- **Generador de specs técnicas:** Para cada escena, determina: shot type, camera movement, lighting, transición
- **Generador de b-roll:** Sugiere footage para escenas Hold y Payoff
- **Generador de text overlay:** Para Hook y puntos clave, especifica texto (5-7 palabras máximo) con timing
- **Generador de audio cues:** Suggeste music bed type y sound effects
- **Validador de formato:** Verifica que la duración total esté en 15-60s

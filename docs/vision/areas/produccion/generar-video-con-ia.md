---
atraviesa: []
id: generar-video-con-ia/01
estado: esbozo
prioridad: next
---
# generar-video-con-ia

**Outcome:** El usuario recibe un video generado automáticamente basado en el guion aprobado, listo para descargar y publicar. · **Depende de:** `generar-contenido-viral` · **Superficie:** UI (vista previa + download)

# se RECORRE → Journey (feliz)
1. **Usuario aprueba guion** → Desde `generar-contenido-viral`, usuario marca "Aprobar"
2. **`ORQUESTADOR` decide: iniciar generación** → Llama a `skill-prompts-fal-ai`
3. **`skill-prompts-fal-ai` genera prompts** → Convierte specs técnicas del guion en prompts para Fal AI
4. **Fal AI genera escenas** → Cada escena del guion se genera visualmente
5. **`skill-stitch-video` ensambla** -> Une las escenas con transiciones especificadas
6. **Video generado aparece** → Usuario ve vista previa + botón de download
7. **Usuario descarga video** → Archivo MP4 listo para publicar manualmente

**Excepciones:**
- **Generación falla:** El orquestador reintenta con variación de prompt
- **Timeout:** Si Fal AI tarda >5min, se notifica al usuario y se ofrece continuar/reintentar
- **Quality check fail:** Si el video no cumple specs, se regenera la escena problemática

**Guardrails:**
- Nunca generar sin guion aprobado (human-in-the-loop antes de producir)
- Validar que el video tenga duración especificada (15-60s)
- Limitar a 1 generación por guion (evitar spam)

## Capacidades testables
- [ ] **C1** · El sistema GENERA video automáticamente desde guion aprobado — Input: Guion con specs técnicas → Output: Video MP4 con escenas ensambladas
- [ ] **C2** · El sistema CONVIERTE specs técnicas a prompts Fal AI — Shot, lighting, transitions se traducen a prompts efectivos
- [ ] **C3** · El system ENSAMBLA escenas con transiciones — El video final tiene flujo continuo con las transiciones especificadas
- [ ] **C4** · El sistema PERMITE download del video generado — Usuario obtiene archivo MP4
- [ ] **C5** · El sistema MANTIENE human-in-the-loop — Solo genera tras aprobación explícita del guion

## Composición
- **Places (sección → pieza):**
  - Vista previa de video → `generar-video-con-ia` (generador)
  - Download → `generar-video-con-ia` (acción)
  - Historial de videos → `generar-video-con-ia` (sección de resultados)
- **Jerarquía:** Primario: Vista previa. Secundario: Download (herramienta), Historial (referencia)
- **Wiring:** La vista previa es la interfaz principal. El download es un botón. El historial es scrollable con filtros por estado.

## Conformance E2E
El usuario aprueba un guion y recibe un video generado automáticamente. El video tiene las escenas especificadas con las transiciones correctas. Verificación: El usuario puede descargar el video MP4 y publicarlo manualmente.

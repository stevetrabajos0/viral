---
atraviesa: [skill-referenciar-producto, skill-entender-request, skill-consultar-ejemplos-virales, skill-aplicar-frameworks-virales, skill-escribir-guion-detallado, orquestador-generar-contenido, base-ejemplos-virales, catalogo-productos]
id: generar-contenido-viral/01
estado: detallado
prioridad: now
---
# generar-contenido-viral

**Outcome:** El usuario recibe un guion completo escena por escena con specs técnicas (shots, transiciones, broll, audio) listo para producir, basado en su negocio y frameworks virales probados. · **Depende de:** `configurar-negocio` · **Superficie:** Chat interactivo con modal de productos

# se RECORRE → Journey (feliz)
1. **Usuario inicia chat** → "Quiero contenido para X"
2. **`ORQUESTADOR` detecta intención** → Identifica que el usuario quiere generar contenido
3. **`ORQUESTADOR` decide: mostrar productos** → Llama a `skill-referenciar-producto`
4. **Modal de productos aparece** → Usuario ve catálogo de productos/servicios
5. **Usuario selecciona producto** → Spin del producto seleccionado
6. **`skill-entender-request` hace preguntas de seguimiento** → "¿Qué objetivo tiene?" (ventas/awareness/engagement/lanzamiento), "¿Qué tono querés?" (audaz/inspirador/educativo/humorístico), "¿Hay algún ángulo único?"
7. **`skill-consultar-ejemplos-virales` busca referencias** → Consulta base de ejemplos del nicho con RAG
8. **`skill-aplicar-frameworks-virales` selecciona framework** → Elige entre 24 hooks + estructuras virales
9. **`skill-escribir-guion-detallado` genera guion** → Crea escena por escena con specs técnicas
10. **Usuario recibe guion completo** → Con formato estructurado (ESCENA N → specs técnicas + diálogo + visual)
11. **Usuario aprueba/pide cambios** → Si aprueba, guion queda listo para `generar-video-con-ia`

**Excepciones:**
- **Producto no encontrado:** El orquestador sugiere crearlo primero en `configurar-negocio`
- **Sin ejemplos del nicho:** El orquestador usa solo frameworks virales (sin RAG)
- **Usuario no sabe qué elegir:** El orquestador hace preguntas de seguimiento para refinar
- **Guion no le gusta:** Usuario puede pedir variantes (mismo concepto, diferente hook)

**Guardrails:**
- Nunca generar sin tener contexto del negocio (producto seleccionado + respuestas a preguntas)
- Limitar a 3 variantes por request (evitar loop infinito)
- Validar que el guion tenga estructura HOOK-HOLD-PAYOFF completa

## Capacidades testables
- [ ] **C1** · El sistema GENERA guion completo escena por escena — Input: Producto + objetivo + tono → Output: Guion con ESCENA 1 (Hook 3s) + ESCENA 2 (Hold 5-10s) + ESCENA 3 (Payoff restante), cada una con specs técnicas (shot, audio, visual, transición, broll)
- [ ] **C2** · El system APLICA framework viral probado — El guion usa uno de los 24 hooks documentados (curiosity gap, pattern interrupt, counterintuitive, etc.)
- [ ] **C3** · El sistema USA ejemplos virales del nicho (RAG) — Si hay ejemplos disponibles, el guion adapta patrones de ejemplos reales del nicho
- [ ] **C4** · El sistema PERMITE selección de producto vía `/productos` — Comando muestra modal, usuario selecciona, spin del producto
- [ ] **C5** · El sistema HACE preguntas de seguimiento — Si el input es vago ("contenido para X"), pregunta: objetivo, tono, ángulo único
- [ ] **C6** · El sistema ORQUESTA skills en secuencia correcta — referenciar-producto → entender-request → consultar-ejemplos → aplicar-frameworks → escribir-guion
- [ ] **C7** · El sistema GENERA hasta 3 variantes por request — Si usuario pide cambios, puede regenerar hasta 3 veces
- [ ] **C8** · El sistema MANTIENE contexto conversacional — El usuario puede refinar sin repetir todo el contexto

## Composición
- **Places (sección → pieza):**
  - Chat principal → `generar-contenido-viral` (generador)
  - Modal de productos → `catalogo-productos`
  - Historial de guiones → `generar-contenido-viral` (sección de resultados)
- **Jerarquía:** Primario: Chat principal. Secundario: Modal de productos (herramienta), Historial (referencia)
- **Wiring:** El chat es la interfaz principal. El modal de productos se invoca con `/productos`. El historial es scrollable con filtros por producto/estado.

## Conformance E2E
El usuario selecciona un producto, responde preguntas de seguimiento, y recibe un guion completo con specs técnicas listo para producir. El guion tiene estructura HOOK-HOLD-PAYOFF y usa framework viral probado. Verificación: El usuario puede aprobar el guion y pasarlo a `generar-video-con-ia`.

# design-patterns — cómo se DISEÑA la UI

> Patrones **universales** para que la IA produzca UI que se ve bien **por default**.
> Lo **concreto de tu producto** —los colores exactos, el tono, los ejemplos de tu dominio— vive en el `DESIGN.md` del proyecto (§5), **no acá**. Este doc es universal e igual en todo proyecto.
> Brújula: **simple y suficiente · "menos, pero mejor"** (Dieter Rams).
> Hermano de `code-patterns.md` (cómo se ESCRIBE código) — esto es **la 4ª vara**: el diseño visual.

---

## §1 · La idea: RIELES + DOCTRINA

El agente no tiene "gusto" — tiene patrones. Produce buena UI con **dos** guías:
1. **Rieles** — una *component library* (shadcn/Radix, Material…) que da componentes ya resueltos. El componente **empuja a la consistencia, no a la invención**.
2. **Doctrina** (este doc) — las reglas que evitan el ***drift*** (sin ellas un agente hace `GhostButton`, otro `Button variant="ghost"`, otro `TextButton`).

Rieles solos → ~50% (consistencia inestable). **Rieles + doctrina → ~90%.** El 10% restante + la dirección estética es tuyo (§4).

---

## §2 · Las reglas — QUÉ HACER (rules-as-code)

De *Refactoring UI* (Wathan/Schoger · *"el buen diseño es **sistemas**, no talento"*). En positivo — el agente las aplica al construir:

| Eje | Hacé |
|---|---|
| **Spacing** | usá la **escala fija** (4·8·12·16·24·32·48·64…) · gaps que se noten (≥25%) |
| **Tipografía** | usá el **type-scale** (12·14·16·18·24·30·36…) · 2 pesos · peso ≥400 |
| **Jerarquía** | distinguí por **tamaño + peso + color** · hasta 3 colores de texto · acciones primary(sólido)/secondary(outline)/tertiary(link) |
| **Color** | **grayscale-first** (gris primero, color al final) · referenciá los **tokens** (`--primary`) |
| **Layout** | **whitespace generoso** por default · línea de 45-75 chars · max-width |
| **Elevación** | usá los ~5 niveles de **sombra del sistema** (botón < dropdown < modal) |
| **Forma** | un **border-radius** consistente |
| **Estados interactivos** | diseñá **los seis**: default · hover · focus · active · **disabled** · **loading** |
| **Empty states** | **first-class** — todo contenedor que puede estar vacío tiene su estado diseñado |
| **Feedback** | toda acción **responde**: toast al guardar · confirmación al borrar · spinner mientras procesa |
| **Accesibilidad** | contraste **WCAG 2.2 AA 4.5:1** en todo par texto/fondo |
| **Componentes** | **reusá** el del sistema (`Button`, `Card`) — variantes, no clones |
| **Labels** | en el **lenguaje del usuario** — no nombres de campos, flags internos ni jerga de implementación |

*(Secundario, según el proyecto: responsive/breakpoints · dark mode sistemático · un set de íconos único → se ajustan en §6.)*

> **Litmus:** ¿cada valor (color, spacing, sombra) sale de un token/escala? Si lo inventaste, está mal.

---

## §3 · Do's & Don'ts — los anti-patrones top (para `/audit`)

Los errores que el agente más comete — la cara negativa de §2, para **cazar** al auditar UI:

| ❌ Evitá | ✅ Hacé |
|---|---|
| un hex suelto (`#3b82f6`) | el token (`--primary`) |
| un `div` con clases si ya hay componente | el componente del sistema |
| un spacing en px arbitrario | la escala fija |
| un label técnico (nombre de campo / flag interno) | lenguaje del usuario |
| un contenedor vacío en blanco | su empty-state |
| un botón sin estado disabled/loading | los seis estados |

---

## §3.5 · La sección UX de una superficie (zona 2 · cómo se ESCRIBE)

§2 da las reglas del **estilo** (zona 3). Esta da el formato de la **INTENCIÓN** (zona 2) — lo que va en la sección UX del shard de **cada pieza con superficie**. Un esqueleto de **3 slots de prosa nombrados** (definido acá UNA vez · instanciado por superficie · ni prosa vaga ni wireframe):

1. **JOB / intención** — qué resuelve la pantalla · la **jerarquía de atención** (qué se ve primero · la acción **primaria**) · **qué se esconde** (lo secundario, detrás de un click).
2. **FORMA** — el contenedor (lista · detalle · modal · inline · wizard · split) **CON su razón derivada de la tarea** (rationale de 1 línea, tipo ADR-mini). No la fijes sin justificar; tampoco la dejes sin decidir.
3. **ESTADOS-clave** — el **empty-state** + el **caso-límite que dobla el diseño** (ej. el lienzo vacío de un editor · la lista sin resultados de una búsqueda). Los 6 estados universales (hover/focus/disabled/loading) NO se re-escriben — los cubre §2 · los materializa `/plan`.

> **Litmus:** ¿re-listaste los campos de la entidad? → mal, eso lo **DERIVA el dominio** (zona 1), no se escribe acá. ¿un LLM compondría **dos pantallas distintas** que ambas "cumplen" el texto? → falta **jerarquía** o **acción-primaria**.

**Quién hace qué:** el agente materializa lo **paramétrico** (el componente del sistema · el spacing · los 6 estados · el markup); el humano fija la **intención** UNA vez por superficie. **Verificación por PRESENCIA, no por score** (¿tiene empty-state? ¿acción-primaria clara? ¿contraste AA? — binario contra la vara) · **NUNCA** un puntaje 1-10 (el LLM es ~random en estética · = el veto al 2º-LLM-que-puntúe del reality-check).

---

## §3.6 · La composición de una página (el breadboard · del generador)

§3.5 da el formato de la UX de UNA superficie (la **zona 2** de una **pieza** · el *componente*). Esta da el formato de la **COMPOSICIÓN** — cómo un **generador** ENSAMBLA varias piezas en UNA pantalla (la "página" de Atomic Design · el "breadboard" de Shape Up). Vive en el **`## Composición` del shard del GENERADOR** (no de una pieza): el ensamblaje es propiedad de la **vista**, no del componente reusable. Solo si el generador ensambla **≥2 piezas** en pantalla (un generador-capacidad sin UI no la tiene). **3 slots:**

1. **Places (sección → pieza)** — qué secciones conviven + qué pieza llena cada una. **Referencia** la pieza (`[skill]`), NO re-documentás su UX (eso es §3.5 · vive UNA vez en la pieza · cero duplicación).
2. **Jerarquía** — qué es **primario** vs **secundario** en co-presencia (qué domina la pantalla · qué es lateral/on-demand).
3. **Wiring** — las conexiones entre piezas que SOLO existen en ESTA vista (ej. un panel que lee el estado de otra sección).

> **Frontera (litmus):** acá va la **TOPOLOGÍA** (qué conviven · jerarquía · wiring). NO va: la UX de un componente (*"cómo se ve el botón"* → §3.5 / la pieza) ni el layout-pixel (*"sidebar vs tabs · spacing · tokens"* → §2 / `DESIGN.md`). El breadboard es **estructural, no visual** — la composición es **co-presencia en el ESPACIO** (distinta del *journey* = pasos en el TIEMPO). Delgado vive, pesado/visual se pudre. Aunque generador ≈ pantalla (1:1), el componente-UX **sigue viviendo en la pieza** — no se colapsa en el `## Composición`.

> **Quién decide (CO-DISEÑO · no agente-solo):** el agente **propone** lo derivable —las *places* (del `atraviesa:` del generador) + el *wiring* obvio—; el **owner FIJA la jerarquía** (qué es primario · la intención integrada de la pantalla). La jerarquía es **estrategia de producto** —*qué querés que el usuario haga/vea primero*— irreducible-humano, igual que la intención de §3.5 y la dirección de §4. El agente la propone razonada; el owner la confirma o la cambia (`AskUserQuestion`).

---

## §4 · La frontera: qué es del agente vs tuyo

- **Sistematizable → el AGENTE** (§2-§3): tokens, escalas, jerarquía, contraste, consistencia, estados, empty-states. *"La arquitectura del sistema es mecánica."*
- **Irreducible → tu OJO** (~10% + la dirección): la **dirección estética inicial** (personalidad, tono). *"Polished ≠ personal — la UI puede verse terminada y sentirse prestada."*

Fijás la dirección **una vez** (no por pantalla); el agente la **propaga**. No inventa una dirección nueva — la toma del `DESIGN.md`.

---

## §5 · El `DESIGN.md` del proyecto (≠ este doc)

**La distinción que no hay que mezclar:** `design-patterns.md` (este) es **universal** — las reglas, iguales en cualquier proyecto. El **`DESIGN.md`** es **de tu producto** — la dirección + los tokens + los ejemplos de **tu dominio** (los importes en tu moneda, los términos de tu industria, qué labels usás). Si un ejemplo es específico de un negocio, va al `DESIGN.md`, **nunca acá**. Lo crea `/synthesize`. Sus **8 secciones**:

1. **Overview (Brand & Style)** — la *dirección* en prosa, la fija el dueño *(ej. "limpio tipo Linear · denso pero aireado · labels en el idioma del usuario")*
2. Colors · 3. Typography · 4. Layout · 5. Elevation · 6. Shapes · 7. Components · 8. **Do's & Don'ts** *(acá van los específicos de tu dominio)*

El agente lee **ambos** al construir UI: este doc = el **método** · el `DESIGN.md` = tu **identidad**.

**El ciclo de `DESIGN.md`** (hoy disperso en 5 comandos · acá en un lugar): `/discover` lo **FIJA** —un *gate*, si hay UI y no existe aún (la dirección es del ojo, no derivable)— → `/synthesize` lo **CRISTALIZA** (las 8 secciones) → `/shape` + `/plan` + `/implement` lo **LEEN** (con este doc) al tocar UI → `/synthesize` lo **ACTUALIZA** si la dirección cambia. Sin el gate, el doc queda vacío y el agente diseña genérico (el modo de falla real).

---

## §6 · Adaptación al stack del proyecto

> **`/discover` llena esta sección** al adoptar el framework. Hasta entonces, `TBD`.

```
En este proyecto:
- Component library (los rieles) → {ej. shadcn/ui + Radix · Tailwind}
- Tokens → {dónde viven · ej. CSS vars}
- DESIGN.md → {la dirección + tokens · lo crea /synthesize}
- Secundarios → {responsive · dark mode · íconos · design-lint opcional}
```

---

> **Litmus final:** ¿el agente produce esta pantalla **coherente con el resto sin que le expliques la estética**, leyendo solo `design-patterns.md` + el `DESIGN.md`? Si sí, la 4ª vara funciona. Si tiene que adivinar el look, falta dirección.

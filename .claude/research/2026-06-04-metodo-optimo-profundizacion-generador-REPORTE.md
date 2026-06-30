# Reporte de deep-research · El método ÓPTIMO de profundización de un generador

> **Origen:** el brief en `2026-06-04-metodo-optimo-profundizacion-generador.md` (mismo folder). Corrido el 2026-06-04.
> **Veredicto en una línea:** la hipótesis del dogfood está **validada casi entera por el canon**, con UN matiz importante (la DoR rígida es anti-patrón) y UNA precisión clave (la frontera QUÉ/CÓMO no es "paradigma vs mecanismo" sino **arquitectónicamente-significativo vs realización-local**). El delta al framework es **chico y concentrado** — converge, no hay que investigar un 4º método.

---

## TL;DR (el delta accionable)

El método óptimo es una **fase intermedia de DISEÑO explícita** entre la spec (qué) y las tareas (cómo-local) — exactamente donde el canon 2026 (Spec Kit / Kiro / SDD-para-agentes) ubica las decisiones de arquitectura. La frontera QUÉ/CÓMO la traza la doctrina de **ASR + "all architecture is design, but not all design is architecture"** (Booch/Zimmermann), operacionalizada por un **test de significancia de 7 criterios** donde "cross-cutting / system-wide impact" es uno. Para organizar un feature cross-cutting sin caos, el canon es unánime: **descubrir feature-first (la journey surfacea los gaps), aterrizar el resultado organizado por concepto/componente** — que es literalmente arc42 §8 (cross-cutting concepts) + Event Modeling (timeline → swimlanes).

---

## Veredicto por hipótesis

### H1 — Generador-DRIVEN, pieza-LANDED → **VALIDADA**
"Descubrir feature-first, documentar component-first" es exactamente lo que recomiendan dos autoridades independientes:

- **Event Modeling** separa explícitamente **descubrimiento** de **organización**. Discovery (pasos 1-2): se brainstormean eventos cronológicamente, *"a plausible story made of these events… arranged in a line"* — la journey. Organización (paso 6): *solo después* se reorganizan los eventos en swimlanes por ownership, *"separating the temporal narrative from the structural organization"* ([eventmodeling.org](https://eventmodeling.org/posts/what-is-event-modeling/)). Esto es la hipótesis textual: el flujo descubre, la estructura aterriza.
- **arc42 §8 (Cross-cutting Concepts)** es el hogar canónico de un feature/concern que toca varias piezas: *"it might be easier to communicate or document such cross-cutting topics at a central location, instead of repeating them in the description of the concerned building blocks"*; y el ejemplo es literalmente el del caso: *"Logging concerns all three components, whereas security is relevant only for two"* ([docs.arc42.org §8](https://docs.arc42.org/section-8/)). Documentás el concepto UNA vez, referenciando las piezas que toca — no saltando entre 11 shards.

**Matiz crítico:** Event Modeling distingue lo que es un *slice* (cruza presentación + dominio + infra para una feature) de lo que es **infraestructura cross-cutting genérica** (event persistence, message transport) que *"belongs outside the event model"*. El "motor de routing/runtime" es el segundo caso: no es un slice de feature, es **infraestructura compartida** — y eso refuerza H3: pertenece a arquitectura, no a la realización local de cada pieza.

### H2 — Definition of Ready como vara explícita → **VALIDADA pero CON ADVERTENCIA (matizada)**
Las 4 componentes de la DoR (edge cases cubiertos, reglas en 3 capas, arquitectura core diseñada, cero ambigüedades fundamentales) coinciden con el canon SDD-para-agentes:

- **Arquitectura core diseñada antes de tareas:** la SDD 2026 lo pone como fase propia. *"Phase 2 (Plan)… Architecture choices and rationale. Data model and schemas. API contracts"* y la regla de oro *"cheap iterations on the plan beat expensive iterations on the code"* ([thebcms.com](https://thebcms.com/blog/spec-driven-development)). Kiro lo cristaliza en `design.md`: *"system architecture and component design, sequence diagrams and data flow, error handling and testing strategy"* ([kiro.dev/docs/specs](https://kiro.dev/docs/specs/)).
- **Reglas en 3 capas (EARS + ejemplo concreto):** validado por dos pilares. EARS/RFC2119: *"'It should work well' is not a requirement. EARS or it doesn't count."* Y Specification by Example (Adzic): ejemplos concretos como *"single source of truth"* ejecutable que *"defines expectations clearly"* y *"reduces rework"* ([gojko.net/books](https://gojko.net/books/specification-by-example/)). La tercera capa (ejemplo que dobla de characterization-test) es exactamente el aporte de SbE.
- **Gate explícito:** el canon SDD lo respalda fuerte. *"Humans review at every phase boundary… The spec is reviewed before the plan. The plan is reviewed before tasks… This is what makes SDD predictable"* (BCMS). Kiro lo implementa con *"approval gates"* entre fases.

**LA ADVERTENCIA (el matiz que el research DEBE dar):** la comunidad ágil documentó que un **DoR rígido es un anti-pattern**. El modo de falla: exigir *"100 percent finished before a story can be brought into an iteration"* convierte el flujo en *"sequential, stage-gate approach"* que mata la agilidad (Mike Cohn, vía [rgalen.com](https://rgalen.com/agile-training-news/2016/11/8/definition-of-ready-as-an-anti-pattern)). Galen rescata el DoR pero como **vara de juicio, no checklist de 100%**: *"Should they get stuck on 100% clarity? Of course not."* El criterio sano es *"sufficient understanding"* para tener *"a snowball in hell's chance"* — no perfección.
→ **Implicación:** la DoR debe ser un **gate de juicio ("¿hay ambigüedad FUNDAMENTAL abierta?")**, no una checklist mecánica de N ítems que fuerza cobertura total upfront. Encaja con la doctrina del framework (gate=decisión, no artefacto) y con el principio anti-sobreingeniería.

### H3 — Frontera QUÉ/CÓMO: arquitectura diferenciadora → DISEÑO; realización local → implementador → **VALIDADA, con la línea precisada por el canon**
La hipótesis más fina, y el canon la respalda con precisión:

- **La línea canónica** es la de Booch que adopta Zimmermann: **"All architecture is design but not all design is architecture."** ([ozimmer.ch](https://ozimmer.ch/practices/2021/04/23/AnyDecisionRecords.html)). Una decisión es *arquitectónicamente significativa* (→ va a la spec/ADR, NO se difiere) si pasa el **test de 7 criterios** de Zimmermann: impacto en valor/riesgo de negocio · preocupación de stakeholder clave · QoS inusual · dependencias externas · **cross-cutting / impacto system-wide** · first-of-a-kind para el equipo · malas experiencias pasadas. El "motor de routing/runtime" dispara al menos 3 (cross-cutting, first-of-a-kind, core component) → **es arquitectura, no implementación. Diferirlo a `/plan` era el error correcto de detectar.**
- **El timing:** no "Last Responsible Moment" (que sesga a diferir) ni "Big Design Up Front", sino **Most Responsible Moment (MRM)** de Wirfs-Brock: *"Decisions should be prepared, made and captured at the Most Responsible Moment"* (ozimmer). Una decisión que cruza 11 piezas tiene su MRM **ahora, en diseño** — diferirla obliga a 11 retrofits.
- **Qué SÍ se difiere:** lo no-significativo. La SDD lo dice literal: *"Don't spec implementation details ('use a Map instead of an Object'). Spec behavior and constraints. Let the plan phase handle implementation."* (BCMS). Estructuras de datos internas, naming, micro-organización → implementador. Exactamente la hipótesis.

---

## Los 3 gaps, llenados

### Gap 1 — Feature-centric vs component-centric sin caos
**Respuesta del canon (convergente, 3 fuentes):** son **dos fases, no una elección**.
1. **Descubrís por flujo/journey** (Event Modeling timeline, Story Mapping, el "generador"). Esto es lo que *surfacea* los gaps — y por diseño es saltarín, recorre la journey. Está bien que la fase de descubrimiento cruce piezas.
2. **Aterrizás por concepto/componente.** Event Modeling → swimlanes por ownership. arc42 → un cross-cutting concept documentado **central** (§8) que referencia las building blocks (§5) que toca. C4 da las vistas jerárquicas (context/container/component) para las piezas; arc42 §8 documenta el feature que las cruza *en un solo lugar*.

El antídoto al caos NO es "no cruzar piezas en descubrimiento" — es **no mezclar las dos fases**: descubrir-saltando es correcto; documentar-saltando es el caos. La spec del feature cross-cutting vive **en un lugar** (concepto), con punteros a las piezas — coherente con la doctrina "apunta-no-embebe" y "locality-de-aristas".

### Gap 2 — Dónde EXACTAMENTE está la frontera arquitectura vs realización
La línea operacional, en orden de precisión creciente:
- **Regla gruesa:** "all architecture is design, not all design is architecture" (Booch/Zimmermann).
- **Test accionable (el que conviene embeber):** los **7 criterios de significancia** de Zimmermann. Si una decisión dispara ≥1 (sobre todo *cross-cutting/system-wide* o *first-of-a-kind* o *core component*), es ARQUITECTURA → spec/ADR, MRM = ahora. Si no dispara ninguno → realización local → implementador.
- **Para el caso (motor routing/runtime):** dispara cross-cutting + core + first-of-a-kind → **no diferible**. Además Event Modeling lo clasifica como *infraestructura cross-cutting compartida*, no como slice de feature — segunda confirmación de que es decisión de diseño, no de pieza.
- **El peligro a evitar (ozimmer):** "Any Decision Record" — meter TODA decisión en el ADR diluye las significativas. El gate de 7 criterios es justo para no inflar.

### Gap 3 — Evitar los DOS errores (over-spec Y under-spec) simultáneamente
El equilibrio que recomienda el canon moderno, especialmente para implementador-agente:
- **Under-spec es MÁS caro con agentes** (evidencia 2026, múltiple): *"A prompt like 'add login' is wildly underspecified. The model picks reasonable defaults—and those defaults rarely match what the team actually wanted"* (BCMS). *"Every ambiguity in the spec becomes a wrong guess multiplied across agents"* y *"AI-assisted development dramatically raises the cost of ambiguity… an SDD spec cannot rely on [human gap-filling]"* (amux/Augment). El agente **inventa criterio de producto** en vez de preguntar — la hipótesis bonus, confirmada.
- **Over-spec también falla:** *"over-specification is as dangerous as under-specification… the moment your specification starts reading like pseudo-code, you've missed the point"* (Medium/DSC) y *"Don't spec implementation details… Spec behavior and constraints"* (BCMS).
- **El punto de equilibrio canónico:** **specificá el QUÉ y el PORQUÉ con precisión total (EARS + ejemplos), el CÓMO solo cuando es arquitectónicamente significativo.** El motor de fases (spec → design → tasks) ES el mecanismo anti-ambos-errores: la spec no tiene cómo (evita over-spec), pero la fase design fuerza la arquitectura significativa (evita under-spec donde importa). Y *"cheap iterations on the plan beat expensive iterations on the code"* — iterás barato en diseño, no caro en código-regenerado-from-scratch.

Dato de adopción que respalda el método: GitHub reporta ~orden de magnitud menos ciclos "regenerate from scratch" con Spec Kit; Kiro documenta features de 40h entregadas en <8h humanas cuando se especifican primero.

---

## RECOMENDACIONES ACCIONABLES (el delta concreto al método)

1. **Hacé explícita la fase de DISEÑO de arquitectura para el generador cross-cutting** — el equivalente a `design.md` de Kiro: arquitectura de las piezas CORE + interacciones + contratos en el edge. Hoy esto se filtraba a `/plan` — el canon dice que es decisión de diseño, MRM=antes de descomponer. Esta es la corrección central que el propio diagnóstico del dogfood ya olió.

2. **Adoptá el patrón Event Modeling "descubrir-flujo / aterrizar-concepto" explícitamente:** la conversación recorre la journey del generador (saltarín, OK); el output se escribe **organizado por pieza/concepto cross-cutting (arc42 §8)**, no journey-lineal. Regla a embeber: *"descubrí feature-first, documentá component-first; nunca documentes saltando."*

3. **Operacionalizá la frontera QUÉ/CÓMO con el test de 7 criterios de Zimmermann como litmus determinístico:** para cada decisión emergente, "¿dispara cross-cutting / core-component / first-of-a-kind / QoS-inusual / dep-externa / riesgo-de-negocio / dolor-pasado?" → SÍ = resolver en diseño + ADR ahora (MRM); NO = diferir al implementador. Regla citable en vez de juicio implícito, y evita tanto el "Any Decision Record" como el diferir-arquitectura.

4. **Convertí la DoR en GATE DE JUICIO, no checklist de 100%** (corrección por la advertencia del anti-pattern): la vara es *"¿queda alguna ambigüedad FUNDAMENTAL abierta?"* + *"¿la arquitectura significativa está decidida?"*, no "¿cubrí los N ítems?". Útil-cuando-hay-riesgo (requisitos pobres, deps externas, subestimación), no como stage-gate ritual.

5. **Reforzá la regla de las 3 capas SOLO para reglas no-triviales** (ya está): EARS + RFC2119 + ejemplo-concreto-testeable (Specification by Example). El ejemplo no es decoración — es la capa que **un agente no puede malinterpretar**: dobla de characterization test y cierra la "wrong guess multiplied across agents".

6. **Framing anti-ambos-errores para los comandos:** la spec especifica *qué/porqué* con precisión (EARS+ejemplos, evita under-spec donde el agente inventaría producto); **nunca** *cómo* salvo si es arquitectónicamente significativo (evita over-spec/pseudocódigo). "Iteraciones baratas en el plan > iteraciones caras en el código" como mantra del gate.

---

## Aplicación al framework actual (mapeo · el delta REAL es chico)

Tras analizar el framework (`/discover`, `/synthesize`, `/breakdown`, `/plan`, `FRAMEWORK.md §5`), gran parte del canon **ya está embebido** — el research VALIDA. El delta genuino es concentrado:

**Ya presente (validado · NO re-agregar):**
- R5 (3 capas) — `synthesize.md` ya lo tiene con litmus completo (EARS+RFC2119+ejemplo + "¿sobreviviría a un refactor?").
- R2 núcleo (descubrir-por-generador / aterrizar-por-pieza) — `discover.md §②` ("el eje es el GENERADOR, las piezas EMERGEN") + `synthesize.md` (aterriza por concern).
- R6 parcial — los avisos de "premature depth" (`synthesize.md`, `discover.md §②`) y "seguro ≠ correcto" (§11.6) ya están.
- La **FASE DE FUNDACIÓN** (`FRAMEWORK.md §5` línea 147) ya dice "ir hondo en CORE para lockear keystones" — pero **solo en greenfield**.

**El delta genuino (Paquete N):**
1. **La línea QUÉ/CÓMO de `FRAMEWORK.md §5` (línea 141) es demasiado binaria** ("paradigma→/discover / mecanismo→/plan"). Precisarla con la frontera del canon: **arquitectónicamente-significativo vs realización-local** (Booch/Zimmermann). La arquitectura **diferenciadora** de una pieza CORE aterriza en el `TO-BE` del shard (diseño), NO se difiere a `/plan`; solo la realización local (estructuras internas, naming, micro-organización) va a `/plan`. *(El diagnóstico exacto del dueño.)*
2. **El modo INCREMENTAL de `/discover` carece del "ir hondo en arquitectura CORE"** que sí tiene FUNDACIÓN. Al profundizar un generador CORE incremental, hay que diseñar la arquitectura de sus piezas core (no solo el paradigma), aterrizándola en el shard.
3. **Falta el test citable de la frontera** — agregar la versión destilada de los 7 criterios de Zimmermann como litmus (cross-cutting / core / first-of-a-kind / QoS-inusual / dep-externa / riesgo-negocio / dolor-pasado).
4. **Guardarraíl DoR:** si se usa una vara de "listo para breakdown", que sea gate de juicio (2 preguntas), no checklist. La advertencia del anti-pattern.
5. **Nombrar el modo de falla** "documentar-saltando = caos" (R2) — pequeño afilado en `/discover`/`/synthesize`.

---

### Fuentes leídas (contenido real, no snippets)
- [Martin Fowler — Exploring SDD: Kiro, spec-kit, Tessl](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) (fase design; confusión funcional-vs-técnico; agentes ignoran notas e inventan duplicados)
- [Kiro Docs — Specs](https://kiro.dev/docs/specs/) (requirements/design/tasks; approval gates)
- [ozimmer.ch — ADR = Any Decision Record?](https://ozimmer.ch/practices/2021/04/23/AnyDecisionRecords.html) (MRM; Booch "all architecture is design…"; 7 criterios de significancia)
- [eventmodeling.org — What is Event Modeling](https://eventmodeling.org/posts/what-is-event-modeling/) (discovery≠organización; slice vs infra cross-cutting)
- [arc42 §8 — Cross-cutting Concepts](https://docs.arc42.org/section-8/) (documentación central de concerns multi-building-block; relación §8↔§5)
- [Robert Galen — Definition of Ready as Anti-pattern](https://rgalen.com/agile-training-news/2016/11/8/definition-of-ready-as-an-anti-pattern) (DoR rígido = stage-gate; cuándo es legítimo; juicio no 100%)
- [thebcms.com — SDD Definitive 2026 Guide](https://thebcms.com/blog/spec-driven-development) (under-spec con agentes; fases con arquitectura antes de tasks; over vs under; gate por phase boundary)
- Corroboración cruzada: Gojko Adzic *Specification by Example* ([gojko.net](https://gojko.net/books/specification-by-example/)); SDD-para-agentes 2026 (amux/Augment/Predict — ambigüedad multiplicada, context decay, datos GitHub/AWS).

**Nota de honestidad sobre el cruce de fuentes:** todas las autoridades convergen — no hubo contradicciones reales salvo UNA tensión productiva (DoR útil vs DoR anti-pattern), que se resuelve con la distinción gate-de-juicio vs checklist-rígido. La SDD-para-agentes y el canon ágil clásico **coinciden** en la frontera QUÉ/CÓMO; la novedad 2026 es solo que el costo del under-spec subió (el agente inventa donde el humano preguntaría). No fue necesario un 4º método: la evidencia convergió en el delta de arriba.

# Instalación-a-escala desde un codebase existente: la división auto/juicio + SDD 2026

> 5º deep research del rediseño (sin sesgo). Disparado por la pregunta: ¿cómo instala el framework en un proyecto YA AVANZADO (codebase grande existente), derivando generadores/piezas/subdominios/spec del código a escala? Y: si esos son principios bien definidos (Cockburn/Evans), ¿por qué se necesita curar — no debería el sistema extraerlos solo?

## La pregunta unificadora

¿Cuál es la **división óptima entre extracción automática y juicio humano** al derivar el modelo (generadores + bounded contexts + subdominios + conformance ejecutable) desde un codebase grande, tal que (a) **escale** y (b) **preserve el aprendizaje del dueño** (no-ingeniero · norte "construir mientras me educo")? Y ¿qué adoptar del **spec-driven development maduro de 2026**?

## Veredicto sobre la hipótesis de trabajo

> "El curado humano no se elimina, se *focaliza* en las pocas decisiones estratégicas/ambiguas (active learning); la parte de juicio es irreducible y además es el mecanismo de aprendizaje."

**SOBREVIVE — la evidencia la endurece, con UNA corrección de marco que la vuelve la tesis del producto** (no una optimización de costo): **el conjunto "irreducible-de-automatizar" y el conjunto "donde-el-dueño-aprende-arquitectura" son EL MISMO CONJUNTO.** El curado focalizado no es el peaje del sistema — es su output de valor. La automatización descriptiva existe *para servir* al juicio normativo, no para reemplazarlo. El active learning no ahorra etiquetas: **dirige la atención del dueño al lugar exacto donde se forma el criterio arquitectónico** (donde deja de ser amateur).

## El mapa auto / juicio / zona-gris

La línea divisoria NO es "estructura vs semántica" — es **descriptivo (lo que el código HACE · as-is) vs normativo (lo que DEBERÍA hacer / cuánto VALE · to-be)**.

**AUTOMATIZABLE con alta confianza (descriptivo · as-is) → fan-out a escala:**
- Grafo de dependencias/llamadas, clusters de cohesión/acoplamiento (análisis estático).
- Co-acceso de tablas del schema, co-cambio en git history, flujos reales en logs (las 4 señales fuertes de la IA · Kinde).
- Candidatos de límite por modularidad. Es lo que `/audit` ya hace y `/reality-check` deriva.

**JUICIO HUMANO IRREDUCIBLE (normativo · to-be):**
- **Core vs supporting vs generic** — Evans: *"the same thing core to one application may be supporting infrastructure in another"*. Depende de **dónde compite TU negocio**; no vive en el código (Kinde: *"The AI doesn't understand your business strategy"*).
- **Intención vs deuda accidental** — el reflexion model de Murphy&Notkin existe *precisamente porque* el código realizado diverge de la arquitectura pretendida. La IA recupera el as-built; no sabe si un acoplamiento "debe ser" o "es un bug tolerado". Las técnicas modernas NO cierran esta distinción — es la razón de ser del campo.
- **El nombre del generador y su árbitro** (coffee-break test) — juicio de valor de actor.

**ZONA GRIS (confidence-gating · umbral):**
- Dónde cortar un bounded context cuando cohesión y acoplamiento tiran distinto.
- El tipo de arista del context map (los 9 patrones DDD): a veces legible del código (un adaptador de traducción ≈ ACL), a veces intención.
- Cuándo partir un subdominio (carga cognitiva): la métrica la propone la máquina, el corte lo decide el humano.

## Los números que anclan la irreducibilidad

1. **MoJoFM 38–59%** (Garcia et al., comparativa de 6 técnicas de architecture recovery state-of-the-art) → la descomposición *totalmente automática* es **cerca del azar para algo accionable sin revisión**.
2. **El ground-truth está en disputa** — distintas técnicas (y expertos) descomponen el mismo sistema distinto. **No existe UNA arquitectura "correcta" esperando ser extraída** → un árbitro humano es necesario por definición, no por inmadurez de la herramienta.
3. **Los LLMs sobre-fragmentan** (paper DDD-con-LLMs + Fowler) — proponen MÁS contextos de los prácticos (*"theoretically valid boundaries but fail to consider practical dependencies"*). El sesgo del modelo empuja al **over-split = arquitectura amateur**.

## SDD 2026: el drift NO está resuelto (tu conformance ejecutable está adelante)

- **"Spec ejecutable" es mayormente humo.** De Kiro/spec-kit/Tessl, solo Tessl tiene specs ejecutables; en los otros el "spec" es **markdown estructurado = un prompt elaborado**. Fowler: *Verschlimmbesserung* (empeorar queriendo mejorar); no sirven para *"the majority of real life coding problems"*.
- **El drift (spec↔código) está PENDIENTE en 2026** (jamesm.blog lo lista bajo "What's Coming Next"). "El spec es la fuente de verdad" es aspiracional, no operativo.
- **Spec-as-source es riesgo conocido.** Fowler: repite Model-Driven Development (*"never took off for business applications"*) · arriesga *"the downsides of both MDD and LLMs: inflexibility AND non-determinism"*.
- **Brownfield es la frontera dura que nadie cubre** — meter SDD en código existente es *"even more work"*; el agente *duplicaba clases en vez de referenciarlas*.

**Qué adoptar:** tests-como-spec / **conformance E2E ejecutable** como ancla anti-drift (ya lo tenés · es el mejor activo · un test blindado no miente sobre el código como un markdown sí) · **spec-anchored, NO spec-as-source** (el sweet spot de Fowler: el spec sobrevive al feature, se edita en mantenimiento) · **código = fuente del as-is, visión = fuente del to-be** (tu separación reality-check↔synthesize es lo que el SDD lucha por lograr y aún no tiene). **Lo que falta:** un mecanismo explícito de reconciliación bidireccional cuando el conformance falla (¿se actualiza el spec o se arregla el código?) — pero nadie en 2026 lo tiene; estás en la frontera, no atrás.

## El diseño del mecanismo de instalación-a-escala (`/install` o `/derive` brownfield)

La restricción dura viene del Eje 3 (la **ironía de Bainbridge** · CHI 2025): automatizar el trabajo pesado *"can paradoxically make the human operator's role more critical AND less skilled"*. Ofloadear lo **rutinario/descriptivo es seguro**; ofloadear el **sense-making/problem-framing destruye el aprendizaje** (deskilling: endoscopistas ADR 28%→22% con IA apagada · *"searching for the subtle error in something that presents itself with the authority of a completed product"*). Mapea EXACTO sobre la división auto/juicio.

1. **FAN-OUT AUDIT** (full-auto · descriptivo) — como `/audit`, a escala. Grafo, clusters, co-cambio, candidatos de límite. **Nunca pidas juicio aquí** (desperdicia atención + entrena complacencia).
2. **DERIVAR un borrador con CONFIDENCE-GATING, no un fait accompli** — corré el LLM con **self-consistency / múltiples muestras** (ACL 2025 "Confidence Improves Self-Consistency"; "Two Samples Are Enough" · CISC reduce paths >40%). Por cada candidato de límite/contexto: **alta concordancia + señales estáticas fuertes → auto-aceptar** (marcado *derivado*, no curado) · **baja concordancia / señales en conflicto → NO autocompletar · marcá "ambiguo" y escalá** (uncertainty sampling).
3. **CURADO FOCALIZADO = el mecanismo de aprendizaje** — en los puntos escalados, **NO presentes una respuesta a vetar** (el veto pasivo = comprehension debt <40%). Presentá **la TENSIÓN** (*"cohesión dice juntar, acoplamiento dice separar — ¿cuál gana y por qué?"*) y **OBLIGÁ A ARTICULAR** (>65%). El humano decide core-vs-supporting, intención-vs-deuda, el nombre del generador — los puntos irreducibles, que son **exactamente** donde está el aprendizaje que evita el "amateur".
4. **SYNTHESIZE** — el borrador curado → la visión, con el conformance E2E como ancla anti-drift.

**Por qué escala Y educa sin contradicción:** escala porque el 80-90% descriptivo es full-auto; educa porque el 10-20% normativo (no comprimible) se entrega como articulación forzada, no veto. La automatización del trabajo pesado **no compite** con el aprendizaje — lo *protege*, despejando el ruido para que la atención caiga donde importa.

## Las dos calibraciones (donde la evidencia corrige el diseño)

- **Automatizá lo descriptivo MÁS agresivo de lo que un enfoque conservador asumiría** — el grafo/clusters/co-cambio es sólido; auto-aceptalo sin pudor.
- **NO copies spec-as-source (Tessl)** — el conformance ejecutable blindado ya está adelante del SDD mainstream; doblá esa apuesta, no la cambies.

## Fuentes (primarias)

- Fowler/Böckeler, *Understanding SDD: Kiro, spec-kit, Tessl* — martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- *GitHub Spec Kit in 2026* — jamesm.blog/ai/github-spec-kit-2026-update/
- *Automating Domain-Driven Design: a Prompting Framework* — arXiv 2603.26244
- Garcia et al., *Comparative analysis of software architecture recovery techniques* (MoJoFM 38–59%)
- Murphy & Notkin, *Software Reflexion Models* (intención-vs-realidad)
- Kinde, *AI-Assisted Microservices Decomposition*
- *De-skilling, Cognitive Offloading, and Misplaced Responsibilities* — arXiv 2503.03924 (CHI 2025)
- De-skilling endoscopistas (ADR 28%→22%) — hosanagar.substack.com
- Evans distillation (core/supporting/generic) — herbertograca.com/2016/05/09/ddd-15-distillation/
- *Confidence Improves Self-Consistency in LLMs* (ACL 2025) · *Two Samples Are Enough* (OpenReview)

## Estado

Research completo · **NO construido**. El mecanismo (`/install`/`/derive` brownfield) queda como **diseño validado pendiente** — NO urgente (agentos/studio ya tienen contexto · es para el próximo proyecto avanzado). Cuando se construya, destilar el porqué a `META.md`.

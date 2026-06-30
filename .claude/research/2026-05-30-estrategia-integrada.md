# Estrategia integrada — el modelo de contexto + el camino de acción

> **Síntesis de las dos investigaciones** (2026-05-30 · 25 agentes en total · todo verificado contra disco y fuentes primarias) + el caso real de la sesión paralela (el gate de testing). Fusiona el [diagnóstico de paradigma/simplicidad](2026-05-30-diagnostico-paradigma-y-simplicidad.md) con el diagnóstico profundo del modelo de contexto, en **una estrategia priorizada por leverage**.

---

## El meta-principio (la idea única que organiza todo)

Las dos investigaciones, por caminos distintos, llegaron al **mismo principio** — y resulta que **es el propio principio del framework, que el framework no se aplica a sí mismo**:

> ### No mantengas a mano lo que un proceso puede **derivar** o **verificar**.

Tiene dos caras, y cada workflow iluminó una:

| Cara | Qué dice | De dónde |
|---|---|---|
| **DERIVAR** (qué información existe) | Lo que se puede sacar del código —el AS-IS factual, `deps_in`, el status— **no se cura a mano** (driftea). Se deriva just-in-time. Curá *solo lo underivable*: la intención, el porqué, el qué-no-romper. | Workflow del contexto |
| **VERIFICAR** (cómo se hace cumplir) | Los principios críticos —no inventar, no pisar lo bueno, no meter un test no-hermético— **no se confían al juicio del agente** (que optimiza proxies y se salta lo advisory). Se hacen cumplir con **gates del harness**. | Workflow del paradigma + el gate de testing de la otra terminal |

Son la misma idea en dos planos: el framework ya **predica** ambas (`source-vs-derived` + `determinístico > advisory`) pero **no las aplica consistentemente** — y exactamente ahí es donde driftea y donde pasaron los incidentes. **La estrategia no es "tirá todo": es aplicar tu propio principio donde no lo aplicaste.**

---

## Lo que el 2º workflow encontró sobre tu duda del contexto

Tu sospecha era correcta, y ahora está fundada. Tres verdades distintas operan cuando una IA escribe código:

- **El CÓDIGO** — la verdad ejecutable (no puede mentir, pero es ilegible a escala).
- **Los PESOS** — la verdad estadística (saben *cómo se hace un router*, gratis; no *por qué este router descarta el handoff*).
- **El CONTEXTO** — la verdad **afirmada**: lo único que se puede *curar* y lo único que puede *mentir/pudrirse*. Su trabajo es capturar **lo idiosincrático que ni el código ni los pesos dan**.

**El veredicto sobre la bi-temporalidad (TO-BE / AS-IS):**

- **El TO-BE paga y es el moat.** Es la intención, ciega al código, *underivable*. Es lo que toda la literatura manda curar (Martraire "evergreen", el spec de SDD, el Reflexion Model de Murphy/Notkin). Es el **61% del contenido** de tus shards. **No se toca.**
- **El AS-IS-como-zona-de-prosa NO paga** — y *por tu propio principio*. El framework cita a Martraire (*"documentá lo evergreen, referenciá lo volátil"*) y luego **viola la cita**: el AS-IS es prosa que re-narra el código (lo volátil), así que **driftea**. La prueba en vivo: `orquestacion.md:61` describe un enum `AgentKind` con valores **fantasma** (`classifier`, `extractor`) que **no existen en el código** — el agente leería esa mentira como verdad. Eso no es drift-detection, es **context-poisoning**.
- **El error no es el concepto, es la *implementación simétrica*** (dos zonas de prosa gemelas). El eje correcto de partición no es *tiempo* (lo-que-debe-ser vs lo-que-es) — es **derivabilidad** (lo que se cura vs lo que se recupera del código). Toda la industria frontera (CLAUDE.md, AGENTS.md, Cursor) convergió en esto. Incluso el equipo de Claude Code probó pre-indexar el código vs leerlo on-demand con grep — **grep ganó "by a lot"**. *Si pre-computar un índice de búsqueda pierde, pre-computar un resumen en prosa que además driftea pierce doble.*

**La regla operativa, portable a cualquier proyecto:**
> Si una línea del AS-IS **sobreviviría a un `rename`** sin tocarse → es síntesis evergreen, va a una zona curada.
> Si **se cae con un `rename`** → es un puntero, se referencia por símbolo, no se redacta.

**Y el litmus universal que ordena todo el modelo:** por cada entidad, *"¿un **proceso** la consume, o solo un **humano** la mantiene?"* — si es lo segundo, es ceremonia.

---

## La estrategia — priorizada por leverage

Organizada en capas. **Las dos investigaciones + el crítico coinciden** en qué es alto-leverage-barato vs qué es diferible. Respeta la lección del 1er doc: *separá el fix de la refactor*.

### 🟢 Capa 0 — Gates que cierran sangrado (hacé ya · barato · alto leverage)

| Acción | Qué cierra | Costo |
|---|---|---|
| `git checkout HEAD -- OVERVIEW.md` | El artefacto corrupto que sigue mintiendo en disco | 1 comando |
| **Hook `verify-before-write`** (`PreToolUse`): si el target existe y no fue leído este turno → deny + backup | **Los 2 incidentes** (inventar + pisar lo bueno) | ~20 líneas, infra ya existe |
| **Generalizar el gate de testing al framework** (lo que la otra terminal ya construyó: gate sin-DB + cuarentena para no-herméticos) → que el `template` lo traiga | La pirámide de tests invertida, en *todo* proyecto futuro | mover, no construir |

> Estos tres son el meta-principio "VERIFICAR" hecho operativo. El de testing **ya está vivo** en la otra terminal — solo hay que subirlo al framework para que el próximo proyecto lo herede.

### 🟢 Capa 1 — La poda de contexto de mayor leverage (universal · sin riesgo)

**El cambio de mayor leverage de toda la investigación del contexto** (el crítico lo confirmó sin ambigüedad):

- **Declarar el grafo en UNA sola dirección (`deps_out`) y derivar `deps_in`** (no materializarlo). Hoy cada arista se mantiene de los dos lados a mano, y **el 49% ya está desincronizado con un solo dev** (24/49 aristas) — con un equipo sería ruido total. Derivarlo mata el 100% del bookkeeping con cero pérdida (el grafo derivado es idéntico al sano). Es `source-vs-derived` aplicado al artefacto que más lo viola.
- **Anclar `código:` a símbolo, no a línea** (`model Contact`, `enum AgentKind`) — **todas** las anclas de línea verificadas están stale (un insert de 5 líneas las invalida). Un símbolo sobrevive inserts *y* renames de archivo.
- **Corregir `FRAMEWORK.md:109`**: la promesa *"el gap = el diff entre las dos caras (TO-BE vs AS-IS)"* **ningún comando la computa** — `/gap-audit` compara TO-BE vs **código**. El modelo es *más simple* de lo que el doc se vende: 1 comparación, no 2. (2º en leverage según el crítico.)
- **Cortar la zona `Decisiones` del shard** (0/17 usada — todas las decisiones aterrizan en `decisiones.md` central). Plantilla −25%, cero pérdida.

### 🟡 Capa 2 — El refinamiento del AS-IS (la respuesta directa a tu duda)

- **El AS-IS deja de ser mapa-narrativo del código → síntesis-evergreen + punteros.** Lo que se cae con un rename no se escribe, se referencia. El *cómo-está-hoy* factual se **lee del código** just-in-time, no se redacta. Esto mata la fuente #1 de drift.
- **El status: NO binarizar a ciegas.** Acá el crítico corrigió a la propuesta: el `status` *tiene* 4 lectores vivos (`/breakdown` mapea `divergente/parcial/to-be/deuda`→tipo-de-objetivo). El problema no es el campo, es que **el lado-write nunca dispara** (por eso 17/17 quedó "parcial"). El fix correcto: que `/implement` dispare la transición `parcial→realizado`, **o** derivar el status del código (lo que `gaps.md` ya hace). *No amputar demanda sana para tapar un supply roto.*
- **Un check determinístico del drift — pero angosto.** Validar que los símbolos citados en `código:` resuelven en el repo. Cuidado (el crítico): ~mitad de las entradas `código:` son prosa deliberada — el check va **solo** sobre las marcadas `model/enum/function`, o false-positivea y se desactiva. Mejor aún: que `/gap-audit` **auto-corrija** el `código:` al leer el código (auto-fix, no auto-fail) — reusa el motor que ya existe.

### 🔵 Capa 3 — Decisiones tuyas (diferible · requieren tu juicio de Director)

- **El "shard ligero"** (un nivel intermedio para apps medianas). El crítico advierte: sin un *trigger* claro de cuándo graduar, son 3 SKUs sin criterio. Alternativa más simple: campos opcionales-vacíos-por-defecto (un shard que crece), o para proyectos chicos directamente *ningún shard* (CLAUDE.md + ADRs + grep, que es lo que C4 reserva para "small projects").
- **El glosario** (3 escritores, 0 lectores). ¿Lo usás **vos** como referencia humana para dirigir? Si sí → sacalo del "cerebro computable" y nombralo doc-para-humano. Si no → disolvelo (el vocabulario vive en cada TO-BE, donde la IA sí lo lee).
- **Colapsar 14→8 comandos** (del 1er diagnóstico) — higiene legítima, pero el crítico de ese workflow ya avisó: es diferible, no urgente, y no debe volverse su propia ceremonia.

---

## El foco — y qué sigue

Dos investigaciones profundas, **altísimo rendimiento intelectual** — y ahora la regla que vos mismo pusiste aplica: *el próximo rendimiento alto está en ejecutar, no en investigar.* La otra terminal lo está demostrando (construyó el gate mientras nosotros diagnosticábamos).

**Lo honesto:** casi todo este doc es **refinamiento del framework**, no producto. Es valioso porque el framework es tu herramienta de producción y estaba sangrando (los incidentes corrompían trabajo real). Pero el bot que cobra no se construye refinando el framework — se construye usándolo.

**Mi recomendación de secuencia:**
1. **Capa 0 entera, ya** (revertir OVERVIEW + el hook + subir el gate de testing al template) — cierra el sangrado, es barato, lo hago en una sesión.
2. **Capa 1** cuando toques el cerebro la próxima vez (el grafo `deps_out`-only + anclar a símbolo + corregir el `:109`) — son ediciones quirúrgicas de bajo riesgo.
3. **Capa 2 y 3** quedan documentadas acá; se aplican *cuando el flujo las cruce*, no como un proyecto aparte.
4. **Y volvemos a producto:** Fase 0 (`#11` escalación E2E — ya en marcha en la otra terminal · `#44`/`#45` RAG).

El sistema queda **a prueba de su propio failure mode** con la Capa 0. El resto es jardinería que no bloquea construir.

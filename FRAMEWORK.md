# Framework de Context-Engineering

> Un sistema para construir software con IA: **simple, inteligente y universal.**
> Combina un **proceso** (PIV) + una **estructura** (C4 / DDD) + una **jerarquía** (Director → Operador).
> Portable a cualquier proyecto — de una landing a un producto de IA complejo.

*(Nombre del framework: provisional. Este doc es el manual — **el cómo**; el detalle de cada comando vive en `commands/`. **El porqué** (teoría: C4, DDD, el modelo, por qué escala) → `FOUNDATIONS.md`.)*

---

## §1 · Filosofía (la brújula)

Cuatro reglas que mandan sobre todo lo demás:

1. **Simplicidad inteligente, no tonta.** Simple, entendible, adaptable, veloz. No es hacer *menos* — es hacer *lo justo*, bien.
2. **Simple y suficiente.** Construí *toda* la visión, pero cada cosa en su forma más simple que cumple. *("Simple" es la **forma** de cada pieza, no el tamaño del sistema.)*
3. **Afilar = QUITAR, no agregar.** Si un cambio deja *más* archivos, reglas o ceremonia, fracasó. La mejora se mide en lo que sacás.
4. **El cuello de botella es el campo de visión, no la velocidad.** La IA escribe rápido; se pierde cuando no ve el contexto justo. Todo el sistema existe para darle **el contexto del nivel correcto, ni más ni menos.** Por eso *la arquitectura es el prompt*.

---

## §2 · Cómo se trabaja

### Quién hace qué

> **No necesitás programar. Dirigís; la IA construye.**

| Vos (humano) | La IA |
|---|---|
| Das la **visión** | **Pregunta** (no asume) |
| **Respondés** las preguntas | **Destila** (construye y mantiene el cerebro) |
| **Aprobás** antes de que escriba o ejecute | **Planea · ejecuta · valida** |
| **Revisás** el resultado | **Se auto-corrige** (lee los errores y arregla) |

### Las reglas de proceso

1. **Reduce assumptions** — preguntar antes de asumir. Cada pregunta es una asunción que NO se hace.
2. **Git log = memoria** — commits frecuentes y descriptivos. El agente lee la historia en cada `/prime`.
3. **System evolution = el feedback loop** — el sistema **aprende**: si un error se repite, arreglás *la regla* (en `CLAUDE.md`); y lo que descubrís al construir (una decisión, una dependencia, deuda) se **destila al doc** (`/distill`). El conocimiento no se va con la sesión.
4. **Gate antes de escribir el cerebro** — todo lo que toca la visión o la estructura (`/discover`, `/synthesize`, `/distill`) **propone primero y espera tu OK**. Nada se escribe a ciegas.
5. **Commandify** — si tipeás algo más de 2 veces, hacelo un comando.
6. **Profundidad al investigar** — algo no trivial se lee (WebFetch) o se delega a `deep-research`; nunca te quedes en snippets.

---

## §3 · El problema que resuelve

- La IA brilla en un archivo chico y se **pierde en un sistema grande**: no puede ver el todo.
- Sin un mapa explícito, al iterar **rompe lo viejo para hacer lo nuevo** (regresión).
- Vibecodear sin estructura no acelera: acumula caos (óptimos locales = desorden global).

**El antídoto:** un sistema que le da a la IA el contexto **del nivel justo** en cada momento, y un mapa que le dice **qué no romper.**

---

## §4 · Las tres fuentes (y por qué se combinan)

| Fuente | Aporta | Eje |
|---|---|---|
| **PIV** (Plan · Implement · Validate) | el **proceso** — cómo avanzás en el tiempo | temporal (motor) |
| **C4 Model** | **estructura vertical** — niveles de zoom (sistema → pieza → componente → código) | espacial ↕ |
| **DDD Context Map** | **estructura horizontal** — dependencias entre piezas, con dirección y tipo | espacial ↔ |

Proceso × Estructura son **ortogonales** — motor y chasis. Y todo converge en **una idea — separar "ver el todo" de "escribir las partes",** en una **jerarquía de 3 niveles:**

| | **Director** (corta) | **Gerente** (planea) | **Operador** (ejecuta) |
|---|---|---|---|
| Comando | `/reality-check` (corta las capacidades) | `/shape` → `/plan` (profundiza · cristaliza) | `/implement` |
| Trabaja sobre | un outcome → capacidades (Zona A) | un slice → forks + tasks (el plan.md) | tasks → código |

*(El "ver el todo" — qué slice sigue — lo da **el tablero** (`docs/vision/TABLERO.md` · GENERADO por `tablero.sh` · regenerado on-demand · `/reality-check` lo wrapea con el JUICIO encima); el **estado vivo de los slices** lo pinta `/prime`. `/breakdown` retirado: su corte lo hace `/reality-check`, sus issues los crea `/shape` JIT. `/roadmap` retirado: el orden lo emite el tablero.)*

---

## §5 · El corazón: el generador (fuente) + el shard de pieza spec-anchored

**La tarjeta — lo que VOS navegás (porcelain) vs lo que la IA mantiene (plumbing)** · si esto te queda claro, todo te queda claro:
```
VOS NAVEGÁS (eje VALOR · porcelain):
  ÁREA     = una sección que el consumidor recorre (= tus secciones de consola · UI / grupos-de-recursos API)
     │        agrupa outcomes relacionados · NO se construye · EMERGENTE (aparece cuando hay varios outcomes)
  OUTCOME  = lo que el consumidor LOGRA (= el "generador" · UN done verificable = el conformance E2E)
     │  /reality-check COMPUTA las CAPACIDADES testables del outcome (corré la conformance: verde/rojo) → las ROJAS son las PENDIENTES (la Zona A)
  SLICE    = el incremento construible que cierra un GAP de conformance (una capacidad roja = un gap · NO 1:1: greenfield = el 1er slice cruza varios claims CRÍTICOS shallow · brownfield ≈ uno · `FOUNDATIONS §4`)   → /shape (lo profundiza) → /plan (el plan.md) → /implement

LA IA MANTIENE (eje ESTRUCTURA · plumbing):
  PIEZAS   = los módulos · lente MODELO(datos) / MOTOR(ejecución·core) / UI(shell · las pantallas son COMPOSICIONES)
             + el grafo (qué-no-romper) + el log (decisiones)   ← la IA corta/deriva/extrae · vos no lo operás

El flujo:  enfocás un OUTCOME → reality-check COMPUTA sus capacidades (Zona A · corre la conformance) → agarrás UNO → /shape lo profundiza → /plan (el plan.md) → /implement.   WIP=1.
Los CASOS cambian CUÁNTO cae en Zona A:  greenfield = TODO · maduro = lo que falta · realizado = solo bugs.
Los ESCRIBAS del shard SON DOS:  /synthesize (## Visión · adelante) · /distill (decisiones+deuda · atrás). El ESTADO no se escribe: ni el as-is (se deriva on-read del código) ni el ## Estado/capacidades/tablero (se COMPUTA on-demand corriendo la conformance · los rojos = las pendientes). /reality-check NO es un escriba — es el VIEW computado (WRITES NOTHING · reconcilia mostrando, no almacenando).
Cadencia:  synthesize 1 vez · distill por slice · reality-check on-demand (computa el conformance + las capacidades + el tablero · no persiste nada).
```

> **El generador es un use case «sea-level» (Cockburn) · árbitro = UN COMMIT DEL DOMINIO** (un cierre transaccional/evento terminal verificable — *build: un publish atómico · run: un evento como "duda resuelta"* — ¿uno o varios? · el **coffee-break** *"¿se va satisfecho?"* es el **DESEMPATE** cuando lo objetivo es ambiguo · anclado en ACID/aggregates-DDD/EBP, que Cockburn ya contenía) — NO un módulo de N sub-flujos (eso es un *kite* = un **subdominio**, que agrupa generadores). Y **tres ejes ORTOGONALES que NO se colapsan:** el **generador** = el valor/objetivo (Cockburn) · la **pieza** = la estructura/bounded-context (cohesión de código) · el **issue** = la unidad de trabajo (verificable). Definir el generador por *"qué pieza toca"* (estructura) en vez de *"qué logra el actor"* (valor) es un **error de categoría** (`FOUNDATIONS §4` · `META`). **Para un SUSTANTIVO/activo** (¿gestionarlo es un generador o una faceta?) el árbitro es la **COMPARTICIÓN**: ¿lo usan ≥2 padres / vive sin padre único? → es un **Aggregate Root** → su gestión es un generador propio (`gestionar-X`), el otro lo **referencia por ID** (AIP-124 + aggregate-root-DDD + EBP + Stripe convergen · `7º research`) · un activo es **pieza + generador**, las dos caras, no excluyente. El litmus completo → `discover §②`.

El diseño nace de los **outcomes** (`docs/vision/areas/<area>/<outcome>.md` · lo que el consumidor logra · con su `conformance E2E`); de ellos **emergen** las **piezas** (`docs/vision/piezas/<pieza>.md`): la **intención** (el contrato + las capacidades que garantiza · NO la estructura), con el **as-is derivado** del código (no escrito a mano):

```
OUTCOME (el valor · docs/vision/areas/<area>/<outcome>.md)   ← la fuente · lleva el juicio
  front-matter:  atraviesa (las piezas) · id    (sin tipo enum · la naturaleza —recorre/invoca/consulta— es descriptiva · §4)
  ## Visión:  el journey/contrato/dato + ## Capacidades testables (claims verde/rojo) + el CONFORMANCE E2E (= la conjunción de los claims críticos)   ← /synthesize
  (el ESTADO —Zona A accionable = los claims ROJOS / Zona B radar · "¿qué capacidad falta?"— NO es una sección del shard: se COMPUTA on-demand corriendo la conformance · /reality-check lo muestra, no lo escribe · si hay código)
        ↓ ingeniería inversa (outside-in) → emergen las PIEZAS (el generador las lista en su atraviesa:)
SHARD de PIEZA (docs/vision/piezas/<pieza>.md)   ← la INTENCIÓN + punteros
  front-matter:  tipo · subdominio · deps_out   ← el grafo (source: deps_out a mano · deps_in se DERIVA)
  ## TO-BE — la intención   "qué GARANTIZA (contrato + el porqué plegado · NO la estructura)"   ← source · /synthesize · ciego al código
  ## Abiertas · deuda (con consumidor:)   ·   ## Decisiones locales (residuo underivable · SIN status)    ← /distill (el porqué de-una-pieza se pliega en el Paradigma · cross-cutting → decisiones.md)
  (el AS-IS no es una zona ni un campo — se DERIVA ON-READ del código cuando un comando lo necesita · qué falta → el estado computado del outcome —el TABLERO, generado por tablero.sh—)
```

> **El conformance E2E es EJECUTABLE, no prosa que `/reality-check` dimensiona a ojo.** Cada **capacidad crítica OBJETIVA** del outcome tiene su **acceptance test** tagueado `[<outcome>:Cn]` (Spec-by-Example · el ejemplo `input→output` ES el test · declarativo —comportamiento de dominio, no UI/selectores— · sobrevive al refactor · `code-patterns §5`); el veredicto del outcome se **CORRE, no se juzga** (`/reality-check` grepea los tags y **computa** verde/rojo contra la suite, no estima). Lo **subjetivo** (UI/feel) no se automatiza → **verlo-vos** (juicio humano · veredicto al issue). Así: **conformance E2E = (los acceptance tests de las capacidades críticas pasan) ∧ (las subjetivas verlo-vos'd)**. Y una **capacidad roja** (un acceptance test que FALLA · computado, no opinado) es un **GAP de conformance**; el **slice** es el incremento que lo cierra (NO 1:1 · greenfield: el 1er slice cruza varios claims críticos shallow · brownfield ≈ uno · `FOUNDATIONS §4`). *(El "no todo se automatiza" = el Cucumber-trap: solo las capacidades/reglas críticas suben a acceptance; el resto baja a tests de nivel bajo · `code-patterns §5`.)*

**Dónde vive cada cosa** (2 plantillas distintas · 2 niveles de zoom: `subdominio → pieza`):

| Qué | Dónde vive | ¿Es pieza? |
|---|---|---|
| **capacidades testables** (claims verde/rojo · los ROJOS = las pendientes · cada **objetiva crítica** ⇒ su acceptance test tagueado `[<outcome>:Cn]`) | el **generador** (`## Capacidades testables`) · el test vive en el código | — |
| **conformance E2E** (= la conjunción de los claims críticos · **EJECUTABLE**: los acceptance tests CORREN, lo subjetivo es verlo-vos) | el **generador** (`## Visión`) · el árbitro es la suite, no el juicio | — |
| **el ESTADO** (Zona A = los claims rojos / Zona B radar) | **no se almacena** — se COMPUTA on-demand (corré la conformance) · `/reality-check` lo **muestra** (WRITES NOTHING), no es una sección del shard | — |
| **paradigma · fronteras · invariantes · el porqué plegado** (la intención) | la **pieza** (`TO-BE — la intención`) | sí (es la pieza) |
| **contrato de frontera** (qué publica · capacidad, no firma) | el `deps_out` de la pieza **productora** | — |
| **UX / forma** (zona 2 · `design-patterns §3.5`) | la **pieza** (sección UX, si tiene superficie) | — |
| **journey** (la secuencia de pasos) | el **generador** (tipo flujo) | — |
| **composición / breadboard** (cómo el generador ensambla sus piezas en pantalla · topología) | el **generador** (`## Composición` · si ensambla ≥2 piezas · `design-patterns §3.6`) | — |
| **schema / tipos / símbolos** (la estructura) | **el código mismo** (NO un campo del shard · el as-is se deriva on-read, no se almacena) | **NO** — la estructura no es prosa ni un campo |
| **sub-partes de una pieza** | grande → **pieza propia** (agrupada por `subdominio`) · interno → **sub-encabezado** del shard | **NO** — no hay "subpieza" |

**Source vs derived — la regla que evita el rot.** Lo que se **mantiene curado** (fuentes, lento) vs lo que se **COMPUTA on-demand** (vistas, rápido · nunca almacenado):

```
FUENTES (se editan trabajando · LO ÚNICO almacenado)   COMPUTADO ON-DEMAND (un view · nunca a mano · nunca persistido)
  outcome + pieza · TO-BE → /synthesize                  el ESTADO/las CAPACIDADES (Zona A de cada outcome) → /reality-check COMPUTA (corre la conformance · los rojos = las pendientes)
  pieza · decisiones+deuda → /distill                    el as-is (símbolos Y prosa) → derived-ON-READ del código (grep dirigido por el to-be)
  capacidades · grafo deps_out · glosario · abiertas     el "qué sigue" (el tablero · docs/vision/TABLERO.md) → tablero.sh lo GENERA · /reality-check lo wrapea
  · decisiones.md · Issues (JIT) + git → /plan/implement  el estado del trabajo + la vista de capacidades → /prime (lo computa al pedirlo)
```
> La columna izquierda es **toda** la intención; la derecha es **un view** — `/reality-check` la **computa y muestra**, no la escribe (WRITES NOTHING). Cero materialización · cero refresh manual · cero drift.

**El proceso — un MAPA (una vez) + un LOOP (por outcome · WIP=1).** No es un pipeline lineal: es un loop que repetís outcome por outcome.
```
[UNA VEZ] /discover (porcelain) → las ÁREAS + sus outcomes en `stub` (mapa breadth · ligero · la IA propone el corte, vos confirmás)
[LOOP · por outcome, enfocado por valor/dirección · WIP=1]:
  enfocás UN outcome             (de un área · el orden lo da el tablero · docs/vision/TABLERO.md, generado por tablero.sh · vos curás qué rama con `prioridad:`)
  /discover → /synthesize        PROFUNDIZÁS el outcome a profundidad de vertical-slice-fino: las PIEZAS emergen + el conformance E2E se detalla (la INTENCIÓN)
  /reality-check                 COMPUTA: corre la conformance vs el código → los claims ROJOS = la Zona A + su acceptance test (greenfield lo salta: todo es construir = la visión)
  pull UN slice → /shape         la sesión profunda: saca los forks NO-DERIVABLES · shaped-para-apostar · fija su acceptance test · crea el issue JIT
  → /plan                        cristaliza la sesión en el plan.md (misma sesión · sin /clear entre shape y plan · vos gatillás)
  ⟮/clear⟯ → /implement          CONSTRUIR hasta el verde (el HARNESS verifica cada edición · para en lo fundamental)
  /validate → /commit → /push    el resultado tira del próximo slice → (conformance E2E verde → próximo outcome) → /distill (decisiones+deuda)
```
> Sin `/breakdown` (reality-check computa las capacidades · shape profundiza · plan cristaliza) · `/prime` automático (carga contexto · lee/regenera el `TABLERO.md` al pedirlo — no lo lee de un campo almacenado) · sin `/roadmap` (el orden lo emite el tablero · `docs/vision/TABLERO.md`, generado por `tablero.sh`).

> **La frontera es TRIÁDICA, no binaria.** El error a evitar: "paradigma → `/discover` / mecanismo → `/plan`" (binaria · empuja *todo* el cómo a `/plan`). Son **tres capas**: **(1) el QUÉ** (paradigma · fronteras · conformance E2E) = diseño. **(2) el CÓMO SIGNIFICATIVO** —la arquitectura *diferenciadora* de una pieza core (el motor del dominio · una invariante transversal)— = **también diseño**, aterriza en el `TO-BE` de la pieza, su momento es **ahora** (diferirlo obliga a retrofitear cada pieza que lo toca). **(3) el CÓMO LOCAL** —la realización en código: el algoritmo interno, el schema concreto, el naming, las estructuras— **emerge** en `/shape`→`/implement`, leyendo el código real (no a ciegas). **Mecanismo ≠ diferible:** el mecanismo *diferenciador* se diseña, el *local* se difiere. **Litmus de significancia** (¿diseño o `/plan`?): ¿la decisión es **cross-cutting** (toca muchas piezas) · **core/diferenciadora** · **first-of-a-kind** para el equipo · u **one-way** (cara de revertir · la puerta del ADR)? → arquitectura significativa = se diseña ahora. ¿Ninguna? → realización local = `/plan`. **El árbitro OPERACIONAL es el TEST DE REFACTOR** (`/synthesize`): ¿la oración del `TO-BE` sobrevive a un refactor interno que NO cambia el comportamiento observable? Sí → Capa 1-2 (intención · va al `TO-BE` como contrato/invariante) · No → Capa 3 (estructura · vive en el código, no en el shard · el as-is se deriva on-read). *Desempate:* enumerar los **valores de dominio** (`{ok-data·ok-vacío·error}`) es contrato (va); nombrar el **tipo** (`ToolStatus`) es Capa 3 (no). **Las tres son arquitectura, a distinta altitud:** (1)+(2) las decide `/discover`/`/synthesize` —la de mayor leverage, difícil de revertir, el juicio del dueño—; (3) la decide `/shape` —el dueño la **VALIDA** en el gate de los forks, no la rubber-stampea—. `/shape` **no redefine** el paradigma ni la arquitectura significativa; trabaja dentro de ellos (y si choca, o si la arquitectura significativa de una pieza core falta en el `TO-BE`, lo sube de vuelta a `/synthesize`). *El lever contra "`/shape` inventa mal" es la **nitidez** del constraint (fronteras/conformance/invariantes/arquitectura-significativa claros), NO la profundidad de la spec — afilar ≠ profundizar.*

**Dos estrategias — cuánto diseñás antes de priorizar** (vos elegís):
- **breadth-first** (default): mapa ligero → el tablero ordena → profundizás el elegido *just-in-time*. Evita premature depth.
- **diseño-completo**: diseñás varios generadores (+ su conformance E2E) → el tablero ordena → construís. **Habilita la autonomía** (el harness necesita las done-conditions de lo que va a construir, antes de soltarlo) · el límite: diseñá el QUÉ + la **arquitectura significativa** del core, no la realización local.

> **Profundizar un generador core es UN solo acto: core-first · la journey surfacea · aterrizás por pieza.** La journey *surfacea* los gaps (saltando entre piezas — normal); el diseño *aterriza* en las piezas, las **core primero** (el tronco — todo lo demás se enchufa), y la riqueza se acumula ahí (el generador queda fino). Dos instancias del mismo acto, según scope: **FUNDACIÓN** (greenfield · 1ª corrida) profundiza **TODOS** los generadores CORE/transversales en UNA sesión —para surfacear y lockear los **keystones** (modelo de eventos, modelo de datos, invariantes transversales · que **NO emergen de un mapa shallow**, solo de la profundidad-de-core · se graban como **ADRs**)— por la **cross-pollination** (contexto global = coherencia); el resto queda stub. **INCREMENTAL** (maduro) profundiza **UN** generador, just-in-time, contra la visión ya escrita. Mismo principio, distinto trigger. El alcance (los dos): se diseña el QUÉ + la **arquitectura significativa** del core (no se difiere · ver la frontera triádica ↑) — NO la realización local de todo. *(El §10 lo ilustra: producto complejo = cobertura completa upfront.)* **Un tercer modo, `RE-CORTE`, NO profundiza:** re-mapea un contexto VIEJO a los generadores correctos —solo los **límites** (¿cuántos generadores?), en batch, difiriendo el interior— para reconciliar el modelo (migración · `discover §②` · `/adopt` lo orquesta). FUNDACIÓN/INCREMENTAL *profundizan*; RE-CORTE solo *re-mapea*.

**Los modos — UN proceso, distinta mezcla de gaps** (los flujos operativos: §8):

| Modo | reality-check? | Gap que domina | El conformance E2E es… |
|---|---|---|---|
| construir nuevo (greenfield) | no (sin código) | `CONSTRUIR` | la spec del flujo nuevo |
| maduro con gaps (brownfield) | sí | mezcla | la spec + lo existente |
| nueva feature | outcome nuevo → loop · gap de uno → pull el slice directo | según | la spec del outcome/gap |
| refactor puro | sí | `REFACTOR` | characterization tests (preservar comportamiento) |

**El mapa se zoomea** (la pieza + sus vecinas del grafo, no todo); **el trabajo se mantiene plano** (issues de 1-2 días, con `pieza:` · el dominio que tocan). Son **dos ejes distintos** (§6) que no se mezclan. **El feedback loop los une:** lo que aprendés al construir vuelve al shard (decisiones + deuda) vía `/distill`; el as-is se re-deriva con `/reality-check`.

---

## §6 · Conceptos clave

- **El cerebro = los outcomes (la fuente · en áreas) + las piezas (derivadas) + el grafo.** La inteligencia que **persiste** entre sesiones no es un comando — son los **shards** (`docs/vision/areas/` + `docs/vision/piezas/`). Los ESCRIBAS son DOS: `/synthesize` escribe su **to-be** (el ideal · el outcome + las piezas que derivan); `/distill` sus **decisiones + deuda** (el porqué). El **as-is** y el `## Estado` NO se escriben — se **COMPUTAN on-demand** del código (`/reality-check` es el view computado · WRITES NOTHING · para **cortar las capacidades**, no para persistirlas); `/prime` los **lee**; `/shape`·`/plan`·`/implement` los **usan**. Ningún comando "hace todo": comparten el cerebro.
- **El shard es spec-anchored.** Una pieza = el `TO-BE` (la **intención** — el contrato + las invariantes + el porqué plegado · NO la estructura) + su deuda + sus decisiones locales + el front-matter (`deps_out` · el grafo). El **as-is** (qué es) **no es una zona ni un campo** — se **deriva on-read** del código: el comando que lo necesita lo grepea (dirigido por el to-be) en el momento; el **gap** lo **COMPUTA** `/reality-check` **mapeando las capacidades testables del outcome contra el código** —el veredicto de una capacidad objetiva se **CORRE** (su acceptance test `[<outcome>:Cn]`), no se estima— (un claim ROJO = un acceptance test que falla = una capacidad pendiente) → el `## Estado` del generador (el view computado on-demand · no una sección almacenada). *(Detalle: `FOUNDATIONS §4`/§7.)*
- **Source vs computed (y el board GENERADO · Etapa 4).** Las **fuentes** (to-be · decisiones · issues · git · el `prioridad:` curado) se editan **trabajando**; las **vistas** (el `## Estado`/Zona A de cada outcome, **el as-is** —derivado on-read del código—, el estado del trabajo) se **COMPUTAN on-demand**, nunca se materializan ni se editan a mano. El **tablero** (`docs/vision/TABLERO.md` —▶ MAPA + work boards—) es el caso aparte: un **archivo GENERADO** (`tablero.sh`→`TABLERO.md` · proyección wholesale · regenerado en bordes naturales —on-demand (`/status` · `/reality-check`)—) — NO un source editado a mano, NO un view efímero: se proyecta entero de la fuente, por eso no puede mentir (patrón Serenity living-docs). El rot aparece cuando mantenés a mano lo que debería computarse o generarse.
- **El harness — lo crítico se computa, no se confía (precisión > recall en la inyección).** Los ADRs relevantes y la coherencia del grafo NO se dejan al juicio del LLM (que no se abstiene solo con contexto pobre · alucina con más confianza): **scripts deterministas** los ensamblan e **inyectan** (`assemble` un **índice DELGADO scopeado al SLICE** —las piezas que el slice CONSTRUYE, no el dump del outcome entero— · el **SHARD/síntesis es el contexto de diseño PRIMARIO** —el "CLAUDE.md up-front", la síntesis curada que ya plegó las conclusiones de los ADRs— · el **cuerpo del ADR se FETCHEA on-demand** por su rationale/guard —los ADRs son un changelog/audit-log, no contexto a dumpear— · vía `` !`…` ``) o los **detectan y reportan** (`lint-graph` la incoherencia del grafo + el drift de formato). El *"no confíes en que el LLM los encuentre"* se SOSTIENE pero por otra vía: el índice scopeado le muestra los del slice (sabe que existen) + el shard ya incorporó sus conclusiones —inyectar 53 títulos casi-irrelevantes daña la atención (lost-in-the-middle · hard-negatives) más que ayuda. El *"sistema sabe cuándo no sabe"* lo da la **conformance roja** (el as-is se computa on-read · un acceptance test que falla = un slice) + `lint-graph`, no un veredicto almacenado. Los **hooks** gatean lo que no debe saltarse (`verify-*` · `gate-on-stop`=tests verdes). El **juicio** (diseño · decisiones) se queda en prosa. *(El porqué · la frontera · el límite → `FOUNDATIONS §8`.)*
- **El contexto es la estrella polar.** La inteligencia vive en los **shards**, no en los comandos. Los que **escriben** contexto (`/discover`→`/synthesize` · `/distill`) llevan juicio; `/reality-check` lo **COMPUTA y MUESTRA** (no escribe); los que **consumen** (`/shape`·`/plan`·`/implement`) son procesadores con principios. El **board de capacidades** (el orden enabler-first + el MAPA) lo **GENERA `tablero.sh`** en `docs/vision/TABLERO.md` (determinista · el cómputo es del harness); `/reality-check` lo **wrapea** con el JUICIO encima (el conformance E2E semántico + el radar Zona B + la 6R · el VALOR/qué rama lo cura el dueño con `prioridad:`); el shard da el **contexto técnico** (TO-BE=criterio · qué-no-romper). *(Detalle: `FOUNDATIONS §4`.)*
- **El grafo tipado.** El front-matter de cada shard declara las dependencias con **`deps_out`** (`deps_in` se **deriva** recorriendo los `deps_out` de las otras · una sola copia por arista) → `/reality-check` lo recorre (topological-sort) y `/prime` carga la pieza + sus **vecinas a 1 nivel**. Es el único grafo que se mantiene (calibrado · `FOUNDATIONS §4`).
- **Dos ejes que no se mezclan.** La **estructura** (los generadores + las piezas · `docs/vision/`) es persistente y se **zoomea**. El **trabajo** (issues de 1-2 días) es temporal, vive en GitHub Issues, se mantiene **plano**. **El generador es el valor que persiste, la pieza el sustantivo que emerge; la feature es un verbo que pasa** — una feature *toca* piezas, nunca *es* una. Se cruzan por **`pieza:`** (la **línea-de-visión**: gap→issues→shard); mezclarlos es el error #1.
- **Outcome → Slices → Issues (JIT).** El "¿qué sigue?" lo da **el tablero** (`docs/vision/TABLERO.md` · los slices ordenados enabler-first · lo **GENERA `tablero.sh`** · regenerado on-demand · `/reality-check` lo wrapea). Enfocás un **outcome** (en su área); el board lista sus **slices** (los incrementos que cierran las capacidades ROJAS —los gaps de conformance · NO 1:1 · `FOUNDATIONS §4`— · el conformance E2E es el done) ordenados; agarrás UN slice del top, `/shape` lo profundiza y **crea el issue JIT** (y `/plan` cristaliza el plan.md). *"Lo que falta"* = la Zona A de cada outcome. *(El VALOR/qué rama es juicio humano in-situ, curado con `prioridad:`; el board lo corta y ordena con criterio determinista.)*
- **Infraestructura** — el *plumbing* transversal (DB · auth · logging · config) **no es una pieza**: va aparte (no es un shard).
- **`/clear` = handoff gerente → operador** — entre planear (`/shape`→`/plan`) e implementar (`/implement`) reseteás el contexto. El plan es el "documento de requisitos" autocontenido que el que vio el todo le pasa al que escribe la parte. Previene la regresión.
- **Backlog = GitHub Issues** — estados, dependencias y búsqueda, gratis. **Nunca** un mini-Jira en markdown.

---

## §7 · Los comandos

Verbos que operan sobre los docs y los issues. **Un solo camino de trabajo, sin atajos:** todo cambio de código pasa por `/implement`. El proceso de cada comando vive en `commands/<comando>.md`.

| Comando | `$ARGUMENTS` | Qué hace | Produce |
|---|---|---|---|
| `/discover` | vacío | **pregunta** + cristaliza la visión | la visión (input de `/synthesize`) |
| `/synthesize` | vacío | la visión → el **to-be** (arc42 · ciego al código) | `docs/vision/` (marco · glosario · `areas/` · `piezas/` · decisiones) |
| `/audit` | `[scope]` | radiografía el código (mapa + deuda estructural + candidatos de correctness · §4) | `.claude/audit.md` |
| `/adopt` | `[scope]` | **instala el framework en un codebase existente** — Fase 0 detecta el punto de partida (migrar / adoptar / derivar-de-0) · orquesta `/audit`→`/discover`→`/synthesize`→`/reality-check` · rama **migrar** viva | `docs/vision/` reconciliado (vía los comandos que orquesta) |
| `/reality-check` | `[scope]` | **el view liviano que wrapea `tablero.sh`:** el board de capacidades lo GENERA el harness (`tablero.sh`→`TABLERO.md`); el comando agrega el JUICIO (conformance E2E semántico + radar Zona B + as-is de un slice + la 6R) · WRITES NOTHING a mano · **subordina `/audit`** | el JUICIO en pantalla (el board vive en `docs/vision/TABLERO.md`, generado) |
| `/distill` | vacío | destila una conversación → **decisiones + deuda** (lo underivable) | shards (`Decisiones` · `Abiertas·deuda` · glosario) |
| `/prime` | `[outcome\|pieza]` | **automático** al enfocar: carga contexto (outcome + piezas + vecinas) · **lee/regenera el `TABLERO.md`** (el board generado por `tablero.sh` · el ✅ = su acceptance test verde · no un marcador almacenado) | contexto + estado de las capacidades |
| `/shape` | `<slice>` | la **sesión profunda** del slice: explora código/deps/ADRs → saca los **forks NO-DERIVABLES** · vos decidís → shaped-para-apostar · **crea el issue JIT** + los ADRs | issue (nace listo) + ADRs |
| `/plan` | (la sesión de `/shape`) | **cristaliza** la profundización en el plan.md autocontenido (misma sesión · vos gatillás la transición) | `plans/<x>.md` |
| `/implement` | `<plan>` | **único ejecutor:** task a task + valida + feedback | código + cierra issue |
| `/validate` | — | lint + tipos + tests + E2E | ✓ / ✗ |
| `/commit` → `/push` | — | commit atómico → push + PR · la **Fase 6** sugiere `/reality-check` de los outcomes que la racha dejó sin trabajo abierto (cierre de caja · ON-READ) | git log (memoria) |
| `/review` | `<PR \| diff>` | revisión de código | reporte |

> **`/breakdown` RETIRADO.** Su corte ya lo hace `/reality-check` (la Zona A = las capacidades, con criterio); su creación de issues se mueve a `/shape` (JIT · uno a la vez · WIP=1). No hay descomposición masiva por adelantado. Su conocimiento (SPIDR/INVEST/vertical-slice) vive ahora en el playbook de `/reality-check` (cómo trocear el gap) y `/shape`.

> **`/roadmap` RETIRADO.** El orden ("¿qué sigue?") ya no lo propone un comando on-demand — lo **emite el tablero**: `docs/vision/TABLERO.md`, que **GENERA `tablero.sh`** (las capacidades de todos los outcomes, ordenadas enabler-first · regenerado on-demand) **con el estado y la señal — el ✅ = su acceptance test verde** (`/prime` lo lee/regenera, `/reality-check` lo wrapea). El VALOR (qué rama atacar) lo cura el dueño con el tag `prioridad: now|next|later` del outcome (la fuente curada · derive-on-read: vive en el outcome, no en el board generado).

> **`/discover` cristaliza la visión** y la pasa a **`/synthesize`**, que la proyecta al **to-be** (los shards · arc42 · ciego al código). Ambos **preguntan antes de escribir** y **proponen antes de cerrar** (gate).
>
> **El as-is —símbolos Y prosa— no se almacena: se deriva on-read del código** (grep dirigido por el to-be · `/reality-check` Fase 2 lo computa transitorio para cortar los slices; `/audit` para radiografiar). **`/distill`** escribe lo *underivable* —decisiones + deuda (con `consumidor:`)— tras cada `/implement`; no ancla ningún `código:` (se mató). El **to-be** (`## Visión`) es de `/synthesize`. *(Dos escribas de prosa —y SOLO dos—, territorios disjuntos del shard: `## Visión` / `## Decisiones`+`## Abiertas·deuda`; el `## Estado` NO se escribe — lo COMPUTA `/reality-check` on-demand, nunca se materializa.)*

> **Skills ≠ comandos:** los comandos son el *proceso*; las **skills** (`deep-research`, `agent-browser`) son *capacidades* on-demand que el agente invoca cuando la tarea las pide. Viven en `skills/`.

**El encadenamiento** (el **mapa de fases** de §5, en detalle · cada salida alimenta la siguiente):

```
/discover (porcelain) → visión (áreas + outcomes) ──→ /synthesize → docs/vision/areas/ + piezas/ (el to-be)
   ──→ /reality-check COMPUTA on-demand → as-is + la Zona A (= los SLICES · con criterio · WRITES NOTHING)
   ──→ tablero.sh GENERA el TABLERO (docs/vision/TABLERO.md: las capacidades ordenadas enabler-first · el ✅ = su acceptance test verde · regenerado on-demand · /reality-check lo wrapea) · enfocás un OUTCOME (/prime lee/regenera el board)
   ──→ pull UN slice ──→ /shape (sesión profunda · forks no-derivables · crea el issue JIT) ──→ /plan (cristaliza el plan.md) ──→ ⟮/clear⟯ ──→ /implement → código + cierra el issue ──→ /distill (feedback · el as-is)
   ──→ /validate ──→ /commit → /push → git log ──→ (el resultado tira del próximo slice)
```

> **Evolución del sistema = el feedback loop** (ver §2.3): lo que aprendés al construir vuelve al cerebro vía `/distill`. Y una conversación libre (debug, investigación) también: **conversación → `/distill`**.

---

## §8 · Flujos de uso

**A · Arrancar un proyecto** (nuevo o existente)
```
1. Traés el framework al proyecto (copiás su .claude/).
2. ¿Proyecto NUEVO o con CÓDIGO?
     ├─ nuevo (idea vaga)    → /discover te ayuda a desarrollarla
     ├─ nuevo (lista feats)  → /discover clarifica con AskUserQuestion
     └─ con código           → /audit (radiografía) → /discover (visión + gap)
   (/discover siempre pregunta antes de escribir)
3. /synthesize proyecta la visión → docs/vision/ (el to-be · arc42 · shards).
4. Brownfield: /reality-check COMPUTA vs el código (corre la conformance) → muestra el as-is + el estado de cada generador (el conformance · Zona A/B · WRITES NOTHING).
   (greenfield: no hay código que medir · saltás directo al paso 5)
5. Enfocás un OUTCOME (la IA propone el orden on-demand si dudás · greenfield: el vertical slice fino primero — fundacional+más-valor).
6. /reality-check deriva sus capacidades (Zona A) → pull UN slice → /shape (sesión profunda · crea issue JIT) → /plan (plan.md) → ⟮/clear⟯ → /implement → /distill → ...
   (el primer slice es un vertical slice fino — fino end-to-end · threadea los claims CRÍTICOS)
```
> El **vertical slice fino / tracer bullet = la conjunción del `## Conformance E2E`** (el happy-path integrador mínimo · valor visible E2E) — el 1er slice de un greenfield es esa conjunción, NO la primera capacidad atómica (un **enabler** —que habilita a otra capacidad— entra DENTRO de él, no se shapea solo).
> **Vertical slice fino vs walking skeleton** (el término · `.agents/research/`): el término GENERAL per-outcome es **vertical slice fino / tracer bullet** (*Pragmatic Programmer*). **"Walking skeleton" (Cockburn · GOOS)** se RESERVA para cuando el outcome **estrena arquitectura/cableado nuevo** (per-sistema · énfasis en el pipeline E2E). Escalá con el **riesgo de integración**: sobre piezas YA cableadas un esqueleto es ceremonia (YAGNI); de-riskeás cruzando fino. Caveat (Gojko): a veces lo que de-riskeás es la **UX/idea**, no la integración — el slice fino vale igual.

**B · Agregar una feature** (proyecto en marcha)
```
Idea → hablás con el agente:
   ├─ cierra un outcome de la visión  → enfocás el outcome → reality-check deriva sus capacidades → pull uno → /shape → /plan → /clear → /implement → /distill
   └─ profundizar / cambiar una pieza → /prime <pieza> → conversás → /distill (persiste el as-is nuevo)
```
El camino de ejecución es **siempre el mismo** (`/shape` → `/plan` → `/implement`); no hay atajo por tamaño.

**C · Manejar piezas** (su diseño y su realización)
- Las piezas viven en los **shards** (`docs/vision/piezas/`) y emergen de un generador (registradas en su `atraviesa:` · la fuente del grafo); su **estado** (¿diseñada? ¿construida?) se **deriva on-read del código** (¿existen los símbolos del to-be?), no se escribe a mano. No hay tracker aparte.
- **Crear / cambiar el diseño** de una pieza → **`/synthesize`** (el to-be). **Guardar las decisiones + la deuda** de construir → **`/distill`**. **Computar el estado** (qué hay vs qué falta · as-is + capacidades) → **`/reality-check`** (corre la conformance · no almacena nada).

**D · Cuando la visión cambia** (vision evolution)
- La visión es **viva**. Cambia el rumbo → re-corrés `/discover` (mini) → **`/synthesize`** re-proyecta el `TO-BE` del shard afectado (edita **in place** + marca decisiones viejas *superseded*). **Cambiar de idea no es un desastre — es otro `/synthesize`.**

**E · Cuando cambian docs o configs** (doc/config evolution)
- Updates triviales (typos · sync framework · `TABLERO.md` —regenerado por `tablero.sh`— · un shard standalone · `.gitignore`/`.editorconfig`/etc.) van **commit directo a main · sin PR**.
- **Operativa:** editor → staged solo doc/config → `/commit` (Paso 2 detecta y propone flujo directo) → `git push origin main`.
- **Razón:** no afectan el producto · pasar por PR es ceremonia que introduce drift main vs branch (lo que rompió `/plan` Fase 0 en el deploy del v2.10 cuando el sync del framework se hizo vía PR en lugar de directo).
- **Prerequisito del environment:** la doctrina opera cuando `.claude/settings.local.json` incluye `Bash(git push origin main)` en `permissions.allow`. Sin ese permiso, el classifier de Claude Code bloquea el push directo a main (protección general). El setup lo hace `/discover` al adoptar el framework (paso "Higiene del repo · Permisos del environment").
- **Excepciones legítimas (override consciente → branch + PR):** ADR/RFC importante con review humano del contenido · doc que documenta cambio de código (va CON ese código, regla F del feedback loop) · sync de framework experimental que querés revisar antes de adoptar.
- Detalle operativo: `/commit` (detección · Paso 2 "Caso especial doc/config") · `/push` (excepción a Fase 0) · `workflow §2` (doctrina original de "trivial doc puede ir directo").

**F · Retomar, probar, ajustar lo ya implementado** (el LOOP · complementa el pipeline de creación A-B)
- El pipeline (A-B) **crea**; el loop **ajusta**. Volvés a un slice construido para **probarlo y afinarlo** — incluso desde una sesión limpia. **El contexto del slice vive en el CÓDIGO** (+ los ADRs + el plan + el veredicto guardado en el issue), NO en la sesión → el `/clear` no lo pierde · el agente lo **re-hidrata solo**. El dueño entra por **UNA** puerta: hablar.
```
1. (sesión limpia)  el dueño DESCRIBE qué probar/ajustar   → el agente RE-HIDRATA del código (NO le pide el comando)
2. el dueño PRUEBA + da feedback en sus palabras           (un slice con superficie NO se cerró sin este OK · /implement Fase 4)
   > Al explicarle al dueño (en el loop, o en cualquier charla de diseño): **idea-en-su-dominio + un ejemplo concreto ANTES de la jerga** · definí cada término propio antes de usarlo (la regla de `discover §diseño-técnico-educado` · la murkiness aparece en la exploración abierta).
3. el agente CLASIFICA el feedback y enruta — la ESCALERA (3 niveles):
     bug / no cumple el plan      → corregí (implement · el plan vale)
     se ve/siente mal, idea OK    → /shape → /plan → /implement
     la forma / el modelo mal     → /synthesize (CIERRA: propaga al shard + sella) → /clear → shape → plan → implement
4. volvés a 2 (PROBAR) — el loop se cierra con el OJO del dueño, no con el test verde
```
- **Reglas del loop:** el agente clasifica el nivel (el dueño **NO** elige el comando · la escalera clasifica PROFUNDIDAD). Antes de escalar (la profundidad bug/forma/modelo), un triage de **PERTENENCIA**: lo **DIFERIDO** (un ADR/`abiertas.md` previo) / de **OTRO outcome** (`consumidor:`) / **DERIVABLE** NO se sube al dueño — se nota y sigue · solo lo de-ESTE-slice-no-decidido escala. (Sin esto el agente sube forks ya-diferidos · confunde.) Luego: si un `/shape` descubre que toca el modelo → **escala solo a `/synthesize`** (no sigue shapeando) · el **veredicto de cada vuelta se guarda en el issue** (no se re-aprende ni se re-pregunta lo ya probado) · **`/synthesize` CIERRA su propagación al shard —el `TO-BE`, no solo `decisiones.md`— ANTES de bajar a shape, con `/clear` entre medio (shape re-ancla fresco · no se fusionan)** · `/reality-check` **casi nunca** (solo si el re-diseño afecta tantas capacidades que perdés de vista cuáles). *(El caso real: un slice dio 3+ vueltas porque el framework era pipeline donde la realidad era loop · esto las vuelve 1 ciclo + ajustes con el nivel correcto · sin perder lo aprendido entre sesiones.)*

**De punta a punta — agendar (un generador):**
```
/discover  → la visión       /synthesize → areas/agenda/agendar.md (journey + conformance E2E · el outcome)
                                          ↳ emergen piezas/scheduling/calendario.md + piezas/canal/notificacion.md (agendar.atraviesa: [calendario, notificacion])
/reality-check → ¿corren las capacidades de "agendar"? COMPUTA: corre la conformance + deriva el as-is on-read del código ("PG existe, sync no") → los claims ROJOS = las capacidades pendientes (Zona A · nada se almacena)
enfocás "agendar" (área Agenda) → pull el 1er slice (pieza:calendario · acceptance = el conformance E2E)
/shape → /plan → ⟮/clear⟯ → /implement → código + corre el conformance E2E + cierra el issue → /distill (decisiones + deuda)
```
**Dónde vive cada cosa:** `docs/vision/` = el **to-be** (marco · glosario · `areas/<area>/<outcome>.md` · `piezas/` · decisiones) · el **as-is** = el código (derivado on-read · nunca almacenado) · el **estado** (su gap → la Zona A/B de cada outcome) = un **view COMPUTADO** (corré la conformance · no es una sección del shard) · el **orden** = el tablero (`docs/vision/TABLERO.md` · GENERADO por `tablero.sh` · regenerado on-demand · `/reality-check` lo wrapea) · Issues (JIT) = el **trabajo** · `git log` = la **memoria**.

---

## §9 · Los documentos del sistema

**Lo que trae el framework** (universal · se copia al proyecto):

| Documento | Contiene | Se carga |
|---|---|---|
| `FRAMEWORK.md` | este manual (el cómo) | referencia |
| `FOUNDATIONS.md` | el porqué (teoría: C4 · DDD · el modelo · escala) | una vez |
| `code-patterns.md` | cómo se escribe código (5 principios · micro-escritura · testing) | on-demand |
| `design-patterns.md` | cómo se diseña la UI (la 4ª vara · tokens · jerarquía · estados · empty-states) | on-demand |
| `workflow.md` | cómo se trabaja (brownfield · git · CI · paralelo) | on-demand |
| `CLAUDE-template.md` | esqueleto del `CLAUDE.md` | lo usa `/discover` |
| `commands/` | los 14 comandos (+ `/meta`, el meta-prime · `/breakdown` y `/roadmap` retirados) | — |
| `skills/` | capacidades on-demand (`deep-research` · `agent-browser`) | on-demand |
| `scripts/` (de-proyecto) | el harness determinista (inyección `!`…``): `assemble.sh` (los ADRs gobernantes + el scope diferido) · `lint-graph.sh` (coherencia del grafo + parseabilidad de los ADRs + las señales `kite-suspect`/`model-drift` · `/synthesize`/`/reality-check`/`/adopt` lo invocan) · `migrate-format.sh` (el sweep mecánico de la migración de modelo · `/adopt` rama migrar) | lo corren los comandos · **se copian al proyecto** |
| `scripts/` (meta-tools) | `smoke.sh` (¿corre?) · `lint-consistency.sh` (¿bien cableado/referenciado?) · `meta-map.sh` (qué-hay) — verifican una **instancia desde la fuente** · **NO se instalan por proyecto** | los corre el mantenedor del framework |
| `scripts/hooks/` | los hooks: `verify-before-write`/`verify-after-write` · `gate-on-stop` (tests verdes) · `guard-conformance` (el conformance E2E inmutable) · `board-in-progress` · `protect-vision` (la visión normativa inmutable EN migración · **CANDIDATO** opt-in · NO registrado por default) | — (los invoca el harness · Pre/PostToolUse · Stop) |
| `templates/` | andamiaje a copiar al instalar: `settings.hooks.json` (registra los hooks) · `hooks.env.example` (los comandos del stack + `conformance_re`) | al hacer el setup |
| `research/` | análisis + la **traza del rediseño** (`2026-06-07-rediseño-flujo-contexto.md` · las 4 fases · el porqué · los commits) | referencia · mantenimiento |

**Lo que se genera** (por proyecto · **quién lo escribe**):

| Documento | Contiene | Lo escribe |
|---|---|---|
| `CLAUDE.md` | reglas + comandos + **config** (stack) + puntero a los generadores + las piezas | `/discover` |
| `docs/vision/` | el **to-be**: `marco` · `glosario` · `decisiones` · `abiertas` | **`/synthesize`** |
| `docs/vision/areas/<area>/<outcome>.md` | un **outcome** (= el "generador" · la fuente · `atraviesa`/`id` + journey/contrato/dato + el **conformance E2E**) · cada área un `_index.md` (navegación · lista de outcomes) · *(el `## Estado`/Zona A NO es una sección almacenada — se COMPUTA on-demand)* | **`/synthesize`** |
| `docs/vision/piezas/<pieza>.md` | un **shard** spec-anchored (front-matter/grafo + `tipo: modelo\|motor(core)\|ui` /`subdominio`/`source` + `TO-BE — la intención` [Paradigma+porqué plegado · Invariantes · Anatomía=**roles+flujo**, NO tipos] + deuda + `Decisiones locales` · la estructura/tipos viven en el código · el as-is se deriva on-read, no se almacena) | **`/synthesize`** (to-be) · **`/distill`** (decisiones+deuda) — **los DOS únicos escribas** · *(`/reality-check` NO escribe: computa el as-is/el estado on-demand)* |
| **el estado computado** (vista del outcome · = el TABLERO) — el conformance semántico | el **conformance** + el **radar Zona B** (qué falta cross-pieza · el JUICIO) — **COMPUTADO on-demand, no almacenado ni editable** (ya NO una sección `## Estado`) | **`/reality-check` (lo COMPUTA · no lo escribe) · `tablero.sh` (lo genera)** |
| `docs/vision/TABLERO.md` (▶ MAPA + work boards · el orden "¿qué sigue?") | **el tablero** — las capacidades de todos los outcomes, ordenadas enabler-first (el VALOR/qué rama lo curás con `prioridad:` · sin `Now`/`Next`/`Later`) — **GENERADO por `tablero.sh` (proyección wholesale · regenerado on-demand · el ✅ = su acceptance test verde) · NO editar a mano** | **`tablero.sh`** (lo GENERA) · **`/reality-check`** (lo wrapea) · **`/prime`** (lo lee) |
| `.claude/audit.md` | la radiografía del código — derivado | `/audit` |
| `.claude/archive/` | lo viejo / histórico | — |

**Dónde van las decisiones** (distribuidas — **nunca un monolito**):
- **De una pieza → se PLIEGA** como cláusula `"X porque Z, NO Y"` en el `Paradigma` de su shard (afirmativo-actual · **sin status** · al cambiar se REESCRIBE, git guarda la historia) · el residuo underivable (trade-off descartado · caso-borde) → la zona `## Decisiones locales`. **Transversal (cruza ≥2 piezas) → `docs/vision/decisiones.md`** como **ADR con `status`** (Proposed→Accepted→Superseded) **+ `puerta`** (one/two-way · el status sobrevive SOLO acá) · es un **log** que alimentan quien decide: `/synthesize` (diseño) · `/distill` (ejecución) · `/shape`·`/implement` (al decidir). Qué cambió y cuándo → `git log` · deuda → la zona `Abiertas·deuda` del shard (o `abiertas.md` si es cross-cutting).

**Cómo viven los shards** (lo que evita que se pudran):
- **Mapa, no espejo.** El `TO-BE` captura lo **estable** (propósito, fronteras, reglas); el **as-is** se **deriva on-read** del código (cuando un comando lo necesita lo grepea, dirigido por el to-be · no se almacena en ningún campo), nunca prosa que lo copie. El código es la verdad ejecutable; el shard apunta a él.
- **El to-be casi nunca cambia; el as-is sí** (con cada `/implement` el código cambia; el as-is se re-deriva on-read cuando `/reality-check` lo necesita). Litmus del to-be (el **Test de Refactor**): *"¿esta oración sobrevive a un refactor interno que NO cambia el comportamiento? **Sí → intención** (Capa 1-2 · `/synthesize` la escribe en el `TO-BE` como contrato/invariante). **No → estructura** (Capa 3 · vive en el código, se deriva on-read · o una decisión/deuda → `/distill`)."*
- La **plantilla del shard** (front-matter + las 3 zonas: `TO-BE` · `Abiertas·deuda` · `Decisiones`) vive en `commands/synthesize.md` + `commands/distill.md` — sus dueños.

Regla: cada hecho vive en **un** solo hogar; los demás apuntan. Nada de duplicar.

---

## §10 · Universalidad: escala por profundidad

El mismo patrón sirve para todo — solo cambia *cuántos niveles* desplegás.

| Proyecto | Profundidad | Docs |
|---|---|---|
| Landing / web simple | visión → 3-4 issues | solo `CLAUDE.md` (el orden se ve en `gh issue list`) |
| App media | + piezas | + `docs/vision/piezas/` (+ `areas/` cuando un dominio tiene varios outcomes) |
| Producto de IA complejo | + grafo de deps + áreas/outcomes | + `docs/vision/` completo (marco · `areas/` · `piezas/` · decisiones) + `TABLERO.md` (el tablero generado por `tablero.sh`: ▶ MAPA "¿qué sigue?" + work boards) |

**Mismo molde, más profundidad.** Escala porque el campo de visión se preserva en cada nivel — *la arquitectura es el prompt*: el mapa le da a la IA la rebanada justa (context-sharding), nunca el todo.

---

## §11 · Anti-sobreingeniería (frenos)

La IA tiende a complicar. El sistema lo frena en capas:

1. **Constitucional** — *"simple y suficiente"* vive en `CLAUDE.md`, leída siempre.
2. **De proceso** — `/discover` y `/distill` **proponen antes de escribir** (gate); `/plan` exige **encajar en patrones existentes**, no inventar.
3. **Estructural** — los niveles (C4) hacen que la profundidad **se adapte**: no se despliegan niveles que el proyecto no necesita.
4. **De descomposición** — no inventes una **pieza** sin **lenguaje o regla propia** (lente L·M·D); el trabajo se mantiene **plano** (issues, no jerarquías).
5. **Lente calibrada, no infraestructura** — el modelo es **vocabulario que guía el juicio**. La única excepción es el **front-matter del shard** (`deps_out` · el grafo): un esquema **mínimo y calibrado** —solo lo que un comando computa (`/prime` las vecinas, `/reality-check` el topológico)—; todo lo demás es prosa. *(`status`, `deps_in` y `código:` se quitaron — se derivan; un esquema que un comando no consume se pudre · el as-is se deriva on-read del código, no se almacena.)*
6. **Inferencia sobre input** — cada acción del framework **infiere su contexto** (worktree existente · branch que matchea el plan · multi-terminal detectado · cambio chico vs grande/sensible). El humano solo decide cuando la señal es **ambigua** o quiere override explícito. Pedir flags por defecto = ceremonia inútil; pedir confirmación cuando la heurística no alcanza = respeto al juicio humano. **Y la señal ambigua incluye las decisiones de diseño:** una **decisión fundamental** (arquitectónica/de-producto · alto impacto: dónde vive algo · el modelo de datos · el alcance) que el comando **asumió** —no la derivó de la visión— **es** ambigua → se **sube al dueño** (las fundamentales son suyas · *seguro ≠ correcto* — el sesgo de "alta confianza incorrecta"). Las **derivadas, triviales, o ya aprobadas, no**. *(Aplicado en `/discover` (el corte) · `/shape` (los forks · Fase 3) · `/implement` Fase 2 · `/push` modos `--auto`/`--bg`/`--no-auto`.)*

   > **Test del gate redundante** (aplicación específica post-`ExitPlanMode`): después de aprobar un plan, NO pidas confirmación de pasos que el plan describía literalmente. Plan aprobado = contrato; pedir aprobar lo aprobado = ruido + pausa silenciosa que causa ambigüedad de estado. Operativa en `/plan` Fase 4 (no inventes gates al escribir el plan) · `/implement` Fase 3 (ejecutá end-to-end) · `/implement` Fase 6 (reporte ejecutivo · no narrativa) · `/commit` Paso 1 (mostrar ≠ esperar).

7. **Ejemplos universales** — el framework ilustra con patrones que **todo producto tiene** (form · lista · capas · enum · empty-state), **nunca** con conceptos de **un dominio** (confunden a otros proyectos · y contaminan al dogfoodear sobre un producto concreto). Lo específico del producto vive en el `CLAUDE.md` + los shards del proyecto, **no** en los comandos ni la doctrina universal.

---

> **Litmus del framework mismo:** si este sistema empieza a crecer en archivos, reglas o ceremonia, está roto. **Afilar = quitar. Siempre.**

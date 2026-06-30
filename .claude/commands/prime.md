---
description: Carga el contexto justo — estado general del proyecto, o zoom a un outcome/generador (el valor · sus capacidades) o una pieza (la capacidad)
argument-hint: [outcome|pieza] (vacío = estado general)
allowed-tools: Bash(.claude/scripts/assemble.sh *), Bash(.claude/scripts/tablero.sh *)
---

# /prime — cargar contexto

**Input:** $ARGUMENTS

**Gobernanza (solo si zoom a un gen/pieza · computado · en modo ESTADO da `AVISO`, ignoralo):** !`.claude/scripts/assemble.sh "$ARGUMENTS"`

Cargás el **contexto justo** para arrancar o enfocar. Progressive disclosure: el scope que necesitás, no todo. Es la **vista derivada** del estado (shards + issues + git log) — la armás leyendo, no la mantenés en ningún doc. **Sirve a DOS consumidores:** la **IA** (cargar para construir) y el **dueño** (entender/navegar sin dispersión — la info vive **modular** en los shards/decisiones; la **vista la ensambla on-demand**, no se duplica · *source-vs-derived* · cura la "dispersión" que es de navegación, no de almacenamiento).

> **Línea roja:** solo **leés y orientás** (+ podés CORRER el view computado de `/reality-check` o leer los resultados de CI para derivar el estado). No modificás el cerebro, no ejecutás cambios. El *por dónde voy* lo **COMPUTÁS**: el estado (✅/🔨/⬜) NO vive almacenado en ningún tablero — se deriva on-demand (corré el view computado de `/reality-check`, o cruzá los resultados de CI mapeados a las capacidades `[<outcome>:Cn]` + el verlo-vos log · Etapa 3). La memoria es el `git log`.

## Proceso

### Fase 0 · Detectar modo
`$ARGUMENTS` con una pieza → **ZOOM** · vacío → **ESTADO**.

### Modo ESTADO (arrancar sesión)

> **`/prime` ESTADO** = "estoy arrancando sesión · dame contexto + el *por dónde voy*". **COMPUTÁ el estado** (corré el view computado de `/reality-check` · o cruzá los resultados de CI mapeados a las capacidades `[<outcome>:Cn]` + el verlo-vos log) + `gh issue list` (qué está en vuelo) + `git log` + `.agents/plans/`, **derivás el estado del trabajo** (cada slice en su etapa · agrupado por outcome) y decís el próximo paso. Es **el árbitro** del estado: el board (GitHub Project) es la **vista visual derivada** de la misma fuente (conformance+issues+git); `/prime` computa la etapa de las señales, así que **si el board va atrás, gana `/prime`** (el `#48` quedó "In progress" en el board con el issue cerrado — `/prime` no puede caer en eso porque deriva, no se mantiene). **No genera ningún doc** — la vista es efímera; la fuente es el conformance + los issues + git. La **higiene defensiva** (worktrees · issues stale · triage) vive acá.

**Higiene defensiva (al cargar contexto · `/push` normalmente limpia, esto cubre crashes):**
- `git fetch origin --prune` (silencioso · sincroniza refs).
- `git branch --merged main` → si hay branches feature mergeadas vivas localmente (zombis de sesiones que crashearon, `/push` abortado), reportá: *"Hay N branches mergeadas vivas: <lista>. ¿Borrar con `git branch -d <branch>`?"*
- `git worktree list` → si hay worktrees apuntando a branches mergeadas, reportá para limpieza con `git worktree remove <path>`.
- **`.gitignore` chequeo** → `grep -q '^\.agents' .gitignore` · si NO → reportá: *"Tu `.gitignore` no excluye `.agents/` (convención del framework · ver `CLAUDE-template.md`). Esto genera noise en `git status` y riesgo de commitear scratch del agente. Sugerencia: agregá la línea `.agents/` al `.gitignore`."* → NO auto-edita; el owner decide.
- **Worktrees zombie** → `git worktree list` cruzar con `git branch --merged main` · si worktree apunta a branch ya mergeada y `/push` Fase 5 no limpió → reportá: *"Worktree zombie: `<path>` apunta a `feature/<X>` ya mergeada. Sugerencia: `git worktree remove <path>`."*
- **Issues stale detection** → `gh issue list --state open --search "updated:<$(date -v-30d +%Y-%m-%d)"` · si hay N issues open sin movimiento (commits/PRs/comments) >30 días:
  - Reportá: *"Hay N issues stale (>30 días sin movimiento): #X · #Y · ... ¿cerrar como won't-fix · re-priorizar · o dejar como backlog?"* → NO auto-cierra · owner decide.
- **Triage detection** → `gh issue list --state open` filtrá issues sin label `pieza:*` y sin label `estado:*`:
  - Si hay N: reportá *"Hay N issues sin triage (sin `pieza:` o `estado:`): #X · #Y · ... triage primero con `gh issue edit <N> --add-label \"pieza:Y,estado:ready\"`."* → NO auto-edita · owner decide.

Esto es defensivo · `/push` cierra el ciclo en condiciones normales. Solo aparece si algo se rompió.

**El *por dónde voy*** → lo da **`docs/vision/TABLERO.md`** (el board GENERADO por `tablero.sh` · MAPA + work boards · Etapa 4 · regenerado on-demand): leelo/regeneralo (`.claude/scripts/tablero.sh`) → las **capacidades rojas** del outcome que elijas = sus pendientes; el **próximo slice sin hacer** = el que agarrás (→ `/shape`). Para el JUICIO encima (el radar Zona B · el as-is fino), corré `/reality-check`. El board se **regenera entero de la fuente** (siempre fresco por construcción · no hay copia materializada que re-pintar ni señal `⚠ RE-CORTÁ` que pasar); si no hay visión aún → `/discover`. Como ancla: **qué piezas están construidas** — derivado del estado computado del outcome que la atraviesa (el conformance corrido) o de un grep rápido del código guiado por el `subdominio`/nombre de la pieza (no hay un `codigo:` almacenado · se mató · Etapa 1).

> **Sin staleness del tablero (el board se GENERA · Etapa 4):** el estado de las capacidades NO vive en un `INDEX.md` materializado a mano (el viejo, reemplazado) — el board vive en **`docs/vision/TABLERO.md`**, que **GENERA `tablero.sh`** (proyección wholesale · regenerado on-demand · NO editar a mano · `/reality-check` lo wrapea). `/prime` ya **no LEE un INDEX almacenado**: lee/regenera el `TABLERO.md` (corré `.claude/scripts/tablero.sh` · o `tablero.sh <outcome>` para el work board de uno). Por construcción **no puede quedar stale**: se regenera entero de la fuente (los outcomes + la conformance + el código), no es una copia editada a mano que se desincronice. Murieron el `freshness.sh` y los sellos (`CONFORMANCE-VIEJO`/`TO-BE-NUEVO`/`tobe_en:`/`verificado_en:`) — un board regenerado wholesale no tiene edad que gatear. **Si querés el estado al día, regenerás el board; no hay nada que parchear a mano.**

> **Documentación pendiente (el backstop · que nada se olvide):** cruzá `decisiones.md` con la última síntesis de cada `TO-BE` — si hay un **ADR `Accepted` posterior** a la edición del `TO-BE` de su pieza (`git log` del shard) que el `TO-BE` **no refleja**, avisá: *"hay una decisión sin cristalizar en `<pieza>` · vale `/synthesize <pieza>`"*. Así, aunque la sesión que decidió no lo cristalizó, **`/prime` lo caza al arrancar** — se deriva del estado (el log vs el shard), no de la memoria de la sesión. Es la 3ª capa de retroalimentación (`FOUNDATIONS §7`).

**El estado del trabajo (derivado · el board lo muestra · `/prime` arbitra)** → la etapa de cada issue se **computa** de señales que ya existen:
- **por empezar** — issue abierto, sin plan ni branch · **planeado** — hay plan en `.agents/plans/` para ese `#N` · **en progreso** — hay branch/commits que lo referencian (`git log --all --grep "#N"`) · **hecho** — issue cerrado.
- **Agrupá por OUTCOME (label `outcome:<slug>`):** por cada outcome con issues abiertos → sus **slices** (un issue por slice · tocan piezas) con su etapa derivada, cuáles **faltan plan**, y el **DAG** de deps (`depende de #N`). Los issues sueltos (sin `outcome:`) van en un grupo aparte. *(El **WIP real es la cola de review**: los diffs/PRs sin revisar —~2-3 máx—, no los issues abiertos · con vos+agentes el cuello de botella es tu review, no la implementación.)*
- **Outcome realizado:** si **todos** los slices de un outcome (sus issues `outcome:<slug>`) están cerrados → reportá *"el outcome `<slug>` quedó realizado E2E · corré el view computado de `/reality-check <outcome>` para confirmar su conformance verde"*. *(Derivado de los issues · ya no hay epic-issue que cerrar — WIP=1, un issue por slice.)*

**Output — campos fijos:**
- **Proyecto:** qué es (1 línea).
- **Stack:** tech principal.
- **Piezas:** las de `piezas/` + su **estado derivado** (construida vs sin construir · derivado del estado computado del outcome que la atraviesa —el conformance corrido—, o de un grep rápido del código guiado por el `subdominio`/nombre de la pieza · no hay un `codigo:` almacenado · se mató · Etapa 1) · + la **Infraestructura** (plumbing transversal). *(Opcional · el frente de valor: los **outcomes** con su conformance E2E.)*
- **Patrones clave:** del `code-patterns`.
- **Estado:** dónde está (derivado del `git log`) + branch.
- **Trabajo abierto (por frente):** cada **outcome** con trabajo → sus slices (issues `outcome:<slug>`) con su **etapa derivada** (por empezar · en progreso · hecho) · los que **faltan plan** · el **DAG** (`depende de #N`) · los **outcomes realizados** (todos sus slices cerrados) · **⚠️ los blockers arriba** (el issue que bloquea a otros · NO lo escondas en el detalle — information scent). Issues sueltos en su grupo · el `type:` distingue **feature** (del tablero) de **bug** (hallazgo directo). *(Es lo que muestra el tablero (`TABLERO.md`), pero derivado · si la vista va atrás —moviste `In Progress` a mano—, `/prime` tiene la verdad.)*
- **Diffs sin revisar (el WIP real):** los PRs/branches abiertos esperando tu review · **si son >3, frená de empezar nuevos** — el cuello de botella es revisar, no implementar.
- **Qué sigue:** la hoja `ready` sin blockers de mayor prioridad/riesgo (lo en vuelo · *topological sort* sobre `depende de #N`) · y la **próxima capacidad roja sin issue** (del estado computado) = el próximo a empezar.

### Modo ZOOM (`/prime <outcome|pieza>`)
Detectá la **unidad** y cargá con precisión (no el producto entero · siempre a **1 nivel** · context-engineering):
- **`/prime <outcome>`** → el VALOR: `docs/vision/areas/<area>/<outcome>.md` — su journey/contrato + **`## Capacidades testables`** (los claims verde/rojo · los rojos = sus capacidades pendientes) + **`conformance E2E`** (el criterio = la conjunción de los claims críticos) + **`atraviesa:`** → cargá las **piezas que cruza** (a 1 nivel) + **el estado COMPUTADO** (corré el view computado de `/reality-check`, o cruzá los resultados de CI con las capacidades `[<outcome>:Cn]` + el verlo-vos log → las **capacidades rojas = los pendientes accionables** que `/shape` consume + la deuda de las piezas que cruza · el estado NO se lee de una sección almacenada · Etapa 3) **+ los ADRs que lo gobiernan** (el bloque `GOBIERNA:` ↑ · leé SOLO esos · si `0 ADR`/`AVISO` → omitilos o leé `decisiones.md`) **+ el scope diferido que consume** (el bloque `DIFERIDO:` ↑ · lo que se difirió para este outcome · resurge acá, no se perdió). *"¿qué hace este job E2E, qué piezas toca, qué capacidades le faltan, qué decisiones lo rigen, y qué difirió para después?"*
- **`/prime <pieza>`** → la CAPACIDAD: `docs/vision/piezas/<pieza>.md` — el **`TO-BE`** (Propósito · Paradigma · Fronteras = el ideal, el criterio) **siempre**, + el **as-is**: **DERIVÁ el as-is on-read (no hay un `codigo:` almacenado · se mató · Etapa 1): grepeá el código guiado por el `subdominio`/nombre de la pieza (→ su directorio/archivos), los conceptos del `## TO-BE`/Anatomía (los nombres que aparecen en el código), y los contratos del `deps_out` — igual que `/reality-check` Fase 2 / `/audit` grepean. El símbolo es un puntero que derivás, no que mantenés.** (saltá al **código real** si vas a codear — ahí está el as-is). **Si es una pieza CORE técnica**, su **anatomía + FLUJO DE DATOS** (de dónde viene → qué lo transforma → dónde vive → a dónde sale · lo que el dueño necesita para *entender* el core). Después el **grafo**: los **vecinos a 1 nivel** (`deps` · **con el `patron:` de cada arista** —ej. un `anticorruption-layer` avisa *"esta frontera traduce, no asumas el modelo del otro lado"*—) y el código real **+ los ADRs que la gobiernan** (el bloque `GOBIERNA:` ↑).

Nunca cargues más allá de 1 nivel (el shard + sus vecinos, no todo).

**Output:** qué hace · fronteras · **qué NO romper** · el **flujo de datos** (si es core) · listo para alimentar `/shape`/`/plan`/`/implement` **y para que el dueño COMPRENDA** (la vista ensamblada —shard + ADRs + vecinas + flujo de datos— *navegable de una, no en 3 docs sueltos*).

## Si falta el mapa
¿No existe `docs/vision/` o el shard de la pieza? → no se mapeó. Sugerí **`/audit`** (si hay código) o **`/discover`** (si no) primero. No inventes el mapa.

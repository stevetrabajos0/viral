---
description: Cristaliza la sesión de /shape (en la misma sesión) → el plan.md autocontenido (header · forks resueltos · patrones · tasks · Check E2E) — la MECÁNICA
argument-hint: (sin args · toma la sesión de /shape en curso · o <#N> del issue ya shapeado)
allowed-tools: Bash(.claude/scripts/assemble.sh *), Bash(.claude/scripts/parallel-plan.sh *), Bash(gh issue view *)
---

# /plan — cristalizar la profundización en el plan.md

**Input:** $ARGUMENTS — normalmente **vacío** (toma la sesión de `/shape` en curso, en contexto). Si retomás un slice ya shapeado en otra sesión, pasá `<#N>` (el issue) y `/plan` re-hidrata desde el issue + los ADRs.

`/shape` ya hizo el **juicio** (profundizó el slice · resolvió los forks · creó el issue · escribió los ADRs). `/plan` hace la **mecánica**: toma esa profundización —**la sesión de shape, en contexto, sin `/clear` entre medio**— y la **cristaliza en un `plan.md` autocontenido** que `/implement` ejecuta con contexto fresco. No re-profundizás, no re-decidís los forks, no creás el issue (ya existe) — los **leés** y los **materializás en tasks**.

> **El plan es un ARCHIVO** (`.agents/plans/<N>.md`) que generás e informás — vive en el repo y cruza el `/clear` para que `/implement` lo lea fresco. Es un file del repo, no el «plan mode» del harness.

> **Línea roja:** solo **escribís el plan.md** (la mecánica). No re-abrís los forks (los resolvió `/shape` · si uno se reabre, volvés a `/shape`) · no creás el issue (ya está) · no escribís código (`/implement`). El plan debe ser **autocontenido** — `/implement` lo ejecuta sin ver esta conversación. Sub-agentes OK para *buscar snippets*, nunca para escribir.

## Proceso

### Fase 0 · CONTEXTO (de la sesión de shape · sin crear worktree)

`/plan` GENERA el plan · **NO crea worktree** (lo crea `/implement` al arrancar · planear ≠ implementar · evita worktrees huérfanos). Lo normal es que corras `/plan` **justo después de `/shape`, en la misma sesión** → tenés la profundización viva en contexto.

1. **Recuperá el slice shapeado:** de la sesión de shape (en contexto) tenés el **slice** · el **outcome** (`docs/vision/areas/<area>/<outcome>.md` · su `conformance E2E` · su `atraviesa:`) · las **piezas** · las **piezas-de-CONSTRUCCIÓN del slice** (las que el slice construye · `/shape` paso 1 · el scope de `assemble`) · el **issue `#N`** (recién creado) · los **forks resueltos** + sus **ADRs** · el **appetite** · el **slug**.
2. **Si retomás en frío** (`/plan <#N>` · sesión nueva sin shape en contexto): `gh issue view <#N>` (te da el slice · el **Construye** —las piezas-de-construcción que shape registró en el body— · los forks resueltos · el appetite · los labels `outcome:`/`pieza:`) **+ `.claude/scripts/assemble.sh <pieza-construye-1> <pieza-construye-2> ...`** (las **piezas-de-construcción** del body · NO el outcome — el plan re-deriva en frío con el MISMO scope del slice, sin re-expandir el `atraviesa:` del outcome ni heredar los hubs que el slice solo referencia) → los ADRs que escribió shape · el porqué. **+ leé `code-patterns.md`** (en la raíz · NO en `.claude/` · `/shape` no está en contexto para heredarlo — es el **árbitro del fondo** que tus tasks deben respetar; si el slice toca UI, también `design-patterns.md` + el `DESIGN.md`) → re-hidratás lo necesario para escribir el plan. *(En el caso normal —post-`/shape` en la misma sesión— ya está en contexto; el frío lo perdía. Si el body del issue NO trae el **Construye** —issue viejo, pre-cambio— derivá las piezas-de-construcción del cuerpo del slice/los ADRs antes de correr `assemble`.)* *(Si NO hay issue ni sesión de shape → falta profundizar: corré `/shape <slice>` primero. · Si el issue existe pero lleva **`estado:seed`** → lo sembró `/synthesize` pero **NO se shapeó** → **pará**: corré `/shape <#N>` primero — un seed no tiene Construye/Forks/Appetite para planear.)*
3. **Detección de plan en pausa:** buscá `.agents/plans/*-<slug>.md` en main · si existe → el slice **ya se planeó** → reutilizar (no regenerar) · saltá a Fase 3 OUTPUT.
4. Verificá que estás en main (`git branch --show-current` → main · working tree limpio para `.agents/plans/`).

> **Si shape no cerró el write-back (shape a medias).** Si hay sesión de shape en contexto PERO **sin issue ni write-back hecho** (profundizaste y afinaste los forks, pero no se materializaron) → **completá el write-back de shape como paso EXPLÍCITO, ANTES de las tasks**: materializá los forks resueltos **según su naturaleza** (realización local → el cuerpo del issue + el plan · contrato de-una-pieza → plegado en el `Paradigma`/`deps_out` · **cross-cutting → ADR en `decisiones.md`** `[Proposed]`) + creá el issue (con su linaje), confirmando los forks con el dueño. Recién entonces escribí las tasks, **alineadas con esas decisiones**. **NO improvises los forks mezclados con las tasks** — ahí es donde el diseño y las tasks driftan (el recorte silencioso). *(Distinto del frío ↑: en el frío NO hay sesión de shape; acá SÍ, solo que no la cerró.)*

El plan se generará en `.agents/plans/<N>-<slug>.md` (con el `#N` del issue de shape) directo en main (gitignored · efímero).

**Stacked PRs (deps secuenciales · ver `workflow.md §6`):** si el slice depende de trabajo en vuelo (lo anotó shape), `/implement` (no `/plan`) creará el worktree desde el branch correcto; llevalo al plan (Fuera de scope / deps).

### Fase 1 · SNIPPETS (los patrones concretos · lectura puntual)

La profundización (código · deps · ADRs) ya la hizo `/shape` y está en contexto. Acá solo **bajás a los snippets concretos** que el plan necesita citar: por cada patrón a imitar, abrí el archivo y traé las **3-8 líneas reales** (`// SOURCE: archivo:línea`) — el snippet en mano, para que `/implement` no tenga que ir a buscarlo. Si el slice toca UI, confirmá los componentes/tokens del `DESIGN.md` a reusar. *(Si shape no exploró lo suficiente para escribir tasks atómicas — falta una firma, un tipo, un contrato vecino — **volvé a `/shape`**: el plan no inventa lo que la profundización no cubrió.)*

*(Usá un agente `Explore` (read-only) si hay varios snippets dispersos · el lead sintetiza.)*

### Fase 2 · GENERATE (escribí el plan.md)

Escribí `.agents/plans/<N>-<kebab-slug>.md` (con el `#N` del issue · prefix = sort cronológico + linkeo visual con el issue). El plan contiene:
- **Header:** `Tipo: {…} · Issue: #N · Pieza(s): {…} · Outcome: {id} · Área: {…}`
- **Summary** — qué se construye (1 párrafo).
- **Fuera de scope** — qué NO entra (el límite del appetite · anti scope-creep). **Marcá el linaje del diferido:** si un ítem fuera-de-scope **tiene un consumidor identificable** (otro outcome lo va a necesitar), anotá `` → `consumidor: <outcome>` `` junto a él — es la **señal para `/distill`** (que post-implement lo coseche a `Abiertas·deuda`). El fuera-de-scope **sin consumidor** es puro límite (muere con el plan). **+ Si el faltante es un ENABLER de OTRA pieza** (un activo que ≥2 outcomes usan · ej. un campo nuevo en el modelo de otro outcome, que la bajada al código reveló ausente) → **NO** va a tu `Fuera de scope` como deuda tuya: registralo como **slice/deuda en el shard del outcome PRODUCTOR** (el dueño de esa pieza · *regla de compartición* · `dueño = upstream` · `FOUNDATIONS` "las entidades") con `` → `consumidor: <tu-outcome>` `` — así **nace en la Zona A del productor** (vivo, no huérfano), no perdido del lado del consumidor que lo sufre. **«Necesitarlo» rutea por `consumidor:`; no cambia el dueño** (ej. tu slice descubre que precisa un campo nuevo en un modelo que **pertenece a otro outcome** → el enabler nace como slice de ESE outcome, con `consumidor:` el tuyo).
- **Forks resueltos** — las decisiones no-derivables que tomó el dueño en `/shape`, **destacadas arriba** (no enterradas entre las tasks) · cada una con la opción elegida + **dónde quedó según su naturaleza** (realización local → **acá, en el plan** · contrato de-una-pieza → plegado en el `Paradigma`/`deps_out` · cross-cutting → ADR en `decisiones.md`). *(Las **leés** de la sesión de shape / los ADRs cross-cutting · no las re-decidís. Las de realización son **el spec del plan** —su hogar durable es el plan + el código—.)*
- **Principios chequeados** — un veredicto corto de los **5 principios** (+ lo que el `CLAUDE.md` del proyecto exija) sobre el diseño, con `OK` o la **deuda detectada**. Persiste el gate que con `/clear` se evaporaría, para que `/implement` (contexto fresco) lo vea.
- **Patrones a seguir** — por cada uno, un bloque de código con `// SOURCE: archivo:línea` + el **snippet real** (3-8 líneas del codebase · de Fase 1) a imitar.
- **Archivos a tocar** — tabla `Archivo | Acción (CREATE/UPDATE) | Por qué`.
- **Tasks** (en orden · atómicas) — cada una: Archivo · Acción · Hacer · **Mirror** (`archivo:línea`) · **Validar** (cómo).
- **Validation** (al terminar todo) — bloque bash con los comandos del proyecto: `<type-check>` · `<lint>` · `<test>` (del `CLAUDE.md`).
- **Check E2E — el conformance EJECUTABLE.** Cuando la capacidad es **OBJETIVA**, **escribí un test E2E** a nivel **comportamiento observable** (no selectores · que sobreviva refactors) que prueba el outcome, en el dir de conformance (`conformance_re` del `hooks.env`) — es la **done-condition que `/implement` hace pasar SIN tocarla** (el hook `guard-conformance` la blinda · editarla = reward-hacking). **Tagueá su `describe`/nombre con `[<outcome>:Cn]`** (la capacidad que sirve · el binding que `/reality-check` grepea para leer su verde/rojo · viene del `claim:Cn` que `/shape` ya fijó test-first). Cuando la capacidad es **SUBJETIVA** (marca `juicio: verlo-vos`) o automatizar NO es viable → fallback al **guion verlo-vos** (*corré la app · hacé X · observá Y*) · sin tag (el verdicto va al issue). **Si el slice es el primero del outcome (walking-skeleton), el Check E2E TOMA el `conformance E2E` del outcome** (heredado · no se re-inventa); para los demás, el comportamiento de su slice. **Si el check ejercita una operación DESTRUCTIVA** (delete · cancelación · sobrescritura), el plan especifica un **target descartable** (fixture · fila efímera sembrada y borrada al final) — **nunca el dato real del dogfood**; si solo existe el dato real, ese paso queda al dueño.
- **Acceptance criteria** (del slice + el issue) — checklist `- [ ]`.

> **Coherencia ADR↔tasks (el gate contra el recorte silencioso).** Antes de cerrar las tasks, recorré los ADRs que gobiernan el slice (los de `/shape` + los que `assemble` lista): **cada aserción de un ADR debe estar CUBIERTA por una task O marcada en `Fuera de scope`** (con el porqué). Si el appetite obliga a **recortar** algo que un ADR incluye → **marcalo explícitamente** (al `Fuera de scope`, o ajustá/flipeá el ADR) — **NUNCA lo recortes en silencio**. *El ADR es la verdad; un plan que recorta sin marcar deja el ADR mintiendo* (el caso real: un ADR incluía dos partes, el plan construyó una y recortó la otra **sin marcarlo** → el dueño lo descubrió usando la UI). `/distill` post-build cierra la red (verifica cada aserción del ADR vs el código), pero **marcarlo acá lo previene en origen**.

> **Sin gate del artefacto.** El gate sustantivo ya pasó en `/shape` (los forks · prosa + recomendación). Acá **escribís el plan e informás un resumen**, sin pedir aprobación del plan (un *"¿lo apruebo?"* final es ceremonia + pausa ambigua que `FRAMEWORK §11.6 "Inferencia sobre input"` condena: el dueño decide lo sustantivo en shape, no revisa el artefacto derivado). El plan **describe las tasks para correr end-to-end**.
>
> **Gates SÍ legítimos** (incluilos cuando aplican): (a) el diff resultante diverge del plan · (b) operación destructiva no contemplada (delete grande · force push · drop DB · APIs irreversibles) · (c) cambio sensible explícito (>200 LOC en código del producto · `schema.prisma`, `.env*`, archivos críticos) · (d) override explícito del usuario (flags tipo `--gate-each-step`).

### Fase 3 · OUTPUT

> El gate ya pasó (los forks · en `/shape`); acá solo **informás** el resumen del plan + el próximo paso. Ahora SÍ va el `/clear` (el plan.md es autocontenido · `/implement` lo lee fresco).

> **Próximo:** abrí una terminal nueva (o tab) en el mismo repo y arrancá la implementación:
>
> ```bash
> cd ~/Desktop/Proyectos/<repo>
> claude
> # En la sesión:
> /implement .agents/plans/<N>-<slug>.md
> ```
>
> Para multi-session paralelo en mismo working tree (solo-dev pre-PMF · más simple) → ver `workflow.md §6.1`. Para multi-worktree aislado (team · post-PMF) → ver `workflow.md §6`.

> **Si vas a atacar ≥2 slices a la vez — el CHECK de lote (`parallel-plan.sh`):** corré `.claude/scripts/parallel-plan.sh .agents/plans/*.md` (o pasale los del lote) → te dice cuáles son **DISJUNTOS** (paralelo · `w.sh <N>` arma el worktree con deps+puerto, después `cd <path> && claude`) y cuáles **COMPARTEN archivos** (secuencial · pisan el mismo → conflicto de merge). **"libre" en el tablero es ORDEN, no paralelizable** — el choque real es por ARCHIVO. NUNCA lances paralelo en same-tree con archivos compartidos (el caos del 2026-06-18).

## Por qué autocontenido + `/clear`
El que profundiza (`/shape`) y planea (`/plan`) vio el todo; el que implementa escribe con **contexto fresco**. Esa separación evita la regresión. Si el plan no es autocontenido, `/implement` adivina.

## El plan es efímero; las decisiones, no
El `.agents/plans/<N>-<slug>.md` es un **script de ejecución desechable** — muere cuando el trabajo termina. Lo que **persiste** son el **issue** (el registro del trabajo · de `/shape`) y las **decisiones** (los forks resueltos · su porqué · los ADRs de `/shape`): el as-is lo re-deriva `/reality-check`. No archives el plan crudo; el aprendizaje ya quedó en el shard y el issue.

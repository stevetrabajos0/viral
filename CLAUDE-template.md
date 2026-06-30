# {Proyecto} — CLAUDE.md

> Reglas + mapa del proyecto. **Tight (~250 líneas máx).**
> Los outcomes (el valor · `docs/vision/areas/<area>/`) + las piezas que de ellos derivan (`docs/vision/piezas/`) · el to-be → `docs/vision/` · el conformance + los slices + el orden (qué falta vs código · qué construir primero) → **`docs/vision/TABLERO.md`** (el tablero · GENERADO por `tablero.sh` · regenerado on-demand · NO editar a mano · `/reality-check` lo wrapea con el JUICIO) · la historia → `git log` · lo viejo → `.claude/archive/`.
> **Si este doc crece con narrativa o historial de decisiones, está mal: movelo afuera.** ← regla anti-inflado

---

## Stack
<!-- /discover llena: tech + versiones -->
| Componente | Tecnología | Versión |
|---|---|---|
| {…} | {…} | {…} |

## Comandos
<!-- /discover llena -->
```bash
{dev}      # desarrollo
{build}    # build de producción
{test}     # tests
{lint}     # lint + formato
```

## Las áreas, los outcomes y las piezas
<!-- el catálogo NO se duplica acá · vive en docs/vision/ (areas/ + piezas/) -->
El sistema se diseña desde los **outcomes** (lo que el consumidor RECORRE/INVOCA/CONSULTA · = los «generadores» · 1 outcome = 1 done verificable = su conformance E2E · `docs/vision/areas/<area>/`) — la fuente que lleva el juicio humano; los outcomes que comparten una sección real del producto se agrupan en un **ÁREA** (la carpeta de navegación · emergente, aparece con ≥2 outcomes). Las **piezas** (bounded contexts gruesos · `docs/vision/piezas/`) **emergen** del outcome por ingeniería inversa (el outcome las declara en su `atraviesa:` · el grafo se escribe ahí, una vez · `tablero.sh` deriva la inversa en `docs/vision/TABLERO.md`). Su diseño (`TO-BE`/el ideal), su deuda, sus decisiones y su grafo (`deps_out`) viven en su shard (el front-matter **es** el grafo). Las crea `/synthesize` (el to-be) · `/distill` guarda decisiones+deuda **+ ancla el `código:`** (los símbolos que tocó · write-time) · `/reality-check` reconcilia el as-is (recompute del `código:` + DELETE de muertos) **y corta los slices** (el `## Estado`/Zona A **por outcome**). La **prosa** de as-is **no se escribe a mano** — se deriva del código; el `código:` (símbolos · puntero verificable) lo co-mantienen distill + reality-check. El orden de qué construir ("¿por dónde voy?") → **el tablero** (`docs/vision/TABLERO.md` · las capacidades pendientes · lo GENERA `tablero.sh` ordenado enabler-first · regenerado on-demand · `/reality-check` lo wrapea · el VALOR/qué rama lo curás con `prioridad:`). **El día a día son los issues (GitHub Projects · el frente); el tablero lo abrís bajo demanda para re-estrategizar** (no te saluda al abrir). `/shape` agarra UN issue (lo enriquece/profundiza) → `/plan` (cristaliza el plan.md · WIP=1).

## Infraestructura (transversal · NO piezas)
<!-- /distill llena: el plumbing que usan todas las piezas. Una lista, no un schema. -->
- {DB / ORM / migraciones} · {auth} · {logging} · {config}

## Reglas
- **Simple y suficiente.** Afilar = quitar, no agregar.
- **Los 5 principios** (Modularidad · Cohesión · SoC · Abstracción · Acoplamiento) → ver `code-patterns.md`.
- <500 líneas por archivo · esperá 3 ocurrencias antes de abstraer.
- **`.agents/` = artefactos scratch del agente** (planes en `.agents/plans/`, capturas, etc.) — paralelo a `.claude/` (config del agente). Gitignoreado por convención; no se commitea.
- **Commit atómico (constitucional):** un commit = un feature **OR** un doc housekeeping, NUNCA mezclados. Excepción: el feedback loop de `/implement` del MISMO issue va con el feature (es su consecuencia). Detalle en `/commit`.
- **Doc/config trivial → main directo · sin PR.** Si el staged es SOLO docs (`*.md`, `.claude/`, `CLAUDE.md`) o configs triviales (`.gitignore`, `.editorconfig`, `.prettierrc`, `.claude/settings.local.json`) — sin código del producto — entonces commit `chore(docs|framework|config): ...` directo a main, sin branch ni PR (`/commit` Paso 2 lo detecta automáticamente · `/push` Fase 0 lo permite). Razón: no afecta el producto · pasar por PR es ceremonia que introduce drift main vs branch. Para código del producto, **siempre branch + PR**.
- **El framework infiere · pregunta solo si la señal es ambigua.** `/plan` genera el plan sin crear worktree (Fase 0 · v2.12+) · `/implement` valida el contexto (Fase 2 · si modo team valida worktree · si modo same-tree solo working tree limpio) · `/push` elige modo (`--auto`/`--bg`/`--no-auto`) solo según contexto · `/commit` detecta doc-vs-código solo. Override con flags explícitos cuando querés.
- **Paralelo (opcional).** `parallel-plan.sh` dice qué planes paralelizan (archivos disjuntos) · `w.sh <N>` arma el worktree (`--db` = DB local aislada · `wt_db_auto` on → el SessionStart la prepara sola, invisible · **off por default**) · `w.sh --teardown` limpia. En el worktree se construye **solo código**; el papeleo de vision (distill/synthesize/reality-check · el `TABLERO.md` se regenera on-demand) va **post-merge en main, serial**. Detalle en `workflow.md §6`.
- **Ajustar lo ya implementado = el dueño DESCRIBE, el agente ENRUTA (el loop · `FRAMEWORK §8.F`).** Cuando el dueño prueba algo construido y quiere cambiarlo, **describe el cambio en sus palabras — NO elige el comando.** El agente **re-hidrata el slice del CÓDIGO** (la verdad de lo construido · + ADRs + el plan + el veredicto guardado en el issue · sobrevive al `/clear`), **clasifica la profundidad** y enruta: *bug / no cumple el plan* → corregí (implement) · *se ve/siente mal, la idea OK* → `/shape` · *la forma/el modelo está mal de raíz* → `/synthesize`. Nunca le preguntás *«¿hago shape o synthesize?»* (el juicio del nivel es del agente · la escalera). Y un slice **con superficie no se cierra sin que el dueño lo VEA y apruebe** (el verlo-vos es gate · `/implement` Fase 4).
- **Comandos Bash: paths absolutos · NO `cd` compuesto · verificá refs antes de usar.** El classifier de Claude Code bloquea `cd <path> && <comando>` (compound) · en paralelo cancela hermanas en cascada (`Cancelled: parallel tool call`). Convención: rutas absolutas directas · `git -C <path-absoluto> <comando>` para git en otros directorios · `Bash` desde el cwd actual sin compound. Además: **verificá refs (commits · PRs · issues) ANTES** de invocarlos con `git show`/`gh pr view`/etc. — NO inventes hashes ni números · cazá con `git log`/`gh issue list` primero. Previene alucinación → tool cancellation.
<!-- /discover agrega: convenciones específicas del proyecto -->
- {convención del proyecto}

## Comandos del framework
`/discover` · `/synthesize` · `/audit` · `/reality-check` · `/distill` · `/prime [pieza]` · `/shape` · `/plan` · `/implement` · `/validate` · `/commit` → `/push` · `/review`

**Skills** (on-demand): `deep-research` · `agent-browser` (opcional, UI web).

## On-demand (no se cargan siempre · los `*.md` sueltos de abajo —`code-patterns`, `design-patterns`, `FRAMEWORK`, …— viven en la **RAÍZ** del proyecto, junto a este archivo · **NO** en `.claude/`)
- `FRAMEWORK.md` — el manual (el proceso · el flujo maestro · las fases · la anatomía · §5) · `FOUNDATIONS.md` — la teoría (C4 · DDD · el modelo · una vez).
- `code-patterns.md` — cómo se escribe código (principios · micro-escritura · testing) · `design-patterns.md` — cómo se diseña la UI (la 4ª vara · tokens · jerarquía · estados) · `workflow.md` — cómo se trabaja (git · CI · paralelo).
- `DESIGN.md` — la identidad visual del proyecto (la dirección + tokens · lo **fija** `/discover` con un gate si hay UI · lo **crea** `/synthesize` · lo **leen** `/shape`+`/plan`+`/implement` junto a `design-patterns`).
- `docs/vision/areas/<area>/<outcome>.md` (el outcome · journey/contrato + `conformance E2E` + sus slices) + `docs/vision/piezas/<pieza>.md` (la pieza · `TO-BE` + deuda + decisiones · el as-is se deriva) · cargá lo que tocás con `/prime <outcome|pieza>`.
- `docs/vision/` — el to-be completo: `marco` · `glosario` · `flujos` · `decisiones` · `abiertas` (lo crea `/synthesize`).
- `docs/vision/TABLERO.md` — **el tablero GENERADO** (`tablero.sh`→`TABLERO.md` · proyección wholesale · regenerado on-demand · **NO editar a mano** · no puede mentir como el viejo `INDEX.md` materializado a mano): la zona **▶ MAPA** (por dónde voy · outcome × estado por área, ordenado por `prioridad:`) + las **work boards** (las capacidades por outcome · enabler-first · el ✅ = su acceptance test verde). **El reparto:** el board lo GENERA `tablero.sh` (determinista · el cómputo es del harness); `/reality-check` lo **wrapea** con el JUICIO encima (el radar Zona B · el as-is de un slice); `/prime` lo **lee/regenera**. *(El detalle semántico por outcome lo computa `/reality-check` · brownfield.)*

## Compact Instructions
<!-- Claude Code lee esta sección al auto-compactar · qué preservar en el resumen -->
El **cerebro es la fuente, el resumen es efímero.** Al compactar, preservá **solo el hilo de trabajo**: el outcome/pieza en curso · el slice/issue/PR abierto · el siguiente comando. NO resumas el as-is ni el diseño — viven en `docs/vision/` (+ `CLAUDE.md` + la memoria se **reinyectan desde disco**); **releelos con `/prime <outcome>`**. Un resumen comprimido puede mentir sobre el código → tratalo como **as-is sin verificar**, no como la verdad (es el mismo riesgo que el harness combate · `FOUNDATIONS §8`).

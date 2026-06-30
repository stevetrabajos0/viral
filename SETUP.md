# SETUP — montar el framework en un proyecto nuevo

> De `agentos-framework` (la fuente) a un proyecto. Una vez, al adoptar.
> El **paso 3 (board)** es **solo-UI** y el **#1 olvido** — saltarlo hace que los issues que creás NO aparezcan en el board (pasó en un proyecto real). No lo saltes.

## 1 · Instalar los archivos
Copiá de la fuente al repo del proyecto:
- `commands/` → `.claude/commands/`
- `scripts/hooks/*.sh` → `.claude/hooks/` (+ `chmod +x`)
- `scripts/*.sh` **de-proyecto** (`freshness.sh` · `assemble.sh` · `lint-graph.sh` · `migrate-format.sh`) → `.claude/scripts/` (+ `chmod +x`) · **NO** los meta-tools (`smoke.sh`/`lint-consistency.sh`/`meta-map.sh` · verifican la instancia desde la fuente, no se copian)
- `templates/hooks.env.example` → `.claude/hooks/hooks.env`
- `templates/settings.hooks.json` → `.claude/settings.json`
- `skills/` → `.claude/skills/`
- `FRAMEWORK.md` · `FOUNDATIONS.md` · `code-patterns.md` · `design-patterns.md` · `workflow.md` · `CLAUDE-template.md` → raíz

> **Contadores de los gates** (`gate-on-stop` · `gate-on-stale`) escriben `.claude/.stop-gate-count` / `.claude/.stale-gate-count` (scratch efímero). Agregá `.claude/.*-count` al `.gitignore` del proyecto.

## 2 · Instanciar al stack
- `CLAUDE-template.md` → `CLAUDE.md` · llená **Stack / Comandos / Infraestructura** (lo hace `/discover`).
- `.claude/hooks/hooks.env` → completá `run_lint` / `run_test` con tu stack (ver RECETAS en el archivo) + **`conformance_re`** (la convención de dónde viven los tests de conformance E2E · vacío = el blindaje degrada) + `BOARD_OWNER` / `BOARD_PROJECT` (paso 3).

## 3 · Armar el board (GitHub Project) — SOLO-UI · el #1 olvido
El agente **NO puede** configurar los workflows del Project por API (son solo-UI). **Los prendés vos, una vez** — si no, los issues **no entran al board**.

Creá el GitHub Project y en **⚙ Workflows**:
- [ ] **Auto-add to project** → ON · filtro: **tu repo** + `is:issue` (o `is:issue,pr is:open`)
- [ ] **Item added to project** → ON · **Set value: Status = Ready** *(gotcha: llená el "Set value" ANTES de activar — vacío = no-op, la UI lo bloquea)*
- [ ] **Item closed** → ON · **Set value: Status = Done**
- [ ] **Auto-add sub-issues to project** → ON
- [ ] **Auto-close issue** → **OFF** (`Done` local ≠ issue cerrado · el push lo cierra con `Closes #N`)
- [ ] workflows de **PR** → OFF (inertes en same-tree)

Conectá el hook: en `.claude/hooks/hooks.env` poné `BOARD_OWNER="<owner>"` y `BOARD_PROJECT="<número>"` (el número sale de la URL del Project). El hook `board-in-progress.sh` mueve la card a **In Progress** cuando `/plan` escribe su plan. Sin estas vars → no-op.

**Verificá:** creá un issue de prueba → debe aparecer en **Ready**.
> ⚠️ El auto-add **no es retroactivo**: los issues creados ANTES de armarlo hay que agregarlos a mano: `gh project item-add <N> --owner <owner> --url <issue-url>`.

> Detalle conceptual (board = vista derivada · `/prime` es el árbitro): ver `FOUNDATIONS.md` §"El board, en 3 etapas".

## 4 · Diseñar la visión y arrancar
`/discover` → `/synthesize` (genera `docs/vision/`) → `/reality-check` (corta los slices · emite el tablero) → `/shape` (agarra UN slice del tablero · crea su issue JIT) → `/plan` (cristaliza el plan.md) → `/implement`.
*(Greenfield: el 1er trabajo suele ser un **scaffold** —ENABLER de infra, no un outcome— creado como issue directo, no por `/shape`.)*

---

## Mantener la fuente al día (back-port · la dirección inversa del `resync`)
Las mejoras de **infra-framework** que hagas DENTRO de un proyecto (un hook nuevo, un fix a un comando, una receta de `hooks.env`) **cosechalas de vuelta a `agentos-framework`** en la misma sesión — si no, el próximo proyecto nace sin ellas. *(Pasó con `board-in-progress.sh`: vivió en un proyecto antes de volver a la fuente; por eso el siguiente proyecto no lo tenía.)* El `resync` empuja **fuente → proyecto**; el **back-port** es **proyecto → fuente**, y es tuyo.

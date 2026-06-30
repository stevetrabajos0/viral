---
description: Carga el contexto experto del FRAMEWORK MISMO (arquitectura + el porqué) para discutirlo/evolucionarlo — el meta-prime. /prime es para el proyecto; /meta es para el motor.
argument-hint: (vacío = el modelo completo · <componente> = zoom a un comando/script/hook)
allowed-tools: Bash(bash *meta-map.sh*)
---

# /meta — cargar el cerebro del framework

**Input:** $ARGUMENTS  (vacío = el modelo · un componente como `freshness`/`reality-check` = zoom)

**Mapa de componentes (DERIVADO · qué-hay):** !`bash "$(cat .claude/.meta-source 2>/dev/null || echo .)/scripts/meta-map.sh" "$ARGUMENTS"`

Cargás el contexto para **discutir / comprender / evolucionar el framework MISMO** (el motor), no un proyecto. Es el `/prime` del framework — distinto de `/prime`, que carga el cerebro del *dominio*.

> **Apunta al SOURCE, no a la copia local.** El framework vive en `agentos-framework` — el path está en `.claude/.meta-source` (cuando corrés desde un proyecto) o es el cwd (cuando estás en el source). **`SRC` = ese path.** NO leas la copia de `.claude/` del proyecto (puede estar drifteada del source). Todos los archivos de abajo son **`SRC/<archivo>`**.

## Qué hacer

1. **Leé `SRC/META.md`** (el cerebro · el PORQUÉ): invariantes · decisiones de diseño **con sus alternativas descartadas** · gotchas de instanciación · lecciones. Es lo que el código no dice — el razonamiento que vuelve la discusión profunda (sin esto, sabés el *qué* pero no podés juzgar si está bien).
2. **El mapa ↑** te da el QUÉ-hay (comandos/scripts/hooks). Para el **QUÉ** de un componente, leé su archivo (en `SRC/`); para el **PORQUÉ**, `SRC/META.md`.
3. **Sin arg:** quedás con el modelo mental completo (mapa + `SRC/META.md`). **NO leas las ~4000 líneas del framework** — la profundidad es on-demand: la teoría en `SRC/FOUNDATIONS`, el manual en `SRC/FRAMEWORK`, la historia en `SRC/research/`, la instalación en `SRC/SETUP.md`.
4. **Con arg (`/meta freshness`):** el mapa ↑ ya te dio el zoom (el componente + sus consumidores). Ahora **leé el archivo entero** (`SRC/scripts/freshness.sh`) + las **decisiones de `SRC/META.md` que lo tocan** → el detalle completo.

## La disciplina (no la saltes)

`META.md` es un **cerebro vivo**: tras CADA evolución del framework (un fix, una decisión, un gotcha nuevo), **destilá el razonamiento a `META.md`** — el porqué + lo que se descartó — igual que `/distill` destila al cerebro del proyecto. Si no lo alimentás, se pudre y `/meta` miente. El entendimiento es **acumulativo**: cada sesión deposita, la próxima arranca más profunda.

**Output:** el modelo del framework cargado → listo para discutirlo/evolucionarlo. El siguiente paso lo marca el dueño (una pregunta, un refactor, una decisión de diseño).

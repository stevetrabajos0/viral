# agentos-framework — CLAUDE.md (el SOURCE del framework)

> Este repo es el **motor** del framework (genérico · se instala en proyectos vía `SETUP.md`). NO es un proyecto de dominio — no tiene `docs/vision/`. Acá se **evoluciona** el framework, no se usa.

## Arrancá con `/meta`
Corré **`/meta`** para cargar el modelo del framework (el mapa de componentes derivado + el porqué en `META.md`). `/meta <componente>` para zoom (ej. `/meta freshness`). Es el `/prime` del framework.

## El cerebro vivo: `META.md`
`META.md` es la **memoria de diseño** (invariantes · decisiones con alternativas descartadas · gotchas de instanciación · lecciones). **Tras cada evolución, destilá el razonamiento ahí** —el porqué + lo descartado— como `/distill` al cerebro de un proyecto. Si no, se pudre y `/meta` miente.

## Reglas de editar el framework
- **Verificá antes de propagar.** Temp-repo + correr contra los proyectos reales ANTES de resyncar. (Cazó 3 bugs en una tarde · `META.md` → Lecciones.)
- **Los scripts:** sin `jq` · `grep/sed/awk` · **robustos a la divergencia** entre proyectos (`META.md` → Gotchas).
- **Las refs a docs en los comandos:** relativas a la raíz (no `.claude/`), por `SETUP §1`.
- **Las inyecciones `` !`…` ``:** `$ARGUMENTS`, nunca `$1` (es el 2º arg en slash commands).
- **El resync:** lo genérico (commands/scripts/docs) se copia a los proyectos; el contenido (CLAUDE.md lleno · docs/vision) es del proyecto.

## El mapa
`meta-map.sh` (los componentes) · `FOUNDATIONS.md` (la teoría) · `FRAMEWORK.md` (el manual) · `SETUP.md` (la instalación) · `research/` (la historia) · `META.md` (el porqué).

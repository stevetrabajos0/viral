---
description: Ejecuta un plan task por task, validando cada paso — el Operador (único ejecutor)
argument-hint: <path/al/plan.md>
---

# /implement — ejecutar el plan

**Input:** $ARGUMENTS

Ejecutás un plan (`plans/<x>.md`) **task por task**, validando cada paso. Sos el **único ejecutor**. Contexto fresco (post `/clear`): solo ves el plan.

> **Línea roja:** ejecutás el plan, **no lo re-diseñás**. Si está mal/desactualizado, **parás y lo decís** — y **clasificás a QUÉ nivel volver** (la escalera · el agente clasifica, el dueño NO elige el comando): *la construcción falló / no cumple el plan* → corregí o re-plan (acá mismo) · *el cómo se ve/siente está mal pero la idea es buena* → **`/shape`** · *la forma/el modelo está mal de raíz* → **`/synthesize`** (ver `FRAMEWORK §8.F`). Sub-agentes: **nunca** para escribir.
>
> **Lema:** *never accumulate broken state* — si una validación falla, la arreglás antes de seguir.
>
> *(Para que "validar antes de seguir" sea inviolable, el gate de verificación **mecánica** (lint · typecheck · tests verdes) **debe** anclarse en un **hook** post-edit + el **CI** — **no** en el reporte del agente: los hooks/CI son determinísticos, las instrucciones advisory, y **el agente no es juez confiable de su propio verde** (EvilGenie: finge verdes). Los hooks concretos los instala `/discover`: **`verify-after-write`** reinyecta el lint en rojo tras cada edición (auto-corrección, sin que el owner mire) · **`gate-on-stop`** bloquea el "done" mientras los tests targeted estén en rojo (con escape a los 3 intentos → escala al owner, no loopea).)*

## Proceso

### Fase 1 · LOAD
Leé el plan: patrones, archivos, tasks (en orden), cómo validar, acceptance criteria, `#N` del issue. **+ cargá `code-patterns.md`** (*en la **raíz** del proyecto · junto a `CLAUDE.md` · **NO** en `.claude/`* — la guía de escritura · corta · universal · la misma que usaron `/shape`·`/plan`). **Re-hidratá en cascada el OUTCOME del slice:** plan del slice → **el outcome** (su `conformance E2E` = el oráculo · el contexto que comparten sus slices) → **el shard** (`piezas/<pieza>`). Así no perdés el hilo del outcome entre `/clear`.

### Fase 2 · VERIFY (validación liviana · no improvisa)

`/implement` solo valida el contexto · no improvisa branch ni worktree.

1. Leé el plan → extraé `<N>`, `<slug>`, **pieza** (del header + labels).
2. Verificá cwd: estás en el root del repo que matchea el plan.
3. **Modo del proyecto:**
   - **Same-tree multi-session** (solo-dev pre-PMF · más simple · default recomendado) → trabajás en el branch actual (probablemente main) · sin crear worktree · ver `workflow.md §6.1`.
   - **Multi-worktree aislado** (team · post-PMF · features en branches feature/<slug>) → validá que estás en el worktree correcto · si no · `cd <path-del-worktree> && claude` desde una terminal nueva · ver `workflow.md §6`. **Si el worktree tiene DB aislada** (`wt_db_auto` on → el SessionStart ya la preparó · o `w.sh --db`): la DB/puerto **YA están** → NO los crees · validá que responden (los tests E2E corren contra la DB local del worktree vía su `.env`). **No toques los docs de vision acá** (`decisiones.md`/shards) — el papeleo va post-merge en main, serial (`workflow §6.2`).
4. **Working tree limpio PARA los archivos QUE EL PLAN va a tocar** (no todo el tree). En modo same-tree multi-session puede haber cambios de OTRAS sesiones en OTROS archivos · eso es OK · NO bloquea. Solo bloquea si los archivos del plan tienen cambios no relacionados:
   - Chequeo: `git status -- <archivo-del-plan-1> <archivo-del-plan-2> ...` (path-specific · no global).
   - Si hay cambios no relacionados EN los archivos del plan → **PARÁ** y reportá. Vos decidís (commit/stash/cleanup); `/implement` no improvisa.
   - Si hay cambios en archivos NO del plan → **ignorar** (son de otras sesiones · respetá su trabajo · no los toques).
5. **Backstop de paralelo (anti el caos del 2026-06-18):** si hay OTROS planes en `.agents/plans/` (o WIP de otra sesión en el tree), corré `.claude/scripts/parallel-plan.sh` (este plan vs los otros). Si tu plan **CHOCA** (comparte archivos) con otro en vuelo Y estás en **same-tree** → **PARÁ y avisá**: o `w.sh <N>` (worktree aislado · paralelo limpio) o secuencial (esperá que el otro cierre). **Paralelo ⟹ worktree SIEMPRE** (dos sesiones pisando el mismo archivo en el mismo tree = el caos). Disjunto, o sos la única sesión → seguí.

### Fase 3 · EXECUTE (por cada task)

> **Plan aprobado = autorización para ejecutar end-to-end.** NO interrumpas la cadena con gates artificiales pidiendo confirmación de pasos que el plan ya describió. Reportá progreso via `TaskUpdate` (paso 5 · Track en el plan file) pero NO pares. Solo parar si: (a) desviación real del plan · (b) error inesperado · (c) operación destructiva no anticipada · (d) override explícito del owner. *(El principio rector → `FRAMEWORK §11.6` · "Test del gate redundante".)*

1. **Verificá supuestos** — leé el target + adyacentes *(para no quemar tu contexto, podés delegar la lectura a un **sub-agente `Explore` read-only** que devuelve un resumen)*. ¿El plan acierta (existen funciones/tipos/rutas)? Si **no**:
   - desviación **chica** → ajuste local + **documentá la desviación** y seguí.
   - desviación **grande** (un supuesto base del plan falla) → **pará, no improvises**: escalá a re-plan.
   - **nunca acumules correcciones:** 2 fixes fallidos seguidos → `/clear` + re-plan.
2. **Implementá** — seguí el `Mirror` del plan. Para el **cómo fino que el plan no especifica**, aplicá `code-patterns` §4 (escribir la función: **errores tipados · idempotencia · naming · no-clever · explícito>implícito**). **Si escribís UI**, aplicá `design-patterns` (reusá el componente del sistema · tokens no hex · jerarquía · los seis estados · empty-states · labels sin jerga) + el `DESIGN.md`.
3. **Check integration** — ¿imports resuelven? ¿callers/callees siguen funcionando? ¿el data flow cruza bien las fronteras? *(Respetá el **qué-NO-romper** del plan — viene del **shard** · `Fronteras`.)*
4. **Validá ya** — corré el check de la task (build/lint). Si falla → **arreglá antes de seguir**.
5. **Track en el plan file:** marcá `Task N ✅` **en el `plans/<x>.md`** (no solo en tu cabeza) + los archivos tocados. Así, si el contexto se compacta a mitad de un plan largo, **re-hidratás desde el plan** (tasks hechas · archivos · comandos de validación) sin perder estado.

### Fase 4 · Tests + E2E (hard gate)
- Escribí **tests risk-based** (`code-patterns §5`: lo que puede romper · *not too many* · **evitá mocks** · sobrevive-refactor) — no "un test por función".
- **Scope: TARGETED** — corré los tests que ejercen el código tocado + el oráculo (los characterization tests del outcome, si es REFACTOR). NO la suite completa; esa corre en el CI cuando abrís el PR.
- **El generador es el ORÁCULO del walking-skeleton.** Si el plan tiene **E2E**, corrélos ahora — para un walking-skeleton (CONSTRUIR), el E2E **es el `conformance E2E` del generador** (¿el camino corre de verdad? · acá se cierra el "¿corre?" funcional que `reality-check` dejó read-only). El test ya viene **escrito test-first y tagueado `[<outcome>:Cn]`** (lo fijó `/shape`, lo cristalizó `/plan`) — vos lo **hacés pasar SIN tocar su tag ni su aserción** (el tag es el binding que `/reality-check` grepea para leer el verde de la capacidad). **Hard gate: no avanzás al reporte hasta que pasen.** Si el plan no los tiene → **smoke test** (levantá la app, ejercitá el feature manualmente). **El conformance es INMUTABLE: lo CORRÉS, no lo EDITÁS** (el hook `guard-conformance` lo bloquea) — si creés que el conformance está MAL, NO lo toques: subílo al dueño (editarlo para que pase es reward-hacking · el verde dejaría de significar nada).
- **Si el plan es un REFACTOR** (cambia estructura, no comportamiento): el gate es **behavior-preservation** — los **characterization tests** (escritos antes · `workflow §1`) deben pasar **idénticos**. No mezcles features en el mismo plan (*un sombrero por vez*).
- **Verde = necesario, NO suficiente · el verlo-vos es un GATE, no un self-check:** los tests prueban el *qué*, no el *cómo* (pueden espejar tus propios bugs · el dueño es el único órgano de **validación**). Al cerrar, **mostrale al dueño el comportamiento corriendo** —el conformance ejecutable corrido, o el guion *"cómo verlo vos: \<pasos\>"* (skill `run`/`verify`)— y **esperá su aprobación**: para todo lo que tiene una **cualidad que el test NO mide** (UI · comportamiento · copy · UX), **el cierre (Fase 5 + commit) NO procede sin su OK** — si reprueba, NO está done (es la próxima vuelta del loop · `FRAMEWORK §8.F`). **Excepción:** lo **invisible** (un REFACTOR con su characterization verde · sin superficie ni cualidad observable) se **auto-aprueba** con el verde — no se molesta al dueño. Es un **gate de DISCIPLINA** (el harness no puede juzgar "se siente bien" · §8), como el commit atómico — no un hook.
- **Ningún rojo crónico sin issue:** si un test falla y NO es regresión de tu cambio (anclá con evidencia: `grep` del símbolo, *"no toco X"*, *"0 referencias en el diff"*), **proponé al owner abrir issue de tracking ANTES de continuar** (`gh issue create` con la evidencia del diagnóstico, esperá OK). Los rojos sin tracking se acumulan, el CI se "ensucia" crónicamente, y el auto-merge de `/push` deja de funcionar (espera CI verde que nunca llega).

### Fase 5 · Feedback — cerrar el loop (gate obligatorio, antes del `/clear`)
Con el contexto **fresco** de lo que acabás de construir, reconciliá **el shard** (`piezas/<pieza>`) en estas operaciones (lo *underivable* — el as-is se deriva del código on-read):
1. **¿se saldó alguna deuda listada?** → **quitala** de **`Abiertas · deuda`** (no es append-only — si la dejás, queda **fantasma** engañando a quien lea).
2. **¿hay decisión / dependencia / deuda nueva?** → según su naturaleza (intent-only): una decisión **de-UNA-pieza** → su porqué se **pliega** en el `Paradigma` del shard (afirmativo-actual · vía `/distill`→`/synthesize`, no un ADR con status) · una **cross-cutting** → **ADR** en `decisiones.md` con **`status: Accepted`** (lo descubierto al construir ya es hecho) + **puerta** (lo de construcción suele ser `two-way`) · deuda → `Abiertas·deuda` · dependencia → `deps_out`. **Si el código contradijo una decisión previa:** si era un **ADR cross-cutting** `[Proposed]` de `/shape` que no aguantó → marcá el viejo **`Superseded`** y escribí el nuevo (*append-only, nunca borres el porqué*); si era una decisión **de-una-pieza plegada** → **REESCRIBÍ el `Paradigma`** (afirmativo-actual · git guarda la historia · escalá a `/synthesize`). *(El detalle del plegado lo opera `/distill` al cierre · acá solo lo registrás.)*
3. **¿el dueño REPROBÓ el verlo-vos** (Fase 4 · el feel/comportamiento no convenció)? → **guardá el veredicto en el issue** (`gh issue comment <#N> --body "…"`): qué se probó · por qué no pasó (evidencia · pasos) · si fue construcción / cómo / forma. Sobrevive el `/clear` y las sesiones → la próxima vuelta del loop no repite el error ni re-pregunta lo ya aprendido (`FRAMEWORK §8.F`).

*(NO anclás ningún `codigo:`: el as-is —los símbolos · dónde vive cada pieza— se DERIVA del código on-read (`git grep`) cuando se necesita · ya no se almacena ni se mantiene · FOUNDATIONS §7 · derive-on-read · Etapa 1. El cerebro queda fresco por construcción —el código ES la fuente del as-is—.)*

> **El as-is NO se escribe acá —ni prosa ni símbolos— se DERIVA del código on-read.** La narrativa "qué hace la pieza", el `## Estado`/conformance y los **símbolos** (dónde vive · el `codigo:` se mató) los deriva `/reality-check` del código (`git grep`), o se derivan on-read cuando se necesitan — **ya no se almacenan ni se mantienen** (FOUNDATIONS §7 · derive-on-read · Etapa 1). El `verificado_en` del `## Estado` sigue siendo de `/reality-check`; al **cerrar el issue**, el gap **sale solo** del conformance (`## Estado`) y del tablero (`TABLERO.md`, regenerado de la fuente). Vos persistís solo el **porqué + la deuda** (lo underivable) + el veredicto reprobado.

Todo vía **`/distill`** (con su gate); puede generar también **candidatos a issue**. No es opcional: **el conocimiento no se va con la sesión** — así el sistema aprende.

### Fase 6 · OUTPUT

> **Reporte ejecutivo · no narrativa de cada paso.** Durante la ejecución usá `TaskUpdate` para mostrar progreso (evita pausa silenciosa que causa ambigüedad de estado) pero NO interrumpas con texto narrativo tipo *"procedo con X"* + *"ahora hago Y"* + *"voy a Z"*. El reporte va al final · conciso · qué se hizo · qué salió · qué falta. **Excepción:** si hay desviación real del plan o sorpresa load-bearing, ahí sí interrumpí (eso ES señal · no ruido).

```markdown
## Implementado
| # | Task | Archivo | Estado |
|---|------|---------|--------|
| 1 | {…} | `…` | ✅ |

Tests escritos: {…}
Desviaciones del plan: {lista o "ninguna"}
Destilado al shard: {qué se persistió, o "nada nuevo"}
```
> **Próximo OBLIGATORIO: `/validate`** (gate completo · va antes de cualquier commit). Después: `/commit` (cierra `#N` con *Closes #N*) → `/push`. *(Cerraste un issue → si era el **último del outcome**, el item sale solo del tablero (`TABLERO.md`) al regenerarse de la fuente (sus issues cerraron). El **`/reality-check`** que regenera el report verificado del conformance NO se dispara por-issue acá — lo **sugiere `/push`** en su cierre de caja, una vez, solo si el outcome quedó sin trabajo abierto · evita el alarm fatigue de N avisos del mismo hecho.)*
>
> **No ofrezcas `/commit` ni "revisar diff" como acción inmediata** — aunque hayas corrido checks dentro de `/implement` (Fase 3-4), el gate completo (`/validate`) los reúne y agrega lint/formato/E2E antes de tocar la historia con un commit.
>
> **Auto-limpieza al cerrar:** después del merge de `/push`, el worktree de este feature se considera **completado** · `/push` auto-borra el branch local + propone eliminar el worktree (ver `/push` Fase 5). Vos no hacés housekeeping manual.

## Si una validación falla
| Falla | Acción |
|-------|--------|
| Tipos | leé el error (`archivo:línea`), arreglá, re-corré |
| Tests | ¿bug en código o en el test? arreglá la causa real |
| Lint | auto-fix, luego manual |
| Build | leé el error, arreglá |

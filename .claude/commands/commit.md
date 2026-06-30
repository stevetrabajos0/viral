---
description: Crea un commit atómico que cierra el issue
argument-hint: (vacío | mensaje)
---

# /commit — el snapshot

Creás **un commit atómico** (una sola unidad lógica) con un mensaje claro que **cierra el issue**.

> **Línea roja:** commit **local**. No pusheás (eso es `/push`).

## Proceso

1. **Mostrá el staged diff** (`git diff --staged --stat`).
   - Si el commit es **consecuencia directa de un plan aprobado** (ediciones idénticas a lo que el plan describía) → reportá el diff y **procedé** al Paso 2 sin pedir confirmación.
   - Si el commit incluye cambios **no contemplados en el plan** o emergidos **durante la ejecución** → pedí confirmación antes de continuar.

2. **Caso especial · doc/config trivial (detección automática · flujo acelerado):**
   > **Doc/config trivial → main directo · sin PR. Código del producto → branch + PR.**

   **Antes** de aplicar la regla de atomicidad, chequeá si el staged es **doc/config puro**:
   - **Detección:** TODOS los archivos staged son `*.md`, `.claude/**` (incluyendo `.claude/settings.local.json`), `CLAUDE.md`, `.gitignore`, `.editorconfig`, `.prettierrc`, `*.yml`/`*.yaml` de config simple (NO workflows con lógica) o similares — **Y NINGUNO** toca código del producto (`src/`, `apps/`, `packages/`, `*.ts`/`*.tsx`/`*.py`/`*.js`/`*.go`/`*.rs`/etc.).
   - **Si sí** → es un cambio doc/config trivial · proponé **flujo directo a main · sin branch · sin PR**:
     - Si estás en **main** → commit directo con prefijo `chore(docs)` · `chore(framework)` · `chore(config)` según corresponda.
     - Si estás en **branch de feature** → `git stash` + `git checkout main` + commit en main + `git checkout <branch> && git stash pop` (preserva el feature en curso).
     - El push lo activás vos manual al final (`git push origin main`) · el agente NO empuja a main por defecto (clase de operación que necesita confirmación explícita).
   - **Si NO** (mezcla o solo código) → seguí con la regla constitucional de atomicidad abajo.

   **Excepciones a la detección (override consciente → branch + PR):**
   - **ADR/RFC importante** donde querés review humano del contenido.
   - **Doc que documenta código que cambia** → va CON ese código (regla F del feedback loop).
   - **Sync de framework experimental** que querés revisar antes de adoptar.

3. **Chequeo de atomicidad — la regla constitucional (cuando NO es doc/config trivial):**
   > **Un commit = una unidad lógica = un feature OR un doc housekeeping. NUNCA mezclados.**

   Inspeccioná el staged:
   - **Solo código del feature** (cambios en `src/`, `apps/`, `packages/` de la pieza del issue) → commit normal con `Closes #N`.
   - **Solo doc housekeeping** (`docs/vision/**` —los shards/outcomes— actualizados standalone) → commit `chore(docs): ...` (sin `Closes`). *(Nota: este caso típicamente cae en el flujo directo del paso 2; usá branch+PR solo como override consciente.)*
   - **Mezcla** (código del feature + doc cross-cutting) → **PROPONÉ partir en 2 commits**:
     - Commit 1: el feature (`Closes #N`)
     - Commit 2: el doc housekeeping (`chore(docs): ...`)

   **Excepción legítima:** si el doc update es **feedback loop de `/implement` del MISMO issue** (deuda saldada de la pieza, decisión nueva, dependencia descubierta — todo consecuencia directa de lo que se construyó) → **va con el feature**. Su home es el PR del feature, no un commit doc separado.

   **Disciplina específica para modo same-tree multi-session** (`workflow §6.1` · default desde v2.12.2):

   Si trabajás en `main` con N sesiones paralelas simultáneas (3 terminales en mismo working tree):
   - **`git add <archivos-específicos>` SIEMPRE** · NUNCA `git add .` o `git add -A` (sino agarrás cambios de OTRAS sesiones).
   - **Verificá staged ANTES de commit** con `git diff --staged --stat` · confirmá que solo aparecen TUS archivos.
   - Si ves archivos de otra sesión en staged → `git restore --staged <archivo>` para sacarlos antes del commit.
   - Esta disciplina es **no-negociable** en same-tree multi-session · sin ella · las sesiones se contaminan entre sí.

3. **Mensaje:** *qué* cambió + *por qué* (corto). Si el proyecto usa una convención (definida en `CLAUDE.md`), seguila.

4. Si el cambio cierra un issue → agregá **`Closes #N`** (GitHub lo cierra al llegar a `main`: al mergear el PR, o —en same-tree— al pushear el commit). *(Solo-dev: hacés **N `/commit`**, cada uno con su `Closes #N`, y **UN `/push` agrupado** los cierra a todos de una — no push-por-issue · el board los pasa a `Done` con el built-in `closed→Done`.)*

5. Commit.

6. **Marcá el plan como terminado** (solo si este commit cerró un issue con `Closes #N` **y** existe `.agents/plans/<N>-*.md`): prependé una **nueva primera línea** al plan (encima del título existente · NO lo reescribas):
   ```
   # ✅ DONE · #N <slug> — terminado {YYYY-MM-DD} · seguro de eliminar
   ```
   Es un edit **local** (el plan es gitignored · no entra al commit). **NO borres el plan** — la marca le da al dueño la **claridad para eliminarlo cuando quiera** (`grep -l '^# ✅ DONE' .agents/plans/*.md` lista los borrables · `grep -L` los vivos). *(El plan es efímero —ver `/plan`: "muere al terminar"— y su valor ya se destiló al doc en `/implement` Fase 5; esta marca solo habilita el borrado seguro, no archiva.)*

**Output:** el commit hecho → siguiente: `/push`. *(Si cerraste un outcome completo —todos sus slices—, el tablero (`TABLERO.md`) se regenera solo (SessionStart · `tablero.sh`) —el item completado sale—; el `/reality-check` que regenera el report verificado del outcome lo sugiere `/push` al quedar el outcome sin trabajo abierto.)*

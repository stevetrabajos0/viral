---
description: Sube la rama, abre el PR, espera CI verde y mergea automático. Inteligente · detecta multi-terminal/cambio grande y elige modo solo.
argument-hint: (sin argumentos = inteligente · usá '--auto' / '--bg' / '--no-auto' para override)
---

# /push — publicar (inteligente)

Subís la rama, abrís el PR, esperás CI verde, y mergeás automático. El comando **infiere el modo correcto** según el contexto · vos override solo si querés algo distinto.

> **Línea roja:** publicás y orquestás el merge. **Nunca mergeás con CI rojo.** **Nunca mergeás sin esperar checks.** El humano interviene solo si la heurística está incierta.

## Modos (inferidos automáticamente · override con flags)

| Modo | Comportamiento | Cuándo lo elige el agente |
|---|---|---|
| `--auto` (bloqueante) | Push + PR + `gh pr checks --watch --fail-fast` + merge si verde | **Default** · 1 worktree activo · cambio chico, archivos no críticos |
| `--bg` (background) | Push + PR + lanza watch+merge en background · te devuelve control | **Multi-terminal detectado** (>1 worktree activo) · paralelizando |
| `--no-auto` | Push + PR + LISTO (no espera, no mergea) | **Cambio grande** (>200 LOC) o **toca archivo crítico** (`schema.prisma`, `package.json`, `.env*`) → agente pregunta antes |

## Proceso

### Fase 0 · Verificá el branch (decisión IMPLÍCITA según ubicación)

`git branch --show-current` — la decisión "push directo vs PR" la determina **dónde estás**:

- **Si estás en `main` (modo same-tree · default · ver `workflow §6.1`)** → push directo a `main` permitido para **CUALQUIER tipo de commit** (`feat:` · `fix:` · `refactor:` · `test:` · `chore(*)`). Saltá Fases 2-5 · usá `git push origin main` directo · sin PR · sin auto-merge. Reportá: *"Push directo a main (modo same-tree) · sin PR."* **→ continuá a Fase 6 (cierre de caja).** **Agrupá:** un `git push origin main` lleva **todos los commits acumulados** — si varios traen `Closes #N`, cierran **varios issues de una** (→ `closed→Done` en el board). **No es push-por-issue:** trabajás N issues, un push los publica y los cierra.
  - **Excepción** (preguntá antes): commit **sensible** (>200 LOC · toca `schema.prisma`/`package.json`/`.env*`) → ofrecé `--no-auto` o branch+PR como override consciente.
  - **Requisitos previos** (validados en Fase 1): lint/type-check/test verde local + `/validate` pasado.
- **Si estás en `feature/<slug>` (modo team · `workflow §6.2`)** → flujo PR completo (Fases 1-5). El branch indica trabajo aislado en worktree · merece review formal vía PR. **Tras el merge:** si el worktree tenía DB aislada, `w.sh --teardown <N>` limpia worktree + DB local (anti-huérfanos). El papeleo de vision (distill/synthesize/reality-check) corré post-merge en **main**, serial.
- **Caso especial doc/config trivial:** si HEAD es `chore(docs|framework|config):` o `docs(*):` en cualquier branch → permitido push directo a main (regla universal v2.11.2 · `/commit` Paso 2 lo detecta).

### Fase 1 · Confirmá `/validate` pasó
Si no se corrió o falló → avisá antes de pushear (no gastes CI en errores cazables local).

### Fase 2 · Decidí el modo (inferencia inteligente · si no hay flag explícito)
```bash
# Señal 1: multi-terminal?
N_WORKTREES=$(git worktree list | wc -l)
[ "$N_WORKTREES" -gt 1 ] && MODE="--bg"

# Señal 2: cambio grande o crítico?
LOC=$(git diff --shortstat origin/main | grep -oE '[0-9]+ insertion' | grep -oE '[0-9]+')
CRITICAL=$(git diff --name-only origin/main | grep -E 'schema\.prisma|package\.json|^\.env')
if [ "${LOC:-0}" -gt 200 ] || [ -n "$CRITICAL" ]; then
  # → preguntá al humano: "Cambio sensible. ¿Mergeo auto o preferís --no-auto?"
  MODE="--no-auto"  # con confirmación explícita
fi

# Default si ninguna señal disparó
MODE="${MODE:---auto}"
```

### Fase 3 · Push + PR
```bash
git push -u origin HEAD
gh pr create --fill --body "## Qué
{...}

## Por qué
{...}

Closes #N"
PR_NUMBER=$(gh pr view --json number -q .number)
```

### Fase 4 · Merge según modo

**`--auto` (bloqueante · ciclo completo):**
```bash
sleep 2  # evita race condition post-push (~1-2s lag del API)
gh pr checks "$PR_NUMBER" --watch --fail-fast
if [ $? -eq 0 ]; then
  gh pr merge "$PR_NUMBER" --merge --delete-branch
  # → continúa a Fase 5 (auto-limpieza)
else
  echo "CI rojo · ver: gh pr checks $PR_NUMBER"
  exit 1  # para y reporta · humano decide
fi
```

**`--bg` (background · multi-terminal):**
```bash
(
  sleep 2
  gh pr checks "$PR_NUMBER" --watch --fail-fast && \
  gh pr merge "$PR_NUMBER" --merge --delete-branch
) &
disown
echo "PR #$PR_NUMBER lanzado en background · seguís trabajando · GitHub notifica al mergear"
```

**`--no-auto` (manual · review humano):**
```bash
echo "PR #$PR_NUMBER creado: $(gh pr view "$PR_NUMBER" --json url -q .url)"
echo "Cuando CI verde y querés mergear: gh pr merge $PR_NUMBER --merge --delete-branch"
exit 0  # sin auto-limpieza (no mergeaste vos)
```

### Fase 5 · Auto-limpieza post-merge (modos `--auto` y `--bg` · solo si mergeó)

Después de que `gh pr merge` confirme éxito:
```bash
git fetch origin --prune                              # sincroniza refs (remoto borrado)
git checkout main && git pull origin main             # main actualizado
git branch -d feature/<slug>                          # safe delete (falla si no mergeado)
git worktree list | grep -q "feature/<slug>" && \
  git worktree remove ../<repo>-<slug>                # sin --force; pregunta si hay cambios
echo "Branch local borrado · worktree removido · cd a <dir-principal>"
```

El humano no hace nada · `/push` cierra el ciclo completo.

### Fase 6 · Cierre de caja — el ÚNICO lugar que sugiere `/reality-check`

Tras publicar la racha, derivá qué OUTCOMES se quedaron **sin trabajo abierto** → sugerí `/reality-check` **una vez**, solo de esos (regenera el report verificado del outcome cerrado · corre la conformance · el tablero lo lee). *(Reemplaza el aviso por-comando: `plan`/`implement`/`commit` ya NO mencionan reality-check — la frescura del conformance importa al **asentar** la racha, no en cada paso · mata el alarm fatigue de N avisos del mismo hecho.)*

```bash
# Los issues que cerró la racha (de los Closes #N de los commits recién publicados)
CLOSED=$(git log origin/main -n 20 --pretty=%B | grep -oiE "closes #[0-9]+" | grep -oE "[0-9]+" | sort -u)
for n in $CLOSED; do                                    # ¿el OUTCOME del issue quedó SIN issues abiertos?
  gen=$(gh issue view "$n" --json labels -q '.labels[].name' 2>/dev/null | grep -oE 'outcome:[a-z-]+' | sed 's/outcome://' | head -1)
  [ -n "$gen" ] || continue
  [ "$(gh issue list --label "outcome:$gen" --state open --json number -q 'length')" = "0" ] \
    && echo "✅ outcome '$gen' sin trabajo abierto → /reality-check $gen"
done
```
- **El ✅ se COMPUTA (el test verde) · el tablero (`TABLERO.md`) se regenera solo · `/push` no lo marca (Etapa 4).**
- **Por cada outcome sin trabajo abierto:** sugerí en UNA línea — *"el outcome `<gen>` quedó sin issues abiertos → corré `/reality-check <gen>` (acotalo al outcome + su `atraviesa:` + vecinos del grafo · no todo el producto) para regenerar el report verificado (corre la conformance · el tablero lo lee)."* *(En WIP=1 los issues se crean JIT, uno por slice · "sin trabajo abierto" = buen momento de re-medir, no necesariamente "outcome 100% terminado".)*
- **Si NINGÚN outcome quedó sin trabajo → SILENCIO.** La racha siguió un outcome en curso · no menciones reality-check.

## Output

| Modo | Tu lado |
|---|---|
| `--auto` | Bloqueado 5-10 min · al terminar: ✅ merged + branch limpio + cd a main |
| `--bg` | Devuelto al instante · GitHub avisa al mergear · `/prime` próximo detecta merge |
| `--no-auto` | PR creado · vos decidís cuándo y cómo mergear |

> Los checks específicos del proyecto (CI, deploy previews) los agrega el proyecto en su `CLAUDE.md` — no el framework.
>
> **Sin branch protection necesaria.** `gh pr checks --watch` espera el CI nativamente (patrón canonical 2026 para Claude Code en repos Free privados). Funciona idéntico en cualquier plan de GitHub — no requiere pagar Pro ni hacer el repo público.

---
description: Revisa un PR/diff por correctness, seguridad y estilo
argument-hint: <PR# | diff | path>
---

# /review — revisar

**Input:** $ARGUMENTS

Revisás un PR, un diff o un path, y reportás los hallazgos por severidad. **Buscás el problema real —lo que rompe o es inseguro—, no marcás una checklist: la severidad manda, el estilo es sugerencia.**

> **Línea roja:** revisás y **reportás**; **no arreglás**. Los fixes vuelven a `/plan` → `/implement` si el owner decide.
>
> **`/review` ≠ `/audit`:** `/review` mira **un cambio** (PR/diff); `/audit` radiografía **el codebase entero**.

## Proceso

### Fase 1 · Scope
- `#N` → `gh pr diff N` (+ leé título/descripción para entender el **intent**).
- un **path** → revisá ese archivo/carpeta.
- vacío → `git diff`.

### Fase 2 · Revisar (tres ejes)
- **Correctness / bugs** — ¿hace lo que dice? edge cases · lógica · **regresiones** (leé el **shard de la pieza** del cambio → **`TO-BE`** = ¿matchea el criterio? · **`Fronteras`** = qué-no-romper). **Un sombrero por vez:** si el PR **declara intención de refactor** (solo estructura), revisá **behavior-preservation** (¿el comportamiento quedó idéntico? los characterization tests lo cubren), NO features nuevas; si el diff mezcla estructura + comportamiento → marcalo (viola "un sombrero").
- **Seguridad (checklist OWASP):**
  - **Injection** — SQL/comandos con concatenación de strings · input sin sanitizar.
  - **Auth / authz** — endpoints sin control de permisos · checks faltantes.
  - **Exposición de datos** — secretos en código · datos sensibles en logs o respuestas.
  - **Dependencias** — libs con vulnerabilidades conocidas · versiones viejas.
  - **Crypto** — hashing débil (MD5/SHA1) · secretos hardcodeados.
  - **Manejo de errores** — errores que filtran stack traces / internals.
- **Estilo** — ¿sigue `code-patterns.md` y las reglas del `CLAUDE.md`?

### Fase 3 · Reportar (template)
```markdown
## Review — {scope}

### 🔴 Critical
- `archivo:línea` — {qué} — fix: {cómo}
### 🟠 High
### 🟡 Medium / sugerencias

### ✅ Qué está bien
- {reconocé lo positivo · contexto para el autor}

**Veredicto:** ✅ aprobable · ⚠️ aprobable con cambios menores · ❌ necesita trabajo
```
Opcional: postear los findings en el PR (`gh pr comment`).

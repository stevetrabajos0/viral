---
description: Corre todos los checks (lint · tipos · tests · E2E) y reporta — el gate antes de commit
argument-hint: (sin argumentos)
---

# /validate — el gate

Corrés **todos los checks** y reportás si el código está listo para commitear.

> **Línea roja:** corrés, reportás y **arreglás lo auto-corregible** (errores con `archivo:línea`). No inventás features ni re-arquitecturás.

## Proceso

1. **Correr los checks targeted** (los del `CLAUDE.md` del proyecto): **lint + formato · tipos · tests · E2E** (el **conformance EJECUTABLE** del slice/generador, cuando existe — se CORRE, no es solo una celda del reporte) sobre la **superficie del cambio** — los archivos modificados + sus tests directos + el oráculo de characterization si hay (los tests que congelan el comportamiento del outcome) + lint y types globales. **NO la suite completa por default** — la suite completa la corre el **CI en el PR**, sin que esperes.

> **¿Cuándo SÍ correr la suite completa local?** Antes de release/deploy mayor · para diagnosticar un problema cross-cutting sospechado · para reproducir un fallo del CI. Nunca por reflejo en cada implementación.

> **Disciplina ante un fallo (targeted o full):** anclá cada fallo al diff con evidencia concreta (`grep` del símbolo, "no toco X", "0 referencias") antes de declararlo "ambiental" o "regresión". Nunca asumir.
2. **Reportar** (template):

```
| Check | Result | Detalle |
|-------|--------|---------|
| Lint  | ✅/❌  | N errores / passed |
| Tipos | ✅/❌  | N errores / passed |
| Tests | ✅/❌  | N passed, M failed |
| E2E   | ✅/❌  | passed / {qué falló} |
```

Para cada ✗, listá: `archivo:línea — error — fix sugerido`.

3. **Auto-corregir** lo claro y re-correr. Si un fallo es **ambiguo o de diseño** → **pará y reportá** para que el owner decida.

4. **Ningún rojo crónico sin issue:** si un fallo es **pre-existente** (no causado por el diff · anclalo con evidencia), **proponé abrir issue de tracking** (`gh issue create`) antes de marcar el reporte como completo. Esperá OK del owner. Sin esto, los rojos se acumulan y el auto-merge colapsa.

**Output:** ✅ todo verde → `/commit` · ❌ → lista de fallos + qué falta.

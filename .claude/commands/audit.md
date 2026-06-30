---
description: Radiografía un codebase existente — mapea la estructura real (piezas/dependencias), detecta la deuda estructural (smells) y huele candidatos de correctness (§4 · hipótesis · /validate confirma). Read-only · standalone (entender un codebase · chequear deriva · feed de /reality-check). NO es prerrequisito de /discover.
argument-hint: [scope] (vacío = todo el proyecto · ej: apps/agent-os para acotar en un monorepo)
---

# /audit — radiografiar el código

Mirás un codebase **existente** y producís su **radiografía**: el mapa del código real + la deuda estructural. Sos los ojos sobre lo que **HAY** (lo que *querés* es `/discover`). **Standalone:** entendés un codebase nuevo · chequeás deriva · o alimentás a `/reality-check` (que compara el HAY vs la visión).

> **Sos el MOTOR de las varas derivables-del-código** (calidad `§2` + correctness `§4`). Cuando hay visión, `/reality-check` te **subordina** —aplica tus lentes en su pasada y suma el conformance, una sola foto. `/audit` **solo** (standalone) brilla **sin visión**: onboarding · health-check · feed de `/discover`. Las dos varas derivables no necesitan la visión; por eso el audit solo aporta legítimamente sin ella.

> **Línea roja:** `/audit` solo *lee y reporta*. **No** cristaliza la visión, **no** crea issues, **no** escribe ni refactoriza código. Puede preguntar al dueño para desambiguar **estructura** ("¿X e Y son una pieza?"), **nunca el propósito** (eso es `/discover`). Señalás; el dueño decide.

## Proceso

> **Scope:** si `$ARGUMENTS` trae una ruta (ej. `apps/agent-os`), acotá el audit ahí — clave en monorepos. Sin scope → todo el proyecto.

### Fase 1 · Mapear (comportamiento > carpetas)
La estructura de carpetas miente (refleja una intención vieja). Mapeá pesando el **comportamiento**: qué archivos **cambian juntos** (git co-change) + **dependencias** (imports) → las **piezas reales** (capacidades cohesivas), nombradas en lenguaje de negocio.
**Separá piezas de infraestructura:** una **pieza** es una capacidad de negocio (lenguaje propio); el *plumbing* transversal (DB-mecanismo · auth · logging · config) **no es una pieza** — es infraestructura (va aparte). La **DB no se mapea como pieza**: su schema se reparte entre las piezas que lo usan.
Para un codebase grande, **lanzá agentes `Explore` (read-only) por concern disjunto** (estructura/cohesión · dependencias/ciclos · frecuencia de cambio vía git · testabilidad): 1 si es chico, 2-4 si es grande; scope estrecho, no solapados. Los agentes **recogen señales** (evidencia objetiva), **no veredictos** — el juicio lo hacés vos (el lead). Gotcha: `Explore` ignora el `CLAUDE.md` → repetí las reglas clave en el prompt.

### Fase 2 · Calificar — dos ejes: calidad (estructura) + correctness (comportamiento)

**Eje CALIDAD — ¿está bien hecho?** La vara son los **5 principios del `code-patterns` §2** (+ DRY + testabilidad). Cada hallazgo nombra **qué principio viola**:
- 🔁 **god module** (Cohesión/Modularidad) · 🔗 **ciclos / módulo anémico** (Bajo Acoplamiento) · ☠️ **código muerto** (DRY) · 🧱 **abstracción especulativa <3 usos** (Abstracción) · 🧪 **no testeable aislado** (Testabilidad).

**Con juicio, no checklist** — el smell/número es un **disparador, no un veredicto**:
- ¿**Esencial** (modela una regla del dominio · §5 Brooks) o **accidental** (auto-infligida)? Solo la accidental es deuda — un archivo grande *cohesivo* no es deuda.
- **Regla de 3:** abstraer de más es deuda **igual** que duplicar.
- ¿Cambia por **un solo actor/razón**? → grande pero OK (SRP).

> Si dudás si un patrón es **esencial** o cómo lo resuelve la industria → `deep-research` (estándares) además de `Explore` (código). Son los **dos modos** de investigar: el código real + los estándares.

**Eje CORRECTNESS — ¿funciona sin romperse?** *(read-only · **olés**, no ejecutás)* La vara es `code-patterns §4` (fail-fast · errores tipados · ante-lo-faltante-fallá). Olé **candidatos de bug** en el código tocado a diario: `OrThrow`/acceso sobre **dato no garantizado** (ej. el tenant de una sesión que pudo quedar huérfana), supuestos sin validar, estado inconsistente, edge sin guard, `catch {}` vacío.
- **Son CANDIDATOS (hipótesis), no bugs confirmados.** No ejecutás (`/audit` es read-only) → cada candidato sale con **cómo confirmarlo** (el repro / el property-test) y se rutea a **`/validate`** (que ejecuta). El LLM **no es el oráculo** — suelto, sobre-critica código correcto.
- **Refutador de 1 pase, a ciegas, localizado al claim:** antes de reportar un candidato, un pase adversarial **sobre el claim solo** (no sobre el razonamiento del que lo olió · anti-anchoring): *"¿hay un camino feasible donde la precondición se viola?"*. **Un solo pase** — 2-3 rondas empeoran (drift).
- **Focalizá — es el eje más caro:** miralo en las **zonas de riesgo de contrato** (layouts/auth/webhooks/queries multi-tenant), no en todo el repo.

**Eje DISEÑO — ¿se ve bien?** *(solo si el scope toca UI · `.tsx`)* La vara es `design-patterns` + el `DESIGN.md` del proyecto. Olé violaciones: **color hardcodeado** (no token) · `div` donde hay componente · spacing fuera de la escala · **label técnico/jerga** · contenedor **sin empty-state** · botón sin estado disabled/loading · contraste < **WCAG AA**. *(El linter `@google/design.md` es opcional — el doc basta.)*

**Priorizá por hotspots, no enumeres todo:** ordená por **severidad × frecuencia de cambio** (git · NO con un 2º LLM que puntúe severidad — se mide casi-aleatorio) → **3-5 hallazgos accionables** (la deuda en código tocado a diario duele más que la del rincón muerto). **Señalá, no decidas** — el refactor es un issue (`§5` · Strangler Fig); `/audit` detecta, no refactoriza.

### Fase 3 · (Recurrente) Deriva
Si ya hay un mapa previo (los shards en `docs/vision/piezas/`), señalá **qué cambió**: piezas que crecieron, dependencias nuevas, smells nuevos.

### Fase 4 · Reportar
Producí la **radiografía** en **`.claude/audit.md`** (doc liviano · baseline refrescable · input de `/discover`), con esta plantilla:
```markdown
# Radiografía — {scope}

## Mapa real (qué ES el código hoy)
| Pieza | Qué hace | Código | Usa → |
deps:  auth → db · pagos → auth, db        ← mini-diagrama de dependencias (ASCII)

## Deuda priorizada (hotspots · 3-5, NO inventario · → refactor)
| # | Dónde | Viola (principio) | Severidad | Por qué duele (frecuencia de cambio) |

## Candidatos de correctness (hipótesis · zonas de riesgo · → /validate confirma → bug)
| # | Dónde | Olor (§4 · supuesto/guard faltante) | Cómo confirmar (repro/test) |

## Deriva (recurrente · vs el mapa previo)
- {qué cambió}
```

**Output:** la radiografía →
> Próximo: **`/reality-check`** (compara el HAY vs la visión `docs/vision/`, si existe · corta los slices) · **`/shape`** (la deuda confirmada → slice → issue de `refactor`, JIT → `/plan` lo cristaliza) · los **candidatos de correctness** → **`/validate`** (confirma ejecutando); los confirmados = issue `type:bug`. *(`/audit` NO es prerrequisito de `/discover` — el diseño es ideal-first, ciego al código; el HAY entra como contraste después.)*

> El gap **vs la visión** (qué *sirve/sobra/falta* según lo que querés) no se decide acá — eso necesita la visión, y vive en `/reality-check`. `/audit` solo retrata lo que hay.

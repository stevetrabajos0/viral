# code-patterns — cómo se ESCRIBE código

> Patrones **universales** para que la IA escriba código que se sostiene en el tiempo.
> El detalle de *tu* stack lo agrega `/discover` en §6 (por proyecto).
> Brújula sobre todo: **simple y suficiente.**
> Hermano de `workflow.md` (cómo se TRABAJA — git, CI, testing, paralelo).

---

## §1 · La idea: código que la IA puede auto-corregir

El cuello de botella no es escribir código — es que la IA **vea el error y lo arregle sola**. Eso pasa cuando las herramientas dan feedback preciso. El loop:

```
escribir → correr checks (tipos · lint · tests) → leer el error (archivo:línea) → arreglar → repetir
```

Si tus herramientas producen errores claros, **la IA se corrige sola**. Todo lo de abajo existe para que ese loop funcione.

---

## §2 · Cómo ORGANIZAR el código (los 5 principios)

Aplican a todo: archivos, funciones, componentes, queries.

| Principio | Regla operativa |
|---|---|
| **Modularidad** | piezas con fronteras claras · <500 líneas por archivo (si crece, dividir) |
| **Cohesión** | cada archivo hace UNA cosa (lo describís en una oración sin "y") |
| **Separación de Preocupaciones** | concerns distintos en lugares distintos; no se entrelazan |
| **Abstracción** | **esperá 3 ocurrencias** antes de extraer un helper (no abstraigas lo que imaginás) |
| **Bajo Acoplamiento** | los módulos se hablan por contratos (tipos/interfaces), no por sus tripas |

**Se aterrizan en dos patrones:**

- **Vertical Slice** — cada feature/dominio es **una carpeta con todo su stack** (datos, lógica, validación, errores, tests). Para entender "pagos", leés una carpeta, no cinco. *(= Modularidad + Cohesión aplicadas.)* Un dominio grande se abre en **sub-carpetas por subdominio**, que se hablan por su **API pública** (no por las tripas de otra). Mismo patrón, un nivel más adentro.
- **Clear Boundaries** — las capas se importan en **una dirección** (datos → lógica → entrada), nunca al revés, **sin ciclos**. *(= SoC + Bajo Acoplamiento aplicados.)*

> **El schema de datos vive con su dominio; la DB no es un dominio.** El *schema de negocio* de un dominio (sus tablas/tipos) es parte del dominio. El *mecanismo* de persistencia (ORM, migraciones, conexión) es **infraestructura transversal** — se documenta una vez, aparte, junto con auth/logging/config. ¿Tiene significado de negocio en un solo contexto? → va en ese dominio. ¿Es plumbing reusable por todos? → infra.

> **Testabilidad — el proxy de todos:** si no podés testear una pieza **aislada**, está mal acoplada o poco cohesiva. Código testeable ≈ código bien diseñado.

> **Con juicio, no checklist:** los principios son **lentes, no reglas**. El "<500 líneas" o las "3 ocurrencias" son **señales que disparan la inspección, no veredictos** — un archivo grande *cohesivo* está bien (Fowler: *"algunos métodos largos están perfectamente bien; mirá más profundo"*). Distinguí siempre la **complejidad esencial** (del problema, `workflow §1` Brooks) de la **accidental** (auto-infligida). **Dos pruebas mentales para el deep module:** **(1) deletion test** — *imaginá borrar el módulo; si la complejidad desaparece, era pass-through; si reaparece en N callers, ganaba su lugar de verdad* · **(2) "un adapter = seam hipotético, dos = real"** — *no introduzcas un seam a menos que algo varíe a través de él* (refuerza el "esperá 3 ocurrencias" de la fila Abstracción: la 2ª es la señal, la 3ª es el veredicto).

> **Los principios se aplican por ESCALA.** El mismo principio (ej. Bajo Acoplamiento) se mira a tres alturas: **arquitectura** (fronteras y contratos entre piezas) · **código** (módulos y funciones) · **comportamiento** (qué pasa en runtime). Por eso una auditoría no es "un doc por comando" — es el **mismo** code-patterns a distinta altura: `/reality-check` lo mira a escala arquitectura (los contratos del edge) · `/audit` a escala código (smells `§2`) **y** comportamiento (candidatos de *correctness* · `§4`).

---

## §3 · Cómo el código le HABLA a la IA

Tres hábitos que hacen preciso el feedback de §1:

- **One source of truth** — los tipos se **derivan** de una sola definición (el schema, el validador). Nunca tipos duplicados a mano → la IA no puede crear versiones divergentes.
- **Machine-readable feedback** — tipos **estrictos** + lint + tests. Los errores salen con `archivo:línea` y mensaje claro → la IA navega directo al problema. Estados como **uniones de valores fijos**, no booleanos sueltos.
- **Fail fast** — los errores salen **explícitos y temprano** (validar la entrada, errores tipados con código), visibles desde el origen.

---

## §4 · Escribir la función (la micro-escritura)

§2 dice *dónde* va el código (la organización). Esto dice cómo se ve **una función por dentro** — la capa donde un agente más se equivoca, porque no absorbe la convención tácita del repo como un humano. Hay que hacerla explícita.

**Estado y errores:**
- **Errores tipados y visibles.** Todo error sale explícito, con código, a la vista — un `catch {}` vacío es el fallo #1 del código agéntico. *(extiende "fail fast" de §3 al cómo-se-escribe.)*
- **Idempotencia donde hay efectos.** Si la función escribe (webhook, seed, job, mutación), debe ser **segura de reintentar**: correrla dos veces no rompe ni duplica.
- **Ante lo faltante, preguntá o fallá claro.** Si falta un input o un contrato, **parás** (preguntás / tirás error con código) en vez de rellenar con un default inventado.
- **Seguridad básica.** Nunca pongas secrets en el código; validá y sanitizá todo input externo (es el primer fail-fast). La revisión profunda (injection · authz) es trabajo de un reviewer dedicado.

**Claridad (vale doble cuando el autor es un LLM):**
- **Nombres descriptivos** en la convención del repo — se entiende sin abrir otra función.
- **Explícito > implícito.** El agente no infiere lo no-dicho; escribí el flujo a la vista, no en magia.
- **Escribí código aburrido y legible.** Le gana a lo ingenioso — el próximo agente lo lee con contexto fresco.
- **Comentarios de intención** — el *porqué*, no el *qué* (el qué ya lo dice el código).

**Estructura:**
- **Reusá antes de escribir.** Lo que existe se reusa o se abstrae (a las 3 ocurrencias de §2) — un agente tiende a re-escribir en vez de buscar lo que ya está.
- **Sumá una dependencia solo si hace falta.** Verificá que el paquete exista antes de importarlo (≈1 de cada 5 que un LLM sugiere no existe → *slopsquatting*) y preferí lo que ya está en el codebase.
- **Tocá solo lo que el issue pide.** El resto queda intacto; la limpieza colateral va en su propio issue (cambiar de más infla el diff y mezcla intenciones).
- **Funciones puras vs efectos, separados** — el cálculo no se mezcla con lo que toca el mundo (DB, red); no mutes inputs ni estado compartido, devolvé valores nuevos. Habilita el razonamiento local y el test con dependencias reales (§5).

> **Litmus:** ¿se entiende la función leyéndola sola, sin saltar a otros cinco archivos? Si no, falta explicitud.

> **§4 (+ §5) es la vara del eje *correctness* de la auditoría.** Cuando `/audit` huele un candidato de bug —un `OrThrow`/acceso sobre dato **no garantizado** (ej. el tenant de una sesión que pudo quedar huérfana), un supuesto sin validar, un `catch {}` vacío, un edge sin guard— lo mide contra estas reglas. Es una **hipótesis**, no un veredicto: la confirma un test que falla (`§5`) vía `/validate`, **no el juicio del LLM solo** (suelto, sobre-critica código correcto).

---

## §5 · Disciplina de testing (escribir el test)

Cómo se escribe **un** test que vale. *(La forma de la suite —pirámide, qué corre en qué capa— es estrategia de trabajo: vive en `workflow §3`.)*

- **Risk-based** (Kent Beck): *"testeá lo que puede romper. Si el código es tan simple que no puede fallar, no le escribas un test."* Perseguí **señal, no cobertura**.
- **Not too many** (Testing Trophy · Kent C. Dodds): *"escribí tests. No demasiados. Mayormente de integración."* El **"no demasiados" es el freno al sobre-testing** — el modo de falla #1 del agente, que escribe tests de más por defecto.
- **Testeá contra dependencias reales.** El mock es para el borde externo inevitable, no la herramienta de primera mano (over-mocking medido 42-50% en código agéntico vs 14-23% humano). Si tenés que mockear mucho, el diseño está acoplado (§2) — arreglá eso.
- **Sobrevive-refactor:** un buen test pasa igual tras un refactor que **no cambia el comportamiento**. Si rompe, está testeando las tripas (la implementación) → reescribilo contra el comportamiento o borralo.
- **El spec define qué verificar** (TDAD): el *qué* probar lo trae el issue/acceptance, no lo inventa el agente — la "cobertura comprehensiva" como meta solo trae tests de relleno.
- **Una capacidad-roja OBJETIVA → UN acceptance test** (el mapeo que vuelve la conformance EJECUTABLE · `FRAMEWORK §5`): el ejemplo `input→output` **ES** el test (Spec-by-Example), escrito **declarativo** —el comportamiento de dominio, no el CÓMO/UI/selectores (por eso **sobrevive al refactor**, ↑)— y tagueado `[<outcome>:Cn]` (el binding capacidad↔test, derivado por grep). Escribilo **test-first** (rojo antes del código · el rojo computado ES el slice · evita el test tautológico que el agente que escribió el código pasa por construcción). **NO** automatices todo (el *Cucumber-trap* · es el "not too many" ↑ aplicado a la capa de acceptance: solo las **capacidades/reglas críticas objetivas**; lo demás baja a tests de nivel bajo). Lo **subjetivo** (UI/feel) no es test → **verlo-vos** (juicio humano · veredicto al issue).
- **Anti "auto-test-bias":** el agente que escribió el código **no es juez** de sus propios verdes (comparten el mismo bug). La evidencia de *done* es **comportamiento observado** (correr la app) + **review en contexto fresco** (`/clear`, otro turno/sesión).

> **Litmus:** ¿el test rompería si el código tuviera un bug obvio? Si no — el test miente.

---

## §6 · Adaptación al stack del proyecto

> **`/discover` llena esta sección** al adoptar el framework — traduce los principios de arriba al stack real. Hasta entonces, queda `TBD`.

```
En este proyecto:
- One source of truth → tipos derivados de {ORM / schema}
- Validación de entrada → {librería}
- Tests → {runner}, ubicados en {convención}
- Lint + formato → {herramienta}
- Errores → {patrón de errores tipados}
- Logging → {patrón}
- Estructura de un dominio (vertical slice) → {ej. models · schemas · repository · service · errors · index (API pública) · tests/}
```

---

## §7 · Simple y suficiente (la operativa)

El principio (§2) dice *construí en la forma más simple que cumple*. La operativa, porque **un agente no se auto-modera** — tiende a agregar complejidad (medido: +41% de complejidad, +30% de warnings, en un ciclo que se auto-refuerza). El freno no es pedirle "sé simple", es **darle la señal en el loop** (§1):

- Poné la **complejidad y los warnings en tus checks**: linters de complejidad, `--max-warnings 0`. Si la herramienta lo marca, el agente lo ve y lo corrige; si no, no se modera solo.
- **Afilar = quitar.** Lo que crece en complejidad sin necesidad es deuda — el self-review (`workflow §2`) la caza en el diff.

---

> **Litmus final:** ¿un agente puede entender y **corregir** este código leyendo solo los errores de las herramientas? Si sí, está AI-optimized. Si tiene que adivinar, falta feedback.

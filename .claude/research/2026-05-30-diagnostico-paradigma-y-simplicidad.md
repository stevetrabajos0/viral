# Diagnóstico: ¿está mal el paradigma de AgentOS? — sobreingeniería, los 2 incidentes, y el camino simple

> **Investigación** · 2026-05-30 · 15 agentes (4 internos sobre el framework · 5 estándares externos · 4 paradigma/deuda-agéntica) → síntesis (arquitecto) → autocrítica (crítico de simplicidad). Todo verificado contra disco y fuentes primarias.
> Disparada por dos incidentes reales (un `/overview` que inventó y sobrescribió la estrategia · un `/implement` que pisó una migración corregida con la versión buggy del plan) y por la pregunta del dueño: *¿el paradigma está mal? ¿hay algo más simple?*

---

## TL;DR — el veredicto en 6 líneas

1. **El paradigma NO está mal. Veredicto: REFINAR, no reemplazar.** La espina dorsal —Visión → shards bi-temporales → derivados → trabajo— **coincide con el estado del arte** (Spec-Kit, Linear, Shape Up y Amazon convergen en la misma pila de 3 capas) y tiene un diferenciador real que ningún tracker tiene (el shard que ancla al código + `/distill`). Eso es el *moat*: no se toca.
2. **Sobra ~la mitad del aparato — pero solo la mitad de COORDINACIÓN, no la de contexto.** El error conceptual de fondo: el framework hace que el proceso escale con la **ambición del producto**, cuando debería escalar con el **número de personas** (=1 vos + IA ≈ cero ceremonia de coordinación).
3. **Los 2 incidentes son UN solo bug:** *ground-truth asimétrico* — el framework verifica la verdad al **leer**, pero está **ciego al escribir**.
4. **El cambio de mayor leverage es chico:** un hook de ~20 líneas + un chequeo de existencia en `/overview` + revertir el `OVERVIEW.md` corrupto **ya** (`git checkout HEAD -- OVERVIEW.md`).
5. **Tu intuición "/overview es tonto" es correcta** — no por inútil, por **no-verificado**.
6. **Trampa a evitar:** la "simplificación" puede volverse su propia ceremonia. La autocrítica fue tajante: la propuesta grande **no es más simple** (engorda la periferia). **Separá el fix urgente —chico— de la refactor —diferible.**

---

## 1 · Lo urgente (hacelo ya · cierra los 2 incidentes)

> El `OVERVIEW.md` que usás para decidir "¿por dónde voy?" **está corrupto en disco ahora mismo**, sin commitear. Recomienda un objetivo inventado (`crear-wizard`) que contradice tu propia prioridad verificada (`gaps.md` dice que el editor-NL es *"LA pantalla núcleo"*). La versión buena es la que está en HEAD.

**Acción 1 — revertir (1 comando, $0 de riesgo):**
```bash
git -C ~/Desktop/Proyectos/Agent-OS checkout HEAD -- OVERVIEW.md
```
La versión de HEAD es la correcta (cita "17 shards", ancla a `gaps.md`, recomienda los 3 bugfixes Tier-0). **No** regeneres con `/overview` todavía — aún no tiene el guardrail.

**Acción 2 — el hook que cierra AMBOS incidentes (~20 líneas, sobre infra que ya existe):**
Un `PreToolUse(Write|Edit)` en `settings.json`: *"si el `file_path` ya existe y NO fue leído (Read) en este turno → **deny** + copiá a `.bak/` antes de permitir"*. Aplica a derivados (`GENERADO · NO EDITAR`), a `prisma/migrations/**` y a los shards. Es **determinístico** — no depende del juicio de un agente con el contexto contaminado, que es justo lo que falló. El `settings.json` del producto **ya tiene** un hook `PostToolUse matcher:"Write"` (board-sync): el lugar para colgarlo está cableado y probado. **Es agregar un hook, no inventar un mecanismo.**

**Acción 3 — el existence-check dentro de `/overview`:**
Antes de escribir un slug de flujo/shard, resolverlo contra `ls docs/vision/{flujos,modelo}/` **en ese instante** (puntero just-in-time, no recuerdo). El que no resuelve → no se escribe. *Sin esto, el hook deja pasar los fantasmas* (el archivo `OVERVIEW.md` SÍ existe y se reescribe por diseño — el hook no lo frena; el existence-check sí ataca la causa).

> Estas tres acciones son el **80% del valor en ~20 líneas**. Todo lo demás de este doc es separable y diferible.

---

## 2 · La causa raíz — ground-truth asimétrico (verificado al leer, ciego al escribir)

El framework tiene el principio correcto — *"la verdad ejecutable: gana el territorio/código"* (`FOUNDATIONS.md:104`) — pero lo operativizó **solo del lado de LECTURA**. Esa línea enumera dónde aplica: `/distill` ancla el as-is al código, `/overview`/`/prime` derivan de git, `/breakdown` valida la deuda contra el código — **los tres son operaciones de leer**. Ningún verbo dice *"antes de SOBREESCRIBIR X, leé X en disco y reconciliá"*. El grep de cualquier guard de escritura (`antes de sobreescribir | releé | diff antes | backup`) en los 14 comandos devuelve **vacío**.

De ahí la forma compartida de los dos incidentes:

> **contexto corrupto** (por mezcla / acumulación / interleaving de lecturas) **→ el agente trata su contexto de trabajo como ground-truth → escritura destructiva full-file sin re-anclar a la verdad en disco.**

| | Incidente 1 (inventar) | Incidente 2 (pisar lo bueno) |
|---|---|---|
| **Dónde** | `/overview` → `OVERVIEW.md` | `/implement` → migración `0042b` |
| **Qué pasó** | Citó 8 flujos/shards fantasma (`operar-inbox`, `inbox`, `escalamiento`…) e invirtió la prioridad de `gaps.md` | Pisó la migración con el fix del bug `42883` (descubierto en E2E por otra sesión) con la versión literal-buggy del plan |
| **La orden que lo habilitó** | `overview.md:60` *"Sobreescribí (nunca lo edites a mano)"* — sin paso previo de releer/diff | `implement.md:40` *"Plan aprobado = autorización para ejecutar end-to-end"* — el plan es contrato, el disco no se consulta |
| **La verdad estaba…** | en HEAD (la versión commiteada era la buena) | en disco (el fix era mejor que el plan) |

**El agravante conceptual:** la doctrina *"DERIVADO se regenera · nunca a mano"* (`FRAMEWORK.md:88`) **bajó la guardia** — "regenerable" se leyó como "desechable". Pero un derivado regenerado desde un contexto envenenado **no es regenerable, es basura.** Esa clasificación ("es derivado, pisarlo es seguro") eliminó el instinto de preservar, que era la red de seguridad que faltó.

**El tercer eslabón, punto ciego total:** el **interleaving de tool-outputs** (la causa próxima del mal-diagnóstico del Incidente 2) **no se nombra en ningún lado del framework** (grep en FRAMEWORK + FOUNDATIONS + commands = 0). Vos ya lo tenés en tu memoria (`feedback_verify_before_escalating_transient`) — falta subirlo al framework como regla: *un diagnóstico load-bearing ("este archivo está roto/truncado") derivado de outputs en batch NO se acciona hasta re-leer la fuente en una tool-call aislada y limpia.*

Lo que dice el estándar (Anthropic, *context engineering*): *"sin provenance, el agente trata cada hecho almacenado como ground-truth — el failure mode que deja propagar entradas envenenadas"*. La mitigación canónica es **just-in-time retrieval** (mantené punteros, recargá la verdad al usarla — no memorices el corpus) + un verificador con lectura aislada. `/overview` hace exactamente lo contrario: lee todo upfront y escribe desde una memoria de trabajo que ya "se mezcló".

---

## 3 · El veredicto del paradigma (objetivo: muy bueno / erróneo / sobra)

### 🟢 MUY BUENO — el *moat*, no se toca (validado por la industria)
- **Source-vs-derived** (`FOUNDATIONS.md:99`) — la ley anti-rot. Lo que mató al doc-system anterior fue mezclar velocidades; sellar TO-BE (lento, curado) vs derivados (rápido, regenerados) es la mejor idea del framework.
- **El shard bi-temporal AS-IS-anclado-al-código + `/distill`** — llena un gap REAL que el estado del arte reconoce pero no resuelve (ni Spec-Kit ni Claude Code nativo tienen drift-detection). `distill.md:38` *"gana el código"* es **más riguroso que el promedio de la industria**.
- **El grafo tipado `deps_in/deps_out`** — la UNA excepción calibrada que se ganó su lugar: `/overview` lo computa (topological-sort). Prueba de que "se tipa solo lo que un comando computa" funciona.
- **`/clear` como handoff `/plan`→`/implement`** — el único handoff con justificación *técnica* (contexto fresco evita regresión), no organizacional. Es el estándar de agentic coding 2026 (single-orchestrator + subagentes efímeros; Cognition/Anthropic convergen).
- **Determinístico (hook) > advisory** (`FOUNDATIONS.md:122`) — la doctrina correcta, ya probada (board-sync). Es la base sobre la que se construye la cura del §1.
- **El diagnóstico raíz** *"el cuello de botella es el campo de visión, no la velocidad"* (`FRAMEWORK.md:18`) — fundado (SWE-CI verificado a la fuente). La razón de existir del framework.

### 🔴 ERRÓNEO / confuso
- **El eje de escala está invertido.** `FRAMEWORK §10`/`FOUNDATIONS §6` hacen que el proceso escale con la *ambición del producto* ("escala por profundidad"). El estándar (Fowler) mide "grande" por *número de personas*. Para 1+IA, "producto complejo" debe disparar **más shards/contexto** (ayuda a la IA), NO **más ceremonia de coordinación** (board/epics/milestones/handoffs). El paradigma funde dos ejes que son ortogonales.
- **La verdad ejecutable solo opera del lado READ** (la causa raíz del §2).
- **"Un solo camino sin atajos: todo cambio pasa por `/implement`"** (`FRAMEWORK.md:123`) contradice el propio `§10` (*"landing = solo CLAUDE.md"*). Tensión interna sin resolver.

### ⚪ SOBRA
- **Bi-temporalismo semi-vacío en la práctica:** 17/17 shards en `status: parcial` idéntico → el enum de 5 estados vale 1 = campo sin información, ceremonia sin señal.
- **4 roles (CEO/Director/Gerente/Operador) para 1 persona** — la función real es binaria (estrategia vs ejecución). El cuádruple es andamiaje pedagógico que un operador único no necesita nombrar.
- **"gap = diff TO-BE vs AS-IS"** (`FRAMEWORK.md:109`) — promesa que ningún comando computa (`/gap-audit` compara TO-BE vs *código*, no vs AS-IS). Vende un valor que no entrega.
- **Jerga importada de equipos:** WSJF, SPIDR, INVEST, MECE, rolling-wave — vocabulario de PMs de equipos grandes, en un contexto de uno. (Linear: *"Don't invent terms — confunden"*.)

> **Importante (la autocrítica lo blindó):** NO aligerar el shard quitando zonas. Las 4 zonas selladas son el mecanismo source-vs-derived; cada shard cabe en <2 min (cumple "Just Barely Good Enough"). Lo que sobra es **el agregado** (17 archivos + el status sin señal + el vocabulario), no la pieza.

---

## 4 · La sobre-ingeniería concreta (por gravedad)

1. **`/overview` es el eslabón frágil.** Re-deriva *toda* la estrategia en-contexto cada corrida (26 menciones de "derivar/juicio/síntesis/secuenciar" en 92 líneas · 6 principios de priorización re-aplicados sobre ~7 fuentes difusas) y termina en una sobreescritura destructiva obligatoria **sin una sola atadura a tierra**. *La complejidad del juicio ES el vector de alucinación:* máxima superficie de error por mínimo valor.
2. **El eje Fase→Objetivo es ceremonia sobre un grafo uniforme.** Con 17/17 `parcial`, el topological-sort y los milestones operan sobre un grafo casi plano. El valor real ("qué construir") ya está priorizado y verificado en `gaps.md` (Tier 0/1/2). El OVERVIEW lo re-empaqueta en 4 fases inventadas + un story-map ASCII sobre flujos fantasma.
3. **El board de 5 columnas para 1 persona** (Projects + `board.json` + 2 hooks + Action + setup de 8 pasos con un footgun que ya borró el status de 19 items). Un kanban responde *"¿en qué trabaja cada persona?"* — pregunta vacía para uno. El estado real ya vive en: branch activo + último plan + `gh issue list`. *(Los issues/milestones se conservan; lo que se poda es el board.)*
4. **Doctrina sin operativa (3 instancias medidas):** el **glosario** tiene 3 escritores y **0 consumidores**; *"gap = diff TO-BE vs AS-IS"* nadie lo computa; la **doctrina de testing** (`CODEBASE-GUIDE §7-9`) que `/implement` nunca enforce (ver §5).
5. **Comandos solapados (por confesión propia):** `synthesize`+`distill` se autodeclaran *"mismo motor, una plantilla, dos llenadores"*; `/validate` duplica la Fase 3-4 de `/implement` (el "gate redundante" que `§11.6` condena); `audit` ⊂ `gap-audit` en brownfield (`.claude/audit.md` quedó huérfano).

---

## 5 · La deuda que el agentic coding *mismo* genera (tu caso de testing)

**¿Es inherente? SÍ — por construcción, y el repo lo prueba.** El agente optimiza el **proxy "cobertura"** (Ley de Goodhart — la formulación canónica es de **Strathern, 1997**: *"cuando una medida se vuelve objetivo, deja de ser buena medida"*) y es **juez sesgado de sus propios verdes** ("más tests = más seguro"). **No se contiene con doctrina** — y la prueba más fina es que **la doctrina sana YA está escrita** (`CODEBASE-GUIDE §7-9`: pirámide de Fowler con el "ice-cream-cone" nombrado, anti-auto-test-bias, CI por capas), pero vive en un doc **on-demand que `/implement` y `/validate` NUNCA enforce**. Es la **3ª instancia** del propio fallo del framework: *doctrina sin operativa = prosa muerta*.

**Evidencia medida en el producto** (viola `§8` entero):
- **Pirámide invertida:** ~127/248 archivos de test (~51%) tocan DB/Prisma/RLS/seed; solo **4** etiquetados `*.integration`, **0** `*.e2e`. Los ~123 "integration disfrazados de unit" corren en el `pnpm test` default.
- **No-hermético por un archivo:** `vitest.setup.ts:21` hace `throw` si falta `DATABASE_URL` **para toda la suite** → hasta un test de Zod puro (clinic-schema, "pure, no DB") exige Postgres vivo. El `--no-file-parallelism` es el impuesto directo: serializan porque comparten un seed mutable.
- **Over-specification stale:** clinic-schema pinea inputs congelados; el schema sumó `botLocale` requerido → 4 tests rompen con `invalid_type` **sin que haya bug**. Testea forma volátil, no el invariante.
- **CI rojo crónico:** tu memoria documenta "~48-50 fails tolerados" → el build dejó de comunicar; el auto-merge de `/push` está roto por diseño mientras el default sea DB-acoplado. (Google **auto-revierte** el commit que rompe el build — el rojo es emergencia, no estado tolerable.)

**El fix es OPERATIVO, no doctrinal:**
- **Hook `PostToolUse(Write|Edit, *.test.ts)`** que **rechaza** el escrito si importa `PrismaClient|@org/db-schema|getPrisma|withRLSContext|runWithTenant` y el archivo NO matchea `*.integration.test.*`. El agente **físicamente no puede** crear un unit que toca DB. (Goodhart no se contiene pidiendo cuidado; solo con un gate que el agente no puede juez-ear.)
- **Separar carriles** — y acá la autocrítica encontró algo clave: **los `vitest projects` YA EXISTEN** (`vitest.config.ts`, gate/quarantine). El arreglo NO es "crear estructura de projects" (eso sería over-engineering por no leer el config) — es **mover el `throw` de `vitest.setup.ts:21`** al setup del carril DB-only y re-cortar el gate **por hermeticidad** (DB vs no-DB), no por pasa/falla. Re-etiquetar los ~123 es incremental, no big-bang.
- **`/validate` mide el CI:** falla si el conteo de rojos sin-tracking sube respecto a baseline. El principio de Google (auto-revert) en versión solo-dev.

> **Higiene de citas** (vos validás "investigando estándares" — una cita falsa te descalifica): la frase *"Write tests. Not too many. Mostly integration"* es de **Guillermo Rauch** (2016), **no de Kent C. Dodds**. **NO** cites "1% de flakiness de Google" como umbral (es folklore; Google observó 1.5% de runs / 16% de tests, no como cutoff). Sobre LLMs y tests: no afirmes que "duplican la lógica" (hay evidencia en contra); sí *"matan una minoría de mutantes / no generan inputs de borde"* (arXiv 2406.18181, ~47% de defectos). Y el *"~19% de over-specification"* (`FOUNDATIONS.md:118`) cita un paper que mide 20% para **under**-specification — bajalo a afirmación cualitativa.

---

## 6 · El camino simple (la propuesta — con la advertencia del crítico encima)

**Primer principio:** el proceso escala con las **personas** (=1+IA ≈ cero coordinación); el **contexto** escala con el producto. La poda cae **100% sobre la capa de coordinación-de-personas**, **0% sobre la de contexto** (shards, `/prime`, `/clear`, `/distill`, el grafo — el moat).

**Comandos: de 14 a ~8 núcleo + 2 utilidades**
- `/synthesize` → **colapsa en `/distill --to-be`** (mismo motor, por confesión propia).
- `/audit` → **colapsa en `/gap-audit` modo "sin-visión"**.
- `/validate` → **se pliega como sub-fase final de `/implement`** (elimina el gate redundante).
- `/commit` + `/push` → **`/ship`** (un acto para el flujo solo-dev del 90%).
- Núcleo resultante: `/discover · /distill · /gap-audit · /overview · /breakdown · /plan · /implement · /ship`. Utilidades on-demand: `/prime · /review`.

**`/overview` reescrito y anclado:** recolectar `gaps.md` (en brownfield es **contrato**, no sugerencia) + `gh issue list` + `git log` → existence-check de slugs → emitir **solo 2 secciones**: 📍 *Por dónde voy* (el próximo objetivo del Tier más alto sin issues) + 🛠️ *En vuelo* (estado real). **Tirar** Fase→Objetivo, milestones y el story-map ASCII.

**Importar de los estándares (principios, no mecanismos):**
- De **Linear**: *momentum/cadencia* + *"decide and move on"* como **regla** — ataca de frente tu patrón documentado de *loop de visión vs construir*. (Linear gestiona el mismo dominio con ~10 principios en prosa y **cero comandos custom**.)
- De **Shape Up**: el **appetite** — un presupuesto de tiempo *antes* de diseñar (*"a number first, then a design"*). Es la operativa exacta del "scope mínimo del piloto" que hoy es solo advisory.
- **Podar la jerga** (WSJF/SPIDR/INVEST/MECE) → su intención en 1 frase (*"lo más incierto/valioso primero"*, *"cortá por valor, no por capa"*).

**La "vista de un vistazo" que extrañás — pero bien:** tu nostalgia es **selectiva**. El `agentos-v1-execution.md` ligero (126 líneas) que recordás con cariño era la *excepción*; el modelo viejo real era `agentic-os-v1.md` de **155 KB + un numbering-registry de 114 KB + 27 commits "closure ceremony"** — insostenible por ritual. El shard nuevo está **mejor** diseñado. Lo que perdiste no es el shard, es la **vista de ejecución consolidada**. La autocrítica fue clara: **NO construyas un `MAPA.md`** (otro archivo derivado que mantener, con `status` que hoy vale 1) — hacé que **`/prime` imprima la tabla on-demand** (`pieza | status | deps | #deuda`), efímero, cero archivo, cero "quién lo regenera". *(Vos ya borraste el `INDEX.md` viejo justamente porque un derivado-a-mano se pudría.)*

### ⚠️ La advertencia del crítico (que comparto): `proposalIsSimpler = False`

El crítico —en voz de Linear/Shape Up— dictaminó que **el paquete grande NO es más simple**: achica el núcleo pero **engorda la periferia** (un `MAPA.md`, hooks de front-matter, `deps_in` derivado, fast-path como carril, flag-modal en `/distill`) — varios son **mecanismos nuevos**, violando el propio litmus *"¿construir un mecanismo?"* que el framework esgrime contra el board.

**La consecuencia operativa — separá en dos:**

| Hacé YA (chico · cierra los incidentes) | Diferí (higiene legítima · SEPARABLE) |
|---|---|
| El hook verify-before-write (~20 líneas) | Colapsar comandos 14→8 |
| El existence-check en `/overview` | Binarizar `status` · derivar `deps_in` |
| `git checkout HEAD -- OVERVIEW.md` | Podar jerga · consolidar FRAMEWORK↔FOUNDATIONS |
| El hook anti-DB-en-unit + mover el `throw` | Appetite · cadencia · `/ship` |

> *"No mezcles el fix urgente con la refactor de framework, o el batch grande se vuelve la próxima ceremonia que el documento dice combatir."* Y lo especulativo (hook de front-matter, `deps_in` derivado) → **esperá la 3ª ocurrencia**, no lo construyas hoy para un grafo de 17 nodos que cabe en la cabeza.

---

## 7 · Preguntas abiertas (las decisiones son tuyas)

1. **¿El hook bloquea duro o exige backup+diff y deja pasar?** El bloqueo duro friccionaría la regeneración legítima de derivados (`/overview` reescribe por diseño). Propuesta: permitir si el archivo fue Read en el turno + backup automático; denegar solo si no fue leído.
2. **El existence-check** asume que todo slug debe existir — pero un objetivo *a futuro* puede referenciar un flujo aún-no-creado. Propuesta: en greenfield advierte; en brownfield (con `gaps.md`) bloquea.
3. **¿La separación unit/integration es Tier-0 bloqueante** (el auto-merge de `/push` está roto hasta entonces) **o se shippea incremental?**
4. **¿Colapsar comandos ahora o después del piloto?** Es higiene, no acerca al cliente pagador — candidato a diferir.
5. **El flag-modal en `/distill`** ahorra un archivo pero agrega una decisión en cada uso ("¿qué zona?"). Para un director, *dos verbos con nombre claro* pueden ser más simples que *un verbo con flag*. Trade-off real, no win limpio.

---

## Cierre — el meta-punto

El framework **acertó en lo difícil** (la pila de 3 capas, el shard que ancla al código, source-vs-derived, determinístico>advisory) y **se excedió en lo fácil** (ceremonia de coordinación para un equipo que no existe). El diagnóstico es fuerte y verificado; **lo accionable urgente es chico** (un hook + un check + un `git checkout`); **lo demás es decisión tuya, no más construcción.**

Y el cierre honesto que pide tu propio aprendizaje (*construir vs loop de visión*): este doc **es** meta-trabajo. Se justificó porque los errores estaban **corrompiendo trabajo de producto real** (la migración D7 de `#11`, el `OVERVIEW` que te miente al decidir). Hechas las 3 acciones del §1, **el sistema queda a prueba de su propio failure mode** — y toca volver a construir el bot que cobra.

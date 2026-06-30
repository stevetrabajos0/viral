# workflow — cómo se TRABAJA

> Cómo se lleva el código del cambio al merge: brownfield, git, testing (la forma de la suite), CI, entorno, y trabajo paralelo.
> Patrones **universales**; el detalle del stack lo ajusta `/discover`.
> Hermano de `code-patterns.md` (cómo se ESCRIBE el código).

---

## §1 · Adoptar en un codebase existente (brownfield)

Un proyecto que ya existe (sobre todo caótico) se adopta distinto a uno nuevo.

- **Esencial vs accidental.** El producto puede ser **legítimamente complejo** (esencial — viene del problema, Brooks) sin que la implementación sea sobreingeniería (**accidental** — auto-infligida: abstracciones para futuros que no existen, capas de más). **Cortás lo accidental, no lo esencial.** `/audit` señala los candidatos; **vos decidís con la visión.**
- **Red de seguridad — characterization tests.** Antes de refactorizar código legacy, escribí tests que capturan su comportamiento **actual** (no validan que esté bien — documentan *qué hace*, para no borrar fixes viejos sin querer). **Con agentes son el GATE, no un adorno:** behavior-preservation se **valida** (los characterization verdes prueban que el comportamiento no cambió), no se **asume** — es el modo de falla #1 del refactor agéntico.
- **Refactor incremental — Strangler Fig.** Una pieza a la vez, reversible. **Nunca un big-bang.** Las features nuevas nacen alineadas a `code-patterns`; el código viejo se migra **cuando lo tocás**, más los refactors de fundación priorizados.
- **Seams + context map.** Aislá la pieza (creá un seam) y leé el context map: qué otros dominios dependen → **qué no romper.**
- Un refactor **es un slice como cualquier otro** (`/reality-check` lo corta → `/shape` → `/plan` → `/implement`). **No hay comando `/refactor`.**
- **Un sombrero por diff** (Beck · "two hats"): un commit/PR cambia **estructura** (refactor) **o** comportamiento (feature/fix), **nunca las dos juntas** — los agentes lo violan ~54% (refactorizan como efecto colateral, ensuciando el diff y el review), así que es guardarraíl explícito. El PR de refactor **declara su intención** ("solo estructura") y es self-contained.
- **El agente refactoriza low-level; vos dirigís el high-level.** Los agentes rinden en rename/extract/tipos pero fallan en refactor **arquitectónico** (medido) → la dirección (qué pieza · contra qué visión) la curás vos; el agente ejecuta las tajadas.
- **Las reglas de arquitectura van en el loop de verificación del agente, no solo en CI.** Si la frontera/contrato está en el comando que el agente corre tras cada cambio, **se autocorrige**; si solo vive en CI post-PR, nunca la aprende. *(El PRINCIPIO va acá; el mecanismo —reglas ejecutables / fitness functions— lo arma el proyecto vía `/discover`.)*

---

## §2 · Git workflow (GitHub Flow)

Una **rama corta por unidad de trabajo** (issue) → commits atómicos con [Conventional Commits](https://www.conventionalcommits.org/) cerrando su issue (`Closes #N`) → **PR como gate** → merge → borrar la rama. Ramas viven **<1 día**; integrá rápido.

**El PR no es para revisión de pares** (vale incluso siendo dev solo). Su valor real es triple:
1. **Gate de CI** — corre los checks automáticos sobre el diff, sin que esperes.
2. **Self-review** — leés el diff antes de mergear. Especialmente valioso cuando el código lo escribió la IA: el autor no es juez suficiente.
3. **Trazabilidad** — la cadena issue → branch → PR → commits queda como historia auditable.

Cambios **triviales sin lógica** (typo, doc, bump de config) pueden ir directo a `main` con CI verde. Para todo lo que tenga lógica: branch + PR.

> **Litmus:** `main` siempre debe poder buildear y deployar. El PR + CI es lo que lo garantiza.

---

## §3 · Estrategia de testing (la forma de la suite)

*(Cómo se escribe un buen test individual → `code-patterns §5`. Acá: la forma del conjunto.)*

**La pirámide** (Fowler) / **el trophy** (Dodds): muchos tests **rápidos** (unit + integración), pocos **lentos** (E2E). Si tu suite tarda minutos por cada cambio, invertiste la forma — el *ice-cream cone* (todo E2E) es el anti-patrón. El peso cae en **integración** (lo que más se rompe de verdad), no en unit triviales ni en E2E frágiles.

Qué test corre en qué capa lo define el **CI por capas** (§4): los rápidos bloquean el merge, los lentos avisan.

---

## §4 · CI por capas (required vs optional)

No todos los checks son iguales. Separá tu CI en dos capas:

- **Capa rápida — `required` (bloquea merge):** lint + type-check + unit tests + integración corta + el oráculo de characterization. Verde en **<2 min**, **estable** (nada flaky). Esta es la única capa que `--auto` debería esperar.
- **Capa lenta — `optional` (avisa, no bloquea):** integración contra DB · E2E · tests con servicios externos. Lento, puede tener flakiness (timeouts, drift de entorno). El owner lee los rojos como **señal**, no como bloqueo.

**Por qué:** la flakiness de la capa lenta no debe paralizar el flujo. Si un test de integración rompe por una conexión caída, no querés que bloquee el merge de un cambio de TypeScript. La capa lenta es **early warning**, no gate.

**Implementación:** depende del proveedor de CI. En GitHub Actions: marcá los workflows lentos como `continue-on-error: true`, o ponelos en un workflow separado **no listado en branch protection**. Configurá las required checks de branch protection con solo la capa rápida.

> **Litmus:** ¿un cambio de TypeScript chico se bloquea por un test de DB caído? Si sí, no tenés CI por capas — corregí.

---

## §5 · Entorno como código (no acumular drift)

Tu **entorno de dev** (base de datos, fixtures, mocks) debe ser **reseteable desde scripts del proyecto** — no acumular drift manual con el tiempo.

**Patrón:**
- Un comando único (ej. `pnpm dev:reset` o equivalente) que: aplica todas las migraciones desde cero, siembra fixtures conocidos, regenera mocks. **Idempotente y rápido.**
- Si tu suite empieza a fallar por "drift de entorno" (índice faltante, schema desincronizado, mock atrasado), **primero reseteás el entorno**, después diagnosticás. No parchear a mano (eso crea más drift).

**Por qué:** el drift es el origen #1 de tests "flaky" en proyectos con DB real. Si tu dev no es reseteable, cada vez que algo falla, dudás si es código o entorno. Con el reset disponible, descartás el entorno en segundos.

> **Litmus:** ¿podés recrear tu entorno de dev desde cero en <5 min? Si no, sos prisionero del estado actual.

---

## §6 · Trabajo paralelo (multi-session)

Hay **2 modos** según etapa del proyecto · elegí UNO:

| Modo | Cuándo | Pros | Cons |
|---|---|---|---|
| **§6.1 · Same-tree multi-session** (más simple · default solo-dev pre-PMF) | 1 dev · ship rápido > governance · 2-3 features paralelos disjuntos | Cero `cd` · cero tools nuevas · cero setup · push directo a main | Sin aislamiento (file collisions posibles · push race · main roto afecta todas) |
| **§6.2 · Multi-worktree aislado** (más complejo · team post-PMF) | 2+ devs · CI confiable · features de semanas · governance estricta | Aislamiento total (file · branch · port · DB) | Friction operativa (cd manual · disk × N · port collision · Vercel × N) |

### §6.1 · Same-tree multi-session (más simple · solo-dev pre-PMF)

**Modelo:** 1 working tree (main) · N terminales · N sesiones Claude · trabajo en archivos disjuntos · commits directos a main.

**Cómo:**
1. Abrís N terminales (2-3 max realista).
2. En cada una: `cd <repo> && claude`.
3. Dentro de cada Claude: `/implement .agents/plans/<N>-<slug>.md`.
4. Trabajan archivos disjuntos · commitean atómico · push directo a main.

**Las 5 disciplinas no-negociables** (sin estas · es caos):
1. **Verificar boundaries disjuntas ANTES** de lanzar (las 3 features NO tocan mismos archivos · evitar `prisma/schema/*` simultáneo si 2 lo necesitan).
2. **`git add <archivos específicos>`** (NUNCA `git add .` · sino agarrás cambios de otras sesiones).
3. **`git pull --rebase origin main` ANTES de cada push** (evitar non-fast-forward race).
4. **Lint/test/build local OBLIGATORIO antes de commit** (main debe estar siempre verde · si rompés · todas las sesiones sufren).
5. **Commits frecuentes y chicos** (reduce ventana de colisión).

**Cuándo SÍ funciona:**
- Features con boundaries disjuntas (escalación · contactos · runtime · DB · etc.)
- CI rápido (<5 min) o local-first validation
- Solo-dev o team de 2-3 con coordination informal
- Pre-PMF · velocidad > governance

**Cuándo NO funciona:**
- Features que tocan archivos comunes (refactor cross-cutting · cambios de schema simultáneos · `package.json`)
- CI lento (>10 min · main roto = problemas)
- Tests flaky
- Team grande (>3 devs) sin coordination
- Post-PMF con clientes pagando (main roto = downtime)

**Ceiling realista:** 2-3 sesiones paralelas. Más = coordination overhead > ganancia (validado DORA 2025).

---

### §6.2 · Multi-worktree aislado (más complejo · team post-PMF)

**Modelo central · "1 agente = 1 dominio = 1 worktree = 1 DB aislada":** la unidad de paralelización es el **dominio**, no el issue suelto. Un agente trabaja todos los issues de SU dominio en su worktree, con su DB aislada. **NO múltiples agentes en el mismo dominio** — un dominio en cambio activo es UNA cosa, no la fragmentes.

### Escalera de niveles (cada uno con distinto prerequisito)

| Nivel | Qué se paraleliza | ¿Toca DB? | Prerequisito | Habilitado |
|---|---|---|---|---|
| **L1** | `/reality-check` de N outcomes (corta slices) | No | Casi ninguno (worktrees opcionales) | Inmediato |
| **L2** | `/plan` de N slices independientes | No | Lo mismo · solo lectura | Inmediato |
| **L3** | `/implement` de N issues que **no tocan DB** | No | Worktrees + boundaries de archivos disjuntos | Inmediato con worktrees |
| **L4** | `/implement` de N issues que **tocan DB** | Sí | Todo lo anterior + **DB isolation** | ✓ con `w.sh --db` (DB local por worktree) |

**Insight:** L1 y L2 se paralelizan **inmediatamente** (solo leen). L3 con worktrees + `.worktreeinclude`. **L4 ya está habilitado** — cada worktree levanta su DB **LOCAL** aislada (Postgres/Docker o SQLite · gratis · `wt_db_setup` en `hooks.env`), sin branching cloud de pago.

**La regla que protege el cerebro · construcción paralela, papeleo de vision SERIAL.** Los worktrees aíslan el CÓDIGO, NO los docs de vision (`decisiones.md`, los shards) — son estado compartido. Si N agentes los tocan en paralelo → conflicto de merge (el "decisiones.md contaminado" del dogfood). Por eso: en el worktree `/implement` escribe **solo código + tests**; el `/distill` + el `/synthesize` se corren **post-merge en main, de a uno** (`protect-vision` ya empuja ahí). Y `/reality-check` se corre en **main** (no en un worktree · su `verificado_en` usa el HEAD del cwd).

### Antes de lanzar · el CHECK de paralelización (`parallel-plan.sh`)

**Qué se paraleliza se decide por ARCHIVO, no por pieza.** `parallel-plan.sh <planes>` cruza la sección "Archivos a tocar" de los planes: **disjuntos** (cero archivos comunes) → PARALELO (worktree c/u) · los que **comparten un archivo** → SECUENCIAL (pisan el mismo → conflicto de merge al rebasear). Cierra el gap: **"libre" en el tablero (`orden-tablero.sh`) es ORDEN —sin dependencia—, NO paralelizable** — dos slices del mismo subdominio con archivos disjuntos SÍ se paralelizan; dos que comparten el editor, no (el caso real 2026-06-18: 4 slices de skills, todos pisando `procedure-editor.tsx`). Marca los que tocan DB (⚠ · van L4). Lo corre `/plan` al cerrar (vista de lote) + `/implement` Fase 2 (backstop).

### Armar el worktree · `w.sh` (el "cero manual")

`w.sh <N>` arma el worktree listo en UN comando: `git worktree` + branch + copia los `.worktreeinclude` + install de deps + **puerto único** (derivado del nombre · evita el choque al correr 2 apps). Lee del `hooks.env` el cómo del stack: **`wt_install`** (ej. `pnpm install`) · **`wt_port_file`** (ej. `.env.local`) · **`wt_port_base`** (ej. `4000`) · **`wt_dir`** (default = hermano del repo). Sin esas claves degrada (worktree+branch · avisa qué saltó · nunca rompe). **DB aislada:** `w.sh <N> --db` levanta la DB LOCAL del worktree (vía `wt_db_setup` del `hooks.env` · Postgres/Docker o SQLite · puerto-db único) → los slices que tocan migraciones SÍ paralelizan. **Invisible (opcional · `wt_db_auto` on):** el hook `SessionStart` (`prepare-worktree.sh`) prepara la DB sola al abrir la sesión en el worktree — "no se siente" · **OFF por default** (gateado · no cambia nada para quien no lo prenda). **Limpieza:** `w.sh --teardown <N>` / `--teardown-all` borra worktree(s) + su DB local (anti-huérfanos). Automatiza el checklist de abajo.

### Cómo lanzar

```bash
claude --worktree <dominio> --bg
```

Por cada agente · **staggering 1-2 segundos entre launches** (los servidores tienen burst limits — lanzar 5-6 sesiones simultáneas en bulk falla).

### Ceiling práctico · 3 agentes para empezar, 5 techo realista

No por límite técnico — por **review bandwidth humana** (cada agente produce un PR a revisar) + burst limits del servidor. Anti-patrón: lanzar 10 a la vez.

### Checklist de aislamiento (L3 en adelante)

- **`.worktreeinclude`** (archivo en root, sintaxis gitignore) copia `.env`, secrets, etc. a cada worktree.
- **Ports secuenciales** en dev servers (5174, 5175, 5176, …) — declarado en el `CLAUDE.md` del proyecto.
- **DB schema/branch por worktree** — solo necesario en L4 (ver más abajo).

### Routing de modelos

- **Workers (`/implement`)** → Sonnet o Haiku (más baratos, throughput más alto).
- **Razonamiento arquitectónico (`/plan`)** → Opus.
- Multi-agente cuesta ~15× más tokens — **no derroches Opus en ejecución**.

### Manejo de dependencias entre frentes

| Tipo de dep | Ejemplo | ¿Paralelizable? | Estrategia |
|---|---|---|---|
| **Leve** · B estable, A consume su API | A usa un port estable de B | ✅ Sí · A trabaja contra la API estable | Sin preparación |
| **Fuerte** · B en cambio activo, A depende de cómo termine | A usa una API que B está rediseñando | ⚠️ Solo con **"contrato primero"** · definir API/tipos antes · ambos trabajan contra el contrato | Sino → secuencial |
| **Bidireccional** · A y B se afectan mutuamente | Refactor cross-cutting | ❌ No paralelizar · 1 frente · 1 agente | Secuencial siempre |

El framework detecta esto vía el **grafo de deps** de los shards + las deps entre issues. El orden topológico sale del grafo — **lo desbloqueado va primero**.

### Subdominios del mismo dominio · NO es el default

- **Default seguro:** paralelizá entre **dominios distintos** (boundaries amplias · conflictos raros).
- **Excepcional:** subdominios maduros con API pública estable y **sin overlap de archivos comunes** del dominio (el `index.ts` o equivalente es punto de conflicto típico).
- **Anti-patrón:** subdominios del mismo dominio **en cambio activo simultáneo** → siempre secuencial.

### Estrategia "contrato primero" (para deps fuertes)

Cuando dos frentes paralelos comparten una API en cambio, **acordá el contrato antes** de lanzar los agentes (los tipos · los métodos · qué expone B). Ambos trabajan contra ese contrato. Es el patrón estándar de microservicios + DDD aplicado a coordinación multi-agente.

El framework ya lo hace issue-por-issue en `plan.md` Fase 1 PARSE (*"lo `EXISTING` lo respetás · pin-eá su contrato"*); en paralelización **se eleva a contrato entre dominios**.

### DB isolation (solo necesario en L4)

**Un solo proyecto** del proveedor (Supabase, Neon, RDS, etc.); el aislamiento es **dentro** del proyecto. **Tres opciones** según el stack:

- **A · Schema por worktree** — `DATABASE_URL?schema=worktree_X` · mismo cluster, distintos namespaces. Más barato, requiere migrations por schema al crearlo.
- **B · Database branches** — feature del proveedor (Supabase Branching, Neon). Aislamiento total, suele requerir plan paid.
- **C · Postgres ephemeral local** — Docker compose por worktree. 100% aislado, mayor overhead de inicio.

**Regla operativa cuando L4 aún no está resuelto:** trabajos que tocan DB van secuenciales; los que no tocan DB se paralelizan en L1/L2/L3. La escalera permite empezar inmediatamente sin esperar la pieza pesada.

### Discipline de cierre

- Cada worktree corre `/push --auto` → su PR se mergea solo cuando CI verde.
- Antes de lanzar el próximo worktree, **rebasear contra `main` actualizado** (evita conflictos de merge acumulados).

### Cuándo NO paralelizar (anti-patrones)

- Issues con deps cruzadas no resueltas.
- Review queue saturada (más PRs en cola de los que podés revisar).
- Changes triviales (overhead de coordinación > ganancia).
- Múltiples agentes en el mismo dominio.

> **Litmus:** ¿podés explicar qué hace cada agente sin solaparte? Si sí, son frentes paralelos. Si no, es un solo frente · 1 agente.

### Stacked PRs · para deps secuenciales (cuando paralelización pura no aplica)

Cuando un outcome tiene slices con **deps fuertes en cascada** (ej. los slices `#14 → #15 → #16 → #17` del mismo outcome), §6 dice "secuencial". El patrón **stacked branches** (estándar Graphite, Sapling, Phabricator) acelera el flujo SIN paralelizar:

```
#14: feature/14-characterization   ← branch desde main
#15: feature/15-adapter-reads      ← branch desde feature/14, NO main
#16: feature/16-adapter-writes     ← branch desde feature/15
#17: feature/17-drop-legacy        ← branch desde feature/16
```

Cada PR depende del anterior · trabajás los 4 **en paralelo** (cada uno en su worktree) contra el **contrato pin-eado** del anterior · cuando #14 mergee a main, #15 se rebasea sobre main, mergea, y así en cascada.

**Setup operativo (lo hace `/implement` al arrancar · la dep ya la anotó `/shape` en el issue/plan):**
```
/implement <plan-14>   → crea worktree desde main · branch feature/14-...
/implement <plan-15>   → detecta "Depende de #14" (del plan) · crea worktree desde feature/14
/implement <plan-16>   → desde feature/15
/implement <plan-17>   → desde feature/16
```

**Cierre en cascada:** mergeás #14 → en el worktree de #15 hacés `git rebase main` → mergeás #15 → en el de #16 hacés `git rebase main` → así sucesivamente. `/push --bg` orquesta cada eslabón cuando le toca.

**Limitación honesta:** los conflicts en cascada son inherentes al stacking. Graphite tiene `gt sync` que automatiza el rebase de toda la stack; con git nativo es manual pero predecible.

**Cuándo SÍ vale stacking:**
- Epic con **3+ hojas** que comparten arquitectura (refactor incremental típico).
- Cada hoja es chica (1-2 días); si son grandes, considerá colapsar a 1-2 issues.

**Cuándo NO vale:**
- Deps **bidireccionales** (A y B se afectan mutuamente) → 1 frente, 1 agente.
- **<3 hojas** → secuencial puro (un branch tras otro desde main) es más simple.
- **Hojas paralelas independientes** (no en cascada) → paralelizá sin stacking (§6 normal).

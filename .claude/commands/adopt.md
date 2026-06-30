---
description: Instala el framework en un codebase que YA existe — detecta el punto de partida (visión propia en formato viejo / otro framework / solo código) y reconcilia el modelo (generadores + piezas + grafo + conformance) con lo que el proyecto ya tiene. Un comando, tres ramas (Fase 0 elige). Rama MIGRAR viva (fase 1); derivar-de-0 y adoptar diseñadas pero diferidas.
argument-hint: [scope] (vacío = el proyecto entero · una ruta para acotar en un monorepo)
---

# /adopt — instalar el framework en un codebase existente

**Input:** un proyecto que **ya existe** —con visión del framework en formato viejo, con otro framework agéntico, o solo código— + opcionalmente un scope.

**Drift del modelo (computado · vacío/AVISO = no hay visión del framework → rama derivar-de-0):** !`.claude/scripts/lint-graph.sh 2>&1`

Derivás el modelo del framework (generadores + piezas + grafo + conformance) desde lo que el proyecto **ya tiene**, eligiendo la rama según el punto de partida. Es el comando de **ADOPCIÓN** — el que hace que el framework sirva en **cualquier** proyecto, no solo en los que arrancás de cero. **Hermano de `/discover`:** discover diseña *del problema* (ideal-primero, ciego al código); `/adopt` parte *de lo que existe* (as-is-primero — el código, + la visión previa si la hay) y entrega a `/synthesize`+`/reality-check`.

## Principio rector — la división descriptivo / normativo (5º research)

**Lo descriptivo se deriva; lo normativo se cura — y el curado ES el producto, no el peaje.**
- **DESCRIPTIVO** (lo que el código *hace*: grafo de dependencias, clusters, co-cambio, formato) → **automatizable**. Derivalo a escala (fan-out · script · sin pedir juicio acá).
- **NORMATIVO** (lo que *vale*: core-vs-supporting, intención-vs-deuda, el nombre/valor de cada generador) → **juicio HUMANO irreducible** (no vive en el código · depende de la estrategia del negocio · architecture recovery automática da MoJoFM 38–59% · los LLMs sobre-fragmentan).
- **El curado focalizado es el OUTPUT de valor:** lo irreducible-de-automatizar = donde el dueño aprende su arquitectura (deja de ser amateur). Son **el mismo conjunto**.

> **El curado por TENSIÓN, no por veto.** En los puntos normativos, **NUNCA** presentés un borrador-terminado a aprobar (el veto pasivo construye comprehension debt · <40% comprensión · y el borrador "con autoridad de producto terminado" induce *automation complacency* — ironía de Bainbridge). Presentá **la tensión** (*"cohesión dice juntar, acoplamiento dice separar — ¿cuál gana y por qué?"*) y **obligá a articular** (el modo «diseño técnico educado» de `discover §②` · >65% comprensión). El dueño decide; vos exponés la decisión, no la tomás.

> **Línea roja:** `/adopt` **orquesta** (reusa `/audit`, `/discover`, `/synthesize`, `/reality-check`, `lint-graph`) — **no duplica** su lógica. **NUNCA re-deriva la visión existente desde el código** (el as-built pisaría el by-design · perderías el juicio destilado). En modo migrar **PRESERVA** el contenido normativo, migra solo el **formato** + re-deriva el **as-is**. Trabaja sobre **diff + confirmación** (no escribe sin OK del dueño). NO escribe código, NO crea issues.

## Fase 0 · Detectar el punto de partida

Determinista (el drift inyectado ↑ ya te dice si hay visión). Los casos **NO son excluyentes** (un proyecto puede mezclar) → **ingerí toda la evidencia que haya**; el árbitro binario de seguridad es *"¿hay visión propia que proteger?"*.

| ¿Qué encontrás? | Rama | Estado |
|---|---|---|
| `docs/vision/` del framework (areas/outcomes + piezas) en formato viejo | **MIGRAR** — preservar visión · migrar formato (→ `areas/`) · re-derivar as-is | **viva (fase 1)** |
| Otro framework (spec-kit, `.cursor/`, `AGENTS.md`, docs ad-hoc) | **ADOPTAR** — leer sus specs como *evidencia* + derivar | diferida (fase 3) |
| Solo código, nada más | **DERIVAR-DE-0** — todo del código | diferida (fase 2) |

**Anunciá la rama detectada** (el dueño sabe en qué fase está), luego seguí su sección.

---

## Rama MIGRAR — fase 1 (VIVA)

El proyecto tiene visión **válida** del framework pero en **formato viejo** (el *model-drift*: el motor evolucionó, los shards no). Reconciliás el formato + el as-is **preservando el juicio normativo**. Es el caso de **agentos/studio**, y el **subconjunto seguro** del mecanismo (no re-deriva nada · solo reconcilia lo que envejeció). Cuatro pasos:

### 1 · Detectar el drift
El `lint-graph` inyectado ↑ ya reportó el model-drift como **INFO**: generadores con `tipo:` viejo, aristas con `contrato:` sin `patron:`, y los `kite-suspect`. Es el *"¿qué quedó en formato viejo?"*. Leelo — es tu lista de trabajo.

### 2 · Sweep mecánico (lo descriptivo · sin juicio)
Corré **`.claude/scripts/migrate-format.sh --dry-run`** → mostrá el diff al dueño → con OK, **`--apply`**. Quita los `tipo:` viejos (poly-jerarquía eliminada en T5 · ruido inerte que ningún script lee). Es lo **barato y determinista** — automatizalo sin pudor (el research: automatizá lo descriptivo agresivo). Idempotente.

### 3 · Reportar los kites (NO re-cortar acá)
**Pasá el test de granularidad por TODOS los generadores** — **no solo los `kite-suspect` del conteo.** El árbitro objetivo es **el cierre transaccional**: *¿el generador se confirma en UN commit/publish atómico (→ sea-level) o en N cierres independientes que rinden valor por separado (→ kite)?* — mirá el **código/conformance** (¿un publish o varios? ¿un evento terminal o varios?), no solo el café *(el coffee-break es el desempate)*. Hay **dos clases de kite** y el conteo solo ve una:
- **Ancho en PIEZAS** (`atraviesa: > umbral` · señal `kite-suspect · piezas`) — pero un **orquestador legítimo** también toca muchas piezas (ej. una conversación que invoca cualquier cosa) → el coffee-break decide, no el número.
- **Ancho en GOALS** (verbo-paraguas: `gestionar-`/`administrar-X` · señal `kite-suspect · verbo-paraguas`) — **empaqueta varios goals con POCAS piezas**, así que el conteo NO lo ve (ej. `gestionar-contactos` = 5 piezas, pero *importar la base* / *segmentar* / *consultar un contacto* son goals distintos). **Foco especial acá** — son los kites que el conteo se pierde, y el subdominio pare sus generadores sea-level.

**Dos chequeos de la decisión 2 (sustantivos/activos · `7º research`), antes de declarar kites:**
- **Falso positivo a descartar — `gestionar-<activo>` singular NO es kite:** el verbo-paraguas también marca la **gestión legítima de UN aggregate root** (`gestionar-skill` · `gestionar-conexion` · un solo recurso **compartido** = generador válido). Distinguí por los **cierres**: `gestionar-<área>` con **varios** cierres independientes = kite (partir) · `gestionar-<activo>` con **un** cierre sobre un recurso compartido = generador (dejar). Árbitro: la **compartición + la cascada** (`discover §②`), no el prefijo.
- **El reverso — un activo compartido SIN generador de gestión:** si una pieza/activo está en el `atraviesa:` de **≥2 generadores** y nadie lo **gestiona** (no existe `gestionar-<activo>`), es candidato a **promover** a generador propio (los demás deberían referenciarlo por ID, no redefinirlo) → señalalo para `/discover`. *(No automático —el grafo no distingue un activo de un mecanismo compartido como el runtime— es juicio · regla de 3 ocurrencias.)*

Por cada kite confirmado, **`/adopt` ORQUESTA el re-corte batch**: invocá **`/discover` en modo RE-CORTE** por cada kite (en secuencia · el dueño elige cuáles tocar) → produce los cortes resolviendo **solo los límites** (¿cuántos generadores? · difiere el interior a la profundización · `discover §②`) → **`/synthesize`** los graba. **Orquestar ≠ ejecutar:** el **juicio** del corte sigue viviendo en `/discover` (adopt lo **invoca**, NO lo absorbe — idéntico a cómo ya reusás `synthesize`/`reality-check`). Meter el juicio del corte DENTRO de adopt rompería su **cohesión** (mezclaría lo mecánico del formato con lo normativo del corte · contra la división descriptivo/normativo del 5º research). El dueño sigue en control: vos detectás los kites, él decide cuáles re-cortar, adopt orquesta la secuencia. *(El re-corte profundo de UN kite también se corre directo con `/discover <kite>` fuera de una migración.)*

### 4 · As-is fresco
Corré **`/reality-check`** → re-deriva el `## Estado` + el `codigo:` de cada generador (el código avanzó desde el último sello · ej. un `CONFORMANCE-VIEJO`). Cierra la migración: el formato y la foto del código quedan al día.

> **El guardrail:** durante la migración la visión normativa (ADRs, decisiones, TO-BE) **se preserva** — solo cambian el formato (paso 2) y el as-is (paso 4). Trabajás sobre **diff + confirmación**. *(El hook `protect-vision.sh` existe como candidato **opt-in** —`vision_protect_re` en `hooks.env`— para blindar lo normativo si el diff+confirmación no alcanza; no está registrado por default · la disciplina: no instalar hooks especulativos.)*

---

## Rama DERIVAR-DE-0 — DIFERIDA (fase 2)

> **Esqueleto · no construida.** Solo código, sin visión que preservar → derivás **todo** del código. El flujo diseñado:
> `FAN-OUT AUDIT` (reusa `/audit` · señales estructurales a escala) → `DERIVAR` un borrador con **confidence-gating** (self-consistency · auto-acepta lo descriptivo concordante, **escala lo ambiguo** · NO un fait accompli) → `CURADO FOCALIZADO` (`/discover` modo brownfield · la tensión, no el veto) → `/synthesize` → `/reality-check`.
>
> **Por qué diferida:** el **extractor de señales determinista** + el **confidence-gating** se construyen **contra un codebase crudo real** (el 5º research: el brownfield universal es la frontera **no resuelta** de la industria 2026 · construirlo en abstracto es especular · MoJoFM 38–59% sin curado). **Hoy el camino manual ya existe:** `/audit` → `/discover` (modo BROWNFIELD CAÓTICO · usa el audit como índice) → `/synthesize` → `/reality-check`. `/adopt` lo formalizará y le agregará el gating.

## Rama ADOPTAR — DIFERIDA (fase 3)

> **Esqueleto · no construida.** El proyecto tiene **otro framework**. Leé sus specs/docs como **EVIDENCIA de intención** (no verdad — pueden estar drifteados del código · el SDD 2026 no resuelve el drift) + derivá-de-0 el resto. Se construye cuando aparezca un caso real.

---

## Output / próximo paso

- **Tras MIGRAR:** el contexto queda en el modelo nuevo (formato migrado + as-is fresco), la **visión normativa intacta**, y los kites **reportados** para re-cortar. Próximo: `/discover <kite>` (re-cortar los que el coffee-break test marcó) · mirá el tablero (`TABLERO.md` · generado · `/reality-check`) · o construir.
- **Tras DERIVAR-DE-0 / ADOPTAR** (cuando existan): el borrador curado → `/synthesize` lo cristaliza → `/reality-check` regenera el report verificado y el tablero (`TABLERO.md`) lo refleja.

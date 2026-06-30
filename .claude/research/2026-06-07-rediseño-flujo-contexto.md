# Rediseño del flujo de contexto — la traza (Fases 1-7 · 2026-06-07)

> **Qué es esto.** El registro consolidado del rediseño que llevó el framework de *"el cerebro miente sobre el código"* a **contexto inteligente y completo en cada momento** para los comandos. Las 4 fases viven dispersas en los comandos/scripts que las realizan; esto es el mapa único: qué se hizo, por qué, dónde vive, con qué commit. **Evergreen** (es traza histórica + el porqué, no as-is). NO duplica la doctrina — `FRAMEWORK.md`/`FOUNDATIONS.md` son el *cómo se usa*; esto es el *cómo se llegó*. Derivado de 3 rondas de deep-research.

---

## 1 · El diagnóstico (el bug raíz, con evidencia dura)

El dueño **nunca corrió `/reality-check`** (lo concibió para refactors · lo sentía ambiguo). Consecuencia, comprobada en dos proyectos reales (`agentos`, `studio`): el campo `codigo:` (el as-is · los símbolos donde vive cada pieza) quedó `[]` en **todas** las piezas **pese a haber código construido y commiteado** (ej. `contacto` con ~2.000 LOC + 4 commits `feat`, pero `codigo: []`). **El cerebro miente.** Y `/breakdown` infería "greenfield" de la **ausencia de `## Estado`** → re-planificaba trabajo que ya existía.

**La raíz era estructural, no de disciplina:** el campo `codigo:` colapsaba dos estados opuestos —UNVERIFIED (*puede haber código, nadie midió*) vs EMPTY-VERIFIED (*confirmado sin código*)— y `/reality-check`, el único que lo poblaba, era *opcional* y se salteaba siempre. Pedir disciplina no funciona (el dueño ya demostró que no lo corre).

Dos fugas más, del mismo análisis: **(a)** la constitución (`decisiones.md`) era un blob plano sin índice ADR↔generador → `/breakdown` leía los 40 ADRs y filtraba a mano. **(b)** el **scope diferido emergente** (descubierto al construir, no en el `TO-BE`) no tenía hogar canónico → se perdía.

## 2 · El to-be — las tres garantías

El norte del dueño: *"contexto inteligente y completo en cada momento para los comandos"*. Se descompone en tres:

- **RELEVANTE** — solo lo que toca a este generador (no los 40 ADRs) → requiere un **índice de gobernanza**.
- **COMPLETO** — nada se pierde (ni el scope diferido) → requiere un **hogar canónico** por clase de info.
- **FRESCO** — el as-is no miente → requiere **invalidación/derivación automática**.

El principio que las une: **cada comando consume el destilado verificado de su predecesor, no el crudo de todos sus ancestros.** El framework ya lo lograba para el grafo de *dependencias* (`deps_out`→`deps_in` derivado); el rediseño lo extendió a la *gobernanza*, el *as-is* y el *scope diferido*.

## 3 · El veredicto de harness (por qué scripts, no más prosa)

La ronda 3 respondió la pregunta del dueño —*¿alcanza con mejorar el contenido del cerebro?*— con un **NO honesto**: el cumplimiento del LLM es **probabilístico**. Un gate de abstención escrito en prosa-markdown ES, por definición, juicio del LLM (que *no* se abstiene solo con contexto insuficiente — alucina con más confianza · *Sufficient Context*, ICLR 2025). Para "en cada momento" hace falta **harness**: código determinista que ensambla el contexto y gatea **como código, no como instrucción**.

La frontera (qué migra a harness): **solo si (1) el LLM falla ahí sistemáticamente Y (2) hay un truth-anchor externo** (un sha, un grep, un exit code). Lo demás se queda en markdown (el juicio · lo único que el LLM hace bien). El puente que conserva el markdown portable: la inyección `` !`<script>` `` (el `.md` conserva el juicio · el script entrega el dato ya resuelto · respaldo: *Natural-Language Agent Harnesses*, arXiv 2603.25723). El límite (afilar = quitar): **~5 scripts pequeños, no un orquestador** (Vercel/ETH/Stripe: el mejor harness es hacer *menos*). El framework ya tenía un pie en harness (`gate-on-stop` para los tests) — el rediseño extendió ese patrón del dominio "tests" al dominio "contexto".

## 4 · Las cuatro fases (el mapa)

| Fase | Garantía | Mecanismo (script/hook/campo) | Commit |
|---|---|---|---|
| **1** | FRESCO · detección | `scripts/freshness.sh` + hook `gate-on-stale.sh` + campo `verificado_en` | `05fb4b5` |
| **2** | RELEVANTE | `scripts/assemble.sh` (bloque GOBIERNA) + campo `gobierna:` en ADRs | `e667dbd` |
| **3** | FRESCO · prevención | el loop `/implement`→`/distill` mantiene `codigo:` write-time · freshness por timestamp | `2c83625` |
| **4** | COMPLETO | `assemble.sh` (bloque DIFERIDO) + `consumidor:`/`Lo desbloquea:` + captura del emergente | `7f2ffa8` |

**F1 · freshness end-to-end.** `freshness.sh` emite un veredicto de 3 estados (SIN-VERIFICAR/STALE/FRESCO/AVISO); el hook `gate-on-stale` (PreToolUse sobre `gh issue create`) **bloquea por construcción** descomponer sobre un cerebro stale. Inyección en `breakdown`/`plan`. Arregló el bug exacto: `/breakdown` ya no infiere greenfield de la ausencia de `## Estado` — recibe el veredicto computado. También: grafía `codigo` (sin acento, alineada con disco).

**F2 · gobernanza inversa.** El ADR declara `gobierna: [piezas]` (la arista directa, escrita a mano una vez); `assemble.sh` deriva la inversa (los ADRs que gobiernan *este* gen) y la inyecta en `breakdown`/`prime` (instrucción en `plan`). De ~43 ADRs a ~4-12. El multi-hop refina/supersede queda en prosa (el agente lo navega). Aditiva: sin `gobierna:` poblado, degrada a "leé decisiones.md".

**F3 · write-back continuo.** El `codigo:` se mantiene en el loop (`/distill`, write-time · ADD/UPDATE de los anchors que el feature tocó, verificados con `git grep`); `/reality-check` deja de ser "único escriba / oráculo ocasional" y pasa a **reconciliador** (recompute + DELETE de muertos + inversas). Regla afinada: la **prosa** de as-is no se escribe (se deriva); el **símbolo** sí (puntero verificable). **Desviación del to-be original:** el truth-anchor de freshness pasó de `verificado_en:<sha>` (baseline) a **derivado por timestamp** (`T_shard >= T_codigo`, committer-date) — porque `/distill` corre *pre-commit* y no conoce el sha futuro; con timestamps, el `codigo:` viaja en el mismo commit que el código → **fresco por construcción** (e inmune al squash). `verificado_en` quedó como *flag* de "reality-checkeado" + auditoría.

**F4 · scope diferido sin pérdida.** `assemble.sh` gana el bloque DIFERIDO (lista el scope que el gen consume · grep `consumidor:` global · match por token contra TARGETS · `Lo desbloquea:` = el cuándo · resurge **PULL** por-comando, no grooming). El scope **emergente** se captura en `breakdown`/`distill` (con `consumidor:` → `Abiertas·deuda`; el recortado-sin-consumidor muere — el `consumidor:` es el filtro de admisión, evita el icebox). **Desviaciones:** se reusó `Lo desbloquea:` (idioma ya canónico) en vez de inventar `trigger:`; `gaps-seed` NO se disolvió (mecanismo distinto · ya mitigado por el gate de F1); SessionStart hook descartado (el resurgimiento por-comando es más preciso).

**F6 · cerrar los gaps de uso (post-traza · 2026-06-07).** Usando el framework, el dueño encontró 3 gaps reales — 2 en la propia Fase 2, que había quedado a medias (la arista `gobierna:` sin el mecanismo de lectura): **G2** — `assemble.sh` pasó de emitir solo IDs de ADRs a **extraer su contenido completo** (`decisiones.md` es monolítico → con IDs el agente abría el archivo y cargaba los 44; ahora recibe los ~5 relevantes ya extraídos, sin abrirlo) + sigue la cadena `refina/supersede/confirma` 1-hop, con presupuesto de chars (anti context-rot). **G4** — `scripts/lint-graph.sh` (nuevo) valida la coherencia del grafo (`atraviesa:`→solo-piezas · `deps_out:`→pieza-o-generador) como check determinístico; `reality-check` lo consume como oráculo al construir el INDEX (mecaniza lo que antes cazaba por juicio · guarda de regresión). **G1** — `discover` ahora contrasta el ideal contra el **as-is verificado** (inyecta el *veredicto* de frescura —no el as-is, para no romper ideal-primero— y avisa, sin frenar, si el `## Estado` está sin medir). **G5** (greenfield-real vs UNVERIFIED) se descartó: `breakdown` ya lo maneja. El backfill de `gobierna:` —lo que *enciende* G2— es trabajo de datos por-proyecto (rollout).

**F7 · robustez del parsing (2026-06-07).** Al preparar el backfill de `gobierna:` se descubrió que los dos proyectos escriben los ADRs **distinto** (agentos `· ADR-N ·` · studio `**ADR-N —`/`**K1 —`) porque el formato lo decide el LLM al interpretar la plantilla en prosa — y `assemble` (G2), escrito solo para agentos, daba bloques **vacíos** en studio **sin avisar**. Es el meta-problema del rediseño ("falla en silencio") reencarnado en la capa de formato. Fixes: **(fix Fase 6)** `assemble.adr_line()` robusto a ambos formatos (retrocompat). **(F7)** `lint-graph.sh` gana la regla **`[parse]`** — verifica que cada ADR (enumerado por el ancla estable `status`, no por ID) sea extraíble por `adr_line`; si no, reporta el **drift de formato** en vez de fallar mudo. La cura es un **detector** (O(1) en formatos futuros · falla-cerrado), no más tolerancia reactiva (O(n) · habría que predecir cada formato), ni un esquema rígido (ceremonia · contra la prosa legible). + regla **`[gobierna]`** (token de `gobierna:` → pieza/gen existente · lista para el backfill) + doctrina: `synthesize` fija el **formato canónico** (`· ADR-N ·`) prescriptivo, con `adr_line` aceptando el legacy. Principio: *el sistema sabe cuándo no sabe* — también en la capa de formato.

## 5 · Los anti-patrones evitados (afilar = quitar)
- **No `backlog.md`/icebox** (donde el scope va a morir) — el diferido vive en `Abiertas·deuda` con `consumidor:`; sin consumidor, no entra.
- **No SessionStart hook** (inyectar todo al arranque = context rot) — resurgimiento por-comando.
- **No disolver `gaps-seed`** (scope creep · ya mitigado por el gate).
- **No más-contexto** (el bug es cargar de más, no de menos · context rot en los 18 modelos frontier).
- **No orquestador** (el harness son ~5 scripts, no un control-plane).
- **Capability-by-construction sobre gate** cuando se puede (quitar la capacidad > vigilarla).

## 6 · Estado + lo pendiente
- **Las 7 fases commiteadas** en `agentos-framework` main (F1-F4 funcionales · F5 = este doc · F6 cierra los gaps de uso · F7 la robustez del parsing) + la **consolidación de doctrina** (el paradigma del harness → `FOUNDATIONS §8` / `FRAMEWORK §6`). **Local · sin push.**
- **ROLLOUT HECHO** a `agentos`/`studio` (todo local, sin push): resync de las 7 fases (scripts + hooks + comandos + settings) · backfill de `gobierna:` (los ADRs viejos · los globales/infra omitidos porque viven en CLAUDE.md/marco · synthesize/distill lo escriben en los nuevos) · reconciliación del cerebro (reality-check + synthesize sellados en git). **G2 ENCENDIDO Y VERIFICADO** (`assemble <gen>` lista los ADRs gobernantes con su contenido ▸/↳) · **freshness FRESCO** (P3 sellado · el motor por timestamp probado de nuevo) · `lint-graph` 0 problemas en ambos.
- **PENDIENTE: solo P6** — un ciclo `breakdown→plan→implement→distill` real (banco: studio/`delegar-la-produccion`) que pruebe que el loop mantiene el cerebro fresco *write-time*. Es la única garantía sin probar end-to-end.
- **Frontera PULL** (consciente, no sobre-prometida): el scope diferido resurge *por demanda* (cuando se vuelve al gen vía `assemble`), no se *empuja* al roadmap. El `consumidor:` ES la demanda; si nadie vuelve a ese gen, el ítem espera en el shard (no se perdió · git + `/prime <pieza>` + Zona B).

## 7 · Las fuentes
3 rondas de deep-research (context-engineering + ADR-traceability + derived-freshness · scope-diferido + living-docs + agent-memory · harness-engineering). Mecanismos ancla: *Sufficient Context* (ICLR 2025) · dbt State / *Build Systems à la Carte* (Mokhov, ICFP 2018) · Kruchten 2004 + e-adr · Shape Up + GTD · Mem0/Letta + STALE benchmark · *Living Documentation* (Martraire) · "Agent = Model + Harness" (LangChain) + Fowler *Harness Engineering*. Hallazgo de diferenciación: ningún tool SOTA (Kiro/Spec Kit/Tessl) resuelve el scope diferido ni el drift — el framework lo hace.

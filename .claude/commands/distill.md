---
description: Destila una conversación de EJECUCIÓN → las decisiones + la deuda + el glosario (lo underivable · lo que aprendiste construyendo) + resuelve los ADR [Proposed] de /shape (el build confirmó→[Accepted] · refutó→supersede). Mira ATRÁS. Hermano de /synthesize (que mira adelante); el as-is (la prosa Y los símbolos) se deriva del código on-read, ya no lo escribís a un campo.
argument-hint: (vacío = la conversación actual)
---

# /distill — destilar conocimiento (decisiones + deuda)

**Input:** la conversación actual (o `$ARGUMENTS` si apunta a un texto/sesión).

Tomás una conversación —de implementación, debugging, investigación, lo que sea— y dejás su **conocimiento ordenado en su lugar**: las **decisiones** (el porqué) y la **deuda** del shard (`docs/vision/piezas/<pieza>.md`), y el **glosario**. Sos el **hermano de `/synthesize`** (mismo motor de extracción; él escribe el **ideal**, vos lo **underivable** de la conversación) y el **órgano de aprendizaje** del sistema (el feedback loop pasa por acá). El **as-is** —tanto la prosa "qué hace el código" como los **símbolos** (dónde vive)— **se DERIVA del código on-read** (`git grep`) cuando se necesita · **ya no se escribe a un campo** (`/reality-check` deriva la prosa del conformance; el `codigo:` se mató · FOUNDATIONS §7 · derive-on-read · Etapa 1). Vos persistís solo lo **underivable**.

## Principio rector

**Destilá la conclusión, no el crudo.** La deliberación muere con la sesión; lo que persiste es la *decisión + el porqué*. **Cada hecho vive en UN solo hogar** (no dupliques). Y **nada se escribe sin el OK del dueño** (gate): proponés el ruteo, él aprueba.

> **Línea roja:** persistís lo **underivable** (decisiones + deuda + glosario). **No** escribís **prosa de as-is** (la narrativa "qué hace el código" — eso lo deriva `/reality-check`) **ni el `codigo:`** (los símbolos · el as-is se deriva del código on-read —`git grep`— cuando se necesita · ya no se almacena ni se mantiene · FOUNDATIONS §7 · derive-on-read · Etapa 1) **ni marcás el ✅ de la capacidad** (el ✅ = el acceptance test verde · computado · ya no se marca a mano · Etapa 3) · **no CORTÁS capacidades pendientes nuevas** (descubrir lo que falta es del view computado de `/reality-check`) · **no** escribís el to-be (de `/synthesize`/mini-discover · puede divergir del as-is a propósito) · **no** escribís código · **no** creás issues (eso es `/shape`, JIT) · **no** investigás (el contexto ya lo hizo — capturás su conclusión) · **no** regenerás un doc entero (updates **quirúrgicos** — tocás la línea que cambió). Si un insight es efímero o no cambia nada, **dejalo morir.**

## La lente: ¿qué pieza? ¿qué zona?

El shard suele existir (lo creó `/synthesize` desde el diseño) — pero **podés crear uno** (gated) si una decisión/deuda no tiene pieza hogar. Dos preguntas, en orden:

**1 · ¿Qué pieza toca?** Seguí el código que tocó el trabajo: el `path` → la pieza cuyo `TO-BE`/paradigma lo cubre (qué pieza vive en ese path lo derivás del código on-read con `git grep` · ya no hay un `codigo:` que listarlo). Si **no mapea a ninguna pieza** Y pasa el **litmus** (¿una capacidad cohesiva con frontera propia, no un módulo suelto?) → **creá la pieza** (gated · ver Fase 3): sembrás sus `Decisiones`/`Abiertas·deuda` + la **registrás en el `atraviesa:` del generador del trabajo** (el outcome en contexto · la fuente del grafo), dejás el to-be `_(sin diseñar)_` para `/synthesize` (sin `codigo:` · el as-is se deriva on-read · FOUNDATIONS §7 · Etapa 1). **No inventás el to-be ni el as-is.**

**2 · ¿Qué zona?** Clasificá por naturaleza (tabla en Fase 2).

> **Decisión/modelo: local vs cross-pieza — el ÁRBITRO MECÁNICO es ¿toca ≥2 piezas?** (la causa raíz de la dispersión · deep-research de arquitectura de información · `META` re-enfoque de roles). **UNA pieza** → su §`Decisiones` local (cohesión · co-locación · bien). **≥2 piezas** (un modelo/contrato/realización cross-pieza · ej. un paso que cruza dos piezas) → **UN hogar** (`decisiones.md` global, o el shard del **generador** que las une) **+ las otras piezas lo REFERENCIAN por ID** (`ver #N` · `ver decisiones.md ADR-N`), **NUNCA copian su contenido** en su §Decisiones. *Copiar un hecho cross-pieza en N §Decisiones = N copias editables a mano = drift garantizado* (el caso real: un modelo cross-pieza copiado en las §Decisiones de dos piezas se desincronizó al refinarlo, y obligó al dueño a verificar la propagación a mano). Es el patrón que el fw **ya usa** para los contratos de frontera (cuelgan del productor · el consumidor referencia · `/synthesize` plantilla `:126`) — extendido a decisiones/modelos. **La señal mecánica (para no aplicarlo mal):** si tu insight **nombra/toca ≥2 piezas** → es cross-pieza → **avisá ANTES de copiar** *"esto es cross-pieza → un hogar + referencias, ¿confirmás?"*. **No lo aplanes a una línea** si el cómo+porqué no entra (merece su ADR).

## Proceso

### Fase 1 · Extraer (barrido)
Recorré la conversación y juntá los **candidatos** a persistir. Filtro de qué vale:
- **Duradero**, no efímero (¿seguirá siendo cierto la semana que viene?).
- **Actionable / load-bearing** — ¿quitarlo causaría un error o una mala decisión futura?
- Es una **conclusión**, no el proceso crudo que llevó a ella.

Lo que no pasa el filtro → **muere con la sesión.**

### Fase 1.5 · Chequeo ligero (NO escribís as-is —ni prosa ni símbolos · se deriva on-read · no inventes)

El **as-is** —tanto la prosa "qué hace el código" como los **símbolos** (dónde vive)— **se DERIVA del código on-read** (`git grep`), no lo escribís vos (`/reality-check` deriva la prosa del conformance; el `codigo:` se mató · FOUNDATIONS §7 · derive-on-read · Etapa 1). Tu trabajo: persistir **decisiones + deuda** (lo underivable). El `Grep`/`Read` dirigido sigue sirviendo de **chequeo de realidad**: antes de escribir una deuda/decisión que **nombra un símbolo**, confirmá que existe (anti **deuda fantasma**). El código lo **leés como lente** (¿qué pieza tocó el trabajo?) — pero **no anclás** ningún `codigo:` (no existe).

- Si el código contradice la afirmación → **gana el código** · ajustá (o dejá morir) la deuda/decisión.
- Si es **prosa de as-is** (la narrativa "qué hace el código") → **no va acá** (envejece mal): eso lo deriva `/reality-check`. *(Tampoco anclás el `codigo:` —se mató: el as-is, símbolos incluidos, se deriva del código on-read con `git grep`, no se persiste · FOUNDATIONS §7 · Etapa 1.)*
- Si es un **faltante de la visión** (*"falta X"* que el `TO-BE` quiere y el código no tiene aún) → **tampoco va al shard**: es un **gap**, lo deriva `/reality-check` (TO-BE vs código → el `## Estado` del generador). *Litmus de **3 ramas**: **(1)** ¿la visión **ya lo pide** (está en el `TO-BE`)? → el `## Estado` lo deriva `/reality-check` (NO al shard · escribirlo a mano se duplica/desincroniza). **(2)** ¿es un **defecto/deuda interna** que la visión no nombra (código mal/muerto · ej. split-brain)? → `Abiertas·deuda`. **(3)** ¿**emergió en el build** —trabajo que la capacidad reveló necesario, NO en ningún `TO-BE`, que se recortó del scope— con un **`consumidor:` identificable**? → `Abiertas·deuda` + `Lo desbloquea:`. **El caso (3) es el que se PIERDE si no lo escribís** (no está en el `TO-BE` para que reality-check lo derive, ni es defecto del código existente). El recorte **sin consumidor** (nice-to-have descartado) muere con la sesión.*

> **Por qué importa:** el contexto que destilás —conversación o docs— es el *insumo*, no la verdad; puede estar stale. Una **deuda/decisión** anclada a un símbolo real no envejece mal; el **as-is** (prosa Y símbolos) sí envejece mal si se persiste — por eso **no se almacena**: se **deriva del código on-read** (`git grep`), siempre fresco por construcción (fue el "enum fantasma" · el `codigo:` se mató en la Etapa 1, no se mantiene). *(El porqué profundo → `FOUNDATIONS §7` · "la verdad ejecutable" · derive-on-read.)*

### Fase 2 · Clasificar (pieza + zona)
Cada candidato → su **pieza** (lente paso 1) + su **zona** (la naturaleza). Cada naturaleza tiene un hogar:

| Naturaleza del insight | Hogar |
|---|---|
| **Decisión de-UNA-pieza** (de DISEÑO · + por qué) | su porqué se **PLIEGA en el `Paradigma`** del shard (cláusula `"X porque Z, NO Y"` · afirmativo-actual · lo escribe `/synthesize` · **si el build la reveló, ESCALÁ a `/synthesize`** —no metas vos el TO-BE—) · el **residuo underivable** (trade-off descartado · caso-borde) → `## Decisiones locales` (SIN status) |
| **Decisión cross-cutting** (≥2 piezas · + por qué) | `decisiones.md` global (ADR append-only · con `gobierna:`) |
| **Bug · deuda *interna*** (el código lo tiene mal/muerto · la visión NO lo menciona) | shard → `## Abiertas · deuda` (con `consumidor: <generador>`) |
| **Hotspot / pregunta abierta cross-cutting** | `abiertas.md` global |
| **Dependencia nueva descubierta** (arista) | shard front-matter `deps_out` (deps_in se deriva) |
| **Término propio** (glosario) | `glosario.md` (agregás términos nuevos **con gate** · el dueño/sembrador es `/synthesize`) |
| **Trabajo accionable** | candidato a **capacidad roja** (no lo creás — va a `Abiertas·deuda` con `consumidor:` → `/reality-check` lo deriva a la Zona A, `/shape` lo agarra) |
| **Decisión/deuda sin pieza hogar** (cohesiva · pasa litmus) | **creá la pieza** (gated · plantilla · Fase 3) |
| **Prosa de as-is** (la narrativa "qué hace el código") | ✗ NO acá → lo deriva `/reality-check` |
| **As-is / símbolos** (dónde vive · qué hace el código) | ✗ NO acá → se deriva del código on-read (`git grep`) · ya no se persiste (`codigo:` muerto · FOUNDATIONS §7 · Etapa 1) |
| **Falta-vs-visión** (el `TO-BE` lo quiere · el código no lo tiene aún) | ✗ NO acá → lo deriva `/reality-check` → el `## Estado` del generador |

> **Antes de crear un ADR de build: pasa el umbral `§4`** ("¿merece ser ADR?"). No toda decisión cross-cutting del build lo merece — solo **hard-to-revertir × sorprendente-sin-contexto × trade-off-real**; lo demás → **git/commit** (no ADR, no plegada). *El criterio vive en §4.*

> **Test del lector imaginario** (glosario local vs canónico): si entender el término NO requiere conocer una pieza específica — cruza todas — su hogar es `glosario.md`. Si vive en el lenguaje de UNA pieza, va en su shard. Punteros entre hogares: **ricos** (qué encontrás · por qué importa), no copias.

### Fase 3 · Registrar (crear el hogar si falta)
- Si al shard le **falta una zona** destino (`Abiertas · deuda` · `Decisiones`), creala desde el contrato (abajo).
- Si **no hay shard** para una pieza real (pasó el litmus de Fase 1) → **creá el shard** con la plantilla (abajo · variante "crear pieza"): front-matter (`deps_out` inferidas · **sin `codigo:`** —el as-is se deriva del código on-read · FOUNDATIONS §7 · Etapa 1—) — y **registrala en el `atraviesa:` del outcome del trabajo** (la fuente del grafo) — + `## TO-BE` en `_(sin diseñar · candidato a /synthesize)_` + las zonas `Abiertas·deuda`/`Decisiones` que sembrás. **Gated** (proponés la pieza, el dueño aprueba) — queda flaggeada para que `/synthesize` le diseñe el to-be.

### Fase 4 · Persistir (quirúrgico, con gate)
**Mostrá el ruteo propuesto** —cada insight → su hogar (pieza · zona)— y **esperá el OK**.

> **Antes de escribir, chequeá redundancia.** Leé la zona destino · si el insight ya está, edit quirúrgico in-place (no dupliques). *"Cada hecho vive en UN solo hogar"* se enforce acá: lo que ya vive en otro hogar se referencia con **puntero rico** (`ver X §Y` · qué encontrás · por qué importa), no se copia. **Y un registro que REFINA o cita a otro** (un ADR que corrige a otro · una deuda que cita una decisión) **apunta** a ese para el contexto compartido (el mecanismo · la historia · el spike) — **no lo re-narra**: el ADR es *decisión → por qué → alternativas descartadas → consecuencia*, **no el log** (el crudo vive en git/el plan). *Falla típica: un ADR nuevo que re-explica el mecanismo del que refina · que repite un ítem ya enviado a `abiertas.md` · que re-cuenta el spike — todo eso es duplicación: apuntá.*

Luego escribí, **tocando solo lo que cambió** (nunca regeneres el doc). **Dos velocidades de escritura:**
- una **decisión** es *append-only* (**nunca la borres**) · si **supersede totalmente** a una vieja, **flipeá la línea del viejo** `[Accepted` → `[Superseded` (mantené la puerta · verbo canónico `supersede ADR-N`) — el viejo persiste, el flip lo **demote** del `assemble` (no del log) · **supersesión PARCIAL no flipea** (anotala en prosa, el viejo sigue vivo) · `lint-graph ℹ [zombie]` caza los flips olvidados · **pero NO dejes acumular una CADENA** (re-decidir 3+ veces con partial-supersede deja N muros vivos que `assemble` inyecta todos · `synthesize §supersede`): consolidá al ADR vivo terse + tombstone los viejos + el diseño sobreviviente → el `Paradigma` del shard;
- un ADR **`[Proposed]`** (lo escribió `/shape` · una decisión de diseño **TENTATIVA**) se **resuelve post-build (Modalidad A) con EVIDENCIA del código · aserción por aserción:** **prefiltro de umbral (`§4`)** — antes de promover, confirmá que el ADR `[Proposed]` **sigue mereciendo** registro (hard-to-revertir × sorprendente × trade-off-real · el build lo confirmó pero si quedó trivial → **degradalo a git/commit**, no lo promuevas). Luego, por **CADA** cosa que el ADR afirma (no solo el trazo grueso), `git grep` si existe en el código → **(a) todas confirmadas** → flipeá la línea `[Proposed` → `[Accepted` **y NADA MÁS** (la evidencia del build —el `git grep`, el Check E2E verde— **CONFIRMA** la promoción pero **NO se escribe en el ADR**: el ADR es `{decisión·porqué·descartado}`, la realización —el spike, las LOC, el file-path, la impl-note `type-vs-interface`— vive en **git/commit/el plan** · `synthesize §ADR` + el Test de Refactor · si no, el ADR se infla y `assemble` lo inyecta entero en cada `/shape`·`/plan`); **(b) el build lo refutó** (el spike reveló que no servía · se hizo distinto) → dejá el `[Proposed]` y escribí el ADR que lo **supersede** (con el porqué del cambio); **(c) confirmado PARCIAL** (el ADR pedía X+Y, el código tiene X pero no Y · = un **recorte** del plan) → **NO lo promuevas a `[Accepted]` pleno** (anotá *"parcial · falta Y"*) **+ escribí Y a la deuda** (`Abiertas·deuda` · con `consumidor:`) para que `/reality-check` lo re-derive como capacidad pendiente. *El ciclo que `/shape` abre (`[Proposed]`), `/distill` lo CIERRA — sin este paso los ADR de diseño quedan tentativos para siempre, y los recortes silenciosos del plan pasan sin red.* Es **JUICIO sobre el build** (lo dirime el código que existe, no `lint-graph` · va al comando);
- una **deuda saldada** se **quita** (`Abiertas · deuda` no es append-only — si la dejás, queda fantasma).

*(La **prosa** de as-is —"qué es la pieza hoy"— no es tuya: la deriva `/reality-check`. Los **símbolos** (dónde vive) tampoco: se derivan del código on-read · el `codigo:` se mató · FOUNDATIONS §7 · Etapa 1.)*

> **El status-de-vida (`[Proposed]/[Accepted]/[Superseded]`) es SOLO para los ADR cross-cutting (`decisiones.md`).** Una decisión de-UNA-pieza ya **no nace con status**: su porqué se **pliega afirmativo-actual** en el `Paradigma` (vía `/synthesize`/escalación), y el *"¿se cumple?"* lo responde el **verde/rojo de su capacidad** (lo mide `/reality-check`), no un marcador que vos promovés. El ciclo `[Proposed]→[Accepted]` de abajo **aplica solo** a los ADR cross-cutting (y a los `[Proposed]` legacy que `/shape` aún escriba mientras no se reescriba). **Si el build REFUTA una decisión plegada** (el spike reveló que el contrato estaba mal) → **NO la "supersedés" con un marcador: ESCALÁ a `/synthesize`** para que reescriba el `Paradigma` (afirmativo-actual · git guarda la historia) — es la escalera del loop (`FRAMEWORK §8.F`). **+ Migración LAZY (`META` TIER 5 · al tocar):** si el `## Decisiones` **viejo** de un shard que tocás tiene ADRs **single-pieza con status**, foldealos como cláusulas `"porque"` en el `Paradigma` + renombrá la zona a `## Decisiones locales` — **UN ADR a la vez** (el que tocás), nunca barrido masivo de los ~70. Los **cross-cutting** se quedan en `decisiones.md` con status.

> **Propagación de renames (cross-shard).** Si una **decisión/deuda** que escribís refleja un **rename** (un símbolo · archivo · concepto cambió de nombre · ej. `dispatcher.ts`→`procedure-engine.ts`, `blackboard`→`turn-state`), no alcanza con tocar la pieza primaria: **`grep` el nombre viejo en los otros shards** (`docs/vision/piezas/*.md`) y actualizá cada mención en sus `Decisiones`/`Abiertas·deuda` — **mismo gate, una pasada**. *(Los **símbolos** —dónde vive— se derivan del código on-read, no hay `codigo:` que arreglar; lo tuyo es que una deuda/decisión vecina no nombre un símbolo que ya no existe. Es la fuga #1 del feedback loop: el rename refresca la pieza tocada, no las que la mencionan de pasada.)*

> **Dirty-flag de contrato (propagación cross-issue).** Si la decisión que persistís **refina un contrato compartido** que otras capacidades pendientes **abiertas** del mismo outcome consumen (**no** si es un detalle de implementación · *early-cutoff*: si no toca el contrato, no escribís nada), agregá al **ADR** una **nota de impacto**: *«→ refina el contrato de `<outcome>` · los issues abiertos que lo consumen revisan su **scope** al shapearse en `/shape`, no solo heredan el contrato»*. Es una línea más en el ADR que ya escribís (`decisiones.md`); el dirty viaja por el log que `/shape` ya lee. *(Mismo principio que la propagación de renames, un nivel arriba: el cambio de una capacidad invalida supuestos de los vecinos.)*

Avisá lo que tocás.

> **El as-is NO se ancla (`codigo:` muerto · derive-on-read · Etapa 1).** Ya **no anclás** ningún `codigo:` por las piezas que el trabajo tocó — el as-is (los símbolos · dónde vive cada pieza) **se DERIVA del código on-read** (`git grep`) cuando se necesita · ya no se almacena ni se mantiene (FOUNDATIONS §7 · derive-on-read · Etapa 1). El cerebro queda FRESCO **por construcción** —el código ES la fuente del as-is, el `git grep` no puede quedar stale— sin esperar a `/reality-check` y sin write-time. Lo que SÍ persistís write-time es lo **underivable** (decisiones + deuda). El **✅ de la capacidad ya NO se marca a mano** (lo da el acceptance test verde · computado · Etapa 3) — el estado del tablero se COMPUTA al mirarlo, no se mantiene write-time.

### Fase 5 · Validar el grafo (paso del comando · NO opcional · NO a criterio del modelo)
Acabás de escribir en los shards —si los hubo— aristas nuevas (`atraviesa:` del generador al crear una pieza · `deps_out:` de una dependencia descubierta) y/o ADRs (una decisión nueva · un flip a `[Superseded`). **Validalo con el oráculo determinista:** corré **`.claude/scripts/lint-graph.sh`** —el fitness-function: valida las aristas (`atraviesa:`→solo-piezas · `deps_out:`/`gobierna:`→pieza-o-generador, ningún destino inexistente) + la **parseabilidad** de los ADRs que tocaste (que `assemble` pueda extraerlos · caza el drift de formato del header) + la señal **`[zombie]`** (un ADR nombrado superseded que olvidaste flipear)— y **consumí su veredicto** (no re-valides a mano · si lista una arista muerta → el `atraviesa:`/`deps_out:`/`gobierna:` nombra algo inexistente, corregilo · si lista un ADR no-parseable → su header se desvió del canónico, corregilo · los INFO —kite-suspect/model-drift— son juicio del dueño, no problemas). *El script vive en **`.claude/scripts/`** —NO en `scripts/` (raíz) ni es un `npm run`—; corré el path tal cual.* *(Si la conversación no tocó ningún shard —p.ej. Modalidad B "nada nuevo"— no hay grafo que validar; saltala.)*

## El contrato del shard (dónde escribís)

No definís el shard (eso es `/synthesize`) — escribís en **dos zonas** (`Decisiones` + `Abiertas·deuda`). Recordá quién es dueño de qué:

```markdown
---
deps_out              ← agregás la arista si descubriste una dependencia nueva (deps_in se deriva) · el `contrato:` de una frontera lo diseñan /synthesize·/shape, no vos
                      ← NO hay `codigo:`: el as-is (los símbolos · dónde vive) se DERIVA del código on-read (`git grep`), ya no se almacena ni se mantiene (FOUNDATIONS §7 · derive-on-read · Etapa 1)
---
> ⚠️ **GAP:** …            ← NO lo tocás (lo pone /reality-check si el código diverge del to-be)
## TO-BE — la intención    ← NO lo tocás (de /synthesize · el porqué de-una-pieza se PLIEGA acá como cláusula "porque" · si el build lo cambia, ESCALÁ a /synthesize) · si creás la pieza: `_(sin diseñar)_`
## Abiertas · deuda         ← TU hogar (bugs/deuda local + scope emergente diferido · se quitan al saldarse · cada ítem lleva `consumidor: <generador>` —quién la necesitará, el QUIÉN— **+ `Lo desbloquea: <condición>` opcional** —el CUÁNDO observable, mismo idioma que `abiertas.md`— · el bloque `DIFERIDO:` de `assemble.sh` lo surfacea cuando se vuelve al consumidor (PULL) · es lo que el `## Estado` proyecta a su Zona B · **sin `consumidor:` = limpieza/over-provisioning → `/reality-check` la rutea a la Zona A (accionable) del generador que atraviesa la pieza, NO queda huérfana en el radar**)
## Decisiones locales       ← TU hogar (el **RESIDUO underivable** de-una-pieza —trade-off descartado · caso-borde— **SIN status**, una línea · el QUÉ+porqué ya viven plegados en el `Paradigma`) · una decisión **cross-cutting** → `decisiones.md` (ADR con **`· gobierna: <pieza|gen>, …`** —las piezas que rige · `scripts/assemble.sh` lo invierte para que /shape·/plan lean SOLO los ADRs de su generador)
```

> **Crear pieza** (gated · si una decisión/deuda no tiene hogar): la **misma plantilla** que `/synthesize` — dejás el `## TO-BE` en `_(sin diseñar · candidato a /synthesize)_` **sin `codigo:`** (el as-is se deriva del código on-read · FOUNDATIONS §7 · Etapa 1); vos sembrás `Abiertas·deuda`/`Decisiones`. Una plantilla, sus llenadores.

> **Lente de tiempo.** El **porqué / lo planeado** → `Decisiones` (verbo de intención: *"→ migrar a X porque Y"*). Los **gaps** (deuda · incógnitas) → `Abiertas · deuda`, cada uno → su issue. Las **tareas** (algo que *hacer*) **no** van al shard → son issues. La **prosa** de as-is ("qué hace la pieza") **no se escribe** — la deriva `/reality-check`; los **símbolos** (dónde vive) **tampoco** — se derivan del código on-read (`git grep`), el `codigo:` se mató (FOUNDATIONS §7 · Etapa 1). Litmus: *¿el lector necesita el porqué/la deuda para no romper (→ shard), o alguien tiene que hacerlo (→ issue), o es "qué existe hoy" (→ se deriva del código on-read)?*

> **Código:** el as-is (los símbolos · dónde vive cada pieza) **se DERIVA del código on-read** (`git grep`) cuando se necesita · **ya no se almacena ni se mantiene** en un `codigo:` (FOUNDATIONS §7 · derive-on-read · Etapa 1); el shard **nunca** copia el código —ni en símbolos ni en prosa—.

## Procesamiento según tamaño de la conversación

### Conv chica (1-5K palabras · una pieza, un tema)
Lectura lineal · razonamiento del agente · gate antes de escribir. Las 4 fases sin instrumentación adicional.

### Conv mediana (5K-20K palabras · sesión densa · multi-pieza)
- **Lectura profunda en 1 pasada** + `TaskCreate` interno para trackear candidatos en Fase 1 — evita perder ítems.
- **Gate entre Fase 2 (ruteo propuesto) y Fase 4 (escritura).**
- **NO uses `Explore` por defecto** — overhead innecesario para este tamaño.

### Conv gigante (>50K palabras · sesión densa multi-pieza)
**Divide y vence:**
1. Extraé **todos** los candidatos (barrido completo).
2. **Agrupalos por pieza.**
3. Procesá **pieza por pieza**, con gate por grupo — priorizando las core.

Considerá agentes `Explore` (read-only) por concern disjunto (decisiones · deuda · glosario) si la lectura lineal no escala.

> Mismo proceso de 4 fases en cualquier tamaño — solo cambia la **instrumentación** (TaskCreate · sub-agentes · agrupación por pieza). El principio rector + la lente + el gate humano no cambian.

## Cuándo se invoca · 2 modalidades

### Modalidad A · Post-`/implement` (feedback loop · el trigger primario)
Invocado al cierre de un issue · estás en el branch de ese feature. Los doc updates son **consecuencia directa del trabajo del issue** (deuda saldada/descubierta, decisión nueva, dependencia descubierta). El **as-is** (prosa Y símbolos) **no se escribe** — se deriva del código on-read (`git grep`); `/reality-check` deriva la prosa del conformance, el `codigo:` se mató (FOUNDATIONS §7 · derive-on-read · Etapa 1). *(El shard queda fresco por construcción —el código ES la fuente del as-is, el `git grep` no queda stale—.)* **+ cosechá el scope diferido emergente:** los ítems `Fuera de scope → consumidor:` que `/plan` marcó + los recortes que el build reveló (no en ningún `TO-BE`) → `Abiertas·deuda` con `consumidor:` (+ `Lo desbloquea:` si hay señal · litmus de 3 ramas ↑).
- **+ el delta arquitectónico (cierre · cara al dueño):** tras el ruteo, narrale al dueño en 3-5 líneas qué cambió en su arquitectura, en su idioma: qué decisión de la visión (ADR / `TO-BE`) se **materializó** en qué símbolos (los que el build acaba de crear · citálos `archivo:símbolo`, derivados del código —no de un `codigo:`—) y qué hace ahora la pieza que antes no hacía. **Es el momento de resolver los `[Proposed]`** (↑ Fase 4): el ADR de diseño que el build **materializó** se promueve a `[Accepted]` (flip de status · **la evidencia del build NO se appendea al ADR** · queda en git/el commit · el delta es cara-al-dueño, efímero, NO se cementa); el que **refutó** se supersede — el delta narra justo eso ("el ADR-N que shapeaste ahora ES, mirálo acá"). **Solo hechos** (código que existe), no especulación — es el feedback loop del modelo mental del dueño, el espejo post-build del *eco arquitectónico* de `/discover` (el eco dice "esto será"; el delta, "esto ES — mirálo acá").
- **La capacidad NO se marca ✅ a mano (Etapa 3):** el ✅ lo da el **acceptance test verde**, vía el mecanismo ya cableado: `/reality-check` corre la conformance con el reporter JSON → genera `.vitest-report.json` → `tablero.sh` lo LEE on-read y marca verdes las capacidades cuyo test pasa (las rojas son capacidades pendientes). Ya **no** tocás la Zona A del shard ni la fila del `TABLERO.md` para marcar progreso — no hay un estado almacenado que co-mantener; se COMPUTA al mirarlo (no se materializa). *(El recorte PARCIAL —el ADR pedía X+Y, hiciste X— igual va a `Abiertas·deuda` con `consumidor:`: eso es underivable, NO un ✅ a mano · el ciclo `[Proposed]→PARCIAL` lo maneja.)*
- **Hogar:** el branch del feature (mismo PR · misma unidad lógica de cierre).
- **Excepción a la regla del commit atómico:** estos doc updates SÍ van con el feature — son su consecuencia.

### Modalidad B · Standalone (post-conversación libre)
Después de un debug, investigación, o profundizar una pieza · NO hay un issue en curso al que pertenezca el update. **A demanda (chequeo):** el dueño puede invocarte para que **revises** la conversación + los docs y reportes *"hay X para documentar"* o *"nada nuevo"* — el filtro del **"si-nada"** lo confirma el dueño (no lo decidís solo · es donde más aporta el gate humano).
- **Hogar:** commit doc **directo a main · sin PR** (`chore(docs): ...` · regla universal "doc/config trivial → main directo" · ver `/commit` Paso 2).
- **Aplica la regla del commit atómico:** NO mezclar con un branch de feature ajeno.

> **Doble entrada cuando aplica.** Si un candidato es a la vez **decisión cerrada** Y **trabajo pendiente** (ej. *"decidimos renombrar X→Y porque Z"* + *"ejecutar el rename"*), entra a **dos hogares**:
> - shard → `Decisiones` (append-only · *"YYYY-MM-DD · Decidir X→Y porque Z. Ejecución pendiente."*) — el porqué · **sobrevive** al rename ejecutado.
> - shard → `Abiertas · deuda` (*"Rename X→Y pendiente ejecución · ver Decisiones YYYY-MM-DD"*) — **se quita** cuando se ejecute.
>
> NO es duplicación: la decisión persiste (es el porqué), la deuda se salda (es el qué-falta-hacer). Naturalezas distintas → hogares distintos.

**Output:** el ruteo aplicado (qué fue a qué pieza/zona) →
> Próximo: si quedaron **candidatos a trabajo**, su hogar es `Abiertas · deuda` del shard (con `consumidor:`) → al re-derivar aparecen como **capacidades pendientes** en el `## Estado`/Zona A del outcome que los necesita (vía `/reality-check`) → el **tablero** (`TABLERO.md`) los ordena (topológico + enabler) → `/shape` agarra la capacidad cuando se decida atacarla (→ `/plan` lo cristaliza).

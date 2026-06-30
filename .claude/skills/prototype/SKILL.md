---
name: prototype
description: Construí un prototipo DESCARTABLE que responde UNA pregunta de diseño (NO entrega valor — aprende). Usar cuando una pregunta necesita respuesta RUNNABLE (lógica de estado que no cabe en la cabeza, una variación de UI que hay que ver moverse) — entre /shape y /implement: una pregunta cuya respuesta no se sostiene en prosa. NO para entregar un slice (eso es tracer bullet → /implement) ni para diagnosticar un bug existente (eso es /deep-debug). El código vive en .agents/prototype/ (scratch, gitignored) — el ÚNICO output durable es el VEREDICTO.
context: fork
---

# Prototipo descartable — una pregunta, runnable (NO entrega valor)

> El código es el **instrumento**, el veredicto es el **output**. Si después de correrlo la respuesta no quedó más clara que en prosa, la pregunta no merecía prototype (merecía `/discover` o un ADR).

## Cuándo SÍ / NO
- **SÍ:** *"¿este modelo de estado termina en deadlock?"* · *"¿esta variación de UX se rompe con datos reales?"* · *"¿este algoritmo se cuelga en N=10k?"* — preguntas donde la respuesta cabe en una corrida, no en una hoja.
- **NO:** *"¿cómo arquitecturo X?"* → `/discover` + `/shape` (diseño, no experimento) · *"¿esto anda?"* de algo ya construido → `/validate` o `/deep-debug` (diagnóstico de lo existente) · *"construí la feature"* → `/implement` (entrega valor).
- **Distinción fina:** el **tracer bullet** entrega un slice fino E2E que **vale** (queda en `src/`); el prototype **aprende y se descarta** (deja solo el veredicto). Si te tienta dejar el código, era tracer bullet.
- Si la pregunta se responde leyendo código o pensando 5 min, NO es prototype.

## El protocolo (una pregunta, una corrida, una respuesta)
1. **Fijá la pregunta en UNA oración, falsificable.** *"¿X pasa o no?"* / *"¿X se siente como Y?"*. Si no la podés escribir así, todavía no sabés qué preguntás → volvé a `/shape`. La oración es el criterio de cierre. *(Buena: "¿con 10k ítems en carrito el cálculo de total se cuelga >2s?" · Mala: "¿el checkout es escalable?" — no es falsificable.)*
2. **Elegí el branch:** **logic-terminal** (stdin/stdout, sin UI/DB · corre con `node|python .agents/prototype/<slug>`, los prints son evidencia) o **UI-variaciones** (una pantalla aislada con datos mock, sin persistencia/red · el **ojo** es evidencia).
3. **Escribí en `.agents/prototype/<slug>/`** — NO en `src/`. Un archivo de entrada + lo mínimo. Sin tests, sin tipos, sin polish. **Si te encontrás abstrayendo, pará** — la abstracción es deuda falsa en código de un solo uso.
4. **Un comando para correr.** Si no corre con un comando, no es prototype.
5. **Corré, observá, decidí.** La corrida te da la respuesta. **No hay iteración de pulido** — si la primera corrida contesta, listo; si no, la pregunta estaba mal (volvé al paso 1).
6. **El veredicto es el ÚNICO output durable** — 1-3 líneas contestando + la evidencia. El código se **BORRA** (`rm -rf .agents/prototype/<slug>/`). El veredicto se captura según su destino (↓ handoff).

## Reglas
- **Una pregunta por prototype.** Dos = dos prototypes (mezclarlas contamina la evidencia).
- **`.agents/`, NO `src/`.** Cualquier código en `src/` te arrastra a pulirlo; el scratch se borra.
- **Sin persistencia.** DB/migrations/config → fuera; mockeá en memoria o fixture ephemeral.
- **El código NO se commitea** (`.agents/` gitignoreado · `CLAUDE.md`). Si te tienta commitearlo, se convirtió en entregable → era tracer bullet.
- **Pulir es anti-patrón.** Refactor/nombres/tipos/tests — todo anti-patrón acá.
- **UI-variaciones → mostráselo al dueño antes de borrar.** Su ojo es parte de la evidencia (es el *verlo-vos* del gate); el veredicto de UX no es solo tuyo.

## El handoff — dónde vive el veredicto
El prototype **NO produce test** (no es su output — a diferencia de `/deep-debug`, cuyo CMR sí se codifica como test porque el bug puede volver). El veredicto es una **decisión capturada**:
- **Diseño (arquitectura/frontera)** → **ADR** (`/synthesize` lo cristaliza `[Proposed]` · `/distill` lo flipa `[Accepted]` si el build lo ratifica).
- **Implementación local (patrón/algoritmo)** → nota en el **issue** o el **plan** (`/plan`).
- **Refutación ("no funciona"/"depende")** → **ADR `[Superseded]`** o nota en el issue — capturá *por qué no*, para que nadie reviva la idea muerta.
El código no sobrevive a ninguno de los tres; lo que sobrevive es la **respuesta**, anclada donde viven las decisiones.

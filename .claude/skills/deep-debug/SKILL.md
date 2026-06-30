---
name: deep-debug
description: Diagnosticá UN bug con disciplina de feedback-loop-first (NO adivines la causa). Usar cuando algo se rompe SIN causa obvia — entre el síntoma y /implement: construí un loop que se ponga rojo, reproducí+minimizá, formulá 3-5 hipótesis falsables rankeadas, instrumentá 1 variable, confirmá la causa → alimentá el fix. NO para arreglar directo (eso es /implement) ni para "¿está verde?" (eso es /validate).
context: fork
---

# Diagnóstico profundo de UN bug — un loop rojo, tight (NO adivinación)

> **Esto NO es "probar un fix y ver si anda".** Es **construir la evidencia antes de tocar el arreglo** — el feedback loop rojo y reproducecible ES tu truth-anchor (`FOUNDATIONS §7` · "gana el territorio": el loop ES el territorio hecho observable; §8 lo enrola entre los `truth-anchor externos` — un `git log`, un acceptance test que corre, **un loop que se pone rojo a demanda**). Sin `CONTEXT.md` stateful: **el loop ES el ancla** — si perdés el contexto, lo re-corrés y el rojo sigue ahí. Adivinar la causa sin reproducir = el mismo *"el LLM no se abstiene solo, alucina con más confianza"* que §8 combate.

## Cuándo SÍ / cuándo NO

- **SÍ:** un bug sin causa obvia · un test rojo que no se explica · un comportamiento que "a veces" pasa · "andaba y dejó de andar".
- **NO:** la causa es clara tras leer el error → `/implement` directo · "¿pasa o no pasa la suite?" → `/validate` · "¿el sistema huele mal?" → `/audit`. La disciplina acá es para cuando **el síntoma no te dice el porqué**.

## El protocolo (feedback-loop-first)

1. **Construí un loop que se ponga ROJO, determinista** — hasta encontrar la secuencia mínima que dispara el síntoma **cada vez** que la corrés (lo que haga falta de intentos · sin número fijo). Si no lográs reproducirlo deterministamente, **eso ya es un hallazgo** (es flaky → carrera/timing/estado compartido — no un bug de lógica). *Un bug que no sabés reproducir no lo sabés arreglar — cualquier "fix" es una conjetura sin evidencia.*

2. **Reproducí + minimizá.** Una vez rojo a demanda, **podá** todo lo que no hace falta para que siga rojo (quita datos, simplificá el input, reducí el path). El **caso mínimo reproducecible (CMR)** es la unidad de diagnóstico — cuanto más chico, más obvia la causa. Si al podar deja de romper, **acabás de aislar el factor** (anotalo).

3. **Formulá 3-5 hipótesis falsables, rankeadas.** No UNA causa que "creés" — **varias candidatas**, cada una con: *qué afirmaría el mundo si fuera cierta* + *qué mirarías para confirmarla/refutarla*. Rankealas por (a) qué tan bien explica los síntomas observados × (b) qué tan barato es falsificarla. La 1ª que falsifiqués te acerca a la verdad; la que sobrevive a todas las pruebas es la causa.

4. **Instrumentá UNA variable a la vez.** No agregues 3 logs y mires todo — **un cambio, una observación**. Si la hipótesis #1 dice "es la cache", loggingeá la cache, mirá, decidí. Confirmar/refutar una hipótesis por iteración — cada una **cierra** una rama del árbol de causas. (Cambiar muchas variables a la vez confunde correlación y causa.)

5. **Confirmada la causa → anclala.** Antes de tocar el fix: el **CMR se codifica como test de regresión** (su hogar canónico — un truth-anchor `§8` · la conformance ejecutable) **+ 1 línea en el issue/commit** citando la causa confirmada (para el humano, no para el código). El fix queda anclado a evidencia, no a conjetura — si el bug vuelve, el test se pone rojo solo.

## Reglas
- **Loop antes que teoría.** Si te pescás teorizando sin haber reproducido, pará: volvé al paso 1.
- **Una variable a la vez.** Multi-instrumentación = ruido.
- **Falsable o no es hipótesis.** *"Quizás es algo del estado"* no es hipótesis — *"es el estado global X corrupto; si lo reseteo antes del paso Y, deja de romper"* sí lo es.
- **El loop sobrevive al `/clear`.** Si perdés contexto, re-corré el loop — el rojo está ahí, no en tu memoria (eso lo hace truth-anchor, no nota efímera).
- **Si no encontrás la causa en ~N iteraciones:** el bug es probablemente **de un nivel de abstracción distinto** al que estás mirando (un bug de concurrencia se ve como bug de lógica si lo mirás secuencial). Cambiá de lente, no insistas en el mismo.

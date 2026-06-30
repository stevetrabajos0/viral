# Granularidad de la unidad de valor: el límite transaccional como criterio objetivo

> 6º deep research del rediseño (sin sesgo). Disparado por la ambigüedad irreducible del dueño: ¿cuándo `configurar-X` (configurar-skills / alimentar-kb) es un generador propio vs una sección de un generador mayor? El coffee-break no lo zanjaba sin juicio subjetivo. Pregunta: ¿hay un criterio MÁS objetivo y universal de granularidad?

## Veredicto

**No existe un criterio que elimine el juicio, pero el coffee-break NO es lo mejor que hay.** La granularidad se determina mejor por **dos criterios objetivos en capas**: (1) un **límite transaccional de consistencia** (los *aggregates* de DDD) + (2) un **evento de dominio terminal verificable** (Event Storming). Reducen el juicio a un residuo pequeño y nítido: *cómo el negocio diseña el corte transaccional* (estrategia de producto, no estructura).

## La regla universal (la mejora)

> **Un generador = un "commit" del dominio** — una transacción de consistencia que termina en un evento verificable. ¿UN publish/guardado atómico que activa todo (→ una unidad) o N independientes que rinden valor por separado (→ N unidades)?

*"¿Un commit o varios?"* (objetivo, verificable) reemplaza a *"¿un café satisfecho o varios?"* (subjetivo).

## El hallazgo que reencuadra

El coffee-break/sea-level de Cockburn **NUNCA fue puramente subjetivo** — su definición operativa es el **EBP (Elementary Business Process)**: *"a task… which adds measurable business value **and leaves the data in a consistent state**"*. Esa última cláusula **es** el criterio transaccional de los aggregates de DDD (escrito 10 años antes, desde el análisis). El coffee-break es la intuición; *"estado consistente tras una transacción"* es su forma dura. La fama de "subjetivo" viene de citar el café **sin** el EBP que lo ancla. **El criterio objetivo ya estaba latente en el modelo.** (+ Cockburn tiene el Boss Test y el Size Test [3-9 pasos], más firmes de lo que su fama sugiere.)

## Ranking de objetividad de los marcos

| Marco | Objetividad | Criterio | Residuo de juicio |
|---|---|---|---|
| **Aggregates / límite transaccional** (Evans, Vernon) | **el más objetivo** | invariante que requiere consistencia transaccional (ACID, "true invariant") | bajo: cuál invariante el negocio exige transaccional vs eventual |
| **Event Storming / domain events** (Brandolini) | átomos objetivos, corte semi-objetivo | evento pivotal verificable (pasó/no pasó) | medio: cuáles eventos son "pivotales" |
| **Use cases / EBP** (Cockburn/Larman) | anclas objetivas + gradiente | valor medible + estado consistente + 3-9 pasos | medio: el "go away happy" |
| **JTBD / job map** (Ulwick) | estructura objetiva (8 pasos · los pasos NO son jobs) | el job termina en `conclude` | medio: cuál es el core functional job |
| **User Story Mapping** (Patton) | jerarquía nítida, corte editorial | backbone → tarea → detalle | alto: la "línea" la dibuja el equipo |

**Patrón:** todo marco que aspira a objetividad aterriza en **consistencia transaccional o evento terminal verificable**.

## El caso límite resuelto: `configurar-agente` (3 tabs, 1 publish) = UN generador

Los 5 marcos **convergen en UN generador**, por el límite transaccional único (el publish atómico activa Skills+Persona+Conocimiento juntos = un invariante de consistencia). `SkillConfigured`/`PersonaUpdated`/`KbEntryAdded` son eventos *internos al draft*, no pivotales — el único evento terminal verificable es `AgentPublished`. Las tabs son **subfunciones/tareas** (fish-level), no generadores. **La contraprueba:** se invierte a 3 generadores el día que el producto permita publicar una skill sin re-publicar la persona (3 commits → 3 eventos pivotales). El criterio dice **cuándo** cambiar de opinión, por estructura.

## La jerarquía de tests (recomendación · endurece, no reemplaza)

```
¿Es un generador? → parás en el primero que dispare:
  1. TEST TRANSACCIONAL (primario · objetivo): ¿un commit atómico único, o N independientes?
  2. TEST DEL EVENTO TERMINAL (verificación):  ¿un evento pivotal verificable, o varios?
  3. COFFEE-BREAK (desempate · humano):        solo si 1 y 2 son ambiguos (raro)
```
El coffee-break pasa de árbitro a desempate; el árbitro nuevo es el límite transaccional (que ya estaba dentro del EBP). El eje HACER/TENER sigue como filtro de 1er orden (generador vs pieza); esto refina la granularidad del HACER.

## El residuo de juicio (irreducible · la literatura lo dice)

*Qué ponés dentro de una transacción* es decisión de diseño del negocio, no un hecho (Vernon/Hickey: los invariantes verdaderos guían el aggregate, pero cuál regla es transaccional vs eventual es elección). El corte objetivo **depende de una decisión de commit previa**: el criterio te dice *"dada esta arquitectura de commit, la unidad es ésta"* (determinista); no puede decirte *cómo debería ser la arquitectura de commit* (eso es qué quiere el negocio que el usuario haga atómicamente). **El juicio no está en leer la granularidad; está en diseñar el límite transaccional que la granularidad después lee.** Conclusión honesta: no busques el criterio mágico (no existe) — pero movés el juicio de borroso ("¿café?") a nítido ("¿un commit o varios?").

## Fuentes (primarias)

- Setting Use Case Goal Levels (pjhobday) — EBP "leaves data in consistent state"
- Cockburn Use Cases Guide (binaryphile) — Boss/EBP/Size tests
- DDD Aggregates: Consistency Boundary (James Michael Hickey) — invariantes true vs eventual
- Effective Aggregate Design Part II (Vaughn Vernon, dddcommunity) — un aggregate por transacción
- Event Storming Complete Guide (Qlerify) — eventos objetivos, pivotal = juicio colaborativo
- Mapping the Job-to-be-Done (Ulwick) — job map 8 pasos, los pasos NO son jobs
- User Story Mapping (NN/g · Landabaso) — backbone/tarea/detalle
- Vertical Slice (Wikipedia · Milan Jovanović) — slice = donde "una transacción se completa"

## Estado

Research completo. **Pendiente:** aplicar la jerarquía de tests al framework (discover §② litmus + FOUNDATIONS + el glosario-para-humanos) — endurece el coffee-break con el test transaccional. Es una mejora validada, no un cambio de base.

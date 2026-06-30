# Decisión — el sistema de desarrollo de software con IA (1 dev + IA = 10-100x)

> **Cierre de las 3 investigaciones** (2026-05-30 · 44 agentes en total). Este es el doc de *decisión*: qué adoptar, qué descartar, y qué queda en tus manos. Lidera con la conclusión honesta — incluida la del propio crítico, que des-infló la recomendación de su propio arquitecto.

---

## TL;DR — la verdad sin maquillaje

1. **El paradigma está bien. Las 3 investigaciones convergen: REFINAR, no reemplazar.** Tu espina (visión → piezas → derivados → trabajo) coincide con el estado del arte y tiene un diferenciador que ningún tracker tiene. **~80% del sistema correcto ya existe en el framework.**
2. **El delta accionable es CHICO** — y mucho más chico de lo que la recomendación quiso venderte. El propio crítico verificó contra disco que el arquitecto **fabricó parte del "sangrado"** (una "contradicción" en `agente.md` que el shard ya resuelve) y **vendió como nuevo cosas que ya existen** (anclar a símbolo, derivar `deps_in` — ya implementados). Descontando lo inventado y lo redundante, **el delta real son 2 fixes**.
3. **Hay un hueco de diseño que es TUYO** y que ninguna investigación resolvió: **¿dónde viven los "objetivos vivos" (tus Initials)?** El modelo te dio el *norte* (✓) pero dejó los *objetivos* como huérfanos. Esto *es* tu dolor — hay que cerrarlo.
4. **La advertencia más importante** (del crítico, sobre su propio output): *"el catálogo de 40 principios es aparato-para-evaluador, no instrucción-para-director; el riesgo es que el dueño se enamore del catálogo y entre en otro loop-de-visión en vez de cablear los 2 fixes que importan."* Lo cito porque es exactamente el patrón que tu memoria marca como tu riesgo. **Tomá los principios como lente, cableá los fixes, y a construir.**

---

## La recomendación (el modelo ganador)

Empate en el panel (42/45): **"Dominio Vivo"** + **"El Taller"** → el ganador es el **híbrido**:

> **El dominio como eje organizador, ejecutado por sustracción con gates reales.**

- **El dominio es el eje** porque resuelve *cuatro* cosas con *una* idea (un director sostiene una idea, no cuatro mecanismos): es a la vez (a) el método de descubrimiento — tu cadena `JOBS→FLUJOS→ENTIDADES→SCHEMA→PROYECCIÓN`, (b) la unidad de contexto (el shard = un *bounded context*), (c) el ancla del norte curado, y (d) la frontera que la IA respeta.
- **Ejecutado por sustracción** porque el valor no está en agregar — está en aplicar el principio que el framework *ya predica* a sí mismo, donde no lo aplicaba.

### El día a día que recupera tu claridad

```
$ /overview

📍 POR DÓNDE VOY
   Próximo objetivo: → editor-nl
   Por qué: el operador necesita refinar en NL antes de que el inbox tenga qué mostrar.
   Próximo: /breakdown editor-nl

🛠️ EN VUELO
   branch: main · sin plan activo · último shipped: rag-citations · issues: 0
```

5 líneas. **Sin** story-map ASCII, **sin** 4 fases, **sin** sección Salud (las 108 líneas del OVERVIEW actual). Cada slug se **verifica contra disco en ese instante** — si no existe, no se imprime (eso mata el incidente "la IA citó 8 flujos fantasma"). El norte (tu Discovery) ya existe y es estable: **`marco.md`** (el JTBD + outcomes). El qué-hacer-hoy se *deriva* fresco. **Separados por velocidad** — y ese sellado es justo lo que se rompió cuando el norte se volvió un derivado.

---

## El catálogo de principios re-localizados (la lente para adaptar — úsala, no la veneres)

Lo que pediste: el principio atemporal (se conserva) → cómo se ve para 1 dev + IA (cambia el portador). Los **8 load-bearing** (el resto está en el output completo del workflow):

| Principio (de dónde) | Para 1 dev + IA |
|---|---|
| **Escribí el porqué + non-goals + alternativas antes de construir** (Google design-doc) | El **TO-BE del shard** — y los *non-goals* le dicen a la IA *qué NO inventar* (ataca el incidente directamente) |
| **Definí el resultado para el usuario antes que los medios** (Amazon PRFAQ) | El **JOB arriba del `/discover`**; la IA escribe el borrador y te devuelve las preguntas que no cierran |
| **Una segunda mirada distinta del autor** (code review) | **Agente crítico adversarial con `/clear`** (contexto fresco, objetivo: romper). Lo *chequeable* va a gates; el crítico opina lo *no-chequeable* |
| **Las fronteras son contratos, no convenciones** (Bezos API-mandate) | Un **gate del harness** lo verifica — porque la IA, como un ingeniero apurado, *sí* alcanza internals. Tu `where:{tenantId}` ya *es* esto |
| **La modularidad NO emerge sola** (Parnas + Conway) | ⚠️ El hallazgo central: con 1 dev + IA la fricción que forzaba la modularidad **desaparece por los dos lados** (vos hablás con vos → monolito; la IA cae en el atajo estadístico → ball-of-mud). Por eso los 5 principios se vuelven **MÁS** críticos: la frontera se **cura** (TO-BE) + se **verifica** (fitness function) |
| **El cuello de botella se mudó** | De **producir** (barato, lo hace la IA) a **decidir/validar/dar-contexto** (el mutex serial del único humano). El sistema debe blindar todo lo verificable para concentrar tu juicio escaso en lo que no se delega |
| **El 10-100x es real pero condicional** (METR) | Expertos midieron **−19% real / +20% percibido** en código maduro. *La auto-percepción miente.* Medí por resultado verificado E2E, no por volumen ni por sensación. El moat "qué-no-romper" pasa de útil a crítico cuando el código madura |
| **El proceso escala con personas (≈1), no con ambición** (LeSS) | La poda cae 100% sobre coordinación, 0% sobre contexto. Producto complejo → más *shards*, nunca más roles/boards/milestones |

---

## La des-inflación honesta — qué del "delta" es real

El crítico verificó cada ítem contra disco. Esto es lo que sobrevive:

| Propuesto | Veredicto |
|---|---|
| **Recortar `/overview` a 2 secciones + existence-check** | 🟢 **REAL · el de mayor leverage.** Ataca el dolor diario *y* el incidente. Casi gratis (ya recolecta las fuentes; solo recortar + un `ls`-check) |
| **Hook `verify-before-write`** | 🟢 **REAL.** No existe hoy (verificado). ~20 líneas. Cierra el incidente de escritura |
| **El gate de testing** (anti-DB-en-unit) | 🟢 **REAL** — y la otra terminal *ya lo construyó*. Subirlo al template |
| Anclar `código:` a símbolo | 🟡 **YA EXISTE** (`distill.md` ya lo exige; los 17 shards ya cumplen). No es delta |
| Derivar `deps_in` de `deps_out` | 🟡 **REDUNDANTE** — `/overview` ya une ambas direcciones; es cosmética, no cierra nada |
| Fitness function de pureza-de-dominio | 🔵 **ESPECULATIVO** — el motor *ya* escribe neutro; protege contra una regresión que hoy no pasa. Difiéralo (litmus "3ª ocurrencia") |
| Los 4 roles como nombres (CEO/Director/…) | 🔵 **CEREMONIA lingüística** — 4 sombreros de 1 persona. Cosmético |

**El delta real: 3 gates** (recortar `/overview`, `verify-before-write`, el gate de testing). Eso es todo lo que cierra sangrado.

---

## El hueco abierto — y es el tuyo

El crítico lo aisló con precisión: el modelo **resolvió el norte (Discovery = `marco.md`) pero NO los objetivos vivos (tus Initials)**. Los mandó a `gh issue list` (efímero) + "derivar el próximo objetivo uno a la vez" — pero vos gestionabas una **lista viva de objetivos**, no el-siguiente-solo. *"Declara 3 velocidades pero opera 2"* — irónicamente, la misma doctrina-sin-operativa que dice cerrar.

**Mi lectura:** un *objetivo* (un outcome a lograr en semanas) es **semi-underivable** — es intención de medio plazo. Por el meta-principio, eso **se cura** (como el norte), no se deriva. Así que el hogar natural de los Initials es **un doc curado ligero de objetivos** (`objetivos.md` o similar: lista con slug + appetite), que vos editás — exactamente tus Initials, modernizados. *Esa es la decisión que cierra tu dolor.*

**Y una incomodidad honesta:** el crítico también señaló que **el board de GitHub que montamos hace unas horas es la única ceremonia-de-equipo que sobrevive** en el repo (board vacío, 2 hooks, milestones). Para vos solo, puede ser overhead. No digo desarmarlo ya — pero es candidato a revisión bajo el mismo principio.

---

## La decisión y el foco

Las 3 investigaciones rindieron muchísimo intelectualmente. Y la conclusión madura es **anticlimática a propósito**: el paradigma estaba bien, el delta es chico, y el mayor riesgo ahora es *seguir investigando en vez de cablear los 3 gates*. El propio crítico te lo advirtió.

**Lo que propongo, concreto:**
1. **Cerrar tu hueco** — decidir dónde viven los objetivos vivos (mi voto: un `objetivos.md` curado = tus Initials). Es diseño, es tuyo, es chico.
2. **Cablear los 3 gates reales** (recortar `/overview` + existence-check · `verify-before-write` · subir el gate de testing) + revertir el OVERVIEW corrupto.
3. **Y construir.** El framework queda afilado; el producto espera (`#11`, RAG). El 10-100x no sale de un framework más perfecto — sale de *usarlo*.

> Tomá el catálogo como tu lente para dirigir (es real y es tuyo para adaptar). Pero no es el trabajo. El trabajo son 3 gates y un `objetivos.md`. Después, el bot que cobra.

# 7º research — ¿Cuándo gestionar un SUSTANTIVO es su propia unidad de valor?

> **Fecha:** 2026-06-12 · **Tipo:** SIN SESGO (validar/refutar el candidato) · **Disparó:** el dogfood de `configurar-agente`/`skills` expuso la "decisión 2" (¿gestionar-un-sustantivo es generador propio o faceta?) — hueco no cubierto por HACER/TENER ni por el árbitro transaccional.
> **Pregunta:** criterio objetivo —basado en estándares de ingeniería de software— para decidir cuándo GESTIONAR un recurso/entidad/activo es su propia unidad de valor (generador) vs una faceta de otra.
> **Candidato a validar:** Aggregate vs Value Object (DDD).

---

## Veredicto

**El candidato es CASI correcto — mal anclado en el nivel táctico.** El eje no es *Value Object vs Entity* sino **Aggregate Root vs parte-interna-del-agregado** (hay Entities con identidad —ej. un line-item dentro de una order— que igual son partes internas y NO merecen gestión propia). El discriminante **más objetivo y mecánico** no es identidad/ciclo de vida sino **la COMPARTICIÓN / cardinalidad de pertenencia**: ¿el sustantivo lo usan **≥2 padres**, o vive **sin** padre? Sí → recurso de primer nivel / Aggregate Root → **gestionarlo es un generador**. No (un único padre canónico, muere con él) → **faceta**.

Convergencia de **4 disciplinas independientes** → validación fuerte.

---

## Lo que dice cada disciplina

### 1. DDD — el criterio es **Aggregate Root**, no VO-vs-Entity
Vernon (*Effective Aggregate Design* / IDDD), reglas decisivas:
- **Regla 1 — invariantes en una sola transacción:** un agregado se modifica entero con sus invariantes consistentes **en una transacción**; **un** agregado por transacción.
- **Regla 3 — Reference Other Aggregates By Identity:** si un concepto se referencia **por ID** (no embebido) desde otros, esa es la firma de un agregado independiente.
- **Test VO de Vernon:** *"¿esa parte debe cambiar en el tiempo, o puede reemplazarse entera cuando hay que cambiarla?"* — un VO se **reemplaza entero**, no se "gestiona".
- **Jerarquía:** Subdomain → **Bounded Context (= la PIEZA)** → **Aggregate Root (= el sustantivo cuya gestión puede ser generador)** → Entity/VO. No confundir: la *skill-library* no es un bounded context; la *skill individual reutilizable* es un Aggregate Root dentro de él.

Fuentes: Vernon, Effective Aggregate Design (dddcommunity) · IDDD "Design Small Aggregates" (InformIT) · jerarquía subdomain→BC→aggregate (sapiensworks).

### 2. REST / API design — el criterio más nítido (resuelve EXACTAMENTE el caso)
`/skills/{id}` de primer nivel vs `/agents/{id}` con `config.skills` embebido. **Google AIP-124 (Resource Association):**
> *"shared resources should be referenced, not nested."* · *"A resource **must** have at most one canonical parent."*

El factor es **ownership y compartición, no profundidad**. Si una skill puede ser usada por **>1 agente** → no tiene padre canónico único → **recurso de primer nivel referenciado por ID** → gestión = generador. Si pertenece a exactamente un agente y muere con él → campo embebido.

**El criterio mecánico:** *cardinalidad de la relación de pertenencia.* Uno-a-muchos/compartido → recurso/aggregate/generador propio. Muchos-a-uno con padre único → faceta.

Fuentes: Google AIP-121 (Resource-oriented design) · AIP-124 (Resource association).

### 3. Teoría de casos de uso — "CRUD no es un caso de uso"; el árbitro es el EBP
- Sistema hecho de puro CRUD = *smell* (Brandolini, "Why CRUD use cases are intrinsically evil"): "ver el sistema con ojos del constructor, no del usuario".
- Árbitro = **Elementary Business Process** (Larman): *"tarea de una persona en un lugar en un momento, en respuesta a un evento de negocio, que agrega **valor de negocio medible** y deja los datos en estado **consistente**."*
- Test de Cockburn: *"¿el actor primario se va satisfecho tras hacer esto?"*
- Larman: buenos EBP = "Approve Credit", "Price Order"; **malos** = "delete a line item", "print the document".
- **Consecuencia:** el CRUD de un sustantivo es generador **solo si** crear/editar/versionar ese sustantivo deja al actor satisfecho con valor **por sí solo** — lo que ocurre cuando el sustantivo tiene valor **fuera** de cualquier padre (= reutilizable). "Gestionar la librería de skills" pasa el EBP; "configurar el campo skills del agente" no (es subfunción de configurar-agente).
- Clean Architecture (Martin): el CRUD vive en **Gateways**; el **Use Case/Interactor** orquesta entidades para un objetivo → "CRUD del recurso" ≠ "caso de uso" por defecto.

Fuentes: Brandolini (CRUD evil) · Cockburn, Writing Effective Use Cases · EBP/sea-level · Clean Architecture (Martin).

### 4. Vertical slices — organizar por feature/eje-de-cambio, no por entidad
Bogard (Vertical Slice) + Screaming Architecture (Martin): se organiza por **cohesión / eje de cambio**. No contradice lo anterior: una skill reutilizable gestionada end-to-end ES un eje de cambio propio → un slice/generador; un campo embebido no tiene eje de cambio independiente. "¿Qué cambia junto?" (Bogard) = "¿qué es consistente junto?" (Vernon).

### 5. Plataformas reales — la señal operacional es "reutilizable/compartido"
**Stripe** (evidencia más limpia, valida el eje *compartición*):
- **Coupons** = recurso de primer nivel `/coupons` porque *"created to be used by multiple customers"*.
- **Prices/Products** = catálogo reutilizable, recomendado **en vez de** one-time line items. Un `line_item` (no reutilizable) **no** es de primer nivel; un `price` (reutilizable) **sí**.
- TaxRates/Coupons se referencian por ID desde invoices/subscriptions = "Reference by Identity" de Vernon.
- Señal: **reutilización + identidad estable (IDs prefijados `cus_`/`price_`) + ciclo de vida/versionado propio.**

Fuentes: Stripe (products/prices, coupons) · Twilio (resource-as-REST + typed SIDs).

---

## Síntesis meta — los 3 criterios son consistentes (3 proyecciones de 1 principio)

| Criterio del framework | Proyección de… | sobre el eje… |
|---|---|---|
| (a) HACER vs TENER | Use case (sea-level) vs Bounded Context | el actor y su objetivo |
| (b) commit del dominio | Aggregate = consistency boundary (1 tx) | la transacción |
| (c) **decisión 2** (gestionar-sustantivo) | **Aggregate Root vs parte interna** | identidad/ciclo/**compartición** |

> **META-PRINCIPIO UNIFICADOR:** **boundary transaccional = Aggregate Root = recurso de primer nivel = unidad de valor.** Un sustantivo merece su propio generador cuando es un **Aggregate Root**: identidad estable + ciclo de vida que **sobrevive a cualquier padre** + invariantes propias en su transacción + —señal más decisiva— **referenciado/compartido por ≥2 padres** ("no canonical parent único"). Si no, es **parte interna** (VO o Entity local) y su CRUD es **faceta** del generador del padre.

Vernon (1 tx/agregado) + Cockburn/Larman (EBP: valor medible + estado consistente) + AIP (1 canonical parent; shared→referenced) + Stripe (reusable→first-class) dicen **lo mismo en 4 vocabularios**.

---

## Entregables

### (b) Conjunto mínimo de criterios — CASCADA (el primero que dispara, decide)
1. **Compartición / cardinalidad** *(el más objetivo)* — ¿lo usan **≥2 padres** o existe **sin** padre? → **generador**. Único padre canónico + muere con él → **faceta**. (AIP-124, Stripe).
2. **Independencia de ciclo de vida** — ¿se crea/edita/versiona/borra en momentos distintos al padre? → generador. ¿Se reemplaza entero con el padre? → faceta (VO · test de Vernon).
3. **Test del EBP / "actor satisfecho"** — ¿gestionarlo deja al actor satisfecho con valor medible **por sí solo**? → generador. ¿Subfunción de un objetivo mayor? → faceta. (Cockburn/Larman).
4. **Invariantes propias en su propia transacción** — ¿reglas de consistencia que se mantienen sin tocar al padre? → Aggregate Root → generador. (Vernon Regla 1).

Mínimo viable: **(1) decide la mayoría**; (2) rompe empates; (3) sanity-check de valor; (4) confirma la frontera transaccional (ata con el criterio (b)).

### (c) Formulación universal
> **"Gestionar un sustantivo S es una unidad de valor propia (un generador) si y solo si S es un Aggregate Root: identidad estable e independiente, ciclo de vida no subordinado a otro objeto, invariantes en su propia frontera transaccional, y —señal decisiva— referenciado por identidad desde / compartido entre ≥2 agregados padre (sin un único padre canónico). Si no, S es parte interna (VO o Entity local) de otro agregado, y su CRUD es una faceta del generador que gestiona ese padre."**

### (d) Casos límite IRREDUCIBLES (juicio humano, no falla del método)
1. **Compartición latente / YAGNI** — hoy 1 padre, mañana podría compartirse (skills, templates, tags). Promover temprano = sobreingeniería; tarde = migración dolorosa. **Default: empezá como FACETA, promové al 2º consumidor real** (= la regla de 3 ocurrencias del CLAUDE.md). Documentá con ADR.
2. **Agregado grande vs chico** — identidad propia pero invariantes fuertes con el padre (¿`Address` es agregado o parte de `Customer`?). Preferí agregados chicos; la línea exacta es juicio del invariante.
3. **El "kite inverso"** — dos sustantivos compartidos que forman **una** unidad de valor (siempre en el mismo journey). El generador los agrupa aunque cada uno sea técnicamente un aggregate. Árbitro = el EBP, no la tabla.

En los 3, el método **señala dónde está la decisión**; la toma el humano (el "juicio humano que lleva el generador"). No es ambigüedad del método — es un trade-off de diseño real.

---

## Para el caso `skills`
Skills **compartidas entre agentes** (decisión de producto tomada: *librería*) → dispara el criterio #1 (compartición) → **`gestionar-skill` es un generador propio**; `configurar-agente` **referencia** skills por ID (las asigna, no las define). Las 4 disciplinas concuerdan. *(Si cada skill viviera/muriera dentro de un agente → tab de configurar-agente.)*

**Corrección al modelo mental:** reanclar de *"Aggregate vs Value Object"* a **"Aggregate Root (compartido / identidad / ciclo propio) vs parte interna"**, con la **compartición** como señal #1.

# Sistema de desarrollo de software con IA — documento maestro

> **El consolidado de las 3 investigaciones** (2026-05-30 · 44 agentes · verificado contra disco y fuentes primarias). Pregunta de fondo: *¿cuál es el mejor sistema de desarrollo de software cuando 1 dev + IA rinde como un equipo (10-100x)?*
>
> **Cómo leer este doc:** la **Parte I-II es lo accionable** (la decisión y el método — léelo). La **Parte III es la biblioteca de referencia** (las escuelas reales + los 5 modelos comparados — consúltala cuando quieras adaptar). La **Parte IV** apunta al detalle crudo. No mezcles *consultar* con *hacer*.

---
---

# PARTE I · LA DECISIÓN (lo accionable)

## El veredicto en 5 puntos

1. **El paradigma del framework está bien. REFINAR, no reemplazar.** Tu espina (visión → piezas → derivados → trabajo) coincide con el estado del arte y **~80% del sistema correcto ya existe** en el framework. Lo confirmaron las 3 investigaciones por caminos independientes.
2. **El meta-principio que unifica todo** (y es tu propio principio, que el framework no se aplicaba a sí mismo):
   > **No mantengas a mano lo que un proceso puede DERIVAR o VERIFICAR.**
   > — *Derivá* lo que sale del código (el as-is factual, el grafo inverso, el status). — *Verificá* lo crítico con gates del harness, no con el juicio del agente.
3. **El delta accionable es CHICO** — y más chico de lo que la propia recomendación quiso vender (su crítico la des-infló verificando que fabricó parte del "sangrado"). El delta real son **3 gates** + cerrar 1 hueco.
4. **El hueco que es TUYO:** el modelo te devuelve el *norte* (tu Discovery = `marco.md`, ya existe) pero dejó sin hogar los *objetivos vivos* (tus Initials). Hay que cerrarlo — propuesta: un `objetivos.md` curado.
5. **El riesgo #1 ahora no es el bot — es seguir investigando.** El catálogo de principios (Parte III) es tu lente para dirigir; no es el trabajo. El trabajo son los 3 gates + el `objetivos.md`.

## Qué hacer (ordenado por leverage)

| # | Acción | Qué cierra | Costo |
|---|---|---|---|
| 1 | **Recortar `/overview` a 2 secciones + existence-check** (`📍 Por dónde voy` + `🛠️ En vuelo`; valida cada slug contra disco) | El dolor diario **y** el incidente de los flujos fantasma | casi gratis (solo recortar + un `ls`) |
| 2 | **Hook `verify-before-write`** (si el target existe y no fue leído este turno → deny + backup) | Los 2 incidentes (la IA inventa / la IA pisa lo bueno) | ~20 líneas, infra ya existe |
| 3 | **Subir el gate de testing al template** (anti-DB-en-unit — la otra sesión ya lo construyó) | La pirámide de tests invertida, en todo proyecto futuro | mover, no construir |
| 4 | **Crear `objetivos.md`** (tus Initials: lista curada con slug + appetite) | El hueco de los "objetivos vivos" | diseño tuyo, chico |
| — | **Revertir el `OVERVIEW.md` corrupto** (`git checkout HEAD -- OVERVIEW.md`) | El dato falso que sigue en disco | 1 comando |

**Diferido** (espera la 3ª ocurrencia): la fitness function de pureza-de-dominio (el motor *ya* escribe neutro), colapsar 14→8 comandos, revisar el board de GitHub (la única ceremonia-de-equipo que sobrevive para vos solo).

---
---

# PARTE II · EL MÉTODO RECOMENDADO

## El modelo ganador: híbrido **"Dominio Vivo + El Taller"** (empate 42/45 en el panel)

> **El dominio como eje organizador, ejecutado por sustracción con gates reales.**

**El dominio es el eje** porque resuelve *cuatro* cosas con *una* idea — y para un director no-programador, el costo dominante es *cuántos conceptos sostener*:
- es el **método de descubrimiento** (tu cadena `JOBS→FLUJOS→ENTIDADES→SCHEMA→PROYECCIÓN`),
- es la **unidad de contexto** (la pieza/shard = un *bounded context*),
- es el **ancla del norte curado** (el job es underivable → se cura),
- es la **frontera** que la IA respeta y el gate verifica.

**Ejecutado por sustracción** (de "El Taller"): se refina aplicando el propio principio del framework a sí mismo, con el cambio mínimo verificable — sin importar una sola pieza de ceremonia de equipo.

## El día a día que recupera tu claridad

```
$ /overview

📍 POR DÓNDE VOY
   Próximo objetivo: → editor-nl
   Por qué: el operador necesita refinar en NL antes de que el inbox tenga qué mostrar.
   Próximo: /breakdown editor-nl

🛠️ EN VUELO
   branch: main · sin plan activo · último shipped: rag-citations · issues: 0
```

5 líneas, no 108. Cada slug **verificado contra disco en el instante** (si no existe, no se imprime → mata el incidente fantasma). **Tres velocidades selladas por derivabilidad:**
- **El NORTE** (se *cura* · cambia por trimestre): `marco.md` — el JTBD + outcomes. Es tu Discovery, estable, no se mueve solo.
- **Los OBJETIVOS** (se *curan ligero* · cambian por semana): tus Initials → el `objetivos.md` a crear (slug + appetite).
- **El QUÉ-HACER-HOY** (se *deriva* · efímero · cero archivo): `/overview` lo regenera de `gaps.md` + `gh issue list` + `git log`.

## De dónde sale el 10-100x (el harness, no un agente más listo)

La evidencia es contundente: *LangChain saltó 52.8%→66.5% en Terminal-Bench cambiando solo el harness, no el modelo.* El harness son cuatro mecanismos, todos ya en el framework:
1. **Contexto justo** — `/prime` carga la pieza + vecinos a 1 nivel (~300 tokens enfocados ≫ 113k; *la coherencia estructural empeora el rendimiento* — Chroma).
2. **Un solo escritor + exploración paralela read-only** — paralelizá leer, serializá escribir/decidir (Cognition + Anthropic convergen).
3. **Handoff `/clear` plan→implement** — contexto fresco al que escribe (el único handoff con justificación *técnica*).
4. **Gates deterministas para lo no-negociable** — el juicio del agente se reserva para lo no-chequeable (un agente es juez sesgado de sus propios verdes — Goodhart).

> **El insight que invierte la intuición:** los 5 principios (Modularidad/Cohesión/SoC/Abstracción/Acoplamiento) **se vuelven MÁS importantes con IA, no menos.** La fricción que forzaba la modularidad desaparece por los dos lados: vos te comunicás con vos mismo → monolito (Conway); y la IA cae en el atajo estadístico → *"Hallucinated Coupling"* / ball-of-mud. Por eso la frontera debe **curarse** (en el TO-BE) + **verificarse** (con un gate) — no confiarse al default.

---
---

# PARTE III · LA BIBLIOTECA DE REFERENCIA (los ejemplos)

## A · Las escuelas reales — cómo se ordena el desarrollo, y cómo se re-localiza a 1 dev + IA

> Por cada principio: lo de la izquierda es atemporal (se conserva); lo de la derecha es cómo se ve para 1 dev + IA (cambia el portador — el **contexto** es el lector, la **IA** el constructor, el **gate** el árbitro). Lo que es "coordinación de personas" se descarta (para N≈1 vale cero).

### Equipos grandes (Google · Amazon · Meta · Microsoft)
| Principio | Para 1 dev + IA |
|---|---|
| **Design-doc**: escribí el porqué + non-goals + alternativas antes de construir (Google/Ubl) | El **TO-BE del shard** — los *non-goals* le dicen a la IA *qué NO inventar*. (Descartá: el foro de revisión senior, el template largo.) |
| **Working Backwards/PRFAQ**: definí el resultado para el usuario antes que los medios (Amazon) | El **JOB arriba del `/discover`**; la IA escribe el borrador y te devuelve las preguntas que no cierran. (Descartá: el press-release, la reunión de 6 páginas.) |
| **Code review**: una segunda mirada distinta del autor (Microsoft/Google) | **Agente crítico adversarial con `/clear`** (objetivo: romper). Lo chequeable → gates; el crítico opina lo no-chequeable. (Descartá: el LGTM social, la cola de revisores.) |
| **API-mandate**: las fronteras son contratos, no convenciones (Bezos) | Un **gate del harness** lo verifica (la IA, como un ingeniero apurado, *sí* alcanza internals). Tu `where:{tenantId}` ya *es* esto. |
| **Monorepo/trunk**: una verdad contra HEAD, cambio atómico (Google) | El **hook `verify-before-write`** = la one-version-rule aplicada al agente. |
| **Two-pizza / carga cognitiva acotada** (Amazon/Team Topologies) | Acotá el **contexto a la ventana de atención útil** de la IA, no a un equipo. |

### Open-source maduro (Linux · Rust RFC · Python PEP · IETF)
| Principio | Para 1 dev + IA |
|---|---|
| **Propuesta-antes-del-cambio, escalada al PESO del cambio** (Rust RFC) | El TO-BE/spec se exige *solo* si el cambio mueve una frontera/regla/decisión; si no, directo a implementar. |
| **Rationale registrado y citable, incluyendo lo rechazado** (PEP/Nygard ADR) | El **ADR citable** es la red anti-"blind-reversal": la IA es el "recién llegado que olvidó el contexto" en *cada* turno fresco (`/clear`). |
| **Una regresión es un bug, no importa si el código nuevo es "más correcto"** (kernel) | La **verdad ejecutable gana al ESCRIBIR**: el disco gana sobre el plan en memoria (= el fix del incidente 2). |
| **Ownership por área** (kernel maintainers) | El **shard ES el área**; el contexto acotado vuelve a la IA "el experto de esta área ahora". (Descartá: la jerarquía de maintainers, los 4 roles.) |

### Modelado de dominio (DDD · Event Storming · JTBD · Problem Frames)
| Principio | Para 1 dev + IA |
|---|---|
| **Descubrí desde el PROBLEMA, no desde el schema; el comportamiento primero, las entidades emergen** (los 4 convergen) | Tu cadena `JOBS→FLUJOS→PIEZAS→SCHEMA→PROYECCIÓN`, ciega al código. Produce el **contexto curado**, no código. |
| **El lenguaje ubicuo (1 significado/término) es load-bearing** (Evans/Fowler) | El **filtro semántico**: *"los LLMs son amplificadores"* — afirmá que *order* significa X y la IA amplifica tu claridad; sin él, amplifica tu ambigüedad en ball-of-mud. |
| **El JOB es estable, la solución es volátil** (Ulwick) | El norte se ancla al job (se *cura*), nunca a la implementación (se *deriva*). El job de escuchar música sobrevivió disco→cassette→CD→streaming. |
| **El schema se proyecta de vuelta como config UX** (CQRS/hexagonal) | La **PROYECCIÓN** = tu línea anti-Voiceflow hecha arquitectura. *(Caveat: este 5º eslabón es solo para productos-plataforma; un CLI no lo tiene.)* |

### Disciplina de diseño (Parnas · Conway · Fitness Functions · Hexagonal)
| Principio | Para 1 dev + IA |
|---|---|
| **El criterio de frontera es el CAMBIO, no el flujo** (Parnas 1972) | En el TO-BE: "incluye X · NO incluye Y → otra pieza". Si la frontera sobrevive a un rename es real; si se cae, era flujo accidental. |
| **La conformidad arquitectónica es objetiva, continua, temprana** (Ford) | Las propiedades de los 5 principios → gates deterministas (sin ciclos vía `madge`; pureza-de-dominio; `<500` líneas). |
| **El borde con lo externo es un contrato testeable** (Cockburn) | La **testabilidad-en-aislamiento es el único proxy barato de "buen diseño" que un no-programador puede dirigir** sin leer el código. |

### Frontera agéntica + la tesis 10-100x (Anthropic · Cognition · Karpathy · METR)
| Principio | Para 1 dev + IA |
|---|---|
| **El cuello de botella es el CONTEXTO, no la inteligencia; el contexto se degrada y puede mentir** | Curá lo que la IA *ve*; cada token compite por atención. *"¿quitar esto haría que la IA se equivoque? si no, cortalo."* |
| **Just-in-time con punteros** (grep on-demand ganó a pre-indexar "by a lot") | El shard ancla a `model Contact`, no lo copia. Un diagnóstico load-bearing se re-lee de la fuente en una tool-call *aislada*. |
| **El cuello de botella se mudó** de producir (barato) a **decidir/validar/dar-contexto** (el mutex serial del único humano) | El sistema blinda lo verificable para concentrar tu juicio escaso en lo que no se delega. |
| **El 10-100x es real pero CONDICIONAL; la auto-percepción miente** (METR: −19% real / +20% percibido en código maduro) | Medí por resultado verificado E2E, no por volumen ni sensación. El moat "qué-no-romper" pasa de útil a crítico cuando el código madura. |
| **El proceso escala con personas (≈1), no con la ambición del producto** (LeSS) | La poda cae 100% sobre coordinación, 0% sobre contexto. Producto complejo → más *shards*, nunca más roles/boards/milestones. |

## B · Los 5 sistemas de desarrollo evaluados (las opciones)

| Modelo | Tesis en una línea | Panel | Fortaleza | Debilidad |
|---|---|:--:|---|---|
| **Dominio Vivo** | El dominio es el centro y el lector — un eje resuelve descubrimiento + contexto + norte + frontera | **42** | Coherencia total alrededor de un eje (1 concepto, no 4 mecanismos) | Gap operativo: predica curar-y-verificar pero deja las fronteras como prosa |
| **El Taller** (AgentOS refinado) | Un escritor que cura la intención y cablea los gates; refinar el framework por sustracción | **42** | Disciplina + honestidad: cierra el gap con código real, no prosa | Es más una lista-de-fixes-de-este-repo que un eje organizador |
| **Norte + Specs** (minimalista) | Cura solo lo underivable; derivá todo lo demás; verificá lo crítico con gates | **38** | Máxima alineación con la frontera 2026, mínima superficie de drift | Radicalismo: al madurar el código entra en zona METR donde el moat es crítico |
| **Discovery-Driven** | Dual-track: norte curado ∥ objetivos vivos | **36** | Escala el eje correcto (contexto sí, coordinación no) | Presenta gates que aún no existen como si existieran (harness aspiracional) |
| **AI-Native Emergente** | Reordenar el sistema desde cero para 1-dev+IA | **36** | Diseño brillante, libre de ataduras | Maximalista (~30 marcos) y "desde cero" cuando ~80% ya existe |

**Por qué el híbrido y no uno solo:** "Dominio Vivo" puro tiene el eje pero deja las fronteras como prosa; "El Taller" puro tiene la disciplina pero es una lista de fixes sin eje. El ganador es *el dominio como eje (Dominio Vivo) ejecutado por sustracción con gates reales (El Taller)*, + un refinamiento de "Norte+Specs": el umbral "¿esto merece spec?" se calibra con el **peso del cambio**, no con el tamaño del producto.

> **La honestidad que hereda el ganador** (su crítico verificó a disco y descontó la sobreventa): la "contradicción bi-temporal en `agente.md`" que se citó como sangrado **es falsa** (el shard la reconcilia como cleanup-YAGNI); anclar-a-símbolo y derivar-`deps_in` **ya existen**. Descontado eso, el delta real son los 3 gates de la Parte I.

---
---

# PARTE IV · EL CAMINO (las 3 investigaciones)

Este maestro consolida tres estudios; el detalle de cada uno vive en su doc:

1. **WF1 — Diagnóstico del paradigma** → `2026-05-30-diagnostico-paradigma-y-simplicidad.md`
   *Refinar-no-reemplazar · los 2 incidentes = 1 bug (ground-truth asimétrico) · la deuda de testing inherente al agentic coding (Goodhart).*
2. **WF2 — La teoría del contexto** → fusionado en `2026-05-30-estrategia-integrada.md`
   *Las 3 verdades (código/pesos/contexto) · el eje correcto es DERIVABILIDAD no tiempo · el AS-IS-como-prosa driftea.*
3. **WF3 — El sistema de desarrollo con IA** → `2026-05-30-decision-sistema-desarrollo.md`
   *Las 7 escuelas mapeadas · los 5 modelos · el catálogo · la decisión.*

*(Los hallazgos crudos completos —8-13 por workflow, con todas las citas— quedaron en los outputs efímeros de cada run; si hace falta persistir alguno, se vuelca bajo pedido.)*

---

> **Cierre.** Tres investigaciones rindieron muchísimo y la conclusión madura es anticlimática a propósito: el paradigma estaba bien, el delta es chico, y el valor ahora está en *aplicar*. Este doc es tu biblioteca de método — tu ventaja competitiva, para dirigir y adaptar. El trabajo concreto son los 4 ítems de la Parte I.

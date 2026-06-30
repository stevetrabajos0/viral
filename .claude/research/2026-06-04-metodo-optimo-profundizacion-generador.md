# Brief de deep-research · El método ÓPTIMO de profundización de un generador (framework)

> **Estado:** brief listo · pendiente: correr `deep-research` con este framing → el reporte aterriza ACÁ (mismo folder) → aplicar a `/discover` (incremental) + `/breakdown` + la doctrina QUÉ/CÓMO. **Este archivo es durable** (sobrevive al auto-compact del contexto · un yo en contexto fresco puede lanzar el research solo con esto).

## Por qué (el gap que lo motiva)
Dogfoodeando `/discover conversar-resolver` (modo incremental · profundizar un generador `esbozo`→rico) sobre el proyecto **agentos**, el dueño sintió la profundización **caótica** y detectó que la **arquitectura del motor (routing/runtime) se difería a `/plan`** — cuando es decisión de **diseño**. Síntoma de que **el método de profundización de un generador es el punto flojo del framework.** Objetivo: que profundizar deje **cero ambigüedad** → `/breakdown`, issues y `/plan` **precisos**.

## La pregunta (universal · NO de producto)
> Método óptimo para llevar la spec de un feature/capability de alto-nivel (un párrafo/stub) a un estado **no-ambiguo y listo para descomposición + implementación precisas** — especialmente cuando el feature **atraviesa muchos componentes** — y **dónde está la frontera** entre decisiones de **arquitectura (se resuelven en la spec)** vs de **implementación (se difieren al implementador)**.

## Hipótesis actual (del dogfood · el research VALIDA + ENRIQUECE, no parte de cero)
1. **Generador-DRIVEN, pieza-LANDED:** la journey del generador surfacea los gaps; el diseño-detalle aterriza en los shards de las **piezas**. → organizar la profundización **por pieza**, no saltando.
2. **Vara de "listo para breakdown"** = (a) todos los caminos alternativos cubiertos · (b) reglas no-triviales en **3-capas** (EARS+RFC2119+ejemplo · crisp/testeable) · (c) **arquitectura de las piezas CORE diseñada** (no diferida a /plan) · (d) cero ambigüedades fundamentales abiertas.
3. **Frontera QUÉ/CÓMO afilada:** la **arquitectura diferenciadora** (aunque suene a "mecanismo") = diseño (spec) · solo la **realización local** = `/plan`.

## Los 3 gaps específicos a llenar
- ¿Feature-centric vs component-centric al profundizar algo que **atraviesa muchos componentes**? ¿Cómo se organiza sin caos?
- ¿**Dónde** está la frontera arquitectura-de-diseño vs realización-de-implementación — sobre todo para componentes **CORE/diferenciadores**?
- ¿Cómo se evitan **los dos errores**: over-spec (premature depth) Y under-spec (ambigüedad que fuerza a inventar)?

## Métodos establecidos a sintetizar
Spec-driven development (**Spec Kit · Kiro**) · **Event Modeling / Event Storming** · **Specification by Example / BDD** · **Definition of Ready** (Scrum/SAFe · = la "vara") · **EARS · arc42 · C4** (los que el framework YA usa → refinar, no reemplazar).

## Disciplina de convergencia (canon del owner)
"huele→confirma · no over-research". Validar la hipótesis + llenar los 3 gaps. Si converge en un delta chico → **aplicar**, no investigar un 4º. NO pescar.

## Qué produce → la mejora al framework
Refinamiento concreto del método de profundización: cómo `/discover` incremental + `/breakdown` afinan un generador (organización por-pieza · la frontera diseño-vs-/plan para piezas core · la "definition of ready" como **vara explícita**). Eso vuelve issues y planes precisos.

---

# HANDOFF COMPLETO (para el yo post-compact / sesión nueva · leé esto primero)

## La decisión rectora (por qué existe agentos)
El dueño tiene un **producto maduro y caótico** (Agent-OS · `/Users/estebanmontano/Desktop/Proyectos/Agent-OS` · repo GitHub `clinicaai`) — una fábrica de agentes IA construida **sin framework**, con años de deuda, falta de enfoque, sobre-ingeniería. Decidió **NO seguir refactorizándolo**, sino **probar su agentos-framework desde cero en un proyecto nuevo y limpio**: `agentos` (`/Users/estebanmontano/Desktop/Proyectos/agentos`). La hipótesis: *si el framework es realmente poderoso, tendré un proyecto limpio rápido (no como Agent-OS).* Modo elegido: **"nuevo hogar del producto"** — reconstrucción limpia de la MISMA visión (la fábrica de agentes), pero **re-descubierta** (NO pegada de marco.md), cosechando los packages probados de Agent-OS (Meta/WhatsApp · multi-tenant · AI factory) **cuando el roadmap los traccione** (pull, no push upfront).

## Perfil del dueño (cómo trabajar con él)
- **Dirige, no programa** (no-programador ambicioso · delega al framework + la IA · su techo = su juicio para dirigir/validar). NO abrumarlo con internals; pregunta corta → respuesta corta; "profundo" explícito → ahí sí fondo.
- **El framework ES su ventaja competitiva** — refinarlo es trabajo legítimo, NO desenfoque. NO presionar hacia "terminá el bot/el cliente que paga".
- **Anti-inflación / "afilar = quitar"** · **vocabulario universal en el framework, jamás conceptos de un dominio** (§11.7) · **memoria estrictamente project-scoped** (nunca global) · valora **honestidad** (me refuta seguido y tengo que reconsiderar genuinamente · varios aciertos suyos corrigieron mi diseño esta sesión).

## El arco de la sesión (qué hicimos · todo commiteado+pusheado)
1. **Bootstrap:** creé `agentos` · instalé el framework bajo `.claude/` (14 comandos, skills, hooks, doctrina) · higiene (`.gitignore`, permiso push-main) · `git init` + baseline. Sin código de producto — empieza limpio a propósito.
2. **discover → synthesize** (en la sesión de agentos · yo de copiloto): la visión completa en `agentos/docs/vision/`:
   - 3 actores (Contacto · Operador dueño/staff · Builder) · **2 nortes** ("el contacto resuelve solo"→conversar-resolver · "time-to-launch un vertical"→armar-pack).
   - **11 generadores** (set CERRADO y universal · los verticales son CONFIG/packs, no generadores): conversar-resolver · anticiparse · activar-pack · configurar-agente · conectar-sistema · gestionar-contactos · lanzar-campaña · atender-escalado · medir · gestionar-equipo · armar-pack.
   - **Taxonomía de datos 4 patas:** skill (capacidad) · tool (verbo) · **resource** (registro estructurado) · knowledge (texto) · + **capability** (bundle de dominio · código-1-vez · demand-pulled).
   - **Keystones (ADRs):** DATO-vs-CÓDIGO (litmus de horizontalidad) · event-driven (motor neutro + reacción por pack) · skills siempre declarativas · tool registry-as-data + ejecutores genéricos + capa RESOLUCIÓN (verbo universal/adapter per-tenant vía port) · pack overlay/plantilla-viva · config 3 capas (persona siempre/skill por intención/KB por relevancia) · capability código-por-dominio · campaña unificada · escalado takeover-total v1.
3. **Refinamientos del framework (5 Paquetes · repo `agentos-framework` · pusheados):**
   - **J:** context-awareness (discover/roadmap detectan modo) · fase de FUNDACIÓN (profundidad-de-core para lockear keystones · corrige el §5 idealizado) · línea QUÉ/CÓMO · **lente de modelo-de-datos** · gap-check per-generador · 2 altitudes de arquitectura.
   - **K:** limpió §11.7 (el litmus de amplitud usaba conceptos AgentOS → universalizado).
   - **L:** **quitó** el marcador de skeleton (el dueño lo cazó redundante · roadmap deriva el orden del grafo+valor · afilar=quitar).
   - **M:** roadmap **name-first** (la línea lidera con el slug).
4. **roadmap** (`agentos/docs/vision/roadmap.md`): auto-derivó (validó J/L). **Now** = inbound skeleton (conversar-resolver · conectar-sistema · activar-pack [pack clínica a mano]) · **Next** = armar-pack · configurar-agente · gestionar-contactos · anticiparse · lanzar-campaña · **Later** = atender-escalado · medir · gestionar-equipo. Decisión: pack-a-mano + outbound-en-Next → el `Now` es el inbound skeleton más fino (prueba norte #1).

## El thread que disparó ESTE research
El dueño quiso profundizar `conversar-resolver` (`/discover` incremental) y sintió **caos** (un generador core atraviesa 11 piezas → cross-cut) + cazó que la **arquitectura del motor (routing/runtime) se difería a `/plan`** cuando es **diseño**. → **el método de profundización es el punto flojo del framework** → este deep-research (universal · ver arriba).

## Estado del PRODUCTO (agentos · pausado a mitad · para cuando volvamos)
La profundización de **`conversar-resolver`** (`/discover` incremental, en la sesión de agentos) quedó **pausada a mitad** — fue lo que disparó este research. Estado:
- **Lockeado** (no re-abrir): los ADRs + el contrato base + las excepciones ya esbozadas (baja-confianza · pide-humano · regla-operador · ráfaga=coalesce · cambio-de-tema · abandono=evento+visible).
- **3 forks de producto pendientes** (mi rec entre paréntesis): **identidad** ante acción sensible (Opción 4 *lo decide el pack* como MODELO · pero *confiar-en-el-canal* como default del skeleton · verificación fuerte diferida · roza la abierta de compliance) · **confirmación default** cuando la skill no especifica autonomía (Opción 1 *confirmar = default seguro*) · **no-texto v1** audio/imagen (Opción 1 *rechazo amable*).
- **Gaps de diseño que propongo YO** (no son del dueño): tool-failure/vacío (distinguir "no hay turnos"=resultado-de-negocio vs "calendario caído"=falla-técnica) · slot-filling / conducción multi-turno · saludo del 1er contacto + cierre.
- **El insight clave:** la **arquitectura del `cerebro-runtime`** (routing/orquestación) es **DISEÑO** (deep-research-worthy), NO `/plan`. Para diseñarla → **cosechar Agent-OS**: el deep-research del **router single-call** (prepareStep · dialog-stack · keep=no-route) + los shards `piezas/orquestacion`/`runtime`/`scheduling` de Agent-OS. NO re-investigar lo ya investigado.

## Próximo paso concreto
1. **Correr el deep-research** (el framing de arriba) → reporte a este folder (`research/`).
2. Aplicar → **Paquete N** (QUÉ/CÓMO para piezas CORE: arquitectura diferenciadora = diseño/deep-research, no /plan · "definition of ready" como vara explícita · organización por-pieza al profundizar). Refina `/discover` incremental + `/breakdown` + la doctrina.
3. **Con el método mejorado**, TERMINAR la profundización de `conversar-resolver` (responder los 3 forks · diseñar la arquitectura del runtime cosechando Agent-OS · cubrir tool-failure/slot-filling) → recién ahí **`/breakdown conversar-resolver`**.

> **Caveat de memoria:** una sesión fresca en `agentos`/`framework` NO carga la memoria rica de Agent-OS (project-scoped). **Este handoff ES el contexto primario** — el resto está en git (Paquetes, visión, roadmap).

## Repos / paths
- Framework: `/Users/estebanmontano/Desktop/agentos-framework` (remote `stevetrabajos0/agentos-framework` · main).
- Proyecto piloto: `/Users/estebanmontano/Desktop/Proyectos/agentos` (sin remote · solo local).
- Producto viejo (a NO tocar salvo cosechar): `/Users/estebanmontano/Desktop/Proyectos/Agent-OS`.

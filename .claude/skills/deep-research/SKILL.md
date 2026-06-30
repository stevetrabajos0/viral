---
name: deep-research
description: Investiga un tema a fondo en la web con UN SOLO agente profundo (NO un workflow multi-agente). Usar cuando una pregunta no trivial necesita fuentes reales, comparar opciones, validar estándares o entender un dominio nuevo. NO para datos triviales (eso es 1-2 WebFetch directos).
context: fork
---

# Investigación web profunda — UN agente, a fondo (NO workflow)

> **Esto NO es un workflow multi-agente.** Es **un solo agente que investiga profundamente** — profundo, no ancho. Un agente que lee a fondo > muchos agentes que rozan. Si alguna vez se necesita amplitud masiva con verificación adversarial cruzada (un fleet), eso es **otra cosa** y se pide explícito como workflow — esta skill es deliberadamente **un agente, liviana en orquestación, profunda en lectura.**

## Cómo correrla — escalá el esfuerzo, NUNCA fan-out de agentes

- **Trivial** (un dato · un precio · una página) → **NO uses esta skill.** Hacé 1-2 `WebFetch`/`WebSearch` directos.
- **Moderado / Complejo** (comparar · validar un estándar · entender un dominio) → **UN** agente corre el protocolo. Dos formas, ambas un-solo-agente:
  - **Inline:** vos mismo corrés el protocolo (WebSearch + varios WebFetch + síntesis) en el turno.
  - **Delegado:** spawneás **UN** agente (Agent tool · `subagent_type: general-purpose`) con el protocolo en el prompt, y devuelve la síntesis citada.

  *(Si el tema tiene sub-ejes disjuntos, el MISMO agente los cubre en secuencia — NO spawnees uno por sub-eje. Profundidad secuencial, no fan-out.)*

## El protocolo (va en el prompt del agente, o lo seguís inline)

1. **Buscar** (WebSearch) → fuentes candidatas (títulos + URLs). Esto da snippets, no contenido.
2. **Leer** (WebFetch) las más relevantes — **varias, a fondo** → el contenido real de cada página, no el snippet.
3. **Cruzar** las fuentes → si se contradicen, es **señal** (señalala), no ruido.
4. **Sintetizar** con **citas** (URLs) → conclusión accionable + las fuentes que la respaldan.

## Reglas
- Siempre reportá **qué leíste** (URLs), no "investigué" a secas.
- Distinguí **consenso** de **interpretación**, y **evidencia dura** de **marketing**.
- Si no encontrás algo claro, **decílo** — no inventes.
- **Un agente, profundo.** El costo de un fleet (decenas de agentes + verificación) casi nunca se justifica sobre un agente que lee bien; reservalo para pedidos explícitos de auditoría adversarial.

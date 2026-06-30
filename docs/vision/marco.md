# Marco — Viral Content Agent

## Problema
Dueños de pequeños negocios (locales, ecommerce) necesitan contenido viral para marketing pero **no tienen tiempo ni expertise** para crear contenido que funcione. No saben marketing, necesitan que alguien entienda su negocio y produzca contenido que venda.

## Usuarios (JTBD)
- **Dueños de pequeños negocios** (locales, ecommerce) que necesitan contenido pero no tienen tiempo/expertise
- **Equipos de marketing/content studios** de empresas medianas (futuro)
- **Agencias de marketing** que quieren productizar su servicio (futuro)

**Job to Be Done:** "Quiero crear contenido viral para mi negocio sin tener que aprender marketing o dedicar horas a producirlo."

## Outcomes (cómo se mide el éxito)
- **Conversión** (ventas, leads) — El contenido debe generar resultados de negocio
- **Engagement** (likes, comentarios, shares) — El contenido debe generar interacción
- **Consistencia de calidad + velocidad de producción** — No es "ir viral" una vez, sino producir contenido que consistentemente performe bien, a velocidad

## Restricciones / Invariantes
- **Onboarding primero:** El usuario debe configurar su negocio antes de generar contenido
- **Nicho único al inicio:** Solo se soportará el nicho para el que tengamos ejemplos virales curados
- **Videos cortos:** El foco es TikTok/Reels/Shorts 15-60s
- **Fuera de scope:** Edición automática de video, publicación automática, analytics post, generación de imágenes

## Scope (Must/Should/Won't)
**Must (MVP):**
- Onboarding del negocio (perfil, catálogo, cliente ideal, brand kit)
- Generación de guiones virales completos (escena por escena)
- Chat interactivo con el agente (preguntas de seguimiento)

**Should (Post-MVP):**
- Generación de video con IA (Fal AI)
- Base de ejemplos virales curada automáticamente
- Múltiples nichos

**Won't (Fuera de scope):**
- Edición automática de video (el agente genera el script, pero no edita el video)
- Publicación automática en redes (no postea directamente)
- Análisis post-publicación (analytics del desempeño real)
- Generación de imágenes/assets visuales

## Stack técnico (restricciones)
- **Backend:** Python (FastAPI o Flask)
- **Orquestación:** LangChain o LlamaIndex
- **Base de datos:** PostgreSQL + vector DB (Pinecone/Weaviate para RAG)
- **Transcript/topics:** Supadata.ai
- **Scraping:** Apify (para metadata de videos virales)
- **Video generation:** Fal AI (fase 2)

## Eje dominante
**Generación de contenido viral asistida por IA** — El agente entiende el negocio, aplica frameworks virales probados, y genera guiones completos listos para producir.

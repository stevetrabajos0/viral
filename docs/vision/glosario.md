# Glosario — Viral Content Agent

| Término | Qué es | Ejemplo |
|---|---|---|
| **Harness** | Infraestructura completa alrededor de un LLM (código, configuración, lógica de ejecución) que NO es el modelo mismo. Incluye system prompts, tools, skills, orquestación, hooks, middleware. | El agente creativo `generar-contenido-viral` es un harness que orquesta skills para generar guiones virales. |
| **Skill** | Capacidad especializada (expertise de dominio) que un agente invoca. Es un subcomponente del harness con responsabilidad específica. | `skill-aplicar-frameworks-virales` — Aplica los 24 frameworks de hooks para generar ideas virales. |
| **Orquestador** | Capa separada del harness que coordina múltiples skills. NO es un skill. Decide QUÉ skill llamar y CUÁNDO. | `ORQUESTADOR-GENERAR-CONTENIDO` coordina: referenciar-producto → entender-request → consultar-ejemplos → aplicar-frameworks → escribir-guion. |
| **Catálogo** | Conjunto de productos/servicios del negocio, estructurados como entities con metadata (features, beneficios, target, imágenes). | "Leggings Running Pro" con features ["Térmico", "Secado rápido"] y beneficios ["Mantene seca", "Libertad de movimiento"]. |
| **Nicho** | Vertical de mercado para el cual tenemos ejemplos virales curados (fitness, ecommerce, SaaS, local business). | Al inicio solo soportamos "Ecommerce / Retail" porque tenemos ejemplos curados de ese nicho. |
| **Framework viral** | Patrón documentado de contenido viral (hook, estructura, fórmula). Los 24 frameworks incluyen curiosity gap, pattern interrupt, counterintuitive, etc. | "Transformation narrative" — Problem → Struggle → Solution es un framework que funciona en todos los nichos. |
| **Hook** | Primeros 3 segundos de un video viral. Debe crear curiosity gap o pattern interrupt. | "Lo que nadie te dice sobre X" es un hook de curiosity gap. |
| **Estructura HOOK-HOLD-PAYOFF** | Estructura universal de videos virales: Hook (3 segundos) → Hold (5-10 segundos de contexto) → Payoff (entrega del beneficio). | Un video de 30s: Hook (0-3s) captura atención, Hold (3-10s) eleva stakes, Payoff (10-30s) entrega valor. |
| **Guion completo** | Output del agente: escena por escena con specs técnicas (shots, transiciones, broll, audio, texto overlay). | Escena 1 (0-3s): Hook visual + spoken opener + text overlay + transición + b-roll sugerido. |
| **Specs técnicas** | Especificaciones de producción: shot type, camera movement, lighting, transitions, audio, text overlay timing. | "Shot: Close-up, hand-held, luz natural. Transición: Quick cut to black." |
| **RAG (Retrieval-Augmented Generation)** | Técnica donde el LLM consulta una base de conocimientos (ejemplos virales) antes de generar. | El agente consulta ejemplos virales de fitness antes de generar un guion para leggings running. |
| **Apify** | Servicio de scraping para obtener metadata de videos virales (views, likes, shares, comments, followers). | Usamos Apify para encontrar videos virales del nicho fitness con engagement rate >7.5%. |
| **Supadata.ai** | Servicio de video-to-text que extrae transcript, topics, summaries y structured fields de videos. | Supadata procesa un video de TikTok y extrae: transcript + topics + hook type + formato. |
| **Fal AI** | Servicio de generación de video con IA (fase 2 del proyecto). | El guion aprobado se pasa a Fal AI para generar el video automáticamente. |
| **Onboarding** | Proceso de configuración inicial del negocio (perfil, catálogo, cliente ideal, brand kit). | El usuario completa un formulario y pega info (web, texto) que el skill `organizar-info-caotica` procesa. |
| **Producto/Servicio** | Entity del catálogo que representa lo que el negocio vende. | "Leggings Running Pro" es un producto con id, nombre, features, beneficios, target, imágenes. |
| **Cliente ideal (avatar)** | Definición del target del negocio (demográfico, psychográfico, pains, objections). | "Mujeres 25-40 que corren >5K, buscan rendimiento y confort, objections: precio vs calidad." |
| **Brand kit** | Directrices de marca (tono, estilo, colores, valores). | "Tono: Audaz e inspirador. Estilo: Raw, auténtico, sin sobreproducción." |

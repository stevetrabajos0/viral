---
tipo: core
subdominio: onboarding
deps_out:
  - catalogo-productos
---
# skill-organizar-info-caotica

**Propósito:** Procesar input caótico del usuario (URL de web, texto pegado, descripciones vagas) y extraer structured data del negocio (perfil, productos, target, tono).

## TO-BE — la intención
**Paradigma:** La skill acepta input heterogéneo: URLs, texto libre, archivos. Procesa cada fuente: (a) URLs → scraping de la web, (b) texto → NLP para extraer entidades, (c) descripciones vagas → inferencia con LLM. La skill extrae y estructura: perfil del negocio (nombre, descripción, nicho), productos/servicios (nombre, features, beneficios, precios), cliente ideal (demográfico, pains, objections), tono de marca (formal/casual/audaz). La skill valida coherencia (detecta contradicciones) y genera un perfil organizado que el usuario confirma/edita.

**Invariantes:**
- La skill SIEMPRE genera structured data con campos mínimos: business_profile, productos (array), cliente_ideal, tono_marca
- La skill NUNCA asume valores sin confirmación; siempre presenta el perfil para validación
- La skill SIEMPRE detecta contradicciones obvias (ej. target "mujeres" y "todos los públicos") y pregunta

**UX:** La skill NO tiene superficie propia. Se invoca durante el onboarding de `configurar-negocio` después de cada input significativo. El usuario ve el resultado organizado: "Esto es lo que entendí. ¿Correcto?"

**Anatomía:**
- **Scraper web:** Extrae contenido de URLs (productos, precios, features)
- **Extractor NLP:** Procesa texto libre para identificar entidades (productos, beneficios, target)
- **Inferidor con LLM:** Completa campos faltantes desde descripciones vagas
- **Validador de coherencia:** Detecta contradicciones y genera preguntas
- **Generador de perfil:** Estructura todo en business_profile con formato consistente

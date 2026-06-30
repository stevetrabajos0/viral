---
atraviesa: [skill-organizar-info-caotica, catalogo-productos]
id: configurar-negocio/01
estado: esbozo
prioridad: now
---
# configurar-negocio

**Outcome:** El negocio queda configurado con perfil, catálogo de productos/servicios, cliente ideal y brand kit listos para usar en la generación de contenido. · **Depende de:** N/A · **Superficie:** UI (formulario + input flexible)

# se RECORRE → Journey (feliz)
1. **Usuario accede al onboarding** → Ve formulario simple con campos esenciales (nombre del negocio, qué vende, a quién sirve)
2. **Usuario pega info adicional** (opcional) → URL de web, texto pegado de PDF, descripciones vagas
3. **`skill-organizar-info-caotica` procesa** → Extrae structured data: productos, precios, features, target, tono de marca
4. **Sistema muestra perfil organizado** → "Esto es lo que entendí. ¿Correcto?"
5. **Usuario confirma/edita** → Perfil del negocio queda guardado
6. **Catálogo de productos se crea** → Cada producto/service como entity con metadata
7. **Onboarding completo** → Usuario puede empezar a generar contenido

**Excepciones:**
- **Info insuficiente:** El skill solicita aclaraciones (ej. "¿Vendés productos físicos o digitales?")
- **Info contradictoria:** El skill detecta contradicciones y pregunta al usuario (ej. "Mencionaste 'mujeres' y 'todos los públicos' — ¿cuál es tu target principal?")
- **Scraping falla:** Si la URL no es accesible, el skill pide info manual

**Guardrails:**
- Nunca perder la info del usuario (auto-save en cada paso)
- Validar que campos obligatorios estén completos antes de continuar
- Permitir editar perfil en cualquier momento (no es solo onboarding)

## Capacidades testables
- [ ] **C1** · El sistema PROCESA input caótico (URL + texto pegado + descripción vaga) y EXTRAE structured data (productos con features/beneficios, target definido, tono de marca inferido) — Input: "miweb.com + 'Somos una marca de ropa deportiva para mujeres'" → Output: BusinessProfile con 3+ productos detectados, target "Mujeres 25-40 fitness", tono "Audaz"
- [ ] **C2** · El sistema PERMITE edición del perfil extraído — Usuario puede corregir/agregar campos antes de confirmar
- [ ] **C3** · El sistema CREA catálogo de productos — Cada producto tiene: nombre, descripción, features, beneficios, target_specific, imágenes, palabras_clave, angulos_virales
- [ ] **C4** · El sistema MANTIENE info del negocio (auto-save) — Usuario puede cerrar y volver sin perder progreso

## Composición
- **Places (sección → pieza):**
  - Formulario principal → `configurar-negocio` (generador)
  - Procesamiento de info → `skill-organizar-info-caotica`
  - Catálogo de productos → `catalogo-productos`
- **Jerarquía:** Primario: Formulario principal. Secundario: Catálogo (sección navegable)
- **Wiring:** El formulario llama a `skill-organizar-info-caotica` después de cada input significativo. El catálogo se popula automáticamente desde el perfil extraído.

## Conformance E2E
El usuario completa el onboarding y su negocio queda configurado con perfil completo y catálogo de productos listos para usar en `generar-contenido-viral`. Verificación: El usuario puede seleccionar cualquier producto del catálogo al generar contenido.

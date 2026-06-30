---
tipo: core
subdominio: onboarding
deps_out: []
---
# catalogo-productos

**Propósito:** Almacenar y servir productos/servicios del negocio como entities estructuradas con metadata para uso en generación de contenido.

## TO-BE — la intención
**Paradigma:** El catálogo es una colección de entities (productos/servicios) que el negocio vende. Cada entity tiene: id, nombre, descripcion, tipo (producto/servicio), categoria, precio (opcional), features (lista), beneficios (lista), target_specific (opcional), imagenes (URLs), url_pagina (opcional), tono_sugerido (opcional), palabras_clave (para búsqueda), angulos_virales (sugerencias). El catálogo se popula durante `configurar-negocio` vía `skill-organizar-info-caotica` y se puede editar manualmente. Los productos se referencian por ID en `generar-contenido-viral`.

**Invariantes:**
- Cada producto SIEMPRE tiene fields mínimos: id, nombre, descripcion, tipo, features (lista), beneficios (lista)
- El catálogo NUNCA permite productos sin features o beneficios (esencial para generar contenido)
- El catálogo SIEMPRE mantiene `palabras_clave` para búsqueda fuzzy

**Field model:**
- **Campos de sistema (built-in, neutros):** id, tipo, categoria, fecha_creacion, fecha_actualizacion
- **Campos custom (por instancia):** nombre, descripcion, precio, features, beneficios, target_specific, tono_sugerido, angulos_virales, palabras_clave, imagenes, url_pagina

**UX (componente):** El catálogo tiene superficie en dos lugares: (a) **Sección del dashboard** con lista de productos + acciones (editar, eliminar, agregar), (b) **Modal en `generar-contenido-viral`** para selección. En la dashboard, la forma es lista con cards por producto. En el modal, la forma es lista compacta con search. La jerarquía: producto seleccionado es primario en el modal.

**Anatomía:**
- **CRUD de productos:** Crear, leer, actualizar, eliminar entities
- **Buscador fuzzy:** Búsqueda por nombre, palabras_clave, features
- **Validador de integridad:** Garantiza fields mínimos
- **Importador desde web:** Crea productos desde URLs (delega a `skill-organizar-info-caotica`)

**Flujo de datos:**
- **Viene de:** `skill-organizar-info-caotica` (productos extraídos) o manual input
- **Lo transforma:** CRUD + validación + indexing
- **Donde vive:** PostgreSQL (estructurado)
- **A dónde sale:** A `skill-referenciar-producto` (por búsqueda) + `generar-contenido-viral` (por selección)

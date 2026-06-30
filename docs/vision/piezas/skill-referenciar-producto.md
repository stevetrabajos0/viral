---
tipo: core
subdominio: contenido-viral
deps_out:
  - catalogo-productos
---
# skill-referenciar-producto

**Propósito:** Buscar y referenciar productos/servicios del catálogo del negocio para usarlos en la generación de contenido.

## TO-BE — la intención
**Paradigma:** La skill acepta queries de búsqueda (nombre, palabras clave, ID) y retorna entities completas del catálogo con toda su metadata (features, beneficios, target_specific, imágenes, palabras_clave, angulos_virales). La búsqueda es fuzzy: "leggin" encuentra "Leggings Running Pro". La skill NO crea ni modifica productos; solo LEE.

**Invariantes:**
- La skill SIEMPRE retorna una entity con campos mínimos: id, nombre, descripcion, tipo, categoria, features, beneficios
- La skill NUNCA retorna null si hay match; si no hay match, retorna empty con sugerencias
- La skill SIEMPRE incluye el campo `angulos_virales` si está disponible

**UX:** La skill NO tiene superficie propia. Se invoca desde: (a) el modal `/productos` en `generar-contenido-viral`, (b) el comando `/productos` en chat, (c) autocomplete en el input del usuario.

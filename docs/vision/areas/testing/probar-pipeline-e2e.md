---
atraviesa: [base-ejemplos-virales, skill-organizar-info-caotica, skill-aplicar-frameworks-virales, skill-escribir-guion-detallado, orquestador-generar-contenido]
id: probar-pipeline-e2e/01
estado: esbozo
prioridad: now
---
# probar-pipeline-e2e

**Outcome:** Validar que el pipeline completo (Analizador + Generador) puede procesar videos virales reales del nicho y generar guiones de calidad aceptable. · **Depende de:** N/A · **Superficie:** Script/test E2E

# se RECORRE → Journey (feliz)
1. **Analizador procesa videos del nicho** → Apify scraping de videos Ecommerce/Retail virales
2. **Filtros de calidad se aplican** → engagement >= 7.5%, completion >= 80%, shares >= 5%, ratio 5X
3. **Supadata extrae transcript/topics** → Procesa los videos que pasaron los filtros
4. **Agente deriva principios del nicho** → Clasifica y extrae estructuras universales + principios específicos
5. **Base de ejemplos se popula** → Principios y plantillas quedan almacenados
6. **Generador recibe request de usuario** → Usuario quiere contenido para un producto
7. **Generador consulta base de ejemplos** → RAG sobre principios del nicho
8. **Generador produce ideas de guiones** → 3-5 conceptos con frameworks aplicados
9. **Usuario selecciona y moldea idea** → Elige una y puede refinarla
10. **Guion detallado se genera** → Escena por escena con specs técnicas
11. **Validación de calidad** → ¿El guion es utilizable? ¿Tiene estructura HOOK-HOLD-PAYOFF?

**Excepciones:**
- **Sin videos suficientes:** El Analizador no alcanza el umbral mínimo → extender búsqueda de keywords
- **Supadata falla:** Fallback a transcript raw (menos structure)
- **Guiones de baja calidad:** Iterar en prompts del Generador

**Guardrails:**
- Nunca generar guiones sin que el Analizador haya derivado principios (algunos)
- Validar que cada guion tenga los 3 componentes de estructura (Hook-Hold-Payoff)
- Limitar a 5 guiones de prueba por iteración

## Capacidades testables
- [ ] **C1** · El sistema PROCESA 50-100 videos del nicho con Apify → Supadata → Análisis — Input: URLs de videos Ecommerce/Retail → Output: Base poblada con principios del nicho + plantillas extraídas
- [ ] **C2** · El sistema APLICA filtros de calidad correctamente — engagement >= 7.5%, completion >= 80%, shares >= 5%, ratio 5X
- [ ] **C3** · El sistema GENERA ideas de guiones con RAG — Las ideas usan principios del nicho derivados (no solo frameworks universales)
- [ ] **C4** · El sistema PERMITE selección y moldeo de ideas — Usuario elige una de 3-5 y puede ajustar ángulo/tono
- [ ] **C5** · El sistema GENERA guiones completos con specs técnicas — Escena por escena con shots, transiciones, broll, audio
- [ ] **C6** · Los guiones TIENEN estructura HOOK-HOLD-PAYOFF completa — Validación estructural de cada guion generado

## Composición
- **Places (sección → pieza):**
  - Pipeline de análisis → `base-ejemplos-virales`
  - Generación de ideas → `skill-aplicar-frameworks-virales`
  - Escritura de guion → `skill-escribir-guion-detallado`
  - Orquestación → `orquestador-generar-contenido`
- **Jerarquía:** Primario: Pipeline de análisis (offline). Secundario: Generación (online).
- **Wiring:** El pipeline de análisis puebla la base que el Generador consulta. Son fases separadas pero conectadas por la base de ejemplos.

## Conformance E2E
El Analizador procesa videos reales, deriva principios, y el Generador produce guiones que un humano juzga como útiles o no. Verificación: Al menos 3 de 5 guiones pasan el umbral de calidad mínima (estructura completa + ángulo relevante).

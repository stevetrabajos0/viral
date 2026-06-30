#!/usr/bin/env bash
# Script · migrate-format.sh → el SWEEP MECÁNICO de la migración de modelo (rama MIGRAR de /adopt).
#
# Cuando el framework EVOLUCIONA su modelo, el contexto existente queda en formato viejo (model-drift).
# Parte de esa migración es MECÁNICA (no requiere juicio) → este script la hace, determinista e idempotente.
# Hoy cubre UN drift: el `tipo: flujo|capacidad|dato` de los generadores — ELIMINADO en el T5 (poly-jerarquía
# · ningún script lo computa · es ruido inerte). El 5º research: automatizá lo descriptivo de forma agresiva.
#
# Lo que NO hace (es JUICIO, no mecánico · queda para /discover): re-cortar kites, agregar `patron:` a las
# aristas, clasificar subdominios. El sweep toca SOLO lo que no tiene decisión — la línea descriptivo/normativo.
#
# Uso: bash migrate-format.sh [--apply]   (default: --dry-run · muestra el diff, NO toca nada)
# SIEMPRE exit 0. Idempotente (2ª corrida = no-op). Sin jq · grep/sed.
set -uo pipefail

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
GENDIR="$ROOT/docs/vision/generadores"
AREADIR="$ROOT/docs/vision/areas"
MODE="dry-run"
[ "${1:-}" = "--apply" ] && MODE="apply"

[ -d "$AREADIR" ] || [ -d "$GENDIR" ] || { printf 'MIGRATE-FORMAT: AVISO · no existe docs/vision/areas ni generadores · nada que migrar\n'; exit 0; }

# El drift mecánico: la línea `tipo: flujo|capacidad|dato` (tipo viejo de generador · eliminado en T5).
# OJO: las PIEZAS usan tipo: core|supporting|generic (VÁLIDO) → este sweep toca SOLO generadores/ y SOLO los 3 viejos.
RE='^tipo:[[:space:]]*(flujo|capacidad|dato)[[:space:]]*$'

HITS=0
for gf in $(find "$AREADIR" -name '*.md' ! -name '_index.md' 2>/dev/null; find "$GENDIR" -name '*.md' 2>/dev/null); do
  [ -f "$gf" ] || continue
  LINE=$(grep -nE "$RE" "$gf" 2>/dev/null) || continue
  [ -n "$LINE" ] || continue
  HITS=$((HITS+1))
  gname=$(basename "$gf")
  if [ "$MODE" = "dry-run" ]; then
    printf '  ⤳ %s · quitaría → %s\n' "$gname" "$LINE"
  else
    tmp=$(mktemp)
    grep -vE "$RE" "$gf" > "$tmp" && mv "$tmp" "$gf"
    printf '  ✓ %s · tipo: viejo eliminado\n' "$gname"
  fi
done

if [ "$HITS" -eq 0 ]; then
  printf 'MIGRATE-FORMAT: nada que migrar (sin tipos viejos · ya en el modelo nuevo)\n'
elif [ "$MODE" = "dry-run" ]; then
  printf 'MIGRATE-FORMAT: %s generador(es) con tipo: viejo · DRY-RUN (nada tocado) · corré con --apply\n' "$HITS"
else
  printf 'MIGRATE-FORMAT: %s generador(es) migrados (tipo: viejo eliminado)\n' "$HITS"
fi
exit 0

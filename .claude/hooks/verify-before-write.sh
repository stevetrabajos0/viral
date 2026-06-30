#!/usr/bin/env bash
# Hook · PreToolUse(Write|Edit) → RESPALDA un archivo ANTES de pisarlo.
#
# Si la IA va a sobrescribir un archivo que YA EXISTE, copiamos la versión actual
# a `.bak/` primero — así nada se pierde sin posibilidad de recuperar. Cierra los 2
# incidentes donde la IA pisó archivos buenos (una estrategia inventada · una migración
# corregida). Determinístico: lo ejecuta el harness, no el agente (no se puede "saltar").
#
# Degradable: SIEMPRE exit 0 — es un backup, nunca bloquea el Write. NUNCA imprime a
# stdout (en PreToolUse el stdout puede interpretarse; acá solo respaldamos en silencio).
# Recuperar: la copia queda en `.bak/<ruta>.<timestamp>.bak` (git-ignored).
set -uo pipefail

PAYLOAD=$(cat)
FP=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null) || exit 0
[ -z "$FP" ] && exit 0

# ¿el target ya existe en disco? Si es un archivo nuevo, no hay nada que respaldar.
[ -f "$FP" ] || exit 0

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
REL="${FP#"$ROOT"/}"                       # ruta relativa al proyecto (evita colisiones)
TS=$(date +%Y%m%d-%H%M%S 2>/dev/null || echo ts)
DEST="$ROOT/.bak/$REL.$TS.bak"

mkdir -p "$(dirname "$DEST")" 2>/dev/null && cp "$FP" "$DEST" 2>/dev/null
exit 0

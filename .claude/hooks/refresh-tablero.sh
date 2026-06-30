#!/usr/bin/env bash
# Hook · refresh-tablero.sh (SessionStart) → regenera TABLERO.md (el tablero de slices · derive-on-read · Etapa 4).
#
# Corre tablero.sh → genera docs/vision/TABLERO.md (proyección de los outcomes · NO un source editado a mano).
# Escribe a DISCO (como prepare-worktree escribe el .env) · NO inyecta al contexto (respeta la decisión
# anti context-rot · research 2026-06-07 · el resurgimiento es per-comando). Al abrir/`/clear` el archivo
# queda fresco; el dueño lo ABRE para ver los slices. SIEMPRE exit 0 · invisible (silencioso).
set -uo pipefail
ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
TAB="$ROOT/.claude/scripts/tablero.sh"
[ -f "$TAB" ] || exit 0                 # no instalado → no-op
bash "$TAB" >/dev/null 2>&1 || true      # regenera TABLERO.md · nunca rompe el arranque
exit 0

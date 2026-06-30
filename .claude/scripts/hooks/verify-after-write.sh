#!/usr/bin/env bash
# Hook · PostToolUse(Write|Edit) → LINTEA+FORMATEA el archivo recién escrito.
#
# Determinístico: lo corre el harness, no el agente — no se puede saltar ni fingir
# (el agente NO es juez confiable de su propio verde · EvilGenie). Cierra la promesa
# de implement.md L16: "el gate mecánico debe anclarse en un hook, no en el reporte".
#
# Contrato "success is silent, failures are verbose": si el lint pasa, calla (exit 0);
# si falla, reinyecta el error al modelo (exit 2 → Claude Code devuelve el stderr a
# Claude) para que se AUTO-CORRIJA sin que el owner mire cada edición.
#
# Portabilidad: la LÓGICA es universal (acá) · el COMANDO del stack vive en hooks.env
# (lo llena /discover). Degradable: sin hooks.env o sin run_lint → exit 0 (no-op · nunca
# rompe el flujo).
set -uo pipefail

PAYLOAD=$(cat)
FP=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null) || exit 0
[ -z "$FP" ] && exit 0
[ -f "$FP" ] || exit 0

# Solo código — docs/config no se lintean igual (evita ruido en cada .md/.json escrito).
case "$FP" in
  *.md|*.mdx|*.json|*.txt|*.lock|*.yml|*.yaml|*.toml|*.env) exit 0 ;;
esac

# Config del stack del proyecto (separada de la lógica · la llena /discover).
ENV_FILE="$(dirname "$0")/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"
type run_lint >/dev/null 2>&1 || exit 0   # degrada si el proyecto no la definió

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
OUT=$( cd "$ROOT" && run_lint "$FP" 2>&1 )
STATUS=$?

[ "$STATUS" -eq 0 ] && exit 0   # success silent

# failure verbose → el stderr vuelve al modelo (exit 2), que lo corrige
printf '⚠️  lint/format falló en %s:\n%s\n' "$FP" "$OUT" >&2
exit 2

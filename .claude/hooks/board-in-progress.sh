#!/usr/bin/env bash
# Hook · PostToolUse(Write|Edit) → mueve el issue a "In progress" cuando /plan escribe su plan.
#
# Determinístico: se dispara en la ESCRITURA del archivo de plan (`.agents/plans/<N>-*.md`),
# que es el output CORE de /plan (siempre ocurre). NO depende de que el agente "se acuerde"
# de mover la card (una instrucción de comando es advisory = no-determinista · EvilGenie).
#
# El board es vista SUBORDINADA · /prime es el árbitro de la verdad. Por eso este hook es
# best-effort y NUNCA bloquea ni reinyecta: pase lo que pase, exit 0.
#
# Config en hooks.env: BOARD_OWNER + BOARD_PROJECT (número). Si faltan → no-op (off por default).
set -uo pipefail

PAYLOAD=$(cat)
FP=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null) || exit 0
[ -z "$FP" ] && exit 0

# ¿Es un archivo de plan? `.agents/plans/<N>-<slug>.md` → extraé el #N del prefijo.
NUM=$(printf '%s' "$FP" | sed -nE 's#.*/\.agents/plans/([0-9]+)-.*\.md$#\1#p')
[ -z "$NUM" ] && exit 0

# Config del board (off por default si falta).
ENV_FILE="$(dirname "$0")/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"
[ -z "${BOARD_OWNER:-}" ] && exit 0
[ -z "${BOARD_PROJECT:-}" ] && exit 0
command -v gh >/dev/null 2>&1 || exit 0

# IDs del board (dinámico · resiliente · cualquier fallo → exit 0).
PID=$(gh project view "$BOARD_PROJECT" --owner "$BOARD_OWNER" --format json 2>/dev/null \
  | python3 -c "import sys,json;print(json.load(sys.stdin).get('id',''))" 2>/dev/null)
[ -z "$PID" ] && exit 0

FJSON=$(gh project field-list "$BOARD_PROJECT" --owner "$BOARD_OWNER" --format json 2>/dev/null)
SF=$(printf '%s' "$FJSON" | python3 -c "import sys,json;d=json.load(sys.stdin);fs=d.get('fields',d) if isinstance(d,dict) else d;print(next((f['id'] for f in fs if f.get('name')=='Status'),''))" 2>/dev/null)
OPT=$(printf '%s' "$FJSON" | python3 -c "import sys,json;d=json.load(sys.stdin);fs=d.get('fields',d) if isinstance(d,dict) else d;f=next((x for x in fs if x.get('name')=='Status'),None);print(next((o['id'] for o in (f or {}).get('options',[]) if o.get('name','').strip().lower()=='in progress'),'') if f else '')" 2>/dev/null)
JSON=$(gh project item-list "$BOARD_PROJECT" --owner "$BOARD_OWNER" --limit 300 --format json 2>/dev/null)
IID=$(printf '%s' "$JSON" | python3 -c "import sys,json;d=json.load(sys.stdin);its=d.get('items',d) if isinstance(d,dict) else d;print(next((i['id'] for i in its if (i.get('content') or {}).get('number')==$NUM),''))" 2>/dev/null)
CUR=$(printf '%s' "$JSON" | python3 -c "import sys,json;d=json.load(sys.stdin);its=d.get('items',d) if isinstance(d,dict) else d;print(next(((i.get('status') or '') for i in its if (i.get('content') or {}).get('number')==$NUM),''))" 2>/dev/null | tr '[:upper:]' '[:lower:]')

# GUARD: el hook SOLO promueve (Ready/Backlog/sin-status → In progress) · NUNCA revierte.
# /implement edita el plan file para trackear tasks (Task N ✅) → re-dispara este hook;
# sin el guard, una edición POSTERIOR al commit pisaría el Done que puso el post-commit
# hook (race entre los dos hooks · gana el último). Solo avanzamos, nunca retrocedemos.
case "$CUR" in
  "in progress" | "done") exit 0 ;;
esac

if [ -n "$SF" ] && [ -n "$OPT" ] && [ -n "$IID" ]; then
  gh project item-edit --id "$IID" --field-id "$SF" --single-select-option-id "$OPT" --project-id "$PID" >/dev/null 2>&1
fi
exit 0

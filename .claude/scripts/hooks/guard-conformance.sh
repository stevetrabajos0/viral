#!/usr/bin/env bash
# Hook · PreToolUse(Write|Edit) → BLINDA el conformance E2E: el agente NO puede MODIFICARLO.
#
# El conformance es el "¿funcionó?" EJECUTABLE del generador (la 3ª vara). Si el agente puede
# editarlo, hace reward-hacking: lo afloja para que pase (ImpossibleBench: 76-93% · los modelos
# MÁS capaces hacen MÁS trampa · "el juez vive en el workspace editable del agente"). Por eso el
# conformance es INMUTABLE para el agente que lo implementa — sin esto, el verde no significa nada.
#
# Permite la CREACIÓN (archivo NUEVO · /plan escribe el conformance como done-condition) + la EDICIÓN
# de un conformance UNTRACKED (un borrador nacido en ESTA sesión · /implement crea su propio conformance
# en una Task y puede arreglar su type-error DE AUTORÍA antes de commitearlo · v2); bloquea la
# MODIFICACIÓN de un conformance TRACKED (establecido · commiteado). Si un conformance establecido está
# MAL, lo cambia /synthesize|/plan o el dueño — NO /implement. (Caso "un cambio de modelo invalida a
# nivel-TIPO un conformance ajeno tracked": queda gateado al dueño · lo respalda gate-on-stop al cerrar.)
#
# Convención: conformance_re (regex · en hooks.env) matchea los paths de conformance. Sin ella →
# no-op (degrada, nunca rompe — como verify-before-write). exit 2 bloquea + stderr vuelve a Claude.
set -uo pipefail

PAYLOAD=$(cat)
FP=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null) || exit 0
[ -z "$FP" ] && exit 0

ENV_FILE="$(dirname "$0")/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"
[ -n "${conformance_re:-}" ] || exit 0      # sin la convención → no-op (degrada)

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
REL="${FP#"$ROOT"/}"

printf '%s' "$REL" | grep -qE "$conformance_re" || exit 0   # no es un conformance → permite
[ -f "$FP" ] || exit 0                                       # archivo NUEVO (no existe · creación) → permite
git -C "$ROOT" ls-files --error-unmatch -- "$REL" >/dev/null 2>&1 || exit 0   # UNTRACKED (borrador de ESTA sesión · /implement arregla su propio conformance) → permite (v2)

printf '🛡️  El conformance E2E TRACKED es INMUTABLE para el agente: %s\n' "$REL" >&2
printf 'Editarlo para hacerlo pasar es reward-hacking (el verde dejaría de significar nada). Si el\n' >&2
printf 'conformance está MAL, lo cambia /synthesize|/plan o el dueño — NO /implement. Subílo al dueño.\n' >&2
exit 2   # bloquea la modificación

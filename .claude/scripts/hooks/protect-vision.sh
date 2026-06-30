#!/usr/bin/env bash
# Hook · PreToolUse(Write|Edit) → CANDIDATO · protege el contenido NORMATIVO de docs/vision en una migración.
#
# El riesgo (5º research · ironía de Bainbridge): en /adopt rama MIGRAR, el borrador derivado del código
# (as-built) puede SOBREESCRIBIR la visión destilada (la intención · el juicio normativo irreducible: ADRs,
# decisiones, TO-BE). Perder eso = perder meses de criterio. Este guardrail lo blinda — modelado en
# guard-conformance.sh (el conformance es inmutable para el agente; acá lo normativo es inmutable EN migración).
#
# OPT-IN · TEMPORAL (NO como guard-conformance, que va siempre-on). docs/vision se EDITA legítimamente
# (synthesize escribe, reality-check actualiza, distill, el dueño) → un blindaje permanente rompería el framework.
# Por eso: vision_protect_re VACÍO por default → no-op. El dueño lo ENCIENDE solo mientras corre una migración
# riesgosa (apunta a lo que blinda · ej. 'decisiones\.md' o 'docs/vision/piezas/') y lo APAGA al terminar.
#
# CANDIDATO: NO se registra en settings.hooks.json (v1 de /adopt usa diff + confirmación · la disciplina:
# no instalar hooks especulativos · se activa solo si el uso muestra que el diff+confirmación no alcanza).
#
# exit 2 bloquea + stderr vuelve a Claude. Sin la convención → no-op (degrada, nunca rompe).
set -uo pipefail

PAYLOAD=$(cat)
FP=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null) || exit 0
[ -z "$FP" ] && exit 0

ENV_FILE="$(dirname "$0")/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"
[ -n "${vision_protect_re:-}" ] || exit 0      # sin la convención → no-op (degrada · es el default)

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
REL="${FP#"$ROOT"/}"

printf '%s' "$REL" | grep -qE "$vision_protect_re" || exit 0   # no es normativo protegido → permite
[ -f "$FP" ] || exit 0                                          # archivo NUEVO (creación) → permite

printf '🛡️  Visión normativa PROTEGIDA (migración en curso): %s\n' "$REL" >&2
printf 'Sobreescribir la intención destilada (ADRs/decisiones/TO-BE) con el borrador derivado del código es\n' >&2
printf 'el riesgo de la migración (el as-built pisa el by-design). Migrá el FORMATO, preservá el JUICIO.\n' >&2
printf 'Si esta edición es intencional y segura, desactivá vision_protect_re en hooks.env.\n' >&2
exit 2   # bloquea la sobreescritura

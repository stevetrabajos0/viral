#!/usr/bin/env bash
# Hook · Stop → el GATE de "done": no deja TERMINAR con los tests targeted en rojo.
#
# Cuando el agente intenta cerrar, corre los tests RELACIONADOS a lo que cambió (no la
# suite entera · rápido). El agente no certifica su propio verde (EvilGenie) — el harness
# lo verifica. Si está rojo, bloquea el cierre (exit 2 → Claude Code devuelve el stderr a
# Claude, que sigue trabajando).
#
# Same-tree multi-session (workflow §6.1): verifica SOLO lo que ESTE agente editó —los
# Edit/Write del TRANSCRIPT ∩ el git-diff—, NO el git-diff completo (que en same-tree
# incluye el WIP de CÓDIGO de otras sesiones y dispararía tests ajenos en CADA Stop · 1m+).
# Turno solo-docs (sin código del agente) → intersección vacía → no-op instantáneo.
#
# Escape anti-loop: un contador (.claude/.stop-gate-count). Tras 3 rojos seguidos, NO
# insiste solo — ESCALA al owner (exit 0 + aviso) en vez de loopear. Verde → resetea.
#
# Portabilidad: la LÓGICA es universal (acá) · el COMANDO del stack vive en hooks.env.
# Degradable: sin run_test → exit 0 (no-op).
set -uo pipefail

PAYLOAD=$(cat)
# Si ya venimos de un loop de Stop-hook, no re-disparar en cascada.
ACTIVE=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('stop_hook_active',False))" 2>/dev/null)
[ "$ACTIVE" = "True" ] && exit 0

ENV_FILE="$(dirname "$0")/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"
type run_test >/dev/null 2>&1 || exit 0   # degrada si el proyecto no la definió

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
COUNT_FILE="$ROOT/.claude/.stop-gate-count"

# Qué verificar: los archivos que siguen DIRTY (git-diff) ∩ los que ESTE agente editó (del
# transcript). La intersección excluye el WIP de CÓDIGO de otras sesiones (same-tree) — solo
# se testea TU trabajo pendiente. Turno solo-docs → vacío → exit 0 instantáneo (sin vitest).
DIRTY=$( cd "$ROOT" && { git diff --name-only HEAD; git diff --name-only --cached; } 2>/dev/null | sort -u )
TRANSCRIPT=$(printf '%s' "$PAYLOAD" | python3 -c "import sys,json;print(json.load(sys.stdin).get('transcript_path',''))" 2>/dev/null)
MINE=$( python3 - "$TRANSCRIPT" "$ROOT" <<'PY' 2>/dev/null
import sys, json
root = sys.argv[2].rstrip('/') + '/'
seen = set()
try:
    for line in open(sys.argv[1]):
        try: o = json.loads(line)
        except Exception: continue
        c = (o.get("message") or {}).get("content")
        if not isinstance(c, list): continue
        for b in c:
            if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") in ("Edit","Write","MultiEdit","NotebookEdit"):
                fp = (b.get("input") or {}).get("file_path", "")
                if fp.startswith(root): seen.add(fp[len(root):])
except Exception: pass
print("\n".join(sorted(seen)))
PY
)
CHANGED=$( comm -12 <(printf '%s\n' "$DIRTY" | grep -v '^$' | sort -u) <(printf '%s\n' "$MINE" | grep -v '^$' | sort -u) )
if [ -z "$CHANGED" ]; then
  rm -f "$COUNT_FILE"   # nada MÍO dirty (o turno solo-docs) → nada que verificar
  exit 0
fi

# shellcheck disable=SC2086  # $CHANGED se quiere word-split en paths
OUT=$( cd "$ROOT" && run_test $CHANGED 2>&1 )
STATUS=$?

if [ "$STATUS" -eq 0 ]; then
  rm -f "$COUNT_FILE"   # verde → deja terminar + resetea el contador
  exit 0
fi

N=$(cat "$COUNT_FILE" 2>/dev/null || echo 0)
N=$((N + 1))
if [ "$N" -ge 3 ]; then
  rm -f "$COUNT_FILE"
  printf '🛑 Tests targeted en rojo tras 3 intentos. PARÁ y escalá al owner — no insistas solo:\n%s\n' "$OUT" >&2
  exit 0   # escape: deja terminar (no loop infinito) · el aviso ES la escalada
fi
echo "$N" > "$COUNT_FILE"
printf '⚠️  Tests targeted en rojo (intento %s/3). Arreglá antes de terminar:\n%s\n' "$N" "$OUT" >&2
exit 2   # bloquea el Stop → el agente sigue trabajando

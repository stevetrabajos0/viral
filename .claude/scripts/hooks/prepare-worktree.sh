#!/usr/bin/env bash
# Hook · SessionStart → si estás en un worktree con wt_db_auto on, prepara su entorno (includes +
# install + DB local) INVISIBLE, vía `w.sh --prepare-here`. Da invisibilidad a `claude -w` (que crea
# el worktree sin secrets/deps). PARANOICO: no-op por default · exit 0 SIEMPRE (nunca cuelga/bloquea).
# El teardown va en `w.sh --teardown` (al borrar el worktree · no en SessionEnd · no pierde estado).
set -uo pipefail

cat >/dev/null 2>&1 || true   # drena el stdin JSON de Claude Code (no lo usamos)

ENV_FILE="$(dirname "$0")/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"

# gate 1 · flag OFF → no-op (el caso normal · no cambia NADA para quien no lo prenda)
[ -n "${wt_db_auto:-}" ] || exit 0
# gate 2 · sin DB-isolation instanciada en hooks.env → no-op (el proyecto usa el flujo normal)
type wt_db_setup >/dev/null 2>&1 || exit 0
# gate 3 · ¿worktree SECUNDARIO? (NO el repo principal · sino prepararía en tu sesión normal · blast-radius)
gd=$(git rev-parse --git-common-dir 2>/dev/null) || exit 0
case "$gd" in */worktrees/*) ;; *) exit 0 ;; esac

WTPATH=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
# gate 4 · idempotente: la DB del worktree YA está apuntada en su .env → no-op (no re-prepara ni re-migra
#          en cada /clear · compact · resume). Específico de DATABASE_URL · wt_env_file = dónde vive el .env
#          (monorepo: ej. apps/web/.env · default: .env en el root).
grep -qsE '^DATABASE_URL=.*(localhost|127\.0\.0\.1|file:)' "$WTPATH/${wt_env_file:-.env}" && exit 0

printf '⚙️  preparando el worktree (deps + DB local)… unos segundos\n' >&2
W="$(dirname "$0")/../scripts/w.sh"
[ -f "$W" ] && bash "$W" --prepare-here >&2 2>&1 \
  || printf '⚠️  no pude preparar el worktree (¿Docker? ¿w.sh?) · corré w.sh --db a mano\n' >&2
exit 0

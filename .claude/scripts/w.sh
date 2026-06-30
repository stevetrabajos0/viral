#!/usr/bin/env bash
# Script · w.sh <nombre|issue-N> [--db] → arma un WORKTREE listo para trabajar en paralelo, en UN
# comando: git worktree + branch · copia los .worktreeinclude (.env/secrets gitignoreados) · install
# de deps · puerto único (derivado del nombre). Es el "cero manual" del paralelo (workflow §6.2): en
# vez de crear el worktree + instalar + asignar puerto A MANO, lo hace el script.
#
# Stack-agnóstico: lee del hooks.env el CÓMO (wt_install · wt_port_file · wt_port_base · wt_dir ·
# wt_db_setup · wt_db_port_base). Sin esas claves DEGRADA (crea el worktree + branch y avisa qué paso
# saltó · nunca rompe · como los demás scripts). Con --db (o wt_db_auto on) AÍSLA la DB del worktree
# (DB local · puerto único · vía wt_db_setup) → paralelo aun tocando migraciones. NO lanza la sesión:
# deja el worktree listo y te dice cómo abrirla.
#
# Uso: w.sh <nombre>        (ej. w.sh 86 → worktree feature/86 listo)
#      w.sh <nombre> --db   (+ DB local aislada · si wt_db_setup está instanciado en hooks.env)
#      w.sh --teardown <nombre> | --teardown-all   (borra worktree(s) + su DB local · anti-huérfanos)
set -uo pipefail

NAME="${1:-}"
[ -z "$NAME" ] && { echo "uso: w.sh <nombre|issue-N> [--db]"; exit 1; }
WANT_DB=0; [ "${2:-}" = "--db" ] && WANT_DB=1

ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "✗ no es un repo git"; exit 1; }
REPO=$(basename "$ROOT")

# config del proyecto (hooks.env · si existe · degrada sin ella)
ENV_FILE="$ROOT/.claude/hooks/hooks.env"
[ -f "$ENV_FILE" ] && . "$ENV_FILE"
WT_DIR="${wt_dir:-$(dirname "$ROOT")}"
WT_INSTALL="${wt_install:-}"
WT_PORT_FILE="${wt_port_file:-}"
WT_PORT_BASE="${wt_port_base:-4000}"
WT_DB_PORT_BASE="${wt_db_port_base:-5500}"
WT_DB_AUTO="${wt_db_auto:-}"

# modo teardown · limpiar worktree(s) + su DB local (evita contenedores huérfanos de sesiones muertas)
if [ "$NAME" = "--teardown" ] || [ "$NAME" = "--teardown-all" ]; then
  _td_one() {  # <name>
    local n="$1"; local wp="$WT_DIR/${REPO}-wt-${n}"
    type wt_db_teardown >/dev/null 2>&1 && wt_db_teardown "$n" 2>/dev/null && echo "  · DB removida: $n"
    [ -d "$wp" ] && { git -C "$ROOT" worktree remove "$wp" 2>/dev/null && echo "✓ worktree removido: $wp" \
      || echo "  ⚠ $wp tiene cambios sin commitear · mergealos primero (o: git worktree remove --force)"; }
  }
  if [ "$NAME" = "--teardown-all" ]; then
    git -C "$ROOT" worktree list --porcelain | awk '/^worktree /{print $2}' | grep -- "-wt-" \
      | while read -r wp; do _td_one "$(basename "$wp" | sed 's/.*-wt-//')"; done
    echo "→ sweep de worktrees completo"
  else
    [ -z "${2:-}" ] && { echo "uso: w.sh --teardown <nombre>"; exit 1; }
    _td_one "$2"
  fi
  exit 0
fi

# modo prepare-here · prepara el worktree ACTUAL (includes + install + DB) SIN crearlo · lo invoca el
# SessionStart hook (estás DENTRO del worktree · ROOT ya ES el worktree · esto da invisibilidad a claude -w)
if [ "$NAME" = "--prepare-here" ]; then
  WTPATH="$ROOT"
  COMMON=$(git rev-parse --git-common-dir 2>/dev/null) || exit 0
  MAIN=$(cd "$(dirname "$COMMON")" 2>/dev/null && pwd) || exit 0
  NM=$(basename "$WTPATH" | sed 's/.*-wt-//')
  if [ -f "$MAIN/.worktreeinclude" ]; then
    while IFS= read -r rel; do
      [ -z "$rel" ] && continue; case "$rel" in \#*) continue ;; esac
      [ -e "$MAIN/$rel" ] && { mkdir -p "$(dirname "$WTPATH/$rel")"; cp -R "$MAIN/$rel" "$WTPATH/$rel"; }
    done < "$MAIN/.worktreeinclude"
  fi
  [ -n "$WT_INSTALL" ] && ( cd "$WTPATH" && eval "$WT_INSTALL" )
  if type wt_db_setup >/dev/null 2>&1; then
    DB_PORT=$(( WT_DB_PORT_BASE + $(printf '%s' "$NM" | cksum | cut -d' ' -f1) % 400 ))
    ( cd "$WTPATH" && wt_db_setup "$NM" "$DB_PORT" "$WTPATH" )
  fi
  exit 0
fi

BRANCH="feature/$NAME"
WTPATH="$WT_DIR/${REPO}-wt-${NAME}"

# 1 · worktree + branch (idempotente · -d robusto al symlink /tmp→/private/tmp)
if [ -d "$WTPATH" ]; then
  echo "• worktree ya existe: $WTPATH (solo re-corro el setup)"
elif git -C "$ROOT" show-ref --verify --quiet "refs/heads/$BRANCH"; then
  git -C "$ROOT" worktree add "$WTPATH" "$BRANCH" || { echo "✗ no pude crear el worktree"; exit 1; }
  echo "✓ worktree: $WTPATH · branch existente: $BRANCH"
else
  git -C "$ROOT" worktree add "$WTPATH" -b "$BRANCH" || { echo "✗ no pude crear el worktree"; exit 1; }
  echo "✓ worktree: $WTPATH · branch nuevo: $BRANCH"
fi

# 2 · copiar los .worktreeinclude (gitignoreados que el worktree necesita · .env/secrets)
if [ -f "$ROOT/.worktreeinclude" ]; then
  while IFS= read -r rel; do
    [ -z "$rel" ] && continue
    case "$rel" in \#*) continue ;; esac
    if [ -e "$ROOT/$rel" ]; then
      mkdir -p "$(dirname "$WTPATH/$rel")"
      cp -R "$ROOT/$rel" "$WTPATH/$rel" && echo "  · copiado: $rel"
    fi
  done < "$ROOT/.worktreeinclude"
else
  echo "  ⚠ sin .worktreeinclude (los .env/secrets NO se copiaron · creálo si el worktree los necesita)"
fi

# 3 · install de deps
if [ -n "$WT_INSTALL" ]; then
  echo "• install: $WT_INSTALL"
  ( cd "$WTPATH" && eval "$WT_INSTALL" ) && echo "✓ deps instaladas" || echo "  ⚠ el install falló · corrélo a mano en el worktree"
else
  echo "  ⚠ sin wt_install en hooks.env · instalá deps a mano (ej. pnpm install)"
fi

# 4 · puerto único (derivado del nombre · evita choque al correr 2 apps)
PORT=$(( WT_PORT_BASE + $(printf '%s' "$NAME" | cksum | cut -d' ' -f1) % 900 ))
if [ -n "$WT_PORT_FILE" ]; then
  printf 'PORT=%s\n' "$PORT" >> "$WTPATH/$WT_PORT_FILE"
  echo "✓ puerto único: $PORT (en $WT_PORT_FILE)"
else
  echo "  ⚠ sin wt_port_file en hooks.env · puerto sugerido: $PORT (seteálo si corrés 2 apps a la vez)"
fi

# 5 · DB aislada del worktree (--db explícito, o wt_db_auto on · vía wt_db_setup del hooks.env)
if [ "$WANT_DB" -eq 1 ] || [ -n "$WT_DB_AUTO" ]; then
  if type wt_db_setup >/dev/null 2>&1; then
    DB_PORT=$(( WT_DB_PORT_BASE + $(printf '%s' "$NAME" | cksum | cut -d' ' -f1) % 400 ))
    echo "• DB aislada del worktree (puerto $DB_PORT) · wt_db_setup"
    ( cd "$WTPATH" && wt_db_setup "$NAME" "$DB_PORT" "$WTPATH" ) \
      || echo "  ⚠ wt_db_setup falló · ¿corre Docker? · si no, el slice va SECUENCIAL contra la DB compartida"
  else
    echo "  ⚠ DB pedida pero wt_db_setup NO está en hooks.env (no-op) · ver las recetas «DB ISOLATION» · sin esto: slices que tocan migraciones van secuencial"
  fi
fi

echo "→ listo · abrí la sesión aislada:  cd \"$WTPATH\" && claude"
exit 0

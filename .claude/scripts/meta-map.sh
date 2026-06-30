#!/usr/bin/env bash
# Script · meta-map.sh [componente] → el MAPA de componentes del framework (DERIVADO · para /meta).
#
# Es a /meta lo que assemble.sh es a /plan: el contexto computado. Deriva el índice de
# comandos/scripts/hooks de sus front-matters/headers — NO se cura a mano (no se pudre). El PORQUÉ
# (invariantes · decisiones · gotchas) NO va acá: vive en META.md (curado). Acá solo el QUÉ-hay.
# Sin arg: el mapa completo. Con arg (ej. `tablero`): zoom a ese componente + quién lo invoca.
# ROOT se deriva de la UBICACIÓN del script (vive en <source>/scripts/) → lee el source donde vive,
# sin importar el cwd · así /meta lo invoca igual desde el source o desde cualquier proyecto. Sin jq.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ARG="${1:-}"
CMDDIR="$ROOT/commands"
SCRIPTDIR="$ROOT/scripts"

[ -d "$CMDDIR" ] || { printf 'META-MAP: AVISO · no existe commands/ · ¿corrés desde la raíz del source (agentos-framework)?\n'; exit 0; }

# helpers — extraen una línea del front-matter / la 1ª línea de comentario del script
cmd_desc()    { grep -m1 '^description:'   "$1" 2>/dev/null | sed -E 's/^description:[[:space:]]*//'   | cut -c1-96; }
cmd_args()    { grep -m1 '^argument-hint:' "$1" 2>/dev/null | sed -E 's/^argument-hint:[[:space:]]*//' | cut -c1-64; }
script_desc() { grep -m1 '^# '             "$1" 2>/dev/null | sed -E 's/^#[[:space:]]*//'              | cut -c1-100; }

if [ -n "$ARG" ]; then
  printf 'META-MAP · zoom: %s\n\n' "$ARG"
  if   [ -f "$CMDDIR/$ARG.md" ];        then printf 'COMANDO  /%s\n  %s\n  args: %s\n' "$ARG" "$(cmd_desc "$CMDDIR/$ARG.md")" "$(cmd_args "$CMDDIR/$ARG.md")"
  elif [ -f "$SCRIPTDIR/$ARG.sh" ];     then printf 'SCRIPT   %s.sh\n  %s\n' "$ARG" "$(script_desc "$SCRIPTDIR/$ARG.sh")"
  elif [ -f "$SCRIPTDIR/hooks/$ARG.sh" ]; then printf 'HOOK     %s.sh\n  %s\n' "$ARG" "$(script_desc "$SCRIPTDIR/hooks/$ARG.sh")"
  else printf '  (no existe como comando/script/hook · ¿typo? · corré meta-map.sh sin arg para el índice)\n'; exit 0
  fi
  printf '\nConsumidores (comandos que lo nombran):\n'
  found=0
  for f in "$CMDDIR"/*.md; do
    b=$(basename "$f" .md); [ "$b" = "$ARG" ] && continue
    grep -q "$ARG" "$f" 2>/dev/null && { printf '  /%s\n' "$b"; found=1; }
  done
  [ "$found" = 0 ] && printf '  (ninguno · es de uso directo o standalone)\n'
  printf '\n→ el PORQUÉ de %s: buscalo en META.md (decisiones · gotchas) · el CÓDIGO: leé el archivo entero\n' "$ARG"
  exit 0
fi

# --- MAPA completo ---
printf 'META-MAP · el framework de un vistazo (DERIVADO · el porqué → META.md)\n\n'
printf '== COMANDOS · lo que el dueño INVOCA (el valor) ==\n'
for f in "$CMDDIR"/*.md; do [ -f "$f" ] && printf '  /%-13s %s\n' "$(basename "$f" .md)" "$(cmd_desc "$f")"; done
printf '\n== SCRIPTS · el harness que COMPUTA (ensambla/detecta) ==\n'
for f in "$SCRIPTDIR"/*.sh; do [ -f "$f" ] && printf '  %-15s %s\n' "$(basename "$f")" "$(script_desc "$f")"; done
printf '\n== HOOKS · los gates que BLOQUEAN (determinista, no se saltan) ==\n'
for f in "$SCRIPTDIR"/hooks/*.sh; do [ -f "$f" ] && printf '  %-22s %s\n' "$(basename "$f")" "$(script_desc "$f")"; done
printf '\n→ el PORQUÉ (invariantes · decisiones con alternativas · gotchas · lecciones): leé META.md\n'
printf '→ zoom a un componente: meta-map.sh <nombre>  (ej. tablero · reality-check · assemble)\n'
exit 0

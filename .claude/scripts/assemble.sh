#!/usr/bin/env bash
# Script · assemble.sh <slug> → el contexto RELEVANTE de un generador (o pieza): los ADRs que lo
# GOBIERNAN (bloque GOBIERNA · de `gobierna:`) + el scope DIFERIDO que consume (bloque DIFERIDO ·
# de `consumidor:` en los Abiertas·deuda + abiertas.md · resurge por-comando, PULL, no grooming).
#
# El problema que cierra: /plan, /prime leen decisiones.md ENTERO (~40 ADRs) y
# filtran a mano cuáles gobiernan el generador en foco — caro (context rot), frágil (se saltea
# el clave), y viola "el contexto del nivel justo". Esto deriva la INVERSA de `gobierna:` (la
# arista directa que synthesize/distill escriben a mano en cada ADR) → la lista de ADRs
# relevantes, para inyectar en el comando (Fase 1).
#
# Consumidor: la inyección `!`...`` en prime.md (stdout legible · SIEMPRE exit 0, no rompe el render
# del slash-command). plan.md lo corre como paso (Fase 1 · recibe el slice/outcome en foco).
#
# Degradación clave (Fase 2 es ADITIVA): si NINGÚN ADR tiene `gobierna:` que matchee (estado
# actual · ADRs viejos sin el campo) → emite "0 ADR · fallback" → el comando lee decisiones.md
# entero como HOY. Sin backfill: idéntico a hoy. Con `gobierna:` poblado: solo lo relevante.
#
# G2: emite el CONTENIDO de cada ADR (la línea completa · decisiones.md es 1-línea-por-ADR) → el
# agente NO abre decisiones.md (cierra "al final lee todas"). G2b: sigue SOLO refina 1-hop (el
# superseded NO se arrastra · está muerto · dedup · sin hops-de-hops). Presupuesto de chars (excedente
# → título · anti context-rot). Filtra `[Superseded` (los muertos · el flip los marca). Sin jq · grep/sed/find.
set -uo pipefail

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
DEC="$ROOT/docs/vision/decisiones.md"
_pza() { [ -n "$(find "$ROOT/docs/vision/piezas" -name "$1.md" 2>/dev/null)" ]; }
# resuelve un slug de OUTCOME a su archivo: areas/<area>/<slug>.md (nuevo) · fallback generadores/<slug>.md (legacy)
_genfile() { local s="$1" f; f=$(find "$ROOT/docs/vision/areas" -name "$s.md" 2>/dev/null | head -1); [ -n "$f" ] || f=$(find "$ROOT/docs/vision/generadores" -name "$s.md" 2>/dev/null | head -1); printf '%s' "$f"; }
emit_aviso() { printf 'GOBIERNA: AVISO · %s · leé decisiones.md (fallback)\n' "$1"; exit 0; }
# extrae la línea-header de un ADR por su ID · robusto a AMBOS formatos de decisiones.md: `· ADR-N ·`
# (ID entre puntos-medios) y `**ADR-N —`/`**K1 —` (ID tras `**`). En el HEADER el ID va tras `· ` o
# `**`; en la PROSA (`refina ADR-N`) va tras un espacio simple → no matchea (no agarra el header ajeno).
adr_line() { grep -m1 -E "(· |\*\*)$1([^0-9]|$)" "$DEC" 2>/dev/null; }
# resuelve UN arg a su slug. (1) corta en el 1er char no-slug ("slug ¿prosa?" da el slug). (2) si NO
# resuelve a gen NI pieza, pudo tiparse CON espacios ("conectar sistema") → greedy: uní tokens con guion.
_resolve() {
  local raw="$1" s; s="${raw%%[![:alnum:]._-]*}"
  if [ -z "$(_genfile "$s")" ] && ! _pza "$s"; then
    set -f; local acc="" best="" t                            # set -f: la prosa con ? no expande globs
    for t in $raw; do
      t="${t%%[![:alnum:]._-]*}"; [ -n "$t" ] || break
      acc="${acc:+$acc-}$t"
      { [ -n "$(_genfile "$acc")" ] || _pza "$acc"; } && best="$acc"
    done
    set +f
    [ -n "$best" ] && s="$best"
  fi
  printf '%s' "$s"
}

# MULTI-PIEZA: cada arg posicional = UN slug. `/shape` scopea al SLICE pasando sus piezas-de-CONSTRUCCIÓN
# (`assemble flow tenant-config` une SUS ADRs · NO arrastra un hub que solo REFERENCIÁS · evita los 53→hard-negatives).
# Back-compat: `assemble <outcome>` solo (1 arg) sigue EXPANDIENDO su atraviesa (idéntico a hoy).
SLUGS=""
for _a in "$@"; do [ -n "$_a" ] && SLUGS="$SLUGS $(_resolve "$_a")"; done
SLUGS="${SLUGS# }"
LABEL=$(printf '%s' "$SLUGS" | tr ' ' '+')

[ -n "$SLUGS" ] || emit_aviso "slug vacío"
[ -f "$DEC" ]  || emit_aviso "no existe decisiones.md"

# ── 1 · targets = UNIÓN de los slugs (outcome → {slug} ∪ su atraviesa · pieza → solo la pieza) ──
TARGETS=" "
RESOLVED=0
for SLUG in $SLUGS; do
  GENFILE="$(_genfile "$SLUG")"
  if [ -n "$GENFILE" ]; then
    RESOLVED=1; TARGETS="$TARGETS$SLUG "
    ATRAV=$(grep -m1 -E '^atraviesa:' "$GENFILE" 2>/dev/null | sed -E 's/^atraviesa:[[:space:]]*\[?//; s/\].*$//; s/,/ /g')
    for p in $ATRAV; do
      p=$(printf '%s' "$p" | tr -d ' "'\''')
      [ -n "$p" ] && TARGETS="$TARGETS$p "
    done
  elif _pza "$SLUG"; then
    RESOLVED=1; TARGETS="$TARGETS$SLUG "
  fi
done
[ "$RESOLVED" = 1 ] || emit_aviso "'$SLUGS' no resuelve a generador ni pieza"

# ── 2 · recorrer las líneas con gobierna: → match contra TARGETS → IDs DIRECTOS (orden · dedup) ──
DIRECT=""
while IFS= read -r entry; do
  [ -n "$entry" ] || continue
  N="${entry%%:*}"; LINE="${entry#*:}"
  case "$LINE" in *"[Superseded"*) continue ;; esac          # filtro por STATUS (no "supersedes" en prosa)
  ID=$(printf '%s' "$LINE" | grep -oE '(ADR-[0-9]+|K[0-9]+)' | head -1)
  if [ -z "$ID" ]; then                                       # walk-back defensivo (gobierna: en continuación)
    ID=$(sed -n "1,${N}p" "$DEC" | grep -E '^- \*\*' | tail -1 | grep -oE '(ADR-[0-9]+|K[0-9]+)' | head -1)
  fi
  [ -n "$ID" ] || continue
  GOV=$(printf '%s' "$LINE" | sed -E 's/.*gobierna:[[:space:]]*//; s/(\*\*| — | · |\.[[:space:]]).*$//' | tr ',' ' ')
  for g in $GOV; do
    g=$(printf '%s' "$g" | tr -d ' "'\''')
    [ -n "$g" ] || continue
    case "$TARGETS" in
      *" $g "*) case " $DIRECT " in *" $ID "*) ;; *) DIRECT="$DIRECT $ID" ;; esac; break ;;   # dedup por ID
    esac
  done
done <<EOF
$(grep -nE 'gobierna:' "$DEC" 2>/dev/null)
EOF
DIRECT="${DIRECT# }"

# ── 2.4 · PRIORIZAR por RECENCIA (la fecha del header · truth-anchor) ──
# El loop de arriba recorre decisiones.md en orden de ARCHIVO (= cronológico ascendente · ADR-4 primero),
# así que con presupuesto los VIEJOS foundacionales (ADR-4 «DATO-vs-CÓDIGO») ganaban el budget y los
# RECIENTES —el diseño vivo que estás tocando (ADR-98/104)— degradaban a título. Un hub (gestionar-skill ·
# 22 ADRs gobernantes) NO entra entero en el budget → algo SIEMPRE se cae; recencia decide QUÉ se cae: las
# vivas ganan con cuerpo, las viejas-que-ya-sabés degradan a título (rara vez se necesitan enteras para un
# slice puntual). Determinista (sort por la fecha `YYYY-MM-DD` del header · sin fecha → al fondo).
DIRECT=$(for id in $DIRECT; do
  d=$(adr_line "$id" | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}' | head -1)
  printf '%s\t%s\n' "${d:-0000-00-00}" "$id"
done | sort -r | cut -f2 | tr '\n' ' ')
DIRECT="${DIRECT% }"

# ── 2.5 · G2b · multi-hop 1-nivel: SOLO refina ADR-N de los directos (dedup · sin hops-de-hops) ──
# refina = aditivo (el refinado SIGUE vivo · ej. ADR-72 refina ADR-67 → ambos relevantes). NO se sigue
# `supersede`/`reemplaza`: el superseded está MUERTO → arrastrarlo lo re-inyectaba como vivo (el flip a
# `[Superseded` lo saca del DIRECT abajo; no re-traerlo por hop es la otra mitad del fix).
HOPS=""
for id in $DIRECT; do
  FULL=$(adr_line "$id")
  REFS=$(printf '%s' "$FULL" | grep -oiE '(refina)[[:space:]]+((ADR-[0-9]+|K[0-9]+)[/, ]*)+' | grep -oE '(ADR-[0-9]+|K[0-9]+)')
  for r in $REFS; do
    case " $DIRECT $HOPS " in *" $r "*) ;; *) HOPS="$HOPS $r" ;; esac
  done
done
HOPS="${HOPS# }"

# ── 3 · G2 · emitir GOBIERNA con el CONTENIDO de los ADRs (presupuesto ~7000 chars · excedente → título) ──
if [ -z "$DIRECT" ]; then
  printf 'GOBIERNA: %s · 0 ADR con gobierna: para este slug · leé decisiones.md (fallback al comportamiento de hoy)\n' "$LABEL"
else
  TOTAL=$(grep -cE '^-[[:space:]].*(ADR-[0-9]+|K[0-9]+)' "$DEC" 2>/dev/null || echo '?')
  N_DIR=$(set -- $DIRECT; echo $#)
  HOPNOTE=""; [ -n "$HOPS" ] && HOPNOTE=" + $(set -- $HOPS; echo $#) por refina"
  printf 'GOBIERNA: %s · %s ADR(s) directos%s (de %s · YA extraídos abajo · NO abras decisiones.md):\n' "$LABEL" "$N_DIR" "$HOPNOTE" "$TOTAL"
  BUDGET=7000; USED=0
  emit_adr() {
    full=$(adr_line "$1")
    [ -n "$full" ] || return 0
    if [ "$USED" -lt "$BUDGET" ]; then
      printf '  %s %s\n' "$2" "$full"
      USED=$((USED + ${#full}))
    else
      title=$(printf '%s' "$full" | sed -E "s/.*(· |\*\*)$1//; s/^[^A-Za-z0-9]*//; s/(\.\*\*| · gobierna:| · \[).*\$//" | cut -c1-80)
      printf '  · %s · %s  (presupuesto agotado · leé esta línea en decisiones.md)\n' "$1" "$title"
    fi
  }
  for id in $DIRECT; do emit_adr "$id" "▸"; done
  for id in $HOPS;   do emit_adr "$id" "↳"; done
fi

# ── 4 · recorrer Abiertas·deuda + abiertas.md con consumidor: que matchee TARGETS ──
# El scope DIFERIDO que ESTE gen consume vive en CUALQUIER pieza (no solo las del atraviesa) +
# abiertas.md. Match por TOKEN (consumidor: es multi-valor con `/`) contra TARGETS. Resurge
# por-comando (PULL · el `consumidor:` ES la demanda), no por grooming. Es radar, no gate.
DEUDA=""
PZADIR="$ROOT/docs/vision/piezas"
ABIERTAS="$ROOT/docs/vision/abiertas.md"
SRC=$( { [ -d "$PZADIR" ] && grep -rnE '^[[:space:]]*[-*].*consumidor:' "$PZADIR" 2>/dev/null; [ -f "$ABIERTAS" ] && grep -nE '^[[:space:]]*[-*].*consumidor:' "$ABIERTAS" 2>/dev/null | sed "s#^#${ABIERTAS}:#"; } || true )
while IFS= read -r entry; do
  [ -n "$entry" ] || continue
  FILE="${entry%%:*}"; REST="${entry#*:}"; LINE="${REST#*:}"
  CONS=$(printf '%s' "$LINE" | sed -E 's/.*consumidor:[[:space:]]*//; s/(`|\*\*| — | · |\.[[:space:]]|\.$).*$//' | tr '/' ' ')
  HIT=0
  for c in $CONS; do
    c=$(printf '%s' "$c" | tr -d ' `"'\''')
    [ -n "$c" ] || continue
    case "$TARGETS" in *" $c "*) HIT=1; break ;; esac
  done
  [ "$HIT" = "1" ] || continue
  DESC=$(printf '%s' "$LINE" | sed -E 's/^[[:space:]]*[-*][[:space:]]*//; s/`//g' | cut -c1-70)
  WHEN=$(printf '%s' "$LINE" | sed -nE 's/.*[Ll]o desbloquea:[[:space:]]*([^.·]*).*/\1/p' | cut -c1-55)
  [ -n "$WHEN" ] || WHEN="(sin condición · evaluá al planear)"
  DEUDA="$DEUDA
  [$(basename "$FILE")] $DESC · cuándo: $WHEN"
done <<EOF
$SRC
EOF

# ── 5 · emitir DIFERIDO (el scope diferido que este gen consume) ──
DEUDA=$(printf '%s\n' "$DEUDA" | grep -v '^$' | sort -u || true)
if [ -z "$DEUDA" ]; then
  printf 'DIFERIDO: %s · 0 ítems de scope diferido para este slug\n' "$LABEL"
  exit 0
fi
N_DEF=$(printf '%s\n' "$DEUDA" | wc -l | tr -d ' ')
printf 'DIFERIDO: %s · %s ítem(s) de scope diferido que este gen consume (resurgen acá · NO se perdieron):\n' "$LABEL" "$N_DEF"
printf '%s\n' "$DEUDA"
printf '  (cada ítem vive en su shard `Abiertas·deuda` · ahí el contexto completo · saldarlo lo quita)\n'
exit 0

#!/usr/bin/env bash
# Script · tablero.sh [<outcome>|--count] → el TABLERO de capacidades, COMPUTADO (proyección · derive-on-read).
#
# Etapa 4 del rediseño. El estado (las capacidades ROJAS = las pendientes) NO se almacena: se COMPUTA de los
# outcomes (docs/vision/areas/<area>/<outcome>.md · ## Capacidades testables). Genera TABLERO.md regenerado
# wholesale (patrón Serenity living-docs · NO un source editado a mano → no puede mentir como el viejo INDEX).
# Lo corre el SessionStart hook (al abrir · regenera el archivo), la statusline (--count) y /status (on-demand).
# SIEMPRE exit 0. Sin jq · grep/sed/awk · bash 3.2.
#
# Veredicto por capacidad: si existe el reporte de tests (.vitest-report.json) y la capacidad nombra su test →
# del test (OBJETIVO · v2). Si no → el checkbox del doc ([x]/[ ]) como FALLBACK (SIN VERIFICAR · transicional ·
# se objetiviza con el JSON). roja ([ ]) = una capacidad pendiente. Las subjetivas (juicio: verlo-vos) → su veredicto vive en el issue.
#
# Orden por outcome: enabler-first (la annotation dice 'enabler' · desbloquea otros) → luego por aparición.
# Cross-outcome: el orden de VALOR lo da el tag `prioridad: now|next|later` del front-matter (stored · curado).
#
# Modos: tablero.sh (todos · MAPA + work boards · escribe TABLERO.md) · tablero.sh <outcome> (uno · a stdout) ·
#        tablero.sh --count (statusline · "N rojos").
set -uo pipefail

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
AREADIR="$ROOT/docs/vision/areas"
OUT_MD="$ROOT/docs/vision/TABLERO.md"
ARG="${1:-}"
[ -d "$AREADIR" ] || { printf 'TABLERO: AVISO · no existe docs/vision/areas\n'; exit 0; }

# ── v2 · el veredicto OBJETIVO de los tests (.vitest-report.json · si existe) ──
# El tablero PREFIERE el resultado del test sobre el checkbox: parsea 1 vez el report → PASSED_TAGS/FAILED_TAGS
# (los tags <outcome>:Cn del title del it() · ej. [armar-flujo:C1]). Un tag es PASSED solo si TODOS sus tests
# pasan. Sin report (o sin python3) → vacíos → todo cae al checkbox (fallback v1 · cero regresión).
# Lo GENERA /reality-check (corre la conformance con --reporter=json) · acá SOLO se lee on-read.
PASSED_TAGS=""; FAILED_TAGS=""; REPORT=""
for _p in "$ROOT/.vitest-report.json" "$ROOT"/apps/*/.vitest-report.json "$ROOT"/packages/*/.vitest-report.json; do
  [ -f "$_p" ] && { REPORT="$_p"; break; }
done
if [ -n "$REPORT" ] && command -v python3 >/dev/null 2>&1; then
  _TAGS=$(python3 - "$REPORT" 2>/dev/null <<'PY'
import json, re, sys
try: d = json.load(open(sys.argv[1]))
except Exception: sys.exit(0)
st = {}
for f in d.get("testResults", []):
    for a in f.get("assertionResults", []):
        ok = a.get("status") == "passed"
        hay = " ".join([a.get("title", "")] + a.get("ancestorTitles", []))
        for t in re.findall(r'\[([a-z0-9][a-z0-9-]*:C[0-9]+)\]', hay):
            st[t] = st.get(t, True) and ok
print("P " + " ".join(sorted(t for t, ok in st.items() if ok)))
print("F " + " ".join(sorted(t for t, ok in st.items() if not ok)))
PY
)
  PASSED_TAGS=$(printf '%s\n' "$_TAGS" | sed -n 's/^P //p')
  FAILED_TAGS=$(printf '%s\n' "$_TAGS" | sed -n 's/^F //p')
fi

# ── helpers de parseo (cada outcome es un archivo · cero estado almacenado) ──
_outcomes() { find "$AREADIR" -name '*.md' ! -name '_index.md' 2>/dev/null | sort; }
_caps() { awk '/^## Capacidades testables/{f=1;next} f && /^## /{f=0} f && /^[[:space:]]*-[[:space:]]*\[/' "$1"; }
# la línea del ## Conformance E2E (la conjunción de los claims CRÍTICOS = el 1er slice greenfield · el vertical slice)
_conformance() { grep -m1 -E '^\*\*Conformance E2E:\*\*' "$1" 2>/dev/null | sed -E 's/^\*\*Conformance E2E:\*\*[[:space:]]*//; s/\*\*//g' | cut -c1-100; }
# prioridad del outcome (now|next|later · default 'next') → para el orden de áreas/outcomes
_prio() {
  local p; p=$(grep -m1 -E '^prioridad:' "$1" 2>/dev/null | sed -E 's/^prioridad:[[:space:]]*//; s/[[:space:]].*$//')
  case "$p" in now) echo 0 ;; next) echo 1 ;; later) echo 2 ;; *) echo 1 ;; esac
}
# ¿una capacidad está roja? (fallback checkbox · [ ]=roja, [x]=verde). echo R o V.
_estado_cap() { case "$1" in *'- [ ]'*|*'- [　]'*) echo R ;; *'- [x]'*|*'- [X]'*) echo V ;; *) echo R ;; esac; }
# veredicto v2: PREFIERE el test (tag <outcome>:Cn en PASSED/FAILED_TAGS), cae al checkbox (_estado_cap). echo R/V.
_estado_cap_test() {  # $1=line $2=outcome $3=cn
  if [ -n "$3" ]; then
    case " $FAILED_TAGS " in *" $2:$3 "*) echo R; return ;; esac
    case " $PASSED_TAGS " in *" $2:$3 "*) echo V; return ;; esac
  fi
  _estado_cap "$1"
}
# Cn de la línea
# NOTA perf: estos helpers corren por CADA capacidad (~108) → fork-free (bash nativo · sin printf|grep|sed).
# Antes spawneaban ~15 procesos c/u (~1900 forks → 6.4s en macOS). Ahora ~0-1 fork → sub-segundo (clave para
# el SessionStart que regenera en /clear · y la statusLine que corre --count en cada render).
_cn() { [[ $1 =~ \*\*(C[0-9]+)\*\* ]] && printf '%s' "${BASH_REMATCH[1]}"; return 0; }
# título corto: lo que sigue a "**Cn** ·" hasta " — ej" / " *(" / fin · sin markdown · ~58 chars
_titulo() {
  local t="$1" bt='`'
  t="${t#*· }"                      # quita "- [ ] **Cn** · " (hasta el 1er "· " = el separador del Cn)
  t="${t%% — ej*}"                  # quita " — ej..." al final
  t="${t%% \*\(*}"                  # quita " *(..." (la anotación itálica)
  t="${t//\*\*/}"; t="${t//$bt/}"   # quita ** y `
  printf '%s' "${t:0:58}"
}
# ¿enabler? (la annotation lo TAGUEA · `*(enabler ·` · NO "requiere el enabler" que es consumidor)
_es_enabler() { case "$1" in *'*(enabler'*) echo 1 ;; *) echo 0 ;; esac; }
# las piezas que toca: backtick-words de la capacidad ∩ el atraviesa del outcome (best-effort · orden sort -u)
_piezas_cap() {
  local atrav="$2" out="" w words="" rest="$1" bt='`'
  while [[ $rest =~ ${bt}([a-z][a-z-]+)${bt} ]]; do
    words+="${BASH_REMATCH[1]}
"
    rest="${rest#*"${BASH_REMATCH[0]}"}"
  done
  [ -n "$words" ] || return 0
  for w in $(printf '%s' "$words" | sort -u); do      # 1 sort (solo si hay backtick-words · matchea el orden viejo)
    case " $atrav " in *" $w "*) out="${out}${w}·" ;; esac
  done
  printf '%s' "${out%·}"
}

# ── conteo de un outcome → "rojos total enabler_top_cn enabler_top_titulo" ──
# (usa variables globales R_* seteadas por _scan_outcome)
_scan_outcome() {  # $1 = outcome file
  local f="$1" out line est cn ela ROJOS=0 TOTAL=0 TOPCN="" TOPTIT="" TOPEN=0 tit; out=$(basename "$f" .md)
  ATRAV=$(grep -m1 -E '^atraviesa:' "$f" | sed -E 's/^atraviesa:[[:space:]]*\[?//; s/\].*$//; s/,/ /g')
  SLICES=""   # cada slice: "<enabler> <cn> <titulo> <piezas>" (1 por línea)
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    TOTAL=$((TOTAL+1))
    cn=$(_cn "$line")
    est=$(_estado_cap_test "$line" "$out" "$cn")
    [ "$est" = V ] && continue
    ROJOS=$((ROJOS+1))
    tit=$(_titulo "$line"); ela=$(_es_enabler "$line")
    pz=$(_piezas_cap "$line" "$ATRAV")
    SLICES="$SLICES$ela|$cn|$tit|$pz
"
    [ -z "$TOPCN" ] && { TOPCN="$cn"; TOPTIT="$tit"; }
    [ "$ela" = 1 ] && [ "$TOPEN" = 0 ] && { TOPCN="$cn"; TOPTIT="$tit"; TOPEN=1; }   # el 1er enabler pisa el top (⚡)
  done <<EOF
$(_caps "$f")
EOF
  R_ROJOS=$ROJOS; R_TOTAL=$TOTAL; R_TOPCN=$TOPCN; R_TOPTIT=$TOPTIT; R_TOPEN=$TOPEN; R_SLICES=$SLICES
}

# barra de progreso verde (verdes/total · 5 chars)
_barra() {  # $1=verdes $2=total
  local v=$1 t=$2 full=0 i out=""
  [ "$t" -gt 0 ] && full=$(( v*5/t ))
  for i in 1 2 3 4 5; do [ "$i" -le "$full" ] && out="${out}█" || out="${out}░"; done
  printf '%s' "$out"
}

# ── modo --count (statusline · path RÁPIDO: 1 awk sobre todos los outcomes · NO el scan completo por capacidad) ──
# (la statusLine corre esto en CADA render → solo necesita el conteo de rojas · roja = capacidad NO marcada [x]/[X])
if [ "$ARG" = "--count" ]; then
  TOT=$(awk -v PASSED=" $PASSED_TAGS " '
    /^## Capacidades testables/{f=1; out=FILENAME; sub(/.*\//,"",out); sub(/\.md$/,"",out); next}
    f&&/^## /{f=0}
    f&&/^[[:space:]]*-[[:space:]]*\[/ && $0 !~ /\[[xX]\]/ {
      cn=""; if (match($0,/\*\*C[0-9]+\*\*/)) cn=substr($0,RSTART+2,RLENGTH-4)
      if (cn!="" && index(PASSED, " " out ":" cn " ")) next    # test-verde (v2) → no es rojo
      n++
    }
    END{print n+0}
  ' $(_outcomes))
  if [ "$TOT" -eq 1 ]; then printf '%d capacidad pendiente\n' "$TOT"; else printf '%d capacidades pendientes\n' "$TOT"; fi; exit 0
fi

# ── el work board de UN outcome (a stdout · enablers primero, luego numerados por aparición) ──
_render_work_board() {  # $1 = outcome file
  local f="$1" n lbl conf; n=$(basename "$f" .md)
  _scan_outcome "$f"
  [ "$R_ROJOS" -eq 1 ] && lbl=rojo || lbl=rojos
  printf '### %s   (%s %s)\n' "$n" "$R_ROJOS" "$lbl"
  [ "$R_ROJOS" -eq 0 ] && { printf '   ✓ sin capacidades pendientes\n'; return; }
  if [ "$R_ROJOS" = "$R_TOTAL" ]; then
    # GREENFIELD (todo rojo) → una capacidad NO es un slice 1:1. El 1er slice es un VERTICAL SLICE fino que
    # threadea los claims CRÍTICOS (la conjunción del Conformance E2E) · las capacidades = el backlog de profundización
    conf=$(_conformance "$f")
    printf '   ⛳ greenfield · 1er slice = un VERTICAL SLICE fino (la conjunción del «## Conformance E2E»):\n'
    printf '        %s\n' "${conf:-<sin ## Conformance E2E · leé el outcome>}"
    printf '   ↓ luego el BACKLOG de profundización (las capacidades · cada una PROFUNDIZA en su slice · NO son slices sueltos):\n'
    printf '%s' "$R_SLICES" | awk -F'|' '{printf "        · %s · %s\n",$2,$3}'
  else
    # BROWNFIELD (algunas verdes) → las ROJAS son las capacidades a profundizar (enabler-first · numeradas)
    printf '%s' "$R_SLICES" | awk -F'|' '$1=="1"{printf "   ⚡      %s · %-50s %s\n",$2,$3,($4==""?"—":$4)}'
    printf '%s' "$R_SLICES" | awk -F'|' '$1=="0"{n++;printf "   %2dº     %s · %-50s %s\n",n,$2,$3,($4==""?"—":$4)}'
  fi
}

# imprime un grupo de work boards bajo un header (### <hdr>) — solo outcomes con rojos.
# Para WORK BOARDS agrupados por prioridad: Now (foco) / Next (próximo). Later va colapsado (sin capacidades).
_now_section() {  # $1=header $2=subtitle $3=buffer-de-paths
  local hdr="$1" sub="$2" buf="$3" f open=0
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    _scan_outcome "$f"; [ "$R_ROJOS" -eq 0 ] && continue   # completos → solo el MAPA
    [ "$open" = 0 ] && { printf '### %s\n%s\n\n' "$hdr" "$sub"; open=1; }
    _render_work_board "$f"; printf '\n'
  done <<EOF
$buf
EOF
}

# ── modo <outcome> (uno · a stdout) ──
if [ -n "$ARG" ]; then
  F=$(find "$AREADIR" -name "$ARG.md" ! -name '_index.md' 2>/dev/null | head -1)
  [ -n "$F" ] && [ -f "$F" ] || { printf 'TABLERO: AVISO · no existe el outcome %s\n' "$ARG"; exit 0; }
  _render_work_board "$F"; exit 0
fi

# ── modo TODOS → escribe TABLERO.md (MAPA + work boards) ──
TS=$(git -C "$ROOT" log -1 --format=%cs 2>/dev/null || echo "")   # sin date() (rompe el resume): el día del último commit
{
  printf '<!-- GENERADO por tablero.sh · NO editar a mano · lo regenera el SessionStart hook / /status · proyección, no source -->\n'
  printf '# TABLERO — AgentOS%s\n\n' "${TS:+ · al $TS}"
  printf '> Las **capacidades ROJAS** = las pendientes (computadas de los outcomes). Estado: del checkbox del doc — **SIN VERIFICAR** (corré los tests / wire el JSON de vitest para objetivar). El **orden** es enabler-first (**⚡** = enabler · desbloquea otras capacidades · va primero · `→` = el lead normal); el **valor** (qué rama) lo curás con `prioridad:` en el outcome.\n\n'
  printf '## ▶ MAPA — por dónde voy\n\n'
  # buffers de paths por prioridad (poblados acá · consumidos por los WORK BOARDS de abajo)
  NOW=""; NEXT=""; LATER=""
  # agrupar por área (cobertura por dominio · el foco Now/Next/Later vive en los WORK BOARDS)
  for area in $(find "$AREADIR" -mindepth 1 -maxdepth 1 -type d | sort); do
    AN=$(basename "$area"); printf '### %s\n' "$AN"
    for f in $(find "$area" -name '*.md' ! -name '_index.md' | sort); do
      [ -f "$f" ] || continue
      n=$(basename "$f" .md); _scan_outcome "$f"
      # clasificar al buffer de prioridad (para los WORK BOARDS · now=foco · next=próximo · later=boulder)
      case $(_prio "$f") in
        0) NOW="$NOW$f"$'\n' ;;
        1) NEXT="$NEXT$f"$'\n' ;;
        2) LATER="$LATER$f"$'\n' ;;
      esac
      bar=$(_barra "$((R_TOTAL-R_ROJOS))" "$R_TOTAL")
      if [ "$R_ROJOS" -eq 0 ]; then
        printf '  %-26s %s  ✓ completo\n' "$n" "$bar"
      elif [ "$R_ROJOS" = "$R_TOTAL" ]; then
        # greenfield (todo rojo) → arrancá por el VERTICAL SLICE fino (la conjunción), NO por el enabler atómico ⚡
        printf '  %-26s %s  %s rojos   ⛳ greenfield → el vertical slice fino (la conjunción · ver «## Conformance E2E»)\n' "$n" "$bar" "$R_ROJOS"
      else
        [ "$R_ROJOS" -eq 1 ] && lbl=rojo || lbl=rojos
        [ "$R_TOPEN" = 1 ] && mark="⚡" || mark="→"
        printf '  %-26s %s  %s %s   %s %s\n' "$n" "$bar" "$R_ROJOS" "$lbl" "$mark" "$R_TOPTIT"
      fi
    done
    printf '\n'
  done
  printf '## ▷ WORK BOARDS — las capacidades por outcome (agrupados por prioridad · now=foco / next=próximo / later=boulders)\n\n'
  # Now · el foco (los rojos que debés cerrar)
  _now_section "FOCO · Now" "Lo que estás atacando — los rojos que debés cerrar." "$NOW"
  # Next · cuando Now esté firme
  _now_section "Horizonte · Next" "Cuando lo de Now esté firme." "$NEXT"
  # Later · COLAPSADO (boulders sin deuda activa · solo count + slugs · para ver uno: tablero.sh <outcome>)
  _lc=0; _ln=""
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    _scan_outcome "$f"; [ "$R_ROJOS" -eq 0 ] && continue
    _lc=$((_lc+1)); _ln="${_ln}$(basename "$f" .md) ($R_ROJOS rojos) · "
  done <<EOF
$LATER
EOF
  if [ "$_lc" -gt 0 ]; then
    printf '### Later · boulders\n'
    printf '%d outcomes sin peso de deuda activa (no construir upfront · triggers en marco.md §Scope):\n' "$_lc"
    printf '%s\n' "${_ln% · }"
  fi
} > "$OUT_MD"
printf 'TABLERO: ✓ regenerado %s\n' "${OUT_MD#"$ROOT"/}"
exit 0

#!/usr/bin/env bash
# Script · lint-graph.sh → valida la COHERENCIA del grafo de la visión (fitness-function · Fase 6).
#
# El problema que cierra: nada validaba que el grafo (front-matter) fuera coherente. Caso real
# (cazado por juicio en un /reality-check): un generador listaba OTRO generador en su `atraviesa:`
# (que es solo-piezas). Esto lo mecaniza como check determinístico — guarda de regresión.
#
# Cinco reglas: (a) cada token de `atraviesa:` existe como PIEZA (no generador, no inexistente);
# (b) cada target de `deps_out:` existe como PIEZA o GENERADOR (el lado consumidor es legítimo);
# (c) cada token de `gobierna:` (en decisiones.md) existe como pieza o generador; (d) PARSE: cada
# ADR (ancla = el `status`) es extraíble por el `adr_line` de assemble — caza el DRIFT DE FORMATO de
# los ADRs (prosa-LLM · agentos `· ADR-N ·` vs studio `**ADR-N —`) que hoy falla en silencio (Fase 7);
# (e) cada `patron:` (en deps_out) es uno de los 9 de DDD context map. + señales INFO (NO bloquean): kite-suspect
# (ancho en PIEZAS [atraviesa: > umbral] O verbo-paraguas [gestionar-X = ancho en GOALS] · PREGUNTA) ·
# model-drift (formato VIEJO: `tipo:` eliminado en T5 · aristas con contrato sin `patron:` · lo barre /adopt) ·
# zombie (ADR superseded-TOTAL que sigue [Accepted]) · adr-bloat (ADR que carga REALIZACIÓN —spike/LOC/Check-E2E/
# impl-note/file-path— además de la decisión · va a git, no al ADR).
# NO valida `consumidor:` — ya lo barre /reality-check (sweep consumidor-muerto).
# ETAPA 1 derive-on-read: el check [codigo-muerto] se ELIMINÓ — el `codigo:` se mató (el as-is ya no
# se almacena, se deriva fresco en cada lectura) → no hay símbolos almacenados que verificar.
#
# Es SALUD, no seguridad: reporta, NO bloquea (no es un hook · no hay truth-anchor que justifique
# frenar). /reality-check lo invoca y consume como oráculo al computar el tablero; el dueño puede
# correrlo solo. SIEMPRE exit 0. Sin jq · grep/sed/awk/find.
set -uo pipefail

ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
GENDIR="$ROOT/docs/vision/generadores"
AREADIR="$ROOT/docs/vision/areas"
PZADIR="$ROOT/docs/vision/piezas"
DEC="$ROOT/docs/vision/decisiones.md"
# lista TODOS los archivos de outcome: areas/<area>/<outcome>.md (excluye _index.md) + generadores/<gen>.md (legacy · backward-compat)
_outcomes() { find "$AREADIR" -name '*.md' ! -name '_index.md' 2>/dev/null; find "$GENDIR" -name '*.md' 2>/dev/null; }
[ -d "$AREADIR" ] || [ -d "$GENDIR" ] || [ -f "$DEC" ] || { printf 'LINT-GRAPH: AVISO · no existe docs/vision · nada que validar\n'; exit 0; }
# ESPEJO de assemble.sh:33 (adr_line) — si cambia allá, cambia acá · el check (d) PARSE lo verifica.
adr_line() { grep -m1 -E "(· |\*\*)$1([^0-9]|$)" "$DEC" 2>/dev/null; }

# ── construir los sets (delimitados por espacios · piezas/ está anidada → find recursivo) ──
PIEZAS=" "
for f in $(find "$PZADIR" -name '*.md' 2>/dev/null); do PIEZAS="$PIEZAS$(basename "$f" .md) "; done
GENS=" "
for f in $(_outcomes); do [ -f "$f" ] && GENS="$GENS$(basename "$f" .md) "; done

VIOL=""

# ── (a) atraviesa: → solo PIEZAS ──
for gf in $(_outcomes); do
  [ -f "$gf" ] || continue
  gname=$(basename "$gf")
  ATRAV=$(grep -m1 -E '^atraviesa:' "$gf" 2>/dev/null | sed -E 's/^atraviesa:[[:space:]]*\[?//; s/\].*$//; s/,/ /g')
  for t in $ATRAV; do
    t=$(printf '%s' "$t" | tr -d ' "'\''')
    [ -n "$t" ] || continue
    case "$PIEZAS" in
      *" $t "*) ;;                                            # ok · es una pieza
      *) case "$GENS" in
           *" $t "*) VIOL="$VIOL
✗ [atraviesa→generador]  $gname · '$t' es un GENERADOR, no una pieza" ;;
           *)        VIOL="$VIOL
✗ [atraviesa→inexistente] $gname · '$t' no existe como pieza" ;;
         esac ;;
    esac
  done
done

# ── (b) deps_out: → PIEZA o GENERADOR ──
for sf in $(_outcomes) $(find "$PZADIR" -name '*.md' 2>/dev/null); do
  [ -f "$sf" ] || continue
  sname="${sf#"$ROOT"/docs/vision/}"
  DEPS=$(awk '
    /^deps_out:/ {f=1; next}
    f && /^[^[:space:]]/ {f=0}
    f && /^[[:space:]]+-/ {
      line=$0
      sub(/^[[:space:]]*-[[:space:]]*/,"",line)
      sub(/^pieza:[[:space:]]*/,"",line)
      sub(/[[:space:]].*$/,"",line)
      if (line != "") print line
    }
  ' "$sf")
  for d in $DEPS; do
    d=$(printf '%s' "$d" | tr -d ' "'\''')
    [ -n "$d" ] || continue
    case "$PIEZAS$GENS" in
      *" $d "*) ;;                                            # ok · pieza o generador
      *) VIOL="$VIOL
✗ [deps_out→inexistente] $sname · '$d' no existe como pieza ni generador" ;;
    esac
  done
done

# ── (c) gobierna: (en decisiones.md) → PIEZA o GENERADOR (reusa el sed de assemble.sh:65) ──
if [ -f "$DEC" ]; then
  while IFS= read -r line; do
    GOV=$(printf '%s' "$line" | sed -E 's/.*gobierna:[[:space:]]*//; s/(\*\*| — | · |\.[[:space:]]).*$//' | tr ',' ' ')
    for g in $GOV; do
      g=$(printf '%s' "$g" | tr -d ' "'\''')
      [ -n "$g" ] || continue
      case "$PIEZAS$GENS" in
        *" $g "*) ;;
        *) VIOL="$VIOL
✗ [gobierna→inexistente] decisiones.md · '$g' no existe como pieza ni generador" ;;
      esac
    done
  done <<EOF
$(grep -E 'gobierna:' "$DEC" 2>/dev/null)
EOF
fi

# ── (d) PARSE · cada ADR (ancla = status) extraíble por adr_line — caza el drift de formato ──
if [ -f "$DEC" ]; then
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    ID=$(printf '%s' "$line" | grep -oE '(ADR-[0-9]+|K[0-9]+)' | head -1)
    if [ -z "$ID" ]; then
      VIOL="$VIOL
✗ [parse] decisiones.md · header con status pero SIN ID (ADR-N/K-N) extraíble"
    elif [ -z "$(adr_line "$ID")" ]; then
      VIOL="$VIOL
✗ [parse] decisiones.md · $ID: header con status pero NO extraíble por assemble (formato no canónico · ver synthesize.md)"
    fi
  done <<EOF
$(grep -E '\[(Accepted|Proposed|Superseded)' "$DEC" 2>/dev/null)
EOF
fi

# ── (e) patron: (en deps_out) → uno de los 9 patrones de DDD context map ──
PATRONES=" shared-kernel customer-supplier conformist anticorruption-layer open-host-service published-language partnership separate-ways big-ball-of-mud "
for sf in $(_outcomes) $(find "$PZADIR" -name '*.md' 2>/dev/null); do
  [ -f "$sf" ] || continue
  sname="${sf#"$ROOT"/docs/vision/}"
  while IFS= read -r pl; do
    p=$(printf '%s' "$pl" | sed -E 's/.*patron:[[:space:]]*//; s/[[:space:]].*$//' | tr -d ' "'\''')
    [ -n "$p" ] || continue
    case "$PATRONES" in
      *" $p "*) ;;
      *) VIOL="$VIOL
✗ [patron-inválido] $sname · '$p' no es un patrón DDD válido (los 9: shared-kernel/customer-supplier/conformist/anticorruption-layer/open-host-service/published-language/partnership/separate-ways/big-ball-of-mud)" ;;
    esac
  done <<EOF
$(grep -E '^[[:space:]]+patron:' "$sf" 2>/dev/null)
EOF
done

# ── kite-suspect (INFO · NO bloquea · el tamaño es JUICIO no gate · señal que PREGUNTA) ──
# DOS clases de kite: ancho-en-PIEZAS (conteo) + ancho-en-GOALS (verbo-paraguas · pocas piezas · el conteo NO lo ve).
INFO=""
KITE_THRESHOLD=5
UMBRELLA_RE='^(gestionar|administrar|manejar|gestion)-'   # verbos-paraguas (CRUD) → empaquetan varios goals
for gf in $(_outcomes); do
  [ -f "$gf" ] || continue
  gname=$(basename "$gf" .md)
  N_PZA=$(grep -m1 -E '^atraviesa:' "$gf" 2>/dev/null | sed -E 's/^atraviesa:[[:space:]]*\[?//; s/\].*$//; s/,/ /g' | wc -w | tr -d ' ')
  # (a) ancho en PIEZAS (conteo · un orquestador legítimo puede dispararlo → el coffee-break decide)
  if [ "${N_PZA:-0}" -gt "$KITE_THRESHOLD" ] 2>/dev/null; then
    INFO="$INFO
ℹ [kite-suspect · piezas] $gname · atraviesa $N_PZA piezas (>$KITE_THRESHOLD) — ¿es sea-level o un kite? revisá con el coffee-break test (¿el actor se va con UN café? · discover §②)"
  fi
  # (b) ancho en GOALS (verbo-paraguas · el conteo NO lo ve · ej. gestionar-contactos = 5 piezas pero varios goals)
  if printf '%s' "$gname" | grep -qE "$UMBRELLA_RE"; then
    INFO="$INFO
ℹ [kite-suspect · verbo-paraguas] $gname · nombre tipo 'gestionar/administrar-X' suele empaquetar VARIOS goals (área disfrazada · pocas piezas NO lo descartan) — coffee-break por CADA actividad del journey"
  fi
done

# ── model-drift (INFO · formato VIEJO · lo barre /adopt rama migrar · migrate-format.sh hace lo mecánico) ──
# (i) generadores con `tipo:` viejo (flujo/capacidad/dato · eliminado en T5 · poly-jerarquía · ruido inerte)
for gf in $(_outcomes); do
  [ -f "$gf" ] || continue
  if grep -qE '^tipo:[[:space:]]*(flujo|capacidad|dato)' "$gf" 2>/dev/null; then
    gname=$(basename "$gf" .md)
    INFO="$INFO
ℹ [model-drift · tipo-viejo] $gname · tiene 'tipo: flujo|capacidad|dato' (eliminado en T5 · ningún script lo lee) — corré migrate-format.sh (o /adopt rama migrar)"
  fi
done
# (ii) aristas-frontera con `contrato:` pero sin `patron:` (las aristas se tipan con los 9 DDD · T5)
for sf in $(_outcomes) $(find "$PZADIR" -name '*.md' 2>/dev/null); do
  [ -f "$sf" ] || continue
  NC=$(grep -cE '^[[:space:]]+contrato:' "$sf" 2>/dev/null)
  NP=$(grep -cE '^[[:space:]]+patron:' "$sf" 2>/dev/null)
  if [ "${NC:-0}" -gt "${NP:-0}" ] 2>/dev/null; then
    sname="${sf#"$ROOT"/docs/vision/}"
    INFO="$INFO
ℹ [model-drift · arista-sin-tipar] $sname · $NC contrato(s) / $NP patron(es) — $((NC-NP)) frontera(s) sin patrón DDD (deps_out · T5) — ¿tipar con el patrón de la relación?"
  fi
done

# ── zombie (INFO · ADRs superseded-TOTAL que siguen [Accepted]/[Proposed] · el flip no se hizo) ──
# El LOG (decisiones.md) es append-only: una decisión nueva DEBE marcar la vieja `[Superseded`. Si el
# flip no se hizo, el muerto sigue inyectándose (assemble lo FILTRA por `[Superseded`, no por la prosa).
# Acá lo DETECTAMOS. Heurística (SEÑAL · grep, no juicio · el total-vs-parcial fino lo confirma el dueño
# en el diff): el verbo supersede/reemplaza + ADR-N (≤55 chars) · EXCLUYE negación (no supersede) ·
# parcial · condicional (si el live) · supervivencia (sigue/sobrevive/en ese punto · trailing) ·
# PASIVO (`superseded POR ADR-X` = X es el ASESINO, no la víctima) · verbo-inmediatamente-backtick
# (`reemplaza `optOut`` = reemplaza CÓDIGO, no un ADR · vs `reemplaza la unión `…` (ADR-39)` = sí). Extrae
# SOLO el 1er ADR tras el verbo (no los del contexto). synthesize/distill deben flipear write-time.
if [ -f "$DEC" ]; then
  DEAD=""
  while IFS= read -r frag; do
    [ -n "$frag" ] || continue
    ids=$(printf '%s' "$frag" | grep -oE 'ADR-[0-9]+([ /,]+[0-9]+)*' | head -1 | sed -E 's/ADR-//; s#[ /,]+# #g')
    DEAD="$DEAD $ids"
  done <<EOF
$(grep -oiE '((no (lo )?)?(supersede[a-z]*|reemplaza[a-z]*))[^.]{0,55}ADR-[0-9]+([ /,]+[0-9]+)*[^.]{0,30}' "$DEC" 2>/dev/null \
  | grep -viE 'no (lo )?(supersede|reemplaza)|parcial|si el live|lo promueve|sigue|sobreviv|en ese punto|el lado|por adr|(supersede|reemplaza)[a-z]* `')
EOF
  for n in $(printf '%s' "$DEAD" | tr ' ' '\n' | grep -E '^[0-9]+$' | sort -un); do
    case "$(adr_line "ADR-$n")" in
      *'[Accepted'*|*'[Proposed'*)
        INFO="$INFO
ℹ [zombie] decisiones.md · ADR-$n nombrado superseded por un ADR posterior pero sigue [Accepted]/[Proposed] — ¿flipear a [Superseded]? (confirmá que es TOTAL, no parcial · juicio del dueño · synthesize/distill lo flipean write-time)" ;;
    esac
  done
fi

# ── adr-bloat (INFO · ADR que carga REALIZACIÓN —spike/LOC/Check-E2E/impl-note/file-path— además de la decisión) ──
# El ADR = {decisión · porqué · descartado · consecuencia} (Test de Refactor · synthesize §ADR). La realización (el
# build/spike/impl) vive en git/commit/el plan, NO en el ADR — y assemble lo inyecta ENTERO en cada /shape·/plan, así
# que el bloat se bombea a cada sesión. Acá lo DETECTAMOS (grep de los marcadores OBVIOS · el recorte —juicio:
# ¿decisión o realización?— lo hace distill/synthesize write-time, no el script · el dueño confirma en el diff).
# SOLO líneas-bullet (`^- **`): en un bullet el 1er ADR-N ES el header (la atribución es correcta) · un
# marcador en un sub-bullet/cross-ref de OTRO ADR atribuiría mal (su 1er ADR-N es el citado, no el dueño).
if [ -f "$DEC" ]; then
  BLOAT=""
  while IFS= read -r line; do
    n=$(printf '%s' "$line" | grep -oE 'ADR-[0-9]+' | head -1 | sed 's/ADR-//')
    [ -n "$n" ] && BLOAT="$BLOAT $n"
  done <<EOF
$(grep -E '^- \*\*.*ADR-[0-9]+' "$DEC" 2>/dev/null | grep -iE 'promovido( a [a-zé]+)? por /?implement|confirmad[oa] (en )?(el )?check[ -]?e2e|unscoped ?count|spike #|~[0-9]+ ?loc|nota de impl|[a-z0-9_./-]+\.ts([^a-z]|$)')
EOF
  for n in $(printf '%s' "$BLOAT" | tr ' ' '\n' | grep -E '^[0-9]+$' | sort -un); do
    INFO="$INFO
ℹ [adr-bloat] decisiones.md · ADR-$n huele a REALIZACIÓN (build/spike/LOC/Check-E2E/impl-note/file-path) — el ADR es {decisión·porqué·descartado}; la realización → git/commit/plan. ¿recortar? (juicio · distill/synthesize write-time · assemble lo inyecta entero en cada /shape·/plan)"
  done
fi

# ── adr-muro (INFO · ADR demasiado largo = deliberación o cadena partial-supersede sin colapsar) ──
# El ADR terse = {decisión·porqué·descartado} ≈ 1-4 oraciones (~400-600 chars · synthesize §ADR). Un ADR de
# >700 chars carga DELIBERACIÓN (el verlo-vos/los forks/el SOTA/los seams) o es una CADENA sin consolidar →
# assemble lo inyecta ENTERO y un muro revienta su budget (~7000). DETECTAMOS por char count (truth-anchor) ·
# el recorte —juicio: ¿la decisión o el viaje?— lo hacen synthesize/distill write-time. Excluye [Superseded.
if [ -f "$DEC" ]; then
  while IFS= read -r line; do
    case "$line" in *'[Superseded'*) continue ;; esac
    len=${#line}
    [ "$len" -gt 700 ] || continue
    n=$(printf '%s' "$line" | grep -oE 'ADR-[0-9]+' | head -1 | sed 's/ADR-//')
    [ -n "$n" ] || continue
    INFO="$INFO
ℹ [adr-muro] decisiones.md · ADR-$n es un muro ($len chars · terse ≈ ~500) — ¿deliberación (verlo-vos/forks/SOTA) o cadena sin colapsar? recortá a {decisión·porqué·descartado} (synthesize/distill · assemble lo inyecta entero · un muro revienta su budget)"
  done <<EOF
$(grep -E '^- \*\*.*ADR-[0-9]+' "$DEC" 2>/dev/null)
EOF
fi

# ── shard-lag (INFO · el SHARD es el contexto de diseño PRIMARIO ahora · el guardarraíl de su frescura) ──
# Precisión > recall (derive-on-read · inyección): /shape lee el SHARD (la síntesis) como contexto PRIMARIO ·
# los ADRs son índice + fetch. Eso pone peso en que el shard refleje las decisiones. Si un ADR SUPERSEDE algo
# y la pieza que gobierna NO lo CITA en su shard, el Paradigma puede mentir. Grep de CITA (caza el lag GRUESO:
# el shard ni lo nombra) · NO verifica que el CONTENIDO lo integre (el caso sutil —cita pero el Paradigma no lo
# refleja— queda al ojo del dueño + a /synthesize). SEÑAL, no gate. Solo el SUPERSEDER (excluye la víctima [Superseded.
# El signal PRECISO (citación≠reflexión · el shard no cita CADA ADR viejo absorbido → "no lo cita" es ruido):
# el lag REAL es cuando el shard cita el ADR MUERTO (el superseded) pero NO el nuevo → apunta a la decisión
# muerta. Eso es accionable y raro (queda quieto si el shard está fresco · fires solo en un lag real).
if [ -f "$DEC" ] && [ -d "$PZADIR" ]; then
  while IFS= read -r line; do
    case "$line" in *'[Superseded'*) continue ;; esac          # la víctima no, el asesino sí
    newid=$(printf '%s' "$line" | grep -oE 'ADR-[0-9]+' | head -1)                                          # el superseder (header)
    deadid=$(printf '%s' "$line" | grep -oiE '(supersede[a-z]*|reemplaza[a-z]*)([[:space:]]+parcial)?[^.]{0,15}ADR-[0-9]+' | grep -oE 'ADR-[0-9]+' | head -1)  # el superseded
    [ -n "$newid" ] && [ -n "$deadid" ] && [ "$newid" != "$deadid" ] || continue
    gov=$(printf '%s' "$line" | sed -E 's/.*gobierna:[[:space:]]*//; s/(\*\*| — | · |\.[[:space:]]).*$//' | tr ',' ' ')
    for g in $gov; do
      g=$(printf '%s' "$g" | tr -d ' "'\''')
      [ -n "$g" ] || continue
      case "$PIEZAS" in *" $g "*) ;; *) continue ;; esac        # solo piezas (los outcomes no tienen shard-Paradigma)
      sf=$(find "$PZADIR" -name "$g.md" 2>/dev/null | head -1)
      [ -f "$sf" ] || continue
      grep -q "$deadid" "$sf" 2>/dev/null || continue           # ¿cita el MUERTO?
      grep -q "$newid" "$sf" 2>/dev/null && continue            # ¿y también el nuevo? → ok, está al día
      INFO="$INFO
ℹ [shard-lag] $g cita $deadid (superseded por $newid) pero NO $newid — el Paradigma apunta a la decisión MUERTA · /synthesize debe propagar $newid al shard (el shard es contexto PRIMARIO)"
    done
  done <<EOF
$(grep -E '^- \*\*.*ADR-[0-9]+' "$DEC" 2>/dev/null | grep -iE 'supersede|reemplaza' | grep -viE 'no (lo )?(supersede|reemplaza)' | grep 'gobierna:')
EOF
fi

# ── codigo-muerto: ELIMINADO (ETAPA 1 derive-on-read) · el `codigo:` se mató → no hay símbolos
#    almacenados que verificar. Detectaba que un símbolo/path del `codigo:` de una pieza ya NO existía
#    en el código (el as-is mentía si /reality-check no se corría). Sin `codigo:` el as-is se deriva
#    fresco en cada lectura, así que no puede quedar colgado. Los demás checks siguen intactos. ──

VIOL=$(printf '%s' "$VIOL" | sed '/^$/d')
if [ -z "$VIOL" ]; then
  printf 'LINT-GRAPH: OK · 0 problemas (grafo · gobierna · parseabilidad)\n'
else
  N=$(printf '%s\n' "$VIOL" | grep -c '^✗')
  printf 'LINT-GRAPH: %s problema(s) de salud de los docs —grafo/gobierna/parseabilidad— (reportá al dueño · NO autocorregir):\n' "$N"
  printf '%s\n' "$VIOL"
fi
INFO=$(printf '%s' "$INFO" | sed '/^$/d')
[ -n "$INFO" ] && printf '\nLINT-GRAPH · INFO (señales que PREGUNTAN · no problemas · juicio del dueño):\n%s\n' "$INFO"
exit 0

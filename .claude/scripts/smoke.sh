#!/usr/bin/env bash
# Script · smoke.sh <project-root> → el SMOKE-TEST del framework: corre los scripts+hooks
# instalados en <project-root>/.claude/ con una BATERÍA de inputs (canónicos + edge + los que
# ya rompieron) y reporta PASS/FAIL/WARN por caso. "¿el framework prende sin echar humo?"
#
# No es exhaustivo (no juzga correctness de diseño) — caza REGRESIONES e inputs no cubiertos.
# Cada bug que encontramos se agrega acá como caso → no regresa. Corré ANTES de cada resync.
#
# Uso: bash smoke.sh /ruta/al/proyecto   (default: $PWD)
set -uo pipefail

ROOT="${1:-$PWD}"
SC="$ROOT/.claude/scripts"
HK="$ROOT/.claude/hooks"
export CLAUDE_PROJECT_DIR="$ROOT"

PASS=0; FAIL=0; WARN=0
ok(){   printf '  ✅ %s\n' "$1"; PASS=$((PASS+1)); }
no(){   printf '  ❌ %s\n' "$1"; FAIL=$((FAIL+1)); }
warn(){ printf '  ⚠️  %s\n' "$1"; WARN=$((WARN+1)); }
sec(){  printf '\n── %s ──\n' "$1"; }

# Generador real del proyecto para los casos "válido". Preferimos uno multi-palabra (con guion)
# para ejercitar el caso slug-con-espacios.
GEN_HYPHEN=$( { find "$ROOT"/docs/vision/areas -name '*-*.md' ! -name '_index.md' 2>/dev/null; find "$ROOT"/docs/vision/generadores -name '*-*.md' 2>/dev/null; } | head -1 | xargs -n1 basename 2>/dev/null | sed 's/\.md$//')
GEN_ANY=$( { find "$ROOT"/docs/vision/areas -name '*.md' ! -name '_index.md' 2>/dev/null; find "$ROOT"/docs/vision/generadores -name '*.md' 2>/dev/null; } | head -1 | xargs -n1 basename 2>/dev/null | sed 's/\.md$//')
GEN="${GEN_HYPHEN:-$GEN_ANY}"
[ -n "$GEN" ] || { echo "FATAL: no hay outcomes en $ROOT/docs/vision/areas/ (ni en generadores/)"; exit 1; }
echo "SMOKE · proyecto: $ROOT · outcome de prueba: $GEN"

# ───────────────────────── assemble.sh ─────────────────────────
sec "assemble.sh"
OUT=$(bash "$SC/assemble.sh" "$GEN" 2>&1)
echo "$OUT" | grep -q "GOBIERNA" && ok "assemble <válido> → emite GOBIERNA" \
                                 || no "assemble <válido>: sin bloque GOBIERNA"
N_ADR=$(echo "$OUT" | grep -oE "[0-9]+ ADR" | head -1 | grep -oE "[0-9]+")
[ -n "$N_ADR" ] && ok "assemble <$GEN> trae $N_ADR ADRs (informativo · el presupuesto degrada el excedente a títulos · el conteo NO es deuda)"
OUT=$(bash "$SC/assemble.sh" "noexiste-xyz-123" 2>&1); RC=$?
[ "$RC" = "0" ] && ok "assemble <inexistente> → no crashea (exit 0)" \
                || no "assemble <inexistente>: rc=$RC"
# MULTI-PIEZA: /shape scopea al slice pasando sus piezas-de-construcción (NO el outcome → no hereda hubs).
PZA1=$(find "$ROOT"/docs/vision/piezas -name '*.md' 2>/dev/null | head -1 | xargs -n1 basename 2>/dev/null | sed 's/\.md$//')
PZA2=$(find "$ROOT"/docs/vision/piezas -name '*.md' 2>/dev/null | sed -n 2p | xargs -n1 basename 2>/dev/null | sed 's/\.md$//')
if [ -n "$PZA1" ] && [ -n "$PZA2" ]; then
  OUT=$(bash "$SC/assemble.sh" "$PZA1" "$PZA2" 2>&1)
  echo "$OUT" | grep -q "GOBIERNA: $PZA1+$PZA2" \
    && ok "assemble <multi-pieza $PZA1 $PZA2> → une las dos (label $PZA1+$PZA2 · scope al slice)" \
    || no "assemble <multi-pieza>: sin 'GOBIERNA: $PZA1+$PZA2' (la unión/label falló)"
else
  warn "assemble <multi-pieza> no testeado (<2 piezas en el proyecto)"
fi

# ───────────────────────── lint-graph.sh ─────────────────────────
sec "lint-graph.sh"
OUT=$(bash "$SC/lint-graph.sh" 2>&1); RC=$?
echo "$OUT" | grep -q "OK" && [ "$RC" = "0" ] && ok "lint-graph → OK (grafo coherente)" \
                                              || warn "lint-graph rc=$RC · $(echo "$OUT" | head -1)"

# ───────────────────────── tablero.sh (el TABLERO computado · Etapa 4 · proyección → TABLERO.md) ─────────────────────────
sec "tablero.sh"
if [ -f "$SC/tablero.sh" ]; then
  OUT=$(bash "$SC/tablero.sh" --count 2>&1); RC=$?
  { [ "$RC" = "0" ] && echo "$OUT" | grep -qE '[0-9]+ capacidad(es)? pendiente(s)?'; } \
    && ok "tablero --count → '$OUT' (utilidad · sin errores)" \
    || no "tablero --count: rc=$RC / out='$OUT' (esperaba 'N capacidades pendientes')"
  OUT=$(bash "$SC/tablero.sh" "$GEN" 2>&1); RC=$?
  { [ "$RC" = "0" ] && echo "$OUT" | grep -qE '^### '; } \
    && ok "tablero <$GEN> → work board (### outcome · capacidades ordenadas)" \
    || no "tablero <$GEN>: rc=$RC / sin work board"
  OUT=$(bash "$SC/tablero.sh" 2>&1); RC=$?
  { [ "$RC" = "0" ] && [ -f "$ROOT/docs/vision/TABLERO.md" ] && grep -q 'GENERADO por tablero.sh' "$ROOT/docs/vision/TABLERO.md"; } \
    && ok "tablero (todos) → escribe TABLERO.md (proyección · header GENERADO)" \
    || no "tablero (todos): rc=$RC / no escribió TABLERO.md marcado"
  OUT=$(bash "$SC/tablero.sh" "noexiste-xyz-123" 2>&1); RC=$?
  [ "$RC" = "0" ] && ok "tablero <inexistente> → AVISA (no rompe)" \
                  || no "tablero <inexistente>: rc=$RC (esperaba 0)"
else
  warn "tablero.sh no instalado (resync pendiente · ok en instancia vieja)"
fi

# ───────────────────────── migrate-format.sh (sweep mecánico · rama migrar de /adopt) ─────────────────────────
sec "migrate-format.sh"
if [ -f "$SC/migrate-format.sh" ]; then
  OUT=$(bash "$SC/migrate-format.sh" 2>&1); RC=$?
  { [ "$RC" = "0" ] && echo "$OUT" | grep -q "MIGRATE-FORMAT"; } \
    && ok "migrate-format <dry-run default> → exit 0 + veredicto (NO muta · idempotente)" \
    || no "migrate-format <dry-run>: rc=$RC / sin veredicto"
else
  warn "migrate-format.sh no instalado (resync pendiente · ok en instancia vieja)"
fi

# ───────────────────────── hooks (simulando el payload de Claude Code) ─────────────────────────
sec "hooks (payload simulado por stdin)"
# verify-after-write: un .md debe saltarse (exit 0)
printf '{"tool_input":{"file_path":"%s/x.md"}}' "$ROOT" | bash "$HK/verify-after-write.sh" >/dev/null 2>&1
[ "$?" = "0" ] && ok "verify-after-write <.md> → exit 0 (salta docs)" || no "verify-after-write <.md>: exit≠0"
# verify-after-write: un archivo de código inexistente → exit 0 (no hay nada que lintear)
printf '{"tool_input":{"file_path":"%s/noexiste.ts"}}' "$ROOT" | bash "$HK/verify-after-write.sh" >/dev/null 2>&1
[ "$?" = "0" ] && ok "verify-after-write <código inexistente> → exit 0 (degrada)" || no "verify-after-write: exit≠0"
# verify-before-write: respaldar un archivo existente → exit 0
printf '{"tool_input":{"file_path":"%s/CLAUDE.md"}}' "$ROOT" | bash "$HK/verify-before-write.sh" >/dev/null 2>&1
[ "$?" = "0" ] && ok "verify-before-write <existente> → exit 0 (respalda)" || no "verify-before-write: exit≠0"
# gate-on-stop: payload mínimo → no debe crashear
printf '{}' | bash "$HK/gate-on-stop.sh" >/dev/null 2>&1; RC=$?
[ "$RC" = "0" ] || [ "$RC" = "2" ] && ok "gate-on-stop <payload mínimo> → rc sano ($RC)" || no "gate-on-stop: rc=$RC (crash)"
# guard-conformance: el conformance es INMUTABLE para el agente (rc sano · el comportamiento exacto
# —existente→2 / nuevo→0 / sin-re→0— se prueba directo; acá: no crashea con la convención cargada)
if [ -f "$HK/guard-conformance.sh" ]; then
  printf '{"tool_input":{"file_path":"%s/x.conformance.ts"}}' "$ROOT" | conformance_re='\.conformance\.' bash "$HK/guard-conformance.sh" >/dev/null 2>&1; RC=$?
  { [ "$RC" = "0" ] || [ "$RC" = "2" ]; } && ok "guard-conformance <conformance> → rc sano ($RC · 2 blinda · 0 permite/degrada)" || no "guard-conformance: rc=$RC (crash)"
else
  warn "guard-conformance.sh no instalado en esta instancia (resync pendiente · ok en instancia vieja)"
fi
# protect-vision: CANDIDATO · opt-in · blinda lo normativo en migración (rc sano · matchea+existe→2 / sin-re→0)
if [ -f "$HK/protect-vision.sh" ]; then
  printf '{"tool_input":{"file_path":"%s/docs/vision/decisiones.md"}}' "$ROOT" | vision_protect_re='docs/vision/' bash "$HK/protect-vision.sh" >/dev/null 2>&1; RC=$?
  { [ "$RC" = "0" ] || [ "$RC" = "2" ]; } && ok "protect-vision <normativo + re> → rc sano ($RC · 2 blinda · 0 permite/degrada)" || no "protect-vision: rc=$RC (crash)"
  printf '{"tool_input":{"file_path":"%s/docs/vision/decisiones.md"}}' "$ROOT" | bash "$HK/protect-vision.sh" >/dev/null 2>&1; RC=$?
  [ "$RC" = "0" ] && ok "protect-vision <sin vision_protect_re> → exit 0 (no-op · degrada)" || no "protect-vision <sin re>: rc=$RC"
else
  warn "protect-vision.sh no instalado (candidato · ok si ausente · no se registra por default)"
fi
# prepare-worktree (SessionStart) · PARANOICO: no-op sin flag · NUNCA prepara en el repo principal
if [ -f "$HK/prepare-worktree.sh" ]; then
  printf '{}' | bash "$HK/prepare-worktree.sh" >/dev/null 2>&1; RC=$?
  [ "$RC" = "0" ] && ok "prepare-worktree <sin flag> → exit 0 (no-op)" || no "prepare-worktree <sin flag>: rc=$RC"
  OUT=$(printf '{}' | wt_db_auto=on bash "$HK/prepare-worktree.sh" 2>&1)
  printf '%s' "$OUT" | grep -q "preparando" \
    && no "prepare-worktree: intentó preparar DB en el repo PRINCIPAL (PELIGRO · blast-radius)" \
    || ok "prepare-worktree <flag ON · principal> → no-op (no levanta DB · blast-radius killer)"
else
  warn "prepare-worktree.sh no instalado (resync pendiente · ok en instancia vieja)"
fi
# w.sh --teardown <inexistente> → no-op sin crashear (caza unbound-var u otros errores de runtime)
if [ -f "$SC/w.sh" ]; then
  ( cd "$ROOT" && bash "$SC/w.sh" --teardown __smoke_noexiste__ ) >/dev/null 2>&1; RC=$?
  [ "$RC" = "0" ] && ok "w.sh --teardown <inexistente> → rc 0 (no crashea · no-op)" || no "w.sh --teardown: rc=$RC (crash · ej. unbound var)"
else
  warn "w.sh no instalado en esta instancia"
fi

# ── nota: el "¿hooks.env cableado?" es un check ESTÁTICO → vive en lint-consistency.sh [wired]
#    (extrae el cuerpo REAL de la función · NO se grepea acá: un grep ingenuo matchea las RECETAS
#     comentadas del hooks.env y da falso-VACÍO. El smoke prueba que CORRE, el lint que está CABLEADO.)

# ───────────────────────── veredicto ─────────────────────────
printf '\n══ SMOKE: %d PASS · %d WARN · %d FAIL ══\n' "$PASS" "$WARN" "$FAIL"
[ "$FAIL" -eq 0 ] && echo "Veredicto: PRENDE (los WARN son deuda conocida, no regresión)" \
                  || echo "Veredicto: HUMO · revisá los ❌"
exit "$([ "$FAIL" -eq 0 ] && echo 0 || echo 1)"

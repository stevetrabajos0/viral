#!/usr/bin/env bash
# Script · lint-consistency.sh <project-root> → el "/reality-check del framework":
# verifica que una INSTANCIA esté internamente coherente y bien cableada al stack.
#
# ESTÁTICO (no ejecuta nada · complementa a smoke.sh, que sí corre los scripts).
# Caza la clase de bugs de INSTANCIACIÓN/CONEXIÓN — los que el source no puede prevenir
# solo y que hoy descubrís usándolo. Cada regla nace de un bug REAL ya vivido:
#   [inject]  — la inyección que el glob del usuario rompía (gotcha $ARGUMENTS)
#   [script]  — el lint-graph "no instalado" (script referenciado que falta)
#   [docloc]  — el code-patterns buscado en .claude/ (doc-de-raíz mal ubicado)
#   [wired]   — el hooks.env vacío (la red mecánica apagada) + conformance_re sin cablear con Check E2E presente
#   [rootdoc] — los docs-de-raíz que un comando espera junto a CLAUDE.md
#
# Uso: bash lint-consistency.sh /ruta/al/proyecto   (default: $PWD)
set -uo pipefail

ROOT="${1:-$PWD}"
CMD="$ROOT/.claude/commands"

PASS=0; FAIL=0; WARN=0
ok(){   printf '  ✅ %s\n' "$1"; PASS=$((PASS+1)); }
no(){   printf '  ❌ %s\n' "$1"; FAIL=$((FAIL+1)); }
warn(){ printf '  ⚠️  %s\n' "$1"; WARN=$((WARN+1)); }
sec(){  printf '\n── %s ──\n' "$1"; }

[ -d "$CMD" ] || { echo "FATAL: no hay $CMD (¿es una instancia del framework?)"; exit 1; }
echo "LINT-CONSISTENCY · instancia: $ROOT"

# ── [inject] toda inyección !`…$ARGUMENTS…` debe quotear "$ARGUMENTS" (gotcha del glob) ──
sec "[inject] las inyecciones quotean \$ARGUMENTS"
n=0
while IFS= read -r line; do
  [ -z "$line" ] && continue
  no "sin quotear: ${line#*/commands/}"; n=$((n+1))
done < <(grep -rnoE '!`[^`]+`' "$CMD" 2>/dev/null | grep '\$ARGUMENTS' | grep -v '"\$ARGUMENTS"')
[ "$n" -eq 0 ] && ok "toda inyección con \$ARGUMENTS lo quotea"

# ── [script] todo .claude/scripts/<x>.sh referenciado EXISTE en la instancia (falso-neg lint-graph) ──
sec "[script] los scripts referenciados existen"
n=0
while IFS= read -r ref; do
  [ -z "$ref" ] && continue
  [ -f "$ROOT/$ref" ] || { no "referenciado pero NO existe: $ref"; n=$((n+1)); }
done < <(grep -rhoE '\.claude/scripts/[a-z-]+\.sh' "$CMD" 2>/dev/null | sort -u)
[ "$n" -eq 0 ] && ok "todos los scripts referenciados están instalados"

# ── [docloc] una ref .claude/<doc> es COHERENTE solo si el doc está ahí · si está en raíz = mismatch ──
#    (verifica coherencia ref↔ubicación, NO una convención fija: una instancia vieja con docs en
#     .claude/ Y refs a .claude/ es coherente; el bug es ref .claude/ + doc en raíz → el agente busca mal)
sec "[docloc] las refs a docs coinciden con su ubicación real"
n=0
for doc in code-patterns design-patterns FRAMEWORK FOUNDATIONS workflow DESIGN CLAUDE-template; do
  grep -rqE "\.claude/$doc\.md" "$CMD" "$ROOT/CLAUDE.md" 2>/dev/null || continue
  [ -f "$ROOT/.claude/$doc.md" ] || { no "$doc.md se referencia como .claude/$doc.md pero NO está ahí (está en raíz) → el agente buscará mal"; n=$((n+1)); }
done
[ "$n" -eq 0 ] && ok "toda ref .claude/<doc> coincide con la ubicación real"

# ── [wired] hooks.env tiene run_lint/run_test cableados, no el :  no-op (la red mecánica) ──
sec "[wired] hooks.env cableado al stack"
HE="$ROOT/.claude/hooks/hooks.env"
if [ ! -f "$HE" ]; then warn "no hay .claude/hooks/hooks.env"
else
  for fn in run_lint run_test; do
    body=$(awk -v f="$fn" '$0 ~ "^"f"\\(\\)"{flag=1;next} flag&&/^}/{flag=0} flag{print}' "$HE" 2>/dev/null | grep -vE '^[[:space:]]*#|^[[:space:]]*$')
    if [ "$(printf '%s' "$body" | tr -d '[:space:]')" = ":" ]; then
      warn "$fn() está VACÍO (no-op) → su gate (verify-after-write / gate-on-stop) es inerte"
    else ok "$fn() cableado"; fi
  done
  # conformance_re: si hay Check E2E en el repo pero el patrón NO está cableado, guard-conformance no blinda nada
  CRE=$(grep -E '^[[:space:]]*(export[[:space:]]+)?conformance_re=' "$HE" 2>/dev/null | grep -vE '^[[:space:]]*#' | head -1 | sed -E 's/^[^=]*=//' | tr -d ' "'\''')
  if [ -z "$CRE" ]; then
    E2E=$( { git -C "$ROOT" ls-files 2>/dev/null || find "$ROOT" -name node_modules -prune -o -type f -print 2>/dev/null; } | grep -iE '\.e2e\.|/(e2e|conformance)/' | head -1)
    if [ -n "$E2E" ]; then warn "hay Check E2E ($E2E …) pero conformance_re está vacío/ausente en hooks.env → guard-conformance NO blinda el conformance (queda editable por el agente = reward-hacking)"
    else ok "conformance_re ausente, pero no hay Check E2E aún (ok · cablealo al escribir el 1º)"; fi
  else ok "conformance_re cableado ($CRE)"; fi
fi

# ── [rootdoc] los docs universales existen (en raíz O .claude/ · según la convención del proyecto) ──
sec "[rootdoc] docs universales presentes"
for doc in code-patterns FRAMEWORK FOUNDATIONS; do
  if [ -f "$ROOT/$doc.md" ] || [ -f "$ROOT/.claude/$doc.md" ]; then ok "$doc.md presente"
  else warn "falta $doc.md (ni en raíz ni en .claude/) → instalación incompleta"; fi
done

# ── [session] si el hook de sesión existe, SessionStart debe estar cableado (sino nunca dispara) ──
sec "[session] hook de sesión (paralelo invisible) cableado"
if [ -f "$ROOT/.claude/hooks/prepare-worktree.sh" ]; then
  if grep -qs "SessionStart" "$ROOT/.claude/settings.json" "$ROOT/.claude/settings.local.json" 2>/dev/null; then
    ok "prepare-worktree.sh + SessionStart cableado"
  else
    warn "prepare-worktree.sh existe pero SessionStart NO está en settings → el hook nunca dispara (cablealo)"
  fi
else
  ok "sin prepare-worktree.sh (paralelo invisible no instalado · ok)"
fi

# ── veredicto ──
printf '\n══ LINT-CONSISTENCY: %d PASS · %d WARN · %d FAIL ══\n' "$PASS" "$WARN" "$FAIL"
[ "$FAIL" -eq 0 ] && echo "Veredicto: COHERENTE (los WARN son cableado/instalación pendiente, no incoherencia)" \
                  || echo "Veredicto: INCOHERENTE · la instancia divergió del contrato · revisá los ❌"
exit "$([ "$FAIL" -eq 0 ] && echo 0 || echo 1)"

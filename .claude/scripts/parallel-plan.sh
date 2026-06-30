#!/usr/bin/env bash
# Script · parallel-plan.sh — el CHECK de paralelización: cruza los archivos-target de los planes
# y dice qué se puede correr EN PARALELO (worktrees · archivos disjuntos) vs qué va SECUENCIAL
# (pisan el mismo archivo → conflicto de merge al rebasear).
#
# El gap que cierra: "libre" del tablero es ORDEN (sin dependencia), NO
# paralelizable. El conflicto REAL es por ARCHIVO (no por pieza · la heurística gruesa "mismo
# subdominio = secuencial" de workflow §6 falla con un archivo central como el editor). Dos slices
# del mismo subdominio con archivos DISJUNTOS sí se paralelizan; dos de áreas distintas que
# (raro) comparten un archivo, no. Este script mide la verdad fina.
#
# Lee la sección "## Archivos a tocar" de cada plan (la 1ª columna entre backticks = el path · el
# formato canónico de /plan). Dos planes CHOCAN si comparten ≥1 archivo. Sin choque → PARALELO
# (su worktree · w.sh). Marca los que tocan la DB (schema/migration) → ⚠: paralelizan IGUAL si cada uno
# corre con DB aislada (w.sh --db · workflow §6.2); sin eso van secuencial. Mecánico (intersección de sets · §8 · truth-anchor = los
# archivos del plan). NO crea worktrees ni lanza nada: solo informa.
#
# Uso: parallel-plan.sh <plan1.md> <plan2.md> ...   (sin args → todos los .agents/plans/*.md)
# stdout: 1ª línea = veredicto (PARALELO|LOTES|SECUENCIAL|AVISO) · resto = detalle. SIEMPRE exit 0.
set -uo pipefail

# archivos que tocan la DB (sin DB branching → no paralelizables · L4 workflow §6.2)
DB_RE='(schema\.prisma|/migrations/|\.sql$|/db/|drizzle|/prisma/)'

PLANS=()
if [ "$#" -gt 0 ]; then
  for p in "$@"; do [ -f "$p" ] && PLANS+=("$p"); done
else
  for p in .agents/plans/*.md; do [ -f "$p" ] && PLANS+=("$p"); done
fi
N=${#PLANS[@]}
[ "$N" -eq 0 ] && { echo "AVISO · no hay planes para comparar (pasá <plan.md...> o corré desde el root con .agents/plans/)"; exit 0; }
[ "$N" -eq 1 ] && { echo "SECUENCIAL · 1 solo plan · nada que paralelizar"; exit 0; }

TMP=$(mktemp -d) || { echo "AVISO · no pude crear tmp"; exit 0; }
trap 'rm -rf "$TMP"' EXIT

label() { local bn; bn=$(basename "$1" .md); printf '#%s' "${bn%%-*}"; }

# extraer los archivos-target de cada plan (1ª columna `backtick` de la tabla "Archivos a tocar")
for i in $(seq 0 $((N-1))); do
  awk '
    /^##[[:space:]]+Archivos a tocar/ {f=1; next}
    f && /^\|/ { if (match($0, /`[^`]+`/)) print substr($0, RSTART+1, RLENGTH-2) }
    f && NF && $0 !~ /^\|/ {f=0}
  ' "${PLANS[$i]}" | sort -u > "$TMP/$i.files"
done

para=0; seqc=0; avisos=0
OUT="$TMP/out"; : > "$OUT"
for i in $(seq 0 $((N-1))); do
  li=$(label "${PLANS[$i]}")
  nfiles=$(wc -l < "$TMP/$i.files" | tr -d ' ')
  db=""; grep -qE "$DB_RE" "$TMP/$i.files" 2>/dev/null && db=" · ⚠ toca DB → w.sh --db (DB aislada) o secuencial"
  if [ "$nfiles" -eq 0 ]; then
    avisos=$((avisos+1))
    printf '  %s  ⚠ AVISO · sin sección "Archivos a tocar" parseable → no puedo evaluar choques\n' "$li" >> "$OUT"
    continue
  fi
  clash=""
  for j in $(seq 0 $((N-1))); do
    [ "$i" -eq "$j" ] && continue
    shared=$(comm -12 "$TMP/$i.files" "$TMP/$j.files" 2>/dev/null)
    if [ -n "$shared" ]; then
      lj=$(label "${PLANS[$j]}")
      first=$(printf '%s\n' "$shared" | head -1 | xargs -I{} basename {} 2>/dev/null)
      nshared=$(printf '%s\n' "$shared" | grep -c . )
      extra=""; [ "$nshared" -gt 1 ] && extra=" +$((nshared-1))"
      clash="$clash $lj($first$extra)"
    fi
  done
  if [ -z "$clash" ]; then
    para=$((para+1))
    printf '  %s  PARALELO ✓ (worktree · %s archivos · disjunto)%s\n' "$li" "$nfiles" "$db" >> "$OUT"
  else
    seqc=$((seqc+1))
    printf '  %s  SECUENCIAL ← comparte:%s%s\n' "$li" "$clash" "$db" >> "$OUT"
  fi
done

if   [ "$para" -eq "$N" ];                      then V="PARALELO"
elif [ "$para" -eq 0 ] && [ "$avisos" -eq 0 ];  then V="SECUENCIAL"
else                                                 V="LOTES"
fi

echo "$V · $N planes · $para paralelizable(s) · $seqc en conflicto$([ "$avisos" -gt 0 ] && echo " · $avisos sin-evaluar")"
cat "$OUT"
[ "$V" = "SECUENCIAL" ] && echo "  → todos pisan archivos comunes · uno a la vez (o stacked · workflow §6)"
[ "$para" -gt 0 ] && [ "$seqc" -gt 0 ] && echo "  → lanzá los PARALELO ✓ en su worktree (w.sh) · los SECUENCIAL, uno a la vez"
exit 0

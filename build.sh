#!/usr/bin/env bash
# Build syllabi into ./pdf/ (aux files go to ./build/).
#   ./build.sh            every cs*.tex and template.tex
#   ./build.sh cs434      just that one (several names are fine)
set -euo pipefail
cd "$(dirname "$0")"
# The system TeX Live on the OSU HPC (2018) is too old; prefer TeX Live 2022 when present.
for d in /usr/local/apps/latex/2022/bin/x86_64-linux; do
  [ -x "$d/pdflatex" ] && export PATH="$d:$PATH"
done
mkdir -p build pdf
names=("$@")
[ ${#names[@]} -eq 0 ] && names=($(ls cs*.tex template.tex ai-levels.tex 2>/dev/null | sed "s/\.tex$//"))
status=0
for n in "${names[@]}"; do
  n=${n%.tex}
  ok=1
  for pass in 1 2 3; do
    if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build "$n.tex" >/dev/null; then
      ok=0; break
    fi
    [ $pass -ge 2 ] && ! grep -q "Rerun to get\|Label(s) may have changed" "build/$n.log" && break
  done
  if [ $ok = 1 ]; then
    cp "build/$n.pdf" "pdf/$n.pdf"
    w=$(grep -c "Warning" "build/$n.log" || true)
    printf '%-10s ok   %s pages, %s warnings\n' "$n" "$(grep -o 'Output written.*(\([0-9]*\) page' build/$n.log | grep -o '[0-9]* page' | cut -d' ' -f1)" "$w"
  else
    printf '%-10s FAILED (see build/%s.log)\n' "$n" "$n"; grep -A3 '^!' "build/$n.log" | head -8; status=1
  fi
done
exit $status

#!/usr/bin/env bash
# Build syllabi: PDFs into ./pdf/, HTML into ./html/ (aux files go to ./build/), then run checks.
#   ./build.sh            every cs*.tex, plus template.tex and ai-levels.tex (PDF only)
#   ./build.sh cs434      just that one (several names are fine)
set -euo pipefail
cd "$(dirname "$0")"
# TeX Live 2026 installed on the research share (the system TeX Live on the OSU HPC is 2018/2022).
TL=/nfs/guille/eecs_research/soundbendor/donnellp/texlive/current/bin/x86_64-linux
if [ -x "$TL/pdflatex" ]; then
  export PATH="$TL:$PATH"
elif command -v pdflatex >/dev/null; then
  echo "note: $TL not found; using $(command -v pdflatex)" >&2
fi
year=$(pdflatex --version | head -1 | grep -o 'TeX Live [0-9]*' | grep -o '[0-9]*' || echo 0)
if [ "${year:-0}" -lt 2024 ]; then
  echo "!! TeX Live $year is too old (2024 or later is needed for tagged, accessible PDFs)" >&2; exit 1
fi
mkdir -p build pdf html
names=("$@")
[ ${#names[@]} -eq 0 ] && names=($(ls cs*.tex generic.tex template.tex ai-levels.tex 2>/dev/null | sed "s/\.tex$//"))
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
    o=$(grep -c "^Overfull" "build/$n.log" || true)
    printf '%-10s ok   %s pages, %s warnings, %s overfull\n' "$n" \
      "$(grep -o 'Output written.*(\([0-9]*\) page' build/$n.log | grep -o '[0-9]* page' | cut -d' ' -f1)" "$w" "$o"
    if [[ $n =~ ^cs[0-9]+$ || $n == generic ]]; then python3 tohtml.py "$n" || status=1; fi
  else
    printf '%-10s FAILED (see build/%s.log)\n' "$n" "$n"; grep -A3 '^!' "build/$n.log" | head -8; status=1
  fi
done
python3 check.py "${names[@]}"
exit $status

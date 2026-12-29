#!/bin/bash
# allsec.sh [NAME ..] : builds the details of all (or the named) sections, JOBS at a time (default 4, about 4 GB of memory each)
cd "$(dirname "$0")/.."; . circle/low.sh; export PYTHONIOENCODING=utf-8 S0=$SECONDS; mkdir -p out/log
b(){ S=$SECONDS; bash circle/section.sh $1 > out/log/$1.log 2>&1; echo "$1 $((SECONDS-S))s, $(grep -c FAILED out/log/$1.log) failed | $(tail -1 out/log/$1.log | cut -c1-400)"; }; export -f b
[ $# -gt 0 ] || set -- $(python -c "import json; print(*json.load(open('data/sections.json')))" | tr -d '\r')
printf '%s\n' "$@" | xargs -P ${JOBS:-4} -I{} bash -c 'b {}'; echo "ALL SECTIONS DONE"

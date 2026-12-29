#!/bin/bash
# base.sh : step 3: axis -> heights and calm edges -> measured walls and barriers -> ground -> road, then a first description of every section that has none.  Run again after every change in circle/roads_*.py, lines_*.py, fixes.py
cd "$(dirname "$0")/.."; . circle/low.sh; export PYTHONIOENCODING=utf-8; mkdir -p out/log out/track; S=$SECONDS; rm -f data/treesoff.json data/linepaint.npz out/bad_base
r(){ python -W ignore circle/$1.py > out/log/$1.log 2>&1 || { echo "FAILED $1"; tail -4 out/log/$1.log; exit 1; }; echo "$1 ok $((SECONDS-S)) s"; }
[ -f data/line0.npz ] || cp data/line.npz data/line0.npz; cp data/line0.npz data/line.npz; grep -q '^NEWROAD_OK=\[' circle/fixes.py && r newroad; r fixline; r edges
r axis; cp data/axis.npz data/axis0.npz; r refine; r calm; r lay; r ground; r build; r autospec
for x in $(python -c "import json; print(*json.load(open('data/sections.json')))" | tr -d '\r'); do SEC=$x python -W ignore circle/facts.py > out/log/facts_$x.log 2>&1 || echo "FAILED facts $x"; done
cat out/log/axis.log | cut -c1-300; tail -4 out/log/build.log | cut -c1-300; echo "BASE DONE $((SECONDS-S))s"

#!/bin/bash
# section.sh NAME : builds one section, independent parts at the same time.  Logs in out/sec/NAME/log_*.txt
export SEC=$1; O=out/sec/$1; mkdir -p $O; cd "$(dirname "$0")/.."
run(){ python -W ignore circle/$1 $2 > $O/log_${1%.py}$2.txt 2>&1 || { echo "FAILED $1 $2"; tail -5 $O/log_${1%.py}$2.txt; touch $O/failed; }; }
rm -f $O/failed; [ -f $O/cover.npz ] || run cover.py; run skin.py; [ -f $O/failed ] && exit 1
run houses.py & run things.py & run rails.py & wait; run sink.py; run taken.py; [ -f $O/failed ] && exit 1
for w in trees under grass hills; do run plants.py $w & done; for w in slope rock; do run detail.py $w & done; wait; run clearlane.py; run tuftcut.py; run twigs.py; run wear.py; run hard.py; run shoulder.py; run underlay.py; [ -f $O/failed ] && exit 1; ls -la $O/*.kn5 | awk '{t+=$5} END {print "section done, MB",t/1e6}'

python -W ignore circle/check_sec.py      # then publish.sh copies all finished sections into the track

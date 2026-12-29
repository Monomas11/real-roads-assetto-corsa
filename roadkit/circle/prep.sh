#!/bin/bash
# prep.sh : step 1 of a new road: height tiles, aerial photos, map, first road line.  Safe to run again: finished downloads are kept.  About 5-20 minutes, depends on the servers.  Then LOOK at out/look_*.png (docs/02_HANDBOOK.md, step 2)
cd "$(dirname "$0")/.."; . circle/low.sh; export PYTHONIOENCODING=utf-8; mkdir -p out/log out/sec dem ortho; L=out/log; S=$SECONDS; rm -f $L/bad
go(){ n=$1; shift; python -W ignore "$@" > $L/$n.log 2>&1 || { echo "FAILED $n"; tail -4 $L/$n.log; touch $L/bad; }; grep -h "FAIL" $L/$n.log && touch $L/bad; echo "$n $((SECONDS-S))s"; }
(go findtiles circle/findtiles.py; go dem circle/getdata.py dem) & go photo circle/getdata.py photo & go far circle/getdata.py far & (go osm circle/osm.py; go places circle/places.py) & wait
[ -f $L/bad ] && { echo "run prep.sh again: finished tiles are kept"; exit 1; }
tail -1 $L/findtiles.log; go demgrid circle/demgrid.py; tail -2 $L/demgrid.log; go line circle/line.py; cp data/line.npz data/line0.npz; go newroad circle/newroad.py; cp data/line0.npz data/line.npz; go edges circle/edges.py; [ -f $L/bad ] && exit 1; cat $L/line.log; echo '--- newroad: other places for the line, take only those that sit on the painted middle'; cut -c1-600 $L/newroad.log
go worntex circle/worntex.py; python -W ignore circle/plansheet.py; echo "PREP DONE $((SECONDS-S))s"

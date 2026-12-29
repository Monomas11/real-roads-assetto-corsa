#!/bin/bash
# final.sh : last step: from the finished sections to a track that can be installed and shared: out/stream/track.  Then the game closed: python circle/install.py ; zip: python circle/release.py
cd "$(dirname "$0")/.."; . circle/low.sh; export PYTHONIOENCODING=utf-8 WORK=${WORK:-6}; mkdir -p out/log out/server; L=out/log; S=$SECONDS; rm -f $L/bad; P="python -W ignore"
go(){ n=$1; shift; "$@" > $L/$n.log 2>&1 || { echo "FAILED $n"; tail -4 $L/$n.log; touch $L/bad; }; echo "$n $((SECONDS-S))s"; }
go publish bash circle/publish.sh; [ -f $L/bad ] && exit 1
go life $P circle/life.py & go tele $P circle/teleports.py & go vox $P circle/cameras.py vox & go traffic $P circle/traffic.py & go check $P circle/check.py & go grid $P circle/grid.py & go obstacles $P circle/obstacles.py & wait
go cameras $P circle/cameras.py & go ride $P circle/ride.py & go serverfiles $P circle/serverfiles.py & go trafficcheck $P circle/traffic.py check & wait; [ -f $L/bad ] && exit 1
go pack $P circle/serverpack.py; go stream $P circle/stream.py; [ -f $L/bad ] && exit 1
for x in check grid obstacles trafficcheck cameras stream; do echo "--- $x"; tail -5 $L/$x.log | cut -c1-300; done; echo "--- ride"; grep -A6 "per 50 m" $L/ride.log | cut -c1-300; echo "FINAL DONE $((SECONDS-S))s"

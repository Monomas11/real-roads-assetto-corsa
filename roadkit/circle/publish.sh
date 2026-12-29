#!/bin/bash
# publish.sh : puts all built sections into the track folder out/track and rebuilds what belongs together
cd "$(dirname "$0")/.."; export PYTHONIOENCODING=utf-8; O=out/track; mkdir -p $O/extension; rm -f $O/c[0-9][0-9][0-9]_*.kn5 $O/models_*.ini $O/start_*.kn5; for d in $O/*/; do case $d in */extension/) ;; *) rm -rf "$d";; esac; done; for d in out/sec/c[0-9]*; do s=$(basename $d); cp $d/${s}_*.kn5 $O/ || exit 1; done
cp -r kit/extension/sounds kit/extension/*.lua $O/extension/; cp circle/ext_config.ini $O/extension/      # change settings there, not in out/
python - <<'P' || exit 1
import re,sys; sys.path.insert(0,'circle'); from sections import SECTIONS
p='out/track/extension/ext_config.ini'; s=open(p,encoding='utf-8').read(); L=re.search(r'^ROUGH_MATERIALS=.*$',s,re.M)[0]; add=[k.upper()+'_FAR' for k in SECTIONS if k.upper()+'_FAR' not in L]
if add: open(p,'w',encoding='utf-8').write(s.replace(L,L+', '+', '.join(add)))
P
python -W ignore circle/build.py | tail -8 || exit 1
# what the wheels feel (docs/06): tilt errors against the height scan, then the thin solid skin with bumps, grip and sounds
P="python -W ignore"; mkdir -p out/log; rm -f $O/feel_*.kn5 $O/c000_blend.kn5 $O/c000_net.kn5; { $P circle/feeldata.py && $P circle/retilt.py && $P circle/feeldata.py && $P circle/mouthblend.py && $P circle/roadnet.py && $P circle/feel.py; } > out/log/feel.log 2>&1 || { tail -5 out/log/feel.log; exit 1; }
$P circle/feelcheck.py > out/log/feelcheck.log; tail -n 1 out/log/feelcheck.log; $P circle/layouts.py

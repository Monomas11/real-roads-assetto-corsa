# see.sh SECTION PICTURE km[:angle[:side[:height[:back]]]] .. : pictures of a built section without the game -> out/PICTURE.png (two per row; angle 180 = looking back)
cd "$(dirname "$0")/.."; S=$1; O=$2; shift 2; F=track/circle_road,track/circle_paint
for w in ground trees under grass hills houses special near more far rails wear ${EXTRA-slope rock}; do [ -f out/sec/$S/${S}_$w.kn5 ] && F=$F,sec/$S/${S}_$w; done
python -W ignore circle/look.py $O $F "$@"

# the small set of files an Assetto Corsa server needs (no models): out/server/NAME, and into the game's own server folder if there is one
import os,glob,shutil,json
NAME=json.load(open('road.json',encoding='utf-8'))['track']
O='out/track/'; T='out/server/%s/'%NAME; F=sorted(glob.glob(O+'models_*.ini')+glob.glob(O+'*/data/surfaces.ini'))
dst=[T]; ac=json.load(open('local.json'))['ac']; sv=os.path.join(ac,'server','content','tracks')
if os.path.isdir(sv): dst.append(os.path.join(sv,NAME)+'/')
for d in dst:
    for f in F: g=d+os.path.relpath(f,O); os.makedirs(os.path.dirname(g),exist_ok=True); shutil.copyfile(f,g)
print('server files',len(F),'into',len(dst),'places')

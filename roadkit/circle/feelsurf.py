# feelsurf.py : grip, sound and vibration of the thin skin that feel.py lays over the asphalt.  text(old) gives surfaces.ini: the old file plus the new keys
# The game looks for a key anywhere in the name of a solid mesh: a new key may not be part of any other name.  Never add a key WALL (cars would drive through walls).  Values between those of Kunos: Nordschleife asphalt .98, Trento-Bondone .98/.97/.96, old asphalt in Black Cat County .91 with old.wav, vibration .1/.35
K=[ # key, grip, sound, vibration, its length, valid track, dirt, extra drag, comment
('TARNEW',.985,'',0,0,1,0,0,'new smooth asphalt'),
('TARMID',.97,'',0,0,1,0,0,'normal asphalt'),
('TAROLD',.955,'tyre_rolling.wav',.02,.35,1,0,0,'old, coarse, polished asphalt'),
('TARWEB',.94,'old.wav',.06,.35,1,0,0,'asphalt broken into a web of cracks'),
('TARLINE',.93,'',0,0,1,0,0,'painted lines'),
('TARRIM',.90,'old.wav',.14,.35,1,0,0,'crumbling edge of the asphalt'),
('TARLEAF',.86,'',.02,.35,1,0,0,'fallen leaves and needles on the asphalt'),
('TARDUST',.80,'sand.wav',.06,.3,1,1,0,'gravel and soil washed onto the asphalt'),
('TARGUTR',.93,'old.wav',.05,.6,1,0,0,'concrete gutter'),
('TARSOFT',.74,'gravel.wav',.18,.45,0,1,.01,'firm gravel beside the asphalt')]
def text(old):
    import re; n=max(map(int,re.findall(r'^\[SURFACE_(\d+)\]',old,re.M)))+1; old=old.split('; --- feel ---')[0].rstrip()+'\n'
    return old+'\n; --- feel --- the skin of feel.py (objects named 1TAR*)\n'+''.join('[SURFACE_%d]\n; %s\nKEY=%s\nFRICTION=%s\nDAMPING=%s\nWAV=%s\nWAV_PITCH=0\nFF_EFFECT=NULL\nDIRT_ADDITIVE=%d\nIS_VALID_TRACK=%d\nBLACK_FLAG_TIME=0\nSIN_HEIGHT=0\nSIN_LENGTH=0\nIS_PITLANE=0\nVIBRATION_GAIN=%s\nVIBRATION_LENGTH=%s\n\n'%(n+i,c,k,g,dr,w,di,v,a,b) for i,(k,g,w,a,b,v,di,dr,c) in enumerate(K))

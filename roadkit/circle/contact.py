# contact.py OUT.jpg FOLDER [FOLDER ..] : pictures of game/FOLDER side by side, one folder per column, with the mean brightness (0-255)
import sys,glob,os; from PIL import Image,ImageDraw; import numpy as np
c=[sorted(glob.glob('game/%s/*.jpg'%f)) for f in sys.argv[2:]]; w,h=int(1600/len(c)),0; R=[]
for col in c: R.append([Image.open(p).convert('RGB') for p in col]); h=int(R[0][0].size[1]*w/R[0][0].size[0])
o=Image.new('RGB',(w*len(c),h*max(map(len,R))))
for i,col in enumerate(R):
    for j,a in enumerate(col): b=a.resize((w,h)); ImageDraw.Draw(b).text((8,8),'%s %s %.0f'%(sys.argv[2+i],os.path.basename(c[i][j])[:-4],np.asarray(a).mean()),fill=(255,80,40)); o.paste(b,(i*w,j*h))
o.save(sys.argv[1])

# update.py OLD NEW : small zip with only the files that changed between two release zips -> idrija_circle_update_OLD_to_NEW.zip.  After release.py
import os,sys,zipfile
A,B=sys.argv[1:3]; R=os.environ.get('RELEASE','../idrija_circle_release').rstrip('/')+'/'; U=R+'idrija_circle_update_%s_to_%s.zip'%(A,B)
def ix(p): z=zipfile.ZipFile(p); return z,{i.filename:i for i in z.infolist() if not i.is_dir()}
same=lambda a,b:(a.CRC,a.file_size)==(b.CRC,b.file_size)
_,a=ix(R+'idrija_circle_%s.zip'%A); z,b=ix(R+'idrija_circle_%s.zip'%B); T='READ ME.txt'
gone=[k for k in a if k not in b]; assert not gone,('files were removed, an update by copying is not enough',gone[:9])
ch=[k for k in b if k!=T and (k not in a or not same(a[k],b[k]))]
txt='''Idrija circle, update from %s to %s

Only for people who already have version %s. Everybody else needs the full download.

1. Close Assetto Corsa and Content Manager.
2. Unpack this zip.
3. Copy the folder "content" into your assettocorsa folder and say yes to replacing files.
   (usually C:\\Program Files (x86)\\Steam\\steamapps\\common\\assettocorsa)

Do not delete the old track first: this zip has only the %d files that changed.
In Content Manager the track should then show version %s.
'''%(A,B,A,len(ch),B)
with zipfile.ZipFile(U,'w',zipfile.ZIP_DEFLATED) as o:
    for k in ch: o.writestr(k,z.read(k))
    o.writestr('READ ME.txt',txt.replace('\n','\r\n'))
u,c=ix(U); assert u.testzip() is None
m={**a,**{k:v for k,v in c.items() if k!=T}}          # old version with the update copied over it
assert set(m)==set(b) and all(same(m[k],b[k]) for k in b if k!=T); print('OK old + update == new:',len(ch),'files, zip MB %.1f'%(os.path.getsize(U)/1e6),U)

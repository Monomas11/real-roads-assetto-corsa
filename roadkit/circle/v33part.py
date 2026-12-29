# v33part.py : writes one mesh or node of a kn5 file back to bytes (the name comes from the first project, many tools import it)
import struct; import numpy as np; from knlib import st
def ser(o):
    if o.type==1: ch=[ser(c) for c in o.ch if c is not None]; return struct.pack('<i',1)+st(o.name)+struct.pack('<ib',len(ch),o.active)+np.asarray(o.m,'<f4').tobytes()+b''.join(ch)
    return struct.pack('<i',2)+st(o.name)+struct.pack('<ib',0,o.active)+struct.pack('<3b',*o.flags)+struct.pack('<i',len(o.v))+np.asarray(o.v,'<f4').tobytes()+struct.pack('<i',o.i.size)+np.asarray(o.i,'<u2').tobytes()+struct.pack('<2i2f4fb',o.mat,o.layer,*o.lod,*o.sphere,o.rend)

"""Tiny NBT reader and writer."""
import struct,gzip,io
def read(b):
    f=io.BytesIO(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b); r=lambda n:struct.unpack('>'+n,f.read(struct.calcsize(n)))[0]; s=lambda:f.read(r('H')).decode()
    def p(t):
        if t==1:return r('b')
        if t==2:return r('h')
        if t==3:return r('i')
        if t==4:return r('q')
        if t==5:return r('f')
        if t==6:return r('d')
        if t==7:return [r('b') for _ in range(r('i'))]
        if t==8:return s()
        if t==9: k=r('b'); return [p(k) for _ in range(r('i'))]
        if t==10:
            o={}
            while (k:=r('b')): n=s(); o[n]=p(k)
            return o
        if t in(11,12): return [r('i' if t==11 else 'q') for _ in range(r('i'))]
    r('b'); s(); return p(10)
def write(o):
    W=lambda s:struct.pack('>H',len(s.encode()))+s.encode()
    def ty(v): return 1 if isinstance(v,bool) else 3 if isinstance(v,int) else 6 if isinstance(v,float) else 8 if isinstance(v,str) else 9 if isinstance(v,(list,tuple)) else 10
    def e(v):
        t=ty(v)
        if t==1:return struct.pack('>b',v)
        if t==3:return struct.pack('>i',v)
        if t==6:return struct.pack('>d',v)
        if t==8:return W(v)
        if t==9: return struct.pack('>bi',ty(v[0]) if v else 0,len(v))+b''.join(e(x) for x in v)
        return b''.join(struct.pack('>b',ty(x))+W(k)+e(x) for k,x in v.items())+b'\0'
    return gzip.compress(b'\x0a\0\0'+e(o),9,mtime=0)

"""Model toolkit: cuboid parts with painted 32x textures -> previews now, game export later.
Units are model pixels (16 = one block), y up, front of a mob faces -z, its right hand is at +x."""
import numpy as np, ctypes, math, cv2, zlib, os
HERE=os.path.dirname(os.path.abspath(__file__))
L=ctypes.CDLL(HERE+'/libras.so'); F=ctypes.POINTER(ctypes.c_float); U8=ctypes.POINTER(ctypes.c_ubyte)
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
def ramp(c,n=9,spread=1.0):
    """dark..light ramp, shadows shift cool and highlights warm"""
    c=hexc(c) if isinstance(c,str) else np.array(c,float); out=[]
    for i in range(n):
        t=(i-(n-1)/2)/((n-1)/2)*spread
        if t<0: k=c*(1+t*.72)+np.array([4,2,14])*(-t)
        else: k=c+(np.array([255,250,232])-c)*t*.62
        out.append(np.clip(k,0,255))
    return np.array(out)
def noise(rng,w,h,cell):
    g=rng.random((h//cell+2,w//cell+2)); return cv2.resize(g,(w+cell*2,h+cell*2),interpolation=cv2.INTER_NEAREST)[:h,:w]
FACES='fblrud'   # front(-z) back(+z) left(-x) right(+x) up down
class Mat:
    """a material paints one face: tone map -> colour ramp"""
    def __init__(s,col,rough=.5,edge=1.2,grad=1.0,spread=1.0,kind=None,alpha=255,glow=0,detail=None,cell=2):
        s.col=col;s.rough=rough;s.edge=edge;s.grad=grad;s.spread=spread;s.kind=kind;s.alpha=alpha;s.glow=glow;s.detail=detail;s.cell=cell
    def but(s,**k):
        m=Mat(s.col); m.__dict__.update(s.__dict__); m.__dict__.update(k); return m
    def paint(s,face,w,h,seed):
        rng=np.random.default_rng(seed); r=ramp(s.col,9,s.spread)
        T=np.full((h,w),4.0)
        T+=(noise(rng,w,h,s.cell)-.5)*2.4*s.rough+(noise(rng,w,h,1)-.5)*1.1*s.rough
        yy,xx=np.mgrid[0:h,0:w]
        if face not in'ud' and h>3: T+=(0.5-yy/(h-1))*1.8*s.grad
        if s.kind=='metal':
            T+=np.where((xx+yy*1)%max(9,w)<2,1.1,0); 
        if s.kind=='brushed': T+=(noise(rng,1,h,1).repeat(w,1)-.5)*1.6
        if s.kind=='wood': T+=(noise(rng,w,1,1).repeat(h,0)-.5)*3.0
        if s.kind=='woodh': T+=(noise(rng,1,h,1).repeat(w,1)-.5)*3.0
        if s.kind=='crystal':
            T=4+np.sign(((xx*1.0/w+yy*1.0/h*.6+rng.random()*.3)%.62)-.31)*1.5+(noise(rng,w,h,1)-.5)*.8+(0.5-yy/max(1,h-1))*2.2
        if s.kind=='scales':
            q=(xx+(yy//3%2)*2)%4; T+=np.where(yy%3==2,-1.6,0)+np.where((yy%3==0)&(q==1),1.3,0)+np.where(q==3,-.7,0)
        if s.kind=='cloth': T+=np.where((xx*3+yy)%7==0,-.7,0)+np.where((xx+noise(rng,w,1,3)[0]*4).astype(int)%6==0,-.8,0)
        if s.kind=='bark': T+=np.where(noise(rng,w,1,1).repeat(h,0)>.72,-2,0)+np.where(noise(rng,w,h,2)>.8,1.2,0)
        if s.kind=='rock': T+=np.where(noise(rng,w,h,3)>.62,1.3,-.5)+np.where(noise(rng,w,h,2)<.13,-1.8,0)
        if s.kind=='feather':
            T+=np.where(yy%4==3,-1.5,0)+np.where(xx%3==0,-.6,0)+np.where((yy%4==0),.8,0)
        if s.edge and w>2 and h>2:
            T[0,:]+=s.edge; T[:,0]+=s.edge*.6; T[-1,:]-=s.edge; T[:,-1]-=s.edge*.7
        img=np.zeros((h,w,4),np.uint8); img[...,:3]=r[np.clip(np.round(T),0,8).astype(int)]; img[...,3]=s.alpha
        g=np.full((h,w),float(s.glow))
        if s.detail: s.detail(P(img,g,rng,w,h,face))
        return img,g
class P:
    """pixel painter handed to detail callbacks"""
    def __init__(s,i,g,rng,w,h,face): s.i=i;s.g=g;s.r=rng;s.w=w;s.h=h;s.f=face
    def px(s,x,y,c,glow=0,a=255):
        x=int(x);y=int(y)
        if 0<=x<s.w and 0<=y<s.h: s.i[y,x,:3]=hexc(c) if isinstance(c,str) else c; s.i[y,x,3]=a; s.g[y,x]=glow
    def rect(s,x,y,w,h,c,glow=0,a=255):
        for yy in range(int(y),int(y+h)):
            for xx in range(int(x),int(x+w)): s.px(xx,yy,c,glow,a)
    def shade(s,x,y,w,h,k):
        q=s.i[max(0,y):y+h,max(0,x):x+w,:3]; q[:]=np.clip(q*k,0,255).astype(np.uint8)
    def veins(s,c,n=2,glow=.9,length=None,core=None):
        for _ in range(n):
            x=s.r.integers(0,s.w);y=0 if s.r.random()<.6 else s.r.integers(0,s.h)
            for k in range(length or s.h+4):
                s.px(x,y,core if core and k%4==1 else c,glow)
                if s.r.random()<.72: y+=1
                else: x+=s.r.integers(-1,2)
    def clear(s,x,y,w,h): s.i[max(0,int(y)):int(y+h),max(0,int(x)):int(x+w),3]=0
def rotm(r):
    x,y,z=[math.radians(a) for a in r]
    X=np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]])
    Y=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]])
    Z=np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]])
    return Z@Y@X
class Model:
    def __init__(s,name=''): s.name=name;s.bones={'root':(None,np.zeros(3),(0,0,0))};s.boxes=[];s.parts=[]
    def bone(s,n,pivot,rot=(0,0,0),parent='root'): s.bones[n]=(parent,np.array(pivot,float),rot); return n
    def pose(s,**k):
        for n,r in k.items(): p,pv,_=s.bones[n]; s.bones[n]=(p,pv,r)
    def box(s,bone,x,y,z,w,h,d,mat,rot=(0,0,0),pivot=None,inf=0,faces=None,dens=2,cen=False):
        """from-corner x,y,z (or centre if cen) in model space at rest; mat = Mat or {face:Mat}"""
        if cen: x-=w/2;y-=h/2;z-=d/2
        if pivot is None: pivot=(x+w/2,y+h/2,z+d/2)
        s.boxes.append(dict(bone=bone,o=np.array([x,y,z],float)-inf,s=np.array([w,h,d],float)+2*inf,ts=(w,h,d),mat=mat,rot=rot,pivot=np.array(pivot,float),faces=faces or FACES,dens=dens,id=len(s.boxes)))
    def mirror(s,start,swap):
        """copies boxes added since `start` to the other side"""
        for b in list(s.boxes[start:]):
            c=dict(b); c['o']=np.array([-b['o'][0]-b['s'][0],b['o'][1],b['o'][2]]); c['pivot']=b['pivot']*np.array([-1,1,1]); c['rot']=(b['rot'][0],-b['rot'][1],-b['rot'][2]); c['bone']=swap.get(b['bone'],b['bone']); c['id']=len(s.boxes); s.boxes.append(c)
    def xf(s,bone):
        M=np.eye(3);t=np.zeros(3)
        while bone and bone!='root':
            p,pv,r=s.bones[bone]; R=rotm(r); t=R@(t-pv)+pv; M=R@M; bone=p
        return M,t
    def quads(s):
        for b in s.boxes:
            M,t=s.xf(b['bone']); R=rotm(b['rot']); x0,y0,z0=b['o']; w,h,d=b['s']; tw,th,td=b['ts']
            X,Y,Z=np.eye(3); o=b['o']
            # each face: origin (top-left seen from outside), u, v, texture size
            D={'f':(o+[w,h,0],-X*w,-Y*h,tw,th),'b':(o+[0,h,d],X*w,-Y*h,tw,th),'r':(o+[w,h,d],-Z*d,-Y*h,td,th),'l':(o+[0,h,0],Z*d,-Y*h,td,th),
               'u':(o+[w,h,d],-X*w,-Z*d,tw,td),'d':(o+[w,0,0],-X*w,Z*d,tw,td)}
            for f in b['faces']:
                q,u,v,a,c=D[f]; m=b['mat']; m=m.get(f,m.get('*')) if isinstance(m,dict) else m
                if m is None: continue
                img,g=m.paint(f,max(1,round(a*b['dens'])),max(1,round(c*b['dens'])),zlib.crc32(f"{s.name}{b['id']}{f}".encode()))
                pv=b['pivot']; q=R@(q-pv)+pv; yield M@q+t, M@(R@u), M@(R@v), img, g
KEY=np.array([.45,.8,-.62]);KEY/=np.linalg.norm(KEY); RIM=np.array([-.7,.25,.65]);RIM/=np.linalg.norm(RIM)
class Scene:
    def __init__(s,W,H,bg=('#20222c','#101118'),ss=2):
        s.W,s.H,s.ss=W,H,ss; w,h=W*ss,H*ss; s.w,s.h=w,h
        g=np.linspace(0,1,h)[:,None,None]; s.rgb=np.ascontiguousarray(np.broadcast_to((hexc(bg[0])*(1-g)+hexc(bg[1])*g)/255,(h,w,3)).astype(np.float32)); s.z=np.full((h,w),-1e9,np.float32); s.em=np.zeros((h,w,3),np.float32); s.txt=[]; s.late=[]
    def cam(s,yaw,pitch): return rotm((pitch,0,0))@rotm((0,yaw,0))
    def quad(s,o,u,v,img,glow,C,cx,cy,k,light=None,clear=False):
        k*=s.ss; S=np.array([-k,-k,-k]) # look along +z: viewer sits at -z, x flips so the front reads correctly
        n=np.cross(v,u); ln=np.linalg.norm(n); 
        if ln<1e-9: return
        n/=ln; o2,u2,v2,n2=C@o,C@u,C@v,C@n
        lam=.50+.52*max(0,n2@KEY)+.16*max(0,n2@RIM)
        lt=np.full(4,lam,np.float32) if light is None else (lam*np.asarray(light)).astype(np.float32)
        a=lambda q,b=0:(q*S+np.array([cx*s.ss,cy*s.ss,0])*b).astype(np.float32)
        gm=float(glow.max()) if hasattr(glow,'max') else glow
        tr=(img[...,3]<250)&(img[...,3]>8)
        args=(a(o2,1),a(u2),a(v2))
        if tr.any(): s.late.append((float((o2+u2/2+v2/2)[2]*S[2]),args,img,glow,lt)); return
        s._q(args,img,glow,lt,0)
    def _q(s,args,img,glow,lt,blend):
        def call(im,g):
            im=np.ascontiguousarray(im); L.quad(s.rgb.ctypes.data_as(F),s.z.ctypes.data_as(F),s.em.ctypes.data_as(F),s.w,s.h,*[q.ctypes.data_as(F) for q in args],im.ctypes.data_as(U8),im.shape[1],im.shape[0],lt.ctypes.data_as(F),ctypes.c_float(g),blend)
        gs=np.unique(np.round(glow,2)) if hasattr(glow,'max') else [glow]
        if len(gs)==1: call(img,float(gs[0])); return
        for g in gs:
            im=img.copy(); im[np.round(glow,2)!=g,3]=0; call(im,float(g))
    def add(s,m,cx,cy,k,yaw=-28,pitch=-14,shadow=True,at=(0,0,0)):
        """draw model with its origin (feet) at screen cx,cy; k = pixels per model unit"""
        C=s.cam(yaw,pitch)
        if shadow:
            r=11*k; ov=np.zeros((s.H,s.W),np.float32); cv2.ellipse(ov,(int(cx),int(cy)),(int(r),int(r*.36)),0,0,360,1,-1); ov=cv2.GaussianBlur(ov,(0,0),r*.16); ov=cv2.resize(ov,(s.w,s.h)); s.rgb*=(1-.55*ov[...,None])
        for o,u,v,img,g in m.quads(): s.quad(o+np.array(at),u,v,img,g,C,cx,cy,k)
        s.flush()
    def flush(s):
        for _,a,i,g,lt in sorted(s.late,key=lambda q:q[0]): s._q(a,i,g,lt,1)
        s.late=[]
    def text(s,t,x,y,size=20,col='#e8e8f0',anchor='mm',bold=True): s.txt.append((t,x,y,size,col,anchor,bold))
    def save(s,path,bloom=.75):
        s.flush(); q=cv2.resize(s.em,(s.W//4,s.H//4),interpolation=cv2.INTER_AREA)
        gl=cv2.GaussianBlur(q,(0,0),1.6)*.55+cv2.GaussianBlur(q,(0,0),5)*.65; gl=cv2.resize(gl,(s.W,s.H),interpolation=cv2.INTER_LINEAR)
        im=cv2.resize(s.rgb,(s.W,s.H),interpolation=cv2.INTER_AREA)+gl*bloom
        from PIL import Image,ImageDraw,ImageFont
        I=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I)
        for t,x,y,z,c,a,b in s.txt: d.text((x,y),t,fill=c,anchor=a,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),z))
        I.save(path)
SW={'rarm':'larm','larm':'rarm','rleg':'lleg','lleg':'rleg'}
def rig(m,scale=1):
    m.bone('body',(0,12,0)); m.bone('head',(0,24,0),parent='body'); m.bone('rarm',(5,22,0),parent='body'); m.bone('larm',(-5,22,0),parent='body'); m.bone('rleg',(2,12,0)); m.bone('lleg',(-2,12,0)); return m
def seg(m,bone,a,b,th,mat,over=.3):
    """square rod from point a to point b"""
    a=np.array(a,float);b=np.array(b,float);d=b-a;l=np.linalg.norm(d);d/=l;c=(a+b)/2
    m.box(bone,c[0],c[1],c[2],th,l+over,th,mat,rot=(math.degrees(math.asin(np.clip(d[2],-1,1))),0,math.degrees(math.atan2(-d[0],d[1]))),cen=True)
def path(m,bone,pts,th0,th1,mat,tip=None):
    n=len(pts)-1
    for i in range(n): seg(m,bone,pts[i],pts[i+1],th0+(th1-th0)*i/max(1,n-1),tip if tip and i==n-1 else mat)

from kit import *
import cv2
T='/home/claude/mcsrc/assets/minecraft/textures/block/'
_c={}
def tex(n):
    if n not in _c:
        i=cv2.imread(T+n+'.png',cv2.IMREAD_UNCHANGED)
        if i is None: raise KeyError(n)
        if i.ndim==2: i=cv2.cvtColor(i,cv2.COLOR_GRAY2BGRA)
        if i.shape[2]==3: i=cv2.cvtColor(i,cv2.COLOR_BGR2BGRA)
        _c[n]=cv2.cvtColor(i[:i.shape[1]],cv2.COLOR_BGRA2RGBA)
    return _c[n]
def tint(img,c): o=img.copy(); o[...,:3]=np.clip(o[...,:3]*hexc(c)/200,0,255).astype(np.uint8); return o
FULL=[(0,0,0,16,16,16)]
class B:
    def __init__(s,side,top=None,bottom=None,shape=None,glow=0,light=0,front=None,ff='f',tintc=None,opaque=None,alpha=None):
        s.side=side;s.top=top or side;s.bottom=bottom or s.top;s.shape=shape or FULL;s.glow=glow;s.light=light;s.front=front;s.ff=ff;s.t=tintc;s.op=(s.shape is FULL and alpha is None) if opaque is None else opaque;s.alpha=alpha
    def img(s,f):
        i=tex(s.top if f=='u' else s.bottom if f=='d' else (s.front if s.front and f==s.ff else s.side))
        if s.t: i=tint(i,s.t)
        if s.alpha is not None: i=i.copy(); i[...,3]=np.where(i[...,3]>8,np.maximum(s.alpha,0),0)
        return i
slab=[(0,0,0,16,8,16)]; carpet=[(0,0,0,16,1.5,16)]; post=[(5,0,5,6,16,6)]
def stairs(d): return [(0,0,0,16,8,16),{'f':(0,8,0,16,8,8),'b':(0,8,8,16,8,8),'l':(0,8,0,8,8,16),'r':(8,8,0,8,8,16)}[d]]
def pane(ax): return [(0,0,7,16,16,2)] if ax=='x' else [(7,0,0,2,16,16)]
class Vox:
    def __init__(s): s.v={};s.hide=99
    def set(s,x,y,z,b):
        if b is None: s.v.pop((x,y,z),None)
        else: s.v[(x,y,z)]=b
    def fill(s,x0,y0,z0,x1,y1,z1,b):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1): s.set(x,y,z,b(x,y,z) if callable(b) else b)
    def lights(s):
        L={}; fr=[]
        for p,b in s.v.items():
            if b.light: L[p]=b.light; fr.append(p)
        while fr:
            nx=[]
            for p in fr:
                l=L[p]-1
                if l<=0: continue
                for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                    q=(p[0]+d[0],p[1]+d[1],p[2]+d[2]); b=s.v.get(q)
                    if (b and b.op) or L.get(q,0)>=l: continue
                    L[q]=l; nx.append(q)
            fr=nx
        return L
    def draw(s,sc,cx,cy,k,yaw=45,pitch=-34,center=(15,0,11),lit=True,day=False):
        C=sc.cam(yaw,pitch); L=s.lights() if lit else {}; op=lambda q:(s.v.get(q) is not None and s.v[q].op)
        N={'f':(0,0,-1),'b':(0,0,1),'l':(-1,0,0),'r':(1,0,0),'u':(0,1,0),'d':(0,-1,0)}; I=np.eye(3)
        for (x,y,z),b in s.v.items():
            if y>=s.hide and b.light>=14 and not(20<x<34 and y<9 and b.op is False): continue
            for (a,bb,c,w,h,d) in b.shape:
                full=b.shape is FULL
                for f in 'fblru':
                    n=np.array(N[f]); 
                    if (C@n)[2]>=-1e-6: continue
                    q=(x+N[f][0],y+N[f][1],z+N[f][2]); nb=s.v.get(q)
                    if full and nb is not None and (nb.op or (nb is b)): continue
                    o=np.array([x,y,z],float)-np.array(center)+np.array([a,bb,c])/16.; W,H,D=w/16,h/16,d/16
                    O,u,v,tw,th,tx,ty={'f':(o+[W,H,0],-I[0]*W,-I[1]*H,w,h,16-a-w,16-bb-h),'b':(o+[0,H,D],I[0]*W,-I[1]*H,w,h,a,16-bb-h),'r':(o+[W,H,D],-I[2]*D,-I[1]*H,d,h,16-c-d,16-bb-h),'l':(o+[0,H,0],I[2]*D,-I[1]*H,d,h,c,16-bb-h),'u':(o+[W,H,D],-I[0]*W,-I[2]*D,w,d,16-a-w,16-c-d)}[f]
                    im=b.img(f); sz=im.shape[0]/16; im=im[int(ty*sz):max(int(ty*sz)+1,int((ty+th)*sz)),int(tx*sz):max(int(tx*sz)+1,int((tx+tw)*sz))]
                    if im.size==0: im=b.img(f)[:1,:1]
                    base=1.0 if not lit else .30+.85*(L.get(q if full else (x,y,z),L.get(q,0))/15)**1.1
                    lt=np.full(4,base)
                    if full: # corner AO
                        uu=np.round(u).astype(int); vv=np.round(v).astype(int); cs=[]
                        for su,sv in ((-1,-1),(1,-1),(-1,1),(1,1)):
                            A=op(tuple(np.array(q)+uu*su)); E=op(tuple(np.array(q)+vv*sv)); G=op(tuple(np.array(q)+uu*su+vv*sv)); cs.append(1-.17*(3 if A and E else A+E+G))
                        lt=lt*cs
                    sc.quad(O,u,v,im,b.glow,C,cx,cy,k,light=lt*1.12)
        sc.flush()
b=lambda *a,**k:B(*a,**k)
WHITE=b('white_concrete');LG=b('light_gray_concrete');SMOOTH=b('smooth_stone');BRK=b('stone_bricks');CRK=b('cracked_stone_bricks');MOS=b('mossy_stone_bricks');AND=b('polished_andesite');IRON=b('iron_block');GRAY=b('gray_concrete');DIRT=b('dirt');GRASS=b('grass_block_side',top='grass_block_top',bottom='dirt'); GRASS.t=None
DT=b('deepslate_tiles');PD=b('polished_deepslate');BK=b('bookshelf',top='oak_planks');PLK=b('spruce_planks');BAR=b('barrel_side',top='barrel_top');FURN=b('furnace_side',top='furnace_top',front='furnace_front_on',light=8);COB=b('cobweb',shape=[(2,2,8,12,12,.1),(8,2,2,.1,12,12)]);BARSX=b('iron_bars',shape=pane('x'));BARSZ=b('iron_bars',shape=pane('z'));SEA=b('sea_lantern',glow=.8,light=15);GRATE=b('copper_grate',shape=[(0,13,0,16,3,16)],opaque=False);REDL=b('redstone_lamp_on',glow=.9,light=11);SPAWN=b('spawner',opaque=False);CHAIN=b('iron_block',shape=[(7,0,7,2,16,2)]);SPLICE=b('smithing_table_side',top='smithing_table_top');CHEST=b('oak_planks',shape=[(1,0,1,14,14,14)],tintc='#d09a50');LECT=b('lectern_sides',top='lectern_top',shape=[(4,0,4,8,13,8),(1,12,1,14,3,14)]);BEDR=b('red_wool',shape=[(0,3,0,16,6,16)]);BEDW=b('white_wool',shape=[(0,3,0,16,6,16)]);TERM=b('gray_concrete',front='sculk_catalyst_side' ,top='gray_concrete');HAZ=b('yellow_concrete')
class Theme:
    def __init__(s,accent,floor,fluid,light,core,clutter,lc='#ffffff'):
        s.a=b(accent);s.f=b(floor);s.fl=fluid;s.l=light;s.core=core;s.cl=clutter
        s.fluid=b('white_concrete',tintc=fluid,alpha=120,glow=.55,light=9,shape=[(1,0,1,14,16,14)],opaque=False); s.fluidf=b('white_concrete',tintc=fluid,alpha=115,glow=.5,light=10,opaque=False)
        s.screen=b('gray_concrete',front='white_concrete'); 
TH=dict(radiation=Theme('lime_concrete','gray_concrete','#7CFF4A',b('verdant_froglight_side',top='verdant_froglight_top',glow=.8,light=15),b('slime_block',glow=.7,light=15,tintc='#a0ff60'),b('iron_block',shape=[(2,0,2,12,14,12)],tintc='#b8c040')),
 pyro=Theme('polished_blackstone_bricks','magma','#ff8a2a',b('shroomlight',glow=.9,light=15),b('magma',glow=.9,light=15),b('gilded_blackstone')),
 verdant=Theme('moss_block','rooted_dirt','#5fdc6a',b('verdant_froglight_side',top='verdant_froglight_top',glow=.8,light=15),b('oak_leaves',tintc='#7ad04a',glow=.25,light=14),b('flowering_azalea_side',top='flowering_azalea_top')),
 tide=Theme('prismarine_bricks','dark_prismarine','#3a9aff',b('sea_lantern',glow=.8,light=15),b('sea_lantern',glow=.8,light=15),b('tube_coral_block')))
def rngat(x,y,z,s=1): return (zlib.crc32(f'{x},{y},{z},{s}'.encode())%1000)/1000
def wall(t):
    def f(x,y,z):
        r=rngat(x,y,z)
        if y%6==3: return t.a
        return AND if r<.45 else BRK if r<.75 else CRK if r<.9 else MOS
    return f
def lwall(t): return lambda x,y,z: t.a if y%6==3 else (WHITE if rngat(x,y,z)<.8 else LG)
def tank(V_,t,x,y,z,h=4,broken=False):
    """3x3 giant specimen tank"""
    V_.fill(x-1,y,z-1,x+1,y,z+1,IRON); V_.fill(x-1,y+h+1,z-1,x+1,y+h+1,z+1,IRON); V_.set(x,y+h+2,z,GRAY)
    if not broken:
        V_.fill(x-1,y+1,z-1,x+1,y+h,z+1,t.fluidf)
        S=Mat('#20302a'); V_.set(x,y+1,z,b('black_concrete',shape=[(4,4,5,3,12,6),(9,4,5,3,12,6)],opaque=False)); V_.set(x,y+2,z,b('black_concrete',shape=[(3,0,4,10,12,8),(0,0,5,3,12,6),(13,0,5,3,12,6),(4,12,4,8,4,8)],opaque=False)); V_.set(x,y+3,z,b('black_concrete',shape=[(4,0,4,8,5,8)],opaque=False))
    else:
        for dx in(-1,1):
            for dz in(-1,1): V_.fill(x+dx,y+1,z+dz,x+dx,y+h,z+dz,CHAIN)
        V_.set(x,y+1,z,COB)
def cham(V_,t,x,y,z,broken=False):
    V_.set(x,y,z,b('iron_block',shape=[(0,0,0,16,5,16)],opaque=False)); 
    if not broken: V_.set(x,y,z,b('white_concrete',tintc=t.fl,alpha=125,glow=.55,light=9,opaque=False)); V_.set(x,y+1,z,b('white_concrete',tintc=t.fl,alpha=125,glow=.55,light=9,opaque=False))
    else: V_.set(x,y+1,z,CHAIN)
    V_.set(x,y+2,z,b('iron_block',shape=[(0,0,0,16,6,16)],opaque=False))
def shell(V_,t,x0,z0,x1,z1,h,floor,w):
    V_.fill(x0,0,z0,x1,0,z1,floor)
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x in(x0,x1) or z in(z0,z1): V_.fill(x,1,z,x,h,z,w)
def door(V_,x,z,ax,w=2,h=2,t=None):
    for i in range(w):
        for y in range(1,h+1): V_.set(x+(i if ax=='x' else 0),y,z+(i if ax=='z' else 0),None)
def cut(V_,X,Z,keep=1):
    """slice away the walls nearest the camera so you can see in"""
    for (x,y,z) in list(V_.v):
        if y>keep and (x>=X or z<=Z): V_.set(x,y,z,None)
def b1(t):
    v=Vox(); fl=lambda x,y,z: t.f if (x+z)%7==0 and rngat(x,y,z)<.6 else (SMOOTH if rngat(x,y,z)<.85 else LG); w=lwall(t)
    shell(v,t,0,0,32,24,5,fl,w)
    for x in range(33):
        for z in(10,14): v.fill(x,1,z,x,5,z,w)
    for x in range(1,32): v.set(x,0,12,HAZ if x%4<2 else GRAY)
    for x in (8,15,20,26): v.fill(x,1,0,x,5,10,w)
    for x in (11,22): v.fill(x,1,14,x,5,24,w)
    for x in (4,11,17,23,28): door(v,x,10,'x',2,3)
    for x in (5,16,26): door(v,x,14,'x',2,3)
    for x in range(3,32,5): v.set(x,5,12,t.l)
    # dormitory
    for x in (1,3,5): 
        for y in (1,3): v.set(x,y,1,BEDW); v.set(x,y,2,BEDR)
        v.set(x,2,1,CHAIN); v.set(x+1,1,1,BAR)
    v.set(7,1,8,BAR);v.set(7,2,8,BAR);v.set(1,1,8,CHEST); v.set(4,5,5,t.l)
    # canteen
    for x in range(9,15): v.set(x,1,1,FURN if x%2 else b('smoker_side',top='smoker_top'))
    for z in (4,7): v.fill(10,1,z,12,1,z,b('oak_planks',shape=[(0,13,0,16,3,16),(6,0,6,4,13,4)],opaque=False)); v.fill(10,1,z+1,12,1,z+1,b('spruce_planks',shape=stairs('b'),opaque=False))
    v.set(12,5,5,t.l)
    # stairwell and lift
    v.fill(16,1,1,19,5,2,GRAY); v.fill(17,1,1,18,3,2,None); v.fill(17,0,1,18,0,2,IRON); v.set(17,4,2,REDL)
    for i in range(5): v.fill(16,0,8-i,16,i,8-i,BRK); v.set(16,i+1,8-i,b('stone_bricks',shape=stairs('f'),opaque=False)); v.set(17,i+1,8-i,b('stone_bricks',shape=stairs('f'),opaque=False)); v.fill(17,0,8-i,17,i,8-i,BRK)
    # decontamination
    for z in (2,5,8): v.fill(21,1,z,21,4,z,IRON); v.fill(25,1,z,25,4,z,IRON); v.fill(21,5,z,25,5,z,t.a); v.set(23,4,z,b('white_concrete',tintc=t.fl,alpha=60,glow=.8,light=12,shape=[(0,-48,6,16,64,4)],opaque=False))
    v.fill(21,0,1,25,0,9,b('light_blue_concrete')) 
    # security
    v.fill(27,1,2,27,1,8,GRAY)
    for z in range(2,9): v.set(27,2,z,b('black_concrete',shape=[(0,1,1,5,14,14)],opaque=False)); v.set(28,2,z,b('white_concrete',shape=[(-10.7,2.5,2,.4,11,12)],tintc=(t.fl if z%3 else '#ffb050'),glow=.95,light=7,opaque=False)); v.set(27,3,z,b('black_concrete',shape=[(0,0,1,5,14,14)],opaque=False)); v.set(28,3,z,b('white_concrete',shape=[(-10.7,1.5,2,.4,11,12)],tintc=(t.fl if z%4 else '#60c8ff'),glow=.95,light=7,opaque=False))
    v.set(29,1,4,b('spruce_planks',shape=stairs('r'),opaque=False)); v.set(29,1,7,b('spruce_planks',shape=stairs('r'),opaque=False)); v.fill(30,1,1,31,2,1,BAR); v.set(29,5,6,t.l)
    # records
    for z in (17,20,23): v.fill(1,1,z,8,3,z,lambda x,y,z:BK if rngat(x,y,z)<.88 else None)
    v.set(10,1,23,CHEST);v.set(10,1,18,LECT);v.set(10,1,21,LECT); v.set(5,5,18,t.l);v.set(5,5,22,t.l)
    # surgery
    for x in (14,18): v.fill(x,1,18,x,1,20,b('iron_block',shape=[(1,11,0,14,3,16),(6,0,6,4,11,4)],opaque=False)); v.set(x,1,18,b('white_wool',shape=[(1,11,0,14,5,16),(6,0,6,4,11,4)],opaque=False)); v.set(x,4,19,b('white_concrete',shape=[(1,6,1,14,4,14),(7,10,7,2,14,2)],glow=.9,light=14,opaque=False))
    v.fill(12,1,23,21,1,23,IRON); v.set(13,2,23,SPLICE); 
    for x in (15,17,19): cham(v,t,x,2,23)
    # generators
    for x in (24,28):
        for z in (17,21): v.fill(x,1,z,x+2,1,z+1,IRON); v.fill(x,2,z,x+2,3,z+1,t.core); v.fill(x,4,z,x+2,4,z+1,IRON); v.set(x+1,5,z,b('copper_block'))
    v.set(23,1,23,BAR);v.set(23,2,23,BAR)
    for x,z in ((3,6),(13,12),(20,13),(9,19),(30,12),(22,11)): v.set(x,1,z,COB if (x+z)%2 else t.cl)
    return v
def b2(t):
    v=Vox(); fl=lambda x,y,z: t.f if rngat(x,y,z)<.25 else SMOOTH; w=wall(t)
    shell(v,t,0,0,34,26,9,fl,w); v.fill(20,1,0,20,9,26,w); v.fill(20,1,15,34,9,15,w)
    # specimen hall: two rows of giant tanks, chambers along the walls, a catwalk above
    v.fill(9,0,1,11,0,25,lambda x,y,z:HAZ if (x!=10 and z%4<2) else GRAY)
    for i,z in enumerate((5,11,17,23)): tank(v,t,5,1,z,4,broken=(i==2)); tank(v,t,15,1,z,4,broken=(i==1))
    for z in range(2,26,2): cham(v,t,1,1,z,broken=rngat(1,1,z)<.3)
    for z in range(1,26): v.set(9,6,z,GRATE); v.set(11,6,z,GRATE); v.set(10,6,z,GRATE)
    for z in range(1,26,3): v.set(8,7,z,None)
    for z in range(1,26): v.set(8,7,z,None)
    for z in (4,10,16,22): v.set(10,9,z,t.l); v.set(10,8,z,CHAIN); v.set(10,7,z,t.l)
    for x in (2,18):
        for z in (3,12,21): v.set(x,9,z,t.l)
    v.set(12,1,8,SPAWN); v.set(8,1,20,SPAWN)
    # reactor core
    cx,cz=27,7
    for x in range(21,34):
        for z in range(1,15):
            r=math.hypot(x-cx,z-cz)
            if r<5.6: v.set(x,0,z,t.a)
            if 3.4<r<4.6: v.set(x,0,z,b('white_concrete',tintc=t.fl,glow=.8,light=10))
            if r<2.4: v.set(x,1,z,IRON); v.set(x,9,z,IRON)
            if 1.5<r<2.6: v.fill(x,2,z,x,8,z,b('white_concrete',tintc=t.fl,alpha=70,glow=.3,light=0,opaque=False))
    v.fill(cx,2,cz,cx,8,cz,t.core); 
    for y in (3,5,7):
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)): v.set(cx+dx,y,cz+dz,t.core)
    for dx,dz in ((5,5),(-5,5),(5,-5),(-5,-5)): v.fill(cx+dx,1,cz+dz,cx+dx,8,cz+dz,PD); v.set(cx+dx,5,cz+dz,t.l)
    door(v,20,6,'z',3,4)
    # vault
    v.fill(21,0,16,33,0,25,DT)
    for x in range(21,35):
        for y in range(1,10):
            for z in (15,26):
                if rngat(x,y,z,3)<.6: v.set(x,y,z,IRON if y%3 else t.a)
    v.fill(20,1,19,20,4,22,IRON); v.fill(20,1,20,20,3,21,None); v.fill(24,1,19,30,1,23,PD); v.fill(26,2,20,28,2,22,t.a); v.set(27,3,21,b('white_concrete',tintc=t.fl,alpha=150,glow=.9,light=15,shape=[(4,2,4,8,10,8)],opaque=False))
    for x,z in ((24,19),(30,19),(24,23),(30,23)): v.fill(x,2,z,x,6,z,t.a); v.set(x,7,z,t.l)
    for z in (17,25): cham(v,t,33,1,z); 
    v.set(33,1,20,CHEST);v.set(33,1,21,CHEST);v.set(33,1,22,BAR)
    for x,z in ((7,8),(13,14),(17,8),(6,14),(24,13),(18,20)): v.set(x,1,z,COB if x%2 else t.cl)
    return v
def surface(t):
    v=Vox(); G=lambda x,y,z:GRASS
    v.fill(-6,-2,-6,38,-2,32,DIRT); v.fill(-6,-1,-6,38,-1,32,DIRT); v.fill(-6,0,-6,38,0,32,G)
    v.fill(12,0,-6,16,0,3,lambda x,y,z:b('gravel') if rngat(x,y,z)<.7 else GRASS); v.fill(24,0,2,37,0,14,lambda x,y,z:GRAY if rngat(x,y,z)<.85 else b('cobblestone'))
    ew=lambda x,y,z:(t.a if y==5 else WHITE if rngat(x,y,z)<.62 else LG if rngat(x,y,z)<.85 else CRK)
    def bld(x0,z0,x1,z1,h,ruin):
        v.fill(x0,0,z0,x1,0,z1,SMOOTH)
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                if x in(x0,x1) or z in(z0,z1):
                    top=h
                    if ruin: top=h-int(max(0,(math.sin(x*.55+1)+math.sin(z*.6))*1.6+1.1))
                    for y in range(1,top+1):
                        along=x-x0 if z in(z0,z1) else z-z0; win=y%5 in(2,3) and along%4 in(2,3) and not((x in(x0,x1)) and (z in(z0,z1)))
                        if win: v.set(x,y,z,None if rngat(x,y,z)<.3 else b('light_blue_stained_glass',shape=pane('x' if z in(z0,z1) else 'z'),opaque=False,glow=.12))
                        else: v.set(x,y,z,ew(x,y,z))
        for x in(x0,x1):
            for z in(z0,z1): v.fill(x,1,z,x,h-(2 if ruin else 0),z,GRAY)
    bld(4,3,22,20,10,True); v.fill(5,5,4,21,5,19,lambda x,y,z:SMOOTH if rngat(x//2,y,z//2)<.72 else None); v.fill(5,10,12,21,10,19,lambda x,y,z:LG if rngat(x//3,y,z//2)<.6 else None)
    v.fill(12,1,3,15,3,3,None); v.fill(11,1,1,11,4,2,GRAY); v.fill(16,1,1,16,4,2,GRAY); v.fill(11,5,1,16,5,2,t.a); v.fill(12,4,3,15,4,3,b('white_concrete',tintc=t.fl,glow=.9))
    # dome wing: the observatory over the lift shaft
    cx,cz=27,23
    for x in range(20,35):
        for y in range(1,9):
            for z in range(16,31):
                r=math.sqrt((x-cx)**2+(y*1.05)**2+(z-cz)**2)
                if 6.4<r<=7.4: v.set(x,y,z,GRAY if (x-cx)%4==0 or (z-cz)%4==0 or y==1 else (None if rngat(x,y,z)<.14 else b('white_concrete',tintc=t.fl,alpha=110,glow=.35,opaque=False)))
    v.fill(26,1,22,28,6,24,b('white_concrete',tintc=t.fl,glow=.8,alpha=170,opaque=False)); v.fill(25,0,21,29,0,25,IRON)
    # comms mast
    for y in range(1,20): 
        for dx,dz in((0,0),(2,0),(0,2),(2,2)): 
            if y<14 or (dx,dz)==(0,0): v.set(7+dx,y+0,24+dz,b('iron_block',shape=[(5,0,5,6,16,6)],opaque=False))
        if y%4==0 and y<14: v.fill(7,y,24,9,y,26,b('iron_bars',shape=[(0,6,0,16,3,16)],opaque=False,tintc='#c8c8c8'))
    v.set(7,20,24,REDL); 
    for i in range(-3,4):
        for j in range(-3,4):
            q=i*i+j*j
            if q<14:
                h=0 if q<3 else 1 if q<9 else 2; v.set(8+i,14+h,25+j,LG); (v.set(8+i,13+h,25+j,LG) if h and q in(4,5,9,10) else 0)
    # yard: containers, truck pad, fence
    v.fill(26,1,4,31,3,6,t.a); v.fill(26,1,9,31,3,11,b('orange_concrete')); v.fill(27,4,9,31,6,11,b('light_blue_concrete')); v.set(26,2,5,b('iron_block'));
    for x in range(-5,38):
        for z in (-5,31):
            if not(11<=x<=17 and z==-5) and rngat(x,1,z)<.86: v.fill(x,1,z,x,2,z,BARSX)
            if x%6==0: v.fill(x,1,z,x,3,z,GRAY)
    for z in range(-5,32):
        for x in (-5,37):
            if rngat(x,1,z)<.86: v.fill(x,1,z,x,2,z,BARSZ)
            if z%6==1: v.fill(x,1,z,x,3,z,GRAY)
    for x in(10,18): v.fill(x,1,-5,x,4,-5,GRAY); v.set(x,5,-5,t.l)
    LV=b('oak_leaves',tintc='#86b850'); LG_=b('oak_log',top='oak_log_top')
    for x,z,h in ((-2,0,5),(0,28,6),(-3,14,4),(34,-2,5),(15,28,5)):
        v.fill(x,1,z,x,h,z,LG_)
        for dx in range(-2,3):
            for dz in range(-2,3):
                for dy in(0,1,2):
                    if abs(dx)+abs(dz)+dy<4.2 and rngat(x+dx,dy,z+dz)<.9: v.set(x+dx,h+dy,z+dz,LV)
    for i in range(46):
        x=int(rngat(i,1,1)*42)-5; z=int(rngat(i,2,2)*36)-5
        if (x,1,z) not in v.v and v.v.get((x,0,z)) is GRASS: v.set(x,1,z,b(('fern','short_grass','short_grass','dead_bush')[i%4],shape=[(0,0,8,16,16,.1),(8,0,0,.1,16,16)],opaque=False,tintc=('#8fc060' if i%4<3 else None)))
    for x in range(4,23):
        for y in range(1,9):
            if rngat(x,y,77)<.16 and (x,y,3) in v.v: v.set(x,y,2,b('vine',shape=[(0,0,15.5,16,16,.2)],opaque=False,tintc='#6aa040'))
    return v
def grassfix(): _c['grass_block_top']=tint(tex('grass_block_top'),'#8fc060')
if __name__=='__main__':
    grassfix(); t=TH['radiation']
    s=Scene(1900,1180,bg=('#8fb4d8','#c9dcea')); s.text('GENE LAB: SURFACE COMPOUND',950,40,30,'#16202c'); surface(t).draw(s,950,690,24.5,yaw=38,pitch=-30,center=(16,0,13),lit=False); s.save('p_lab1.png',bloom=.3)
    s=Scene(1900,1000); s.text('GENE LAB: BASEMENT 1, LIVING AND RESEARCH FLOOR (ceiling removed)',950,36,28,'#ffffff'); v=b1(t); v.hide=5; cut(v,32,0); v.draw(s,950,585,28,yaw=36,pitch=-46,center=(16,0,12)); s.save('p_lab2.png')
    s=Scene(1900,1100); s.text('GENE LAB: BASEMENT 2, SPECIMEN HALL, REACTOR AND VAULT (ceiling removed)',950,36,28,'#ffffff'); v=b2(t); v.hide=7; cut(v,34,0); v.draw(s,950,680,26.5,yaw=36,pitch=-44,center=(17,0,13)); s.save('p_lab3.png')

    s=Scene(1900,760); s.text('EVERY LAB IS THEMED TO ITS MUTATION (basement 2 shown)',950,36,28,'#ffffff')
    for i,(k,n) in enumerate((('pyro','Pyro'),('verdant','Verdant'),('tide','Tidecaller'))):
        v=b2(TH[k]); v.hide=7; cut(v,34,0); v.draw(s,325+i*625,400,13.6,yaw=36,pitch=-44,center=(17,0,13)); s.text(n+' lab',325+i*625,715,24)
    s.save('p_lab4.png')

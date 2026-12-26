from lab import *
import lab, sys, random
MOD='/home/claude/mutations-mod/src/main/resources/assets/mutations/textures/block/'
_t0=lab.tex
def tex2(n):
    if n not in lab._c:
        p=MOD+n+'.png'
        if n.startswith('m:'):
            i=cv2.imread(MOD+n[2:]+'.png',cv2.IMREAD_UNCHANGED); i=cv2.cvtColor(i,cv2.COLOR_BGR2BGRA) if i.shape[2]==3 else i; lab._c[n]=cv2.cvtColor(i[:i.shape[1]],cv2.COLOR_BGRA2RGBA)
        else: return _t0(n)
    return lab._c[n]
lab.tex=tex2
R=rngat
C_={}
def k(side,**kw):
    key=(side,str(kw))
    if key not in C_: C_[key]=B(side,**kw)
    return C_[key]
def st_(t,d): return k(t,shape=stairs(d),opaque=False) if True else 0
_sh={}
def st(t,d):
    if (t,d) not in _sh: _sh[(t,d)]=B(t,shape=stairs(d),opaque=False)
    return _sh[(t,d)]
def sl(t,top=False):
    if (t,'s',top) not in _sh: _sh[(t,'s',top)]=B(t,shape=[(0,8 if top else 0,0,16,8,16)],opaque=False)
    return _sh[(t,'s',top)]
def shp(t,s,key,**kw):
    if (t,key) not in _sh: _sh[(t,key)]=B(t,shape=s,opaque=False,**kw)
    return _sh[(t,key)]
def fence(t): return shp(t,[(6,0,6,4,16,4),(0,6,7,16,2,2),(0,12,7,16,2,2),(7,6,0,2,2,16),(7,12,0,2,2,16)],'fence')
def wal(t): return shp(t,[(4,0,4,8,16,8),(0,0,5,16,13,6)],'wall')
LAN=B('lantern',shape=[(5,0,5,6,8,6)],opaque=False,glow=0,light=14); 
def lamp(c='#ffd890'): return shp('white_concrete',[(4,0,4,8,9,8)],'lamp'+c,tintc=c,glow=1,light=14)
FIRE=B('white_concrete',shape=[(2,0,2,12,3,12)],opaque=False); 
def camp(): return shp('white_concrete',[(3,2,3,10,10,10),(5,10,5,6,6,6)],'camp',tintc='#ff9a30',glow=1,light=15)
def glowb(c,g=.8,l=12,a=None,**kw): return k('white_concrete',tintc=c,glow=g,light=l,alpha=a,opaque=(a is None),**kw)
def plant(t,tint_=None): return shp(t,[(0,0,8,16,16,.1),(8,0,0,.1,16,16)],'pl'+str(tint_),tintc=tint_)
WATER=B('white_concrete',tintc='#2f6fd0',alpha=150,opaque=False); LAVA=B('white_concrete',tintc='#ff7a20',glow=1,light=15)
CRY=B('white_concrete',tintc='#40e8c8',glow=.75,light=14)
try: CRY=B('m:mutagen_crystal_block',glow=.7,light=13); tex2('m:mutagen_crystal_block')
except Exception as e: print('no crystal tex',e)
try: MET=B('m:meteorite'); tex2('m:meteorite')
except Exception: MET=B('blackstone')
NUL=B('white_concrete',tintc='#48e070',glow=.8,light=11)
def spike(c,h=1): return shp('white_concrete',[(5,0,5,6,16,6),(3,0,3,4,8,4),(10,0,9,4,10,4)],'spk'+c,tintc=c,glow=.75,light=9)
def grass(v,x0,z0,x1,z1,depth=2,hf=None,top=None,cut=None):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if cut and not cut(x,z): continue
            h=hf(x,z) if hf else 0
            for y in range(-depth,h): v.set(x,y,z,DIRT)
            v.set(x,h,z,top(x,h,z) if top else GRASS)
def mix(*p):
    def f(x,y,z):
        r=R(x,y,z); a=0
        for b_,w in p:
            a+=w
            if r<a: return b_
        return p[-1][0]
    return f
def tree(v,x,y,z,h,kind='oak',s=2):
    T_={'oak':('oak_log','oak_leaves','#86b850'),'spruce':('spruce_log','spruce_leaves','#5f8a5f'),'jungle':('jungle_log','jungle_leaves','#5fae30'),'acacia':('acacia_log','acacia_leaves','#a8b04a'),'dark':('dark_oak_log','dark_oak_leaves','#5a8a3a'),'cherry':('cherry_log','cherry_leaves',None),'dead':('oak_log',None,None)}[kind]
    v.fill(x,y,z,x,y+h-1,z,k(T_[0],top=T_[0]+'_top'))
    if not T_[1]: 
        v.set(x+1,y+h-2,z,k(T_[0])); v.set(x,y+h-1,z+1,k(T_[0])); return
    L=k(T_[1],tintc=T_[2]); 
    if kind=='spruce':
        for dy in range(2,h+3):
            r=max(0,(h+2-dy)*.42+(.6 if dy%2 else -.2))
            for dx in range(-4,5):
                for dz in range(-4,5):
                    if dx*dx+dz*dz<=r*r+.3 and (dx or dz or dy>=h): v.set(x+dx,y+dy,z+dz,L)
        return
    for dx in range(-s-1,s+2):
        for dy in range(-1,s+1):
            for dz in range(-s-1,s+2):
                if dx*dx+dz*dz+dy*dy*1.6<(s+.6)**2 and R(x+dx,y+dy,z+dz)<.93 and (x+dx,y+h+dy-1,z+dz) not in v.v: v.set(x+dx,y+h+dy-1,z+dz,L)
def gable(v,x0,x1,y,z0,z1,roof,axis='x',end=None,ov=1):
    """gable roof; ridge runs along `axis`"""
    if axis=='x': a0,a1,b0,b1=z0,z1,x0,x1
    else: a0,a1,b0,b1=x0,x1,z0,z1
    w=a1-a0+2*ov; n=(w+2)//2
    for i in range(n):
        lo,hi=a0-ov+i,a1+ov-i
        if lo>hi: break
        for q in range(b0-ov,b1+ov+1):
            for a,d in ((lo,'b' if axis=='x' else 'r'),(hi,'f' if axis=='x' else 'l')):
                bl=st(roof,d) if lo!=hi else k(roof)
                p=(q,y+i,a) if axis=='x' else (a,y+i,q); v.set(*p,bl)
            if end and q in(b0,b1):
                for a in range(lo+1,hi):
                    p=(q,y+i,a) if axis=='x' else (a,y+i,q); v.set(*p,end)
def house(v,x,y,z,w,d,h,wall_,frame,roof,axis='x',floor=None,win='#ffdf90',door='x',end=None,found=None):
    X,Z=x+w-1,z+d-1; fr=frame if isinstance(frame,B) else k(frame,top=frame+'_top')
    v.fill(x,y,z,X,y,Z,found or floor or k('cobblestone'))
    for i in range(x,X+1):
        for j in range(z,Z+1):
            if i in(x,X) or j in(z,Z):
                co=(i in(x,X)) and (j in(z,Z)); al=i-x if j in(z,Z) else j-z; L=w if j in(z,Z) else d
                for yy in range(1,h+1): 
                    wn=not co and yy%4 in(2,) and al%3==2 and al<L-1
                    v.set(i,y+yy,j,fr if co else glowb(win,.75,10,shape=pane('x' if j in(z,Z) else 'z')) if False else (shp('white_concrete',pane('x' if j in(z,Z) else 'z'),'win'+win+('x' if j in(z,Z) else 'z'),tintc=win,glow=.8,light=9) if wn else (wall_(i,yy,j) if callable(wall_) else wall_)))
            else: v.fill(i,y+1,j,i,y+h,j,None)
    dx=x+w//2; 
    if door=='x': v.fill(dx,y+1,z,dx,y+2,z,shp('dark_oak_planks',pane('x'),'doorx')); v.set(dx,y+3,z-1,lamp()) if h>3 else None
    else: v.fill(X,y+1,z+d//2,X,y+2,z+d//2,shp('dark_oak_planks',pane('z'),'doorz'))
    if roof: gable(v,x,X,y+h+1,z,Z,roof,axis,end or (wall_ if isinstance(wall_,B) else k('oak_planks')))
def post(v,x,y,z,t='spruce_planks',h=3,c='#ffd890'): v.fill(x,y,z,x,y+h-1,z,shp(t,[(6,0,6,4,16,4)],'post')); v.set(x,y+h,z,lamp(c))
def scatter(v,x0,z0,x1,z1,n,items,seed=1,y=1,on=None):
    r=random.Random(seed)
    for _ in range(n):
        x,z=r.randint(x0,x1),r.randint(z0,z1)
        for yy in range(12,-6,-1):
            if (x,yy,z) in v.v:
                if (v.v[(x,yy,z)] is GRASS or (on and v.v[(x,yy,z)] in on)): v.set(x,yy+1,z,r.choice(items))
                break
PL=[plant('short_grass','#8fc060')]*5+[plant('fern','#8fc060'),plant('poppy'),plant('dandelion'),plant('cornflower')]
def cloth(c): return k(c+'_wool')
def tent(v,x,y,z,c,L=5):
    for i in range(3):
        for j in range(L): v.set(x+i,y+i,z+j,st(c,'r')); v.set(x+5-i,y+i,z+j,st(c,'l'))
def show(name,title,v,k_,center,cy,day=True,bg=None,H=1100,yaw=38,pitch=-32,sub=None,bloom=None,W=1900,cx=950):
    s=Scene(W,H,bg=bg or (('#8fb4d8','#c9dcea') if day else ('#20222c','#0d0e14'))); dark=day and name!='prison1'
    v.draw(s,cx,cy-14,k_,yaw=yaw,pitch=pitch,center=center,lit=not day); s.text(title,W/2,38,29,'#16202c' if dark else '#ffffff')
    if sub: s.text(sub,W/2,H-24,19,'#16202c' if dark else '#d8d8e4',bold=False)
    s.save(f'w_{name}.png',bloom=bloom if bloom is not None else (.4 if day else .7)); print(name,len(v.v),flush=True)
SCN={}
def scene(f): SCN[f.__name__]=f; return f
@scene
def haven():
    v=Vox(); RX,RZ=36,28; ST=mix((k('stone'),.5),(k('andesite'),.2),(k('mossy_cobblestone'),.15),(k('tuff'),.15)); FL=mix((k('moss_block'),.62),(k('coarse_dirt'),.15),(k('mossy_cobblestone'),.12),(k('rooted_dirt'),.11))
    n=lambda x,z:(x/RX)**2+(z/RZ)**2
    def terr(x,z):   # terraces climb toward the back (-x and +z sides)
        q=n(x,z)+(-x/RX*.5+z/RZ*.62)*.55; return 9 if q>1.18 else 6 if q>.98 else 3 if q>.76 else 0
    for x in range(-RX-3,RX+4):
        for z in range(-RZ-3,RZ+4):
            q=n(x,z)
            if q<=1.0:
                h=terr(x,z)
                for y in range(-3,h): v.set(x,y,z,ST(x,y,z))
                v.set(x,h,z,FL(x,h,z))
            elif q<=1.19:
                back=-x/RX*.62+z/RZ*.72; top=int(3+max(0,back)*27+R(x//2,3,z//2)*3) if back>-.1 else int(R(x,2,z)*2)
                for y in range(-3,top): v.set(x,y,z,CRY if R(x//2,y//2,z//2,5)<.035 and y>6 else k('glow_lichen') if False else ST(x,y,z))
    # Heart Tree: a giant glowing crystal tree in the middle
    wd=k('stripped_warped_stem',top='stripped_warped_stem_top') ; bk=k('mangrove_roots_side') if False else k('dark_oak_log',top='dark_oak_log_top')
    for y in range(1,24):
        r=3.4-y*.1+(2.4 if y<3 else 0)
        for x in range(-6,7):
            for z in range(-6,7):
                if x*x+z*z<=r*r: v.set(x,y,z,CRY if (x*7+z*5+y*3)%11==0 else bk)
    for a in range(9):
        t=a*.7; L=9+a%3*2; y0=15+a%4*2
        for i in range(L): x,z=round(math.cos(t)*i),round(math.sin(t)*i); y=y0+int(i*.55); v.set(x,y,z,bk); v.set(x,y+1,z,bk)
        cx,cz,cy=round(math.cos(t)*L),round(math.sin(t)*L),y0+int(L*.55)+1
        for x in range(-4,5):
            for y in range(-2,4):
                for z in range(-4,5):
                    if x*x+y*y*2.2+z*z<15 and R(cx+x,cy+y,cz+z)<.82: v.set(cx+x,cy+y,cz+z,(k('warped_wart_block',glow=.3) if R(x+a,y,z)<.62 else CRY))
        for i in range(2,6): 
            if (cx,cy-i,cz) not in v.v: v.set(cx,cy-i,cz,shp('white_concrete',[(7,0,7,2,16,2)],'vine',tintc='#60ffe0',glow=.8,light=6))
    # plaza ring and river
    for x in range(-14,15):
        for z in range(-14,15):
            r=math.hypot(x,z)
            if 6.4<r<13.2 and terr(x,z)==0: v.set(x,0,z,k('polished_andesite') if int(r)==9 else mix((k('stone_bricks'),.7),(k('mossy_stone_bricks'),.3))(x,0,z))
            if 5.6<r<=6.4: v.set(x,1,z,wal('mossy_stone_bricks')) if (x+z)%2 else None
    for i in range(-RX,RX):
        zz=round(-15+math.sin(i*.16)*3)
        for d in range(-2,3):
            if n(i,zz+d)<.98 and terr(i,zz+d)==0: v.set(i,0,zz+d,WATER); v.set(i,-1,zz+d,k('clay'))
    for x0 in (-2,14):
        for z in range(-20,-9): v.fill(x0,1,z,x0+2,1,z,sl('spruce_planks')); v.set(x0-1,1,z,fence('spruce_planks')); v.set(x0+3,1,z,fence('spruce_planks'))
    # waterfall from the back wall
    for y in range(1,21):
        for z in range(9,13): v.set(-31+(0 if y>9 else 1 if y>6 else 2),y,z,B_FALL)
    # houses on every level
    WL=[mix((k('white_terracotta'),.8),(k('calcite'),.2)),mix((k('stripped_spruce_log'),1)),mix((k('mossy_cobblestone'),.5),(k('cobblestone'),.5)),mix((k('stripped_dark_oak_log'),1)),mix((k('light_blue_terracotta'),1)),mix((k('mud_bricks'),1))]
    RF=['spruce_planks','dark_prismarine','warped_planks','mangrove_planks','dark_oak_planks','prismarine_bricks']
    H=[(-26,3,3,7,6,5,0,1),(-20,3,13,7,6,8,1,2),(-9,3,18,8,6,5,2,0),(3,3,17,7,6,8,3,4),(13,3,13,7,6,5,4,3),(-31,6,-6,6,7,5,5,2),(-27,0,-13,7,6,4,2,1),(-18,6,20,6,5,4,3,5),(5,6,23,7,4,4,0,2),(23,0,3,7,7,6,1,4),(24,0,-9,6,6,4,5,0),(15,0,-25,7,5,4,3,3)]
    for (x,y,z,w,d,h,a,b_) in H:
        y=max(y,terr(x+w//2,z)); 
        for i in range(x-1,x+w+1):
            for j in range(z-1,z+d+1):
                for yy in range(terr(i,j)+1,y+1): v.set(i,yy,j,k('spruce_planks') if yy==y else (k('spruce_log') if (i in(x-1,x+w) and j in(z-1,z+d)) else None))
                for yy in range(y+1,y+h+8):
                    if (i,yy,j) in v.v and v.v[(i,yy,j)] is not bk: v.set(i,yy,j,None)
        house(v,x,y,z,w,d,h,WL[a],'spruce_log',RF[b_],'x' if w>=d else 'z',win=('#ffdf90','#8affe8')[(x+z)%2],end=k('spruce_planks'))
        v.fill(x+w-2,y+h+1,z+d-2,x+w-2,y+h+4,z+d-2,k('bricks'))
    # stairs between terraces, rope bridge
    for i in range(6): v.set(-13-0,1+i//2,9+i,st('stone_bricks','b')) if i%2==0 else None
    for i in range(17): y=9-int(math.sin(i/16*math.pi)*1.6); v.fill(-14+i,y,16,-14+i,y,17,sl('spruce_planks')); 
    # market stalls
    for i,(x,z,c) in enumerate(((9,-9,'red'),(11,-3,'yellow'),(-11,-8,'lime'),(-13,-2,'purple'),(-12,5,'orange'),(9,7,'cyan'))):
        for dx in (0,3):
            for dz in(0,2): v.fill(x+dx,1,z+dz,x+dx,2,z+dz,fence('spruce_planks'))
        for dx in range(4):
            for dz in range(3): v.set(x+dx,3,z+dz,sl((c if dx%2 else 'white')+'_wool'))
        v.set(x+1,1,z,k('barrel_side',top='barrel_top_open')); v.set(x+2,1,z,k('melon_side',top='melon_top') if i%2 else k('pumpkin_side',top='pumpkin_top'))
    # forge with lava, training ring, glowcap farm, pens
    v.fill(28,1,-3,32,1,0,k('blackstone')); v.fill(29,1,-2,31,1,-1,LAVA); v.fill(28,2,0,32,4,0,k('polished_blackstone_bricks')); v.fill(30,5,0,30,9,0,k('bricks')); v.set(27,1,-4,shp('anvil',[(2,0,4,12,16,8)],'anv'))
    for x in range(-31,-20):
        for z in range(-6,4):
            pass
    for x in range(-6,7):
        for z in range(-27,-19):
            if n(x,z)<.98: v.set(x,0,z,k('sand')); 
            if (x in(-6,6) or z in(-27,-20)) and n(x,z)<.98: v.set(x,1,z,fence('dark_oak_planks'))
    for x,z in ((-3,-23),(3,-23)): v.fill(x,1,z,x,2,z,k('hay_block_side',top='hay_block_top')); 
    for i in range(14):
        x=15+i%4*2; z=-8+i//4*2
        if v.v.get((x,0,z)) is not WATER and terr(x,z)==0 and (x,1,z) not in v.v: v.set(x,0,z,k('mycelium_side',top='mycelium_top')); v.set(x,1,z,shp('mushroom_stem',[(6,0,6,4,8,4)],'ms')); v.set(x,2,z,shp('white_concrete',[(2,-8,2,12,6,12)],'cap'+str(i%3),tintc=('#ff7ad0','#7affd0','#ffd060')[i%3],glow=.8,light=9))
    for x,z in ((-9,-11),(9,-12),(12,2),(-6,11),(6,11),(-14,-14),(21,-3),(20,8),(-20,-4)): post(v,x,terr(x,z)+1,z,c=('#ffd890','#80ffe8')[(x+z)%2])
    for i in range(60):
        a=i*2.4; r=.3+.65*R(i,1,1); x,z=int(math.cos(a)*RX*r),int(math.sin(a)*RZ*r); h=terr(x,z)
        if (x,h+1,z) not in v.v and v.v.get((x,h,z)) and v.v[(x,h,z)] is k('moss_block'): v.set(x,h+1,z,(plant('fern','#8fd070'),plant('allium'),spike('#50f0d0'),plant('azure_bluet'))[i%4])
    show('haven','THE MUTANT HAVEN (cave opened up)',v,15,(0,8,0),672,day=False,H=1240,sub='A whole hidden town under a glowing Heart Tree: 12 homes and shops, market, forge, training ring, glowcap farm, river and waterfall')
B_FALL=B('white_concrete',tintc='#7fc4ff',alpha=185,glow=.3,light=5,opaque=False)
DB=mix((k('deepslate_bricks'),.55),(k('cracked_deepslate_bricks'),.22),(k('deepslate_tiles'),.13),(k('polished_deepslate'),.1))
def crenel(v,x0,x1,y,z0,z1,t):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if (x in(x0,x1) or z in(z0,z1)) and (x+z)%2==0: v.set(x,y,z,t)
@scene
def prison1():
    v=Vox(); grass(v,-28,-26,28,26,3,top=lambda x,y,z:mix((k('stone'),.25),(k('gravel'),.12),(GRASS,.63))(x,y,z)); PD_=k('polished_deepslate')
    v.fill(-21,0,-19,21,0,19,mix((k('gravel'),.35),(k('stone_bricks'),.3),(k('cobbled_deepslate'),.35)))
    for x in range(-22,23):
        for z in range(-20,21):
            e=max(abs(x)-22,abs(z)-20)
            if e==0 or (max(abs(x)-20,abs(z)-18)>=0 and e<0 and max(abs(x)-21,abs(z)-19)>=0):
                v.fill(x,0,z,x,8,z,DB); 
            if e==0: v.set(x,9,z,DB(x,9,z)) if (x+z)%3 else None; v.set(x,10,z,shp('iron_bars',pane('x' if abs(z)==20 else 'z'),'wire'+('x' if abs(z)==20 else 'z')))
    for cx in(-22,22):
        for cz in(-20,20):
            for x in range(-4,5):
                for z in range(-4,5):
                    r=math.hypot(x,z)
                    if r<=4.3:
                        v.fill(cx+x,0,cz+z,cx+x,14,cz+z,DB if r>3.2 else None) if r>3.2 else v.fill(cx+x,0,cz+z,cx+x,0,cz+z,PD_)
                        v.set(cx+x,15,cz+z,k('deepslate_tiles'))
                        if r>3.2: v.set(cx+x,16,cz+z,wal('deepslate_bricks'))
                        if 3.2<r and abs(x)+abs(z)<5: [v.set(cx+x,y,cz+z,glowb('#58f0cf',.8,8)) for y in(9,10)]
            for x in(-3,3):
                for z in(-3,3): v.fill(cx+x,16,cz+z,cx+x,18,cz+z,shp('iron_block',[(6,0,6,4,16,4)],'ip'))
            for i in range(4):
                for x in range(-4+i,5-i):
                    for z in range(-4+i,5-i): v.set(cx+x,19+i,cz+z,k('deepslate_tiles') if i<3 else glowb('#58f0cf',1,12))
            v.fill(cx-1,16,cz-1,cx+1,17,cz+1,glowb('#fff4c8',1,14))
    # keep
    v.fill(-11,0,-6,11,14,13,None); shell2(v,-11,-6,11,13,14,DB); v.fill(-11,15,-6,11,15,13,k('deepslate_tiles')); crenel(v,-11,11,16,-6,13,wal('deepslate_bricks'))
    shell2(v,-6,-1,6,9,24,DB,y0=15); v.fill(-6,25,-1,6,25,9,k('deepslate_tiles')); crenel(v,-6,6,26,-1,9,wal('deepslate_bricks'))
    for y in(4,5,9,10):
        for x in range(-9,10,3): v.set(x,y,-6,BARSX) if abs(x)>2 else None
        for z in range(-4,12,3): v.set(11,y,z,BARSZ)
    for y in range(18,23):
        for x in(-4,-3,0,3,4): v.set(x,y,-1,glowb('#58f0cf',.8,8))
        for z in(1,4,7): v.set(6,y,z,glowb('#58f0cf',.8,8))
    v.fill(-2,1,-7,2,5,-6,k('iron_block')); v.fill(-1,1,-7,1,4,-7,k('iron_trapdoor')); v.fill(-3,0,-9,3,0,-7,k('polished_blackstone')); v.fill(-3,6,-8,3,6,-7,k('polished_blackstone')); 
    for x in(-3,3): v.fill(x,1,-9,x,5,-9,k('chiseled_deepslate')); v.set(x,6,-9,glowb('#58f0cf',1,14))
    v.fill(-1,26,3,1,31,5,k('polished_deepslate')); v.set(0,32,4,glowb('#48e070',1,15)); v.fill(0,33,4,0,38,4,shp('iron_block',[(7,0,7,2,16,2)],'rod'))
    # banners
    for x in(-8,8): v.fill(x,8,-7,x,13,-7,shp('black_wool',[(1,0,14,14,16,1)],'ban')); v.set(x,11,-7,shp('white_concrete',[(4,2,13.6,8,8,1)],'bane',tintc='#58f0cf',glow=.9))
    # gatehouse
    for x in(-6,5): v.fill(x,0,-23,x+1,12,-19,DB); 
    v.fill(-6,10,-23,6,12,-19,DB); crenel(v,-6,6,13,-23,-19,wal('deepslate_bricks')); v.fill(-4,1,-21,4,9,-20,None); 
    for x in range(-4,5): v.fill(x,4+(abs(x)%2),-21,x,9,-21,shp('iron_bars',pane('x'),'port'))
    v.fill(-4,0,-26,4,0,-19,k('polished_blackstone'))
    # yard: landing pad, exercise cage, crates, gallows light
    for x in range(12,20):
        for z in range(-17,-9): v.set(x,0,z,k('yellow_concrete') if x in(12,19) or z in(-17,-10) or ((x in(14,17)) and -15<z<-11) or (z==-13 and 14<x<17) else k('gray_concrete'))
    for x in range(-20,-12):
        for z in range(-17,-8):
            if x in(-20,-13) or z in(-17,-9): v.fill(x,1,z,x,4,z,shp('iron_bars',pane('x' if z in(-17,-9) else 'z'),'cg'+('x' if z in(-17,-9) else 'z')))
            v.set(x,5,z,shp('iron_bars',[(0,0,0,16,1,16)],'cgt'))
    for x,z in((14,3),(15,3),(14,5),(-16,4),(-16,5),(-17,4)): v.fill(x,1,z,x,1+int(R(x,1,z)*2),z,k('barrel_side',top='barrel_top'))
    for x,z in((-15,-2),(16,-4),(-8,-14),(8,-14)): v.fill(x,1,z,x,5,z,shp('iron_block',[(6,0,6,4,16,4)],'ip')); v.set(x,6,z,glowb('#58f0cf',1,14))
    for i in range(9): x,z=((-26,-22),(26,-23),(-26,10),(27,8),(25,24),(-25,24),(-27,-6),(10,-25),(-12,24))[i]; tree(v,x,1,z,6,'dead') if i%2 else tree(v,x,1,z,7,'spruce')
    show('prison1','CONTAINMENT PRISON: THE FORTRESS',v,15.4,(0,10,0),600,H=1240,pitch=-44,bg=('#4a5468','#8a94a6'),sub='Four searchlight towers, a gatehouse, a central keep and an exercise cage in the yard')
def shell2(v,x0,z0,x1,z1,h,w,y0=1,cut=False):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x in(x0,x1) or z in(z0,z1): v.fill(x,y0,z,x,(2 if cut and (x==x1 or z==z0) else h),z,w)
            else: v.set(x,y0-1,z,k('polished_deepslate'))
@scene
def prison2():
    v=Vox(); PD_=k('polished_deepslate'); BB=k('polished_blackstone_bricks'); IN=glowb('#58f0cf',.95,14); R0=19
    # round panopticon: 3 rings of cells around a guard tower
    for x in range(-R0-2,R0+3):
        for z in range(-R0-2,R0+3):
            r=math.hypot(x,z)
            if r>R0+1.6: continue
            v.set(x,0,z,k('crying_obsidian') if 11.4<r<12.3 else PD_ if (x+z)%2 else k('deepslate_tiles'))
            back=(x<3 or z>-3) if True else 0; near=(x*.62-z*.78)>4
            if r>R0+.5: v.fill(x,1,z,x,(2 if near else 17),z,DB)
            for f in(0,1,2):
                y=1+f*5
                if near and f>0: continue
                if 13.2<=r<=14.1:
                    a=math.degrees(math.atan2(z,x))%360; seg_=a%22.5
                    if not near or f==0:
                        for yy in range(y,y+4):
                            if near and yy>2: continue
                            v.set(x,yy,z,DB(x,yy,z) if seg_<4 or seg_>18.5 else shp('iron_bars',pane('x' if abs(z)>abs(x) else 'z'),'b'+('x' if abs(z)>abs(x) else 'z')))
                if 14.1<r<=R0+.5:
                    a=math.degrees(math.atan2(z,x))%22.5
                    if a<2.6 or a>19.9: v.fill(x,y,z,x,(2 if near else y+4),z,DB)
                if f and r>11.6 and not near: v.set(x,y-1,z,k('deepslate_tiles') if r>13 else shp('copper_grate',[(0,13,0,16,3,16)],'gr'))
            if r<=3.6: v.fill(x,1,z,x,13,z,(BB if r>2.6 else k('blackstone')))
            if r<=5.2: v.set(x,14,z,k('deepslate_tiles')); v.set(x,19,z,k('deepslate_tiles'))
            if 4.2<r<=5.2: v.fill(x,15,z,x,17,z,glowb('#58f0cf',.6,9,150)); v.set(x,18,z,BB)
    for a in range(8):
        t=a*math.pi/4; x,z=round(math.cos(t)*8),round(math.sin(t)*8); v.set(x,0,z,IN); v.fill(round(math.cos(t)*3.6),6,round(math.sin(t)*3.6),round(math.cos(t)*3.6),7,round(math.sin(t)*3.6),IN)
    v.set(0,20,0,glowb('#48e070',1,15)); 
    for t in(math.pi*.75,): 
        for i in range(5,13): x,z=round(math.cos(t)*i),round(math.sin(t)*i); v.set(x,14-(i-5)//2*0,z,shp('copper_grate',[(0,13,0,16,3,16)],'gr'))
    for i in range(16):
        t=(i+.5)*math.pi/8; x,z=round(math.cos(t)*17),round(math.sin(t)*17); near=(x*.62-z*.78)>4
        for f in range(1 if near else 3): v.set(x,1+f*5,z,(shp('red_wool',[(0,0,0,16,6,16)],'bed'),COB,k('bone_block_side'),glowb(('#ff8a30','#6fdcff','#c45aff')[i%3],.9,10))[(i+f)%4])
    # warden office, right
    ox=27
    shell2(v,ox,-9,ox+18,9,9,lambda x,y,z:(k('gilded_blackstone') if y==4 and (x+z)%3==0 else BB),cut=True); 
    for x in range(ox+1,ox+18):
        for z in range(-8,9): v.set(x,0,z,k('red_wool') if abs(z)<2 else (k('polished_blackstone') if (x+z)%2 else BB))
    for x in range(20,ox+1): 
        for z in(-1,0,1): v.set(x,0,z,PD_); v.fill(x,1,z,x,4,z,None)
        for z in(-2,2): v.fill(x,0,z,x,3 if z>0 else 1,z,DB)
    v.fill(ox+13,1,-3,ox+13,1,3,k('dark_oak_planks')); v.fill(ox+15,1,-1,ox+15,3,1,k('polished_blackstone')); v.fill(ox+17,2,4,ox+17,7,7,None)
    for z in range(-7,8): 
        if abs(z)<6: v.fill(ox+5,1,8,ox+5,1,8,k('bookshelf',top='oak_planks'))
    for x in range(ox+2,ox+16,2): v.fill(x,2,8,x,6,8,glowb(('#58f0cf','#ffb050','#58f0cf')[x%3],.9,10))
    for x,z in((ox+3,-6),(ox+8,-6),(ox+3,6),(ox+8,6)): v.fill(x,1,z,x,8,z,k('polished_blackstone')); v.set(x,5,z,IN)
    # deep cell, left-front lower tier
    cx,cz=-30,-6
    for x in range(-12,13):
        for z in range(-12,13):
            r=math.hypot(x,z); X_,Z_=cx+x,cz+z
            if r>12.4: continue
            near=(x*.62-z*.78)>2
            v.set(X_,0,Z_,k('crying_obsidian',glow=.3,light=4) if r<4 or 7.5<r<8.4 else k('obsidian'))
            if r>11.3: v.fill(X_,1,Z_,X_,2 if near else 12,Z_,lambda a,b_,c:k('crying_obsidian') if b_%4==0 else DB(a,b_,c))
    for a in range(6):
        t=a*math.pi/3+.3; x,z=cx+round(math.cos(t)*8),cz+round(math.sin(t)*8); v.fill(x,1,z,x,9,z,k('polished_blackstone')); v.fill(x,4,z,x,6,z,glowb('#ff4a4a',.95,12)); 
        for i in range(1,8): v.set(cx+round(math.cos(t)*i),9-int((8-i)*.75),cz+round(math.sin(t)*i),shp('iron_block',[(5,5,5,6,6,6)],'lnk'))
    v.fill(cx-1,1,cz-1,cx+1,1,cz+1,k('iron_block')); v.fill(cx,2,cz,cx,4,cz,glowb('#ff5a5a',1,15,190))
    for i in range(16):
        t=i*math.pi/8
        for f in(0,1,2):
            x,z=round(math.cos(t)*13.6),round(math.sin(t)*13.6)
            if (x*.62-z*.78)<=4 or f==0: v.set(x,4+f*5 if (x*.62-z*.78)<=4 else 3,z,glowb('#ffd9a0',1,15))
    for x,z in((ox+3,-3),(ox+3,3),(ox+11,-6),(ox+11,6),(ox+16,-6)): v.set(x,1,z,shp('white_concrete',[(4,0,4,8,14,8)],'ol',tintc='#ffc070',glow=1,light=15))
    for i in range(8): v.fill(-20+0-i//4,0,-6,-18,0,-4,PD_)
    v.fill(-20,1,-7,-19,5,-3,k('iron_block')); v.fill(-20,1,-6,-19,4,-4,glowb('#48e070',.7,9,150))
    show('prison2','CONTAINMENT PRISON: UNDERGROUND (opened up)',v,15.2,(3,5,0),590,day=False,H=1060,yaw=38,pitch=-38,sub='The Warden-Director\'s office (left), three rings of cells around a guard tower (middle), Subject Zero\'s cell (right)')
@scene
def crater():
    v=Vox(); rd=22; SC=mix((k('stone'),.25),(k('tuff'),.25),(k('blackstone'),.15),(k('gravel'),.2),(k('cobblestone'),.15)); BN=mix((k('blackstone'),.35),(k('basalt_side'),.2),(k('magma',glow=.8,light=10),.12),(k('tuff'),.33))
    def h(x,z):
        r=math.hypot(x,z)+math.sin(math.atan2(z,x)*5)*1.2
        if r<rd: return round(-10*(1-(r/rd)**2)+3*(r/rd)**6)
        return round(max(0,3-(r-rd)*.6)) if r<rd+6 else 0
    for x in range(-34,35):
        for z in range(-32,33):
            r=math.hypot(x,z); y=h(x,z)
            for yy in range(-13,y): v.set(x,yy,z,(DIRT if yy>-5 and r>rd else k('stone')) if yy>-11 else k('deepslate'))
            ray=(math.degrees(math.atan2(z,x))%45)<5
            v.set(x,y,z,BN(x,y,z) if r<9 else SC(x,y,z) if r<rd+3 or (ray and r<33) else (k('coarse_dirt') if R(x,0,z)<.45 and r<30 else GRASS))
    # glowing cracks
    for a in range(9):
        t=a*.7; x=z=0.
        for i in range(24):
            x+=math.cos(t)*1.0; z+=math.sin(t)*1.0; t+=(R(a,i,1)-.5)*.7; X_,Z_=round(x),round(z)
            if math.hypot(x,z)>5: v.set(X_,h(X_,Z_),Z_,glowb('#48e070',.9,9))
    # huge split meteorite
    for x in range(-9,10):
        for y in range(-8,11):
            for z in range(-9,10):
                d=math.sqrt(x*x*.9+(y*1.15)**2+z*z)+R(x,y,z)*.9+math.sin(x*.8+z*.5)*.5
                gap=abs(x*.8+z*.3-y*.15)<1.1
                if d<7.6:
                    if gap and y>-5: v.set(x,y-6,z,NUL if d<6 else None)
                    else: v.set(x,y-6,z,NUL if d<3 else (MET if R(x,y,z,4)<.88 else NUL))
    for i in range(26):
        a=i*2.39; r=6+i%5*3.2; x,z=round(math.cos(a)*r),round(math.sin(a)*r); y=h(x,z)
        if (x,y+1,z) in v.v: continue
        big=i%4==0; c=NUL if r<12 else CRY
        if big:
            for q in range(5): v.set(x+q//3,y+1+q,z,c)
            v.fill(x+1,y+1,z,x+1,y+3,z,c); v.fill(x,y+1,z+1,x,y+2,z+1,c); v.set(x-1,y+1,z,c)
        else: v.set(x,y+1,z,spike('#48e070' if r<12 else '#50f0d0'))
    # drilling rig over the rock
    IRB=shp('iron_block',[(5,0,5,6,16,6)],'ib')
    for sx in(-11,11):
        for sz in(-11,11):
            for y in range(h(sx,sz)+1,12): f=(y+6)/18; X_,Z_=round(sx*(1-f*.72)),round(sz*(1-f*.72)); X2=X_+(1 if sx<0 else -1); v.fill(min(X_,X2),y,Z_,max(X_,X2),y,Z_,k('yellow_concrete') if y%4<2 else k('black_concrete'))
    v.fill(-4,12,-4,4,12,4,shp('copper_grate',[(0,8,0,16,8,16)],'g8')); v.fill(-2,13,-2,2,15,2,k('iron_block')); v.fill(0,2,0,0,14,0,k('iron_block')); v.set(0,1,0,k('diamond_block')); v.set(3,13,3,glowb('#ff4a3a',1,12)); v.set(-3,13,3,glowb('#ff4a3a',1,12))
    # research camp on the rim
    for (x,z,c) in((-31,-12,'orange_wool'),(-31,-4,'white_wool'),(23,-29,'orange_wool')): tent(v,x,h(x,z)+1,z,c,6)
    v.fill(-31,1,8,-25,4,13,k('white_concrete')); v.fill(-31,3,8,-25,3,8,glowb('#80d0ff',.8,8)); v.fill(-25,2,10,-25,3,11,glowb('#80d0ff',.8,8)); v.fill(-29,5,10,-29,10,10,IRB); v.fill(-31,9,10,-27,9,10,shp('iron_block',[(0,6,6,16,4,4)],'hb'))
    v.fill(26,1,14,31,1,20,sl('gray_concrete')); v.fill(27,2,15,30,4,18,k('yellow_concrete')); v.fill(27,3,14,30,4,14,glowb('#80d0ff',.7,8)); 
    for x in(26,31):
        for z in(15,19): v.fill(x,1,z,x,2,z,k('black_concrete'))
    for i in range(16): a=i*math.pi/8+.2; x,z=round(math.cos(a)*28),round(math.sin(a)*28); y=h(x,z)+1; (v.fill(x,y,z,x,y+1,z,shp('oak_planks',[(6,0,6,4,16,4)],'post')),v.set(x,y+2,z,glowb('#ff6040',.9,8) if i%4==0 else sl('yellow_concrete'))) if (x,y,z) not in v.v else None
    for x,z in((-20,-28),(8,29),(31,2),(-10,30),(14,-29)): tree(v,x,h(x,z)+1,z,6,'dead' if x%2 else 'oak')
    for i in range(7): v.set(-18+i,h(-18+i,26)+1,26,k('oak_log'))
    scatter(v,-34,-32,34,32,70,PL+[plant('dead_bush')]*4,3)
    show('crater','METEOR CRATER, REBUILT',v,14.6,(0,-2,0),590,H=1120,sub='A split meteorite with a Nullite heart, glowing cracks, giant crystals, and an abandoned drilling camp')
@scene
def transport():
    v=Vox(); hf=lambda x,z: 0
    def g(x,z): 
        d=abs(z-0-math.sin(x*.12)*1.2); return -2 if (x<4 and d<3.4) else -1 if (x<6 and d<5) else (1 if x<6 and d<6.6 else 0)
    grass(v,-24,-15,22,16,3,hf=g,top=lambda x,y,z:k('coarse_dirt') if y!=0 else GRASS); W_=k('light_gray_concrete');D_=k('gray_concrete'); St=k('orange_concrete')
    for x in range(-6,19):
        r=3.5-(max(0,x-13)*.55)-(max(0,-x-2)*.3)
        for y in range(-5,6):
            for z in range(-5,6):
                d=math.hypot(y,z)
                if d<=r and d>r-1.15:
                    if R(x,y,z)<.1+(.34 if x<0 else 0): continue
                    if x in(4,5) : continue
                    v.set(x,y+1+int((x+6)*.08),z,St if y==0 else D_ if y<-1 else W_)
    v.fill(16,3,-1,18,3,1,glowb('#80d0ff',.5,6)); v.fill(15,4,-1,17,4,1,glowb('#80d0ff',.5,6))
    for s in(1,-1):
        for i in range(12): 
            if s>0 and 5<i<8: continue
            y=(2 if s<0 else 1); v.fill(4-i//2,y,s*(3+i),8-i//2,y,s*(3+i),W_ if i%5 else St)
        v.fill(4,1,s*8,8,2,s*9,D_); v.set(8,1,s*8,glowb('#ff7a30',.9,10) if s>0 else D_)
    for i in range(6): v.fill(-9-i//2,2+i,0,-6-i//2,2+i,0,St if i>3 else W_); 
    v.fill(-11,2,-4,-9,2,4,W_)
    t=TH['radiation']
    for x,z,b_ in((-1,-1,0),(2,7,1),(-4,-8,0),(-14,3,1),(-17,-4,0),(12,-9,1)): cham(v,t,x,max(g(x,z),-1)+1,z,b_)
    for x,z in((-3,-7),(-5,-9),(-15,4),(3,8)): v.set(x,g(x,z)+1,z,sl('lime_concrete')) if (x,g(x,z)+1,z) not in v.v else None
    for i in range(16): x,z=int(R(i,3,1)*36)-20,int(R(i,4,1)*26)-13; y=g(x,z)+1; v.set(x,y,z,(k('barrel_side',top='barrel_top'),D_,sl('light_gray_concrete'),k('orange_concrete'),CHEST)[i%5]) if (x,y,z) not in v.v else None
    for x,z in((-7,2),(9,3),(-12,-1)): v.set(x,g(x,z)+1,z,camp())
    for y in range(8):
        for j in range(3): a=y*.7+j*2; v.set(round(9+math.cos(a)*y*.2),6+y*1,round(1+math.sin(a)*y*.2),B('gray_concrete',alpha=max(40,150-y*16),opaque=False))
    for x,z,h in((-21,-12,6),(-20,12,7),(18,13,6),(-8,14,6)): tree(v,x,1,z,h,'spruce' if x%2 else 'oak')
    v.fill(-18,1,8,-10,1,8,k('spruce_log')); scatter(v,-24,-15,22,16,90,PL,4)
    show('transport','CRASHED TRANSPORT',v,23,(-1,2,0),540,H=1040,sub='A downed cargo plane, broken specimen tanks, loot crates, and a flight log that maps the way to a Gene Lab')
@scene
def outpost():
    v=Vox(); grass(v,-25,-23,25,23,2); SW=k('stripped_spruce_log',top='stripped_spruce_log_top'); LG2=k('spruce_log',top='spruce_log_top'); GR=glowb('#48e070',.95,13)
    v.fill(-19,0,-17,19,0,17,mix((k('coarse_dirt'),.5),(k('dirt_path_top'),.3),(k('gravel'),.2)))
    for x in range(-20,21):
        for z in range(-18,19):
            if (abs(x)==20 or abs(z)==18) and not(abs(x)<4 and z==-18):
                t=5+((x+z)%2); v.fill(x,1,z,x,t,z,LG2); v.set(x,t+1,z,shp('spruce_log',[(4,0,4,8,8,8)],'tip'))
    for cx,cz in((-20,-18),(20,-18),(-20,18),(20,18)):
        for dx in(-2,2):
            for dz in(-2,2): v.fill(cx+dx,1,cz+dz,cx+dx,13,cz+dz,LG2)
        v.fill(cx-3,9,cz-3,cx+3,9,cz+3,k('spruce_planks')); crenel2=[(x,z) for x in range(-3,4) for z in range(-3,4) if 3 in(abs(x),abs(z))]
        for x,z in crenel2: v.set(cx+x,10,cz+z,k('spruce_planks') if (x+z)%2 else fence('spruce_planks'))
        gable(v,cx-2,cx+2,14,cz-2,cz+2,'dark_oak_planks','x',k('spruce_planks')); v.fill(cx,10,cz,cx,11,cz,k('iron_block')); v.set(cx,12,cz-1 if cz<0 else cz,glowb('#e8ffd8',1,14))
        for y in range(2,9,3): v.fill(cx-1,y,cz-2,cx+1,y,cz-2,shp('spruce_planks',[(0,6,6,16,4,4)],'bm'))
    for x in(-5,4): v.fill(x,1,-19,x+1,9,-17,LG2)
    v.fill(-5,8,-19,5,9,-17,k('spruce_planks')); v.fill(-5,10,-18,5,10,-18,fence('spruce_planks')); 
    for x in(-3,3): v.fill(x,5,-20,x,8,-20,shp('red_wool',[(1,0,14,14,16,1)],'rb')); v.set(x,6,-20,shp('white_concrete',[(4,2,13.5,8,8,1)],'rbe',tintc='#48e070',glow=.8))
    # command hall, barracks, armory
    house(v,-6,0,5,13,10,6,mix((SW,.6),(k('spruce_planks'),.4)),'dark_oak_log','dark_oak_planks','x',win='#c8ffc0',end=k('spruce_planks')); v.fill(-7,1,4,-7,4,4,None)
    v.fill(0,15,10,0,19,10,shp('spruce_planks',[(6,0,6,4,16,4)],'post')); v.fill(1,17,10,4,19,10,shp('red_wool',[(0,0,7,16,16,1)],'flag'))
    for z in(-11,-3,): house(v,-17,0,z,8,6,3,k('spruce_planks'),'spruce_log','dark_oak_planks','x',win='#ffdf90')
    house(v,11,0,2,7,8,4,k('stone_bricks'),k('polished_andesite'),'deepslate_tiles','z',win='#c8ffc0',end=k('stone_bricks'))
    # Nullite pylons, mutant cages, training dummies, fire
    for x,z in((-9,-14),(9,-14),(9,14),(-14,12)): v.fill(x-1,1,z-1,x+1,1,z+1,k('polished_andesite')); v.fill(x,2,z,x,3,z,k('iron_block')); v.fill(x,4,z,x,6,z,GR); v.set(x,7,z,shp('white_concrete',[(4,0,4,8,10,8)],'gt',tintc='#48e070',glow=1,light=14))
    for i,x in enumerate((8,12,16)):
        for dx in range(3):
            for dz in range(3):
                if dx in(0,2) or dz in(0,2): v.fill(x+dx-1,2,-9+dz,x+dx-1,3,-9+dz,shp('iron_bars',pane('x' if dz in(0,2) else 'z'),'cgb'+str(dz in(0,2))))
                v.set(x+dx-1,1,-9+dz,sl('iron_block',True)); v.set(x+dx-1,4,-9+dz,sl('iron_block'))
        v.set(x,2,-8,glowb(('#c45aff','#ff8a30','#6fdcff')[i],.9,10))
    v.set(0,1,-6,camp()); [v.set(x,1,z,k('spruce_log')) for x,z in((-2,-6),(2,-6),(0,-4),(0,-8))]
    for z in(-4,-1): v.fill(6,1,z,6,2,z,k('hay_block_side',top='hay_block_top')); v.set(6,2,z,k('target_side',top='target_top'))
    for x,z in((-3,3),(4,3),(-12,3),(16,-3),(-6,-11),(5,-13)): v.fill(x,1,z,x,1+int(R(x,2,z)*2),z,k('barrel_side',top='barrel_top'))
    for x,z,h in((-24,-5,8),(24,4,8),(-24,21,7),(23,21,7),(24,-21,7),(-8,22,8),(7,22,7),(-23,-21,7)): tree(v,x,1,z,h,'spruce')
    scatter(v,-25,-23,25,23,80,PL,5)
    show('outpost','HUNTER OUTPOST',v,17.6,(0,5,0),590,H=1090,sub='Nullite pylons shut off your powers inside the walls. Break them, free the caged mutants, and beat the Hunter Captain')
@scene
def town():
    v=Vox(); grass(v,-31,-27,31,27,2); PTH=mix((k('dirt_path_top'),.7),(k('gravel'),.15),(k('coarse_dirt'),.15)); BI=B('white_concrete',tintc='#a8ff4a',glow=.6,light=9)
    for i in range(-31,32): v.fill(i,0,-2,i,0,1,PTH); 
    for i in range(-27,28): v.fill(-2,0,i,1,0,i,PTH)
    ruin=lambda a,b_=k('cobweb'):None
    WL=mix((k('white_terracotta'),.62),(k('oak_planks'),.22),(k('cracked_stone_bricks'),.16))
    H=[(-25,-19,9,8,4),(-13,-20,8,8,7),(7,-20,10,8,5),(20,-18,8,8,4),(-26,6,9,8,6),(-13,7,8,9,4),(6,7,9,8,8),(19,7,8,9,4),(-14,20,9,6,3),(9,20,8,6,3)]
    for i,(x,z,w,d,h) in enumerate(H):
        house(v,x,0,z,w,d,h,WL,'oak_log',('spruce_planks','dark_oak_planks','bricks')[i%3],'x',win=('#a8ff6a','#ffd080','#303030')[i%3],end=k('oak_planks'))
        # damage: bite holes out of the roof and walls, boarded and overgrown
        cx,cy,cz=x+(w-2 if i%2 else 2),h+3,z+(2 if i%3 else d-2)
        for a in range(-4,5):
            for b_ in range(-4,5):
                for c in range(-4,5):
                    if a*a+b_*b_+c*c<8+R(a,b_,c)*8: v.set(cx+a,max(1,cy+b_),cz+c,None)
        for q in range(26):
            X_,Y_,Z_=x+int(R(q,i,1)*w),1+int(R(q,i,2)*h),z-1; 
            if (X_,Y_,Z_+1) in v.v and R(q,i,3)<.6: v.set(X_,Y_,Z_,shp('vine',[(0,0,15.5,16,16,.2)],'vn',tintc='#6aa040'))
    # square: dry fountain with a mutagen spill, notice board
    for x in range(-6,7):
        for z in range(-6,7):
            r=math.hypot(x,z)
            if r<6.5: v.set(x,0,z,mix((k('stone_bricks'),.6),(k('mossy_stone_bricks'),.4))(x,0,z))
            if 2.6<r<3.6: v.set(x,1,z,k('stone_bricks'))
            if r<=2.6: v.set(x,1,z,BI)
    v.fill(0,1,0,0,4,0,k('chiseled_stone_bricks')); v.set(0,5,0,BI)
    for i in range(80):
        a=i*2.39; r=3.5+i*.13; x,z=round(math.cos(a)*r),round(math.sin(a)*r)
        if v.v.get((x,0,z)) and R(i,5,5)<.5 and (x,1,z) not in v.v: v.set(x,0,z,BI)
    # hazard tents, fence, checkpoint, bell tower chapel
    for x,z in((-6,-14),(12,-9),(-20,-7)): tent(v,x,1,z,'white_wool',5) if x!=-20 else None
    for x in range(-29,30):
        for z in range(-25,26):
            if (abs(x)==29 or abs(z)==25) and not(abs(x)<4 and z==-25) and R(x,9,z)<.93:
                v.fill(x,1,z,x,3,z,shp('iron_bars',pane('x' if abs(z)==25 else 'z'),'qf'+str(abs(z)==25))); 
                if (x+z)%7==0: v.fill(x,1,z,x,4,z,k('yellow_concrete') if (x//7)%2 else k('black_concrete')); v.set(x,5,z,glowb('#ff5a3a',.9,8)) if (x+z)%14==0 else None
    v.fill(-6,1,-26,-5,4,-24,k('light_gray_concrete')); v.fill(4,1,-26,5,4,-24,k('light_gray_concrete')); v.fill(-6,5,-26,5,5,-24,k('yellow_concrete')); 
    for x in range(-3,3): v.set(x,1,-22,k('yellow_concrete') if x%2 else k('black_concrete'))
    v.fill(-3,0,12,3,0,18,k('stone_bricks')) if False else None
    for x,z in((-8,3),(8,-4),(-17,3),(16,3),(3,-13),(-4,17)): post(v,x,1,z,'oak_planks',3,'#ffcf80' if x%2 else '#606060')
    for x,z in((10,-1),(-11,0),(-22,0)): v.fill(x,1,z,x+3,1,z+1,k('oak_planks')); v.set(x,1,z+2,k('dark_oak_log')); v.set(x+3,1,z+2,k('dark_oak_log')); v.set(x+1,2,z,k('hay_block_side',top='hay_block_top'))
    for x in range(8,16):
        for z in range(16,20): v.set(x,0,z,k('farmland_moist') if x%3 else WATER); v.set(x,1,z,plant('wheat_stage7' if R(x,1,z)<.6 else 'dead_bush')) if x%3 else None
    for x,z in((-9,-10),(4,4),(14,-6),(-19,13),(-5,24),(24,2),(-27,-23)): tree(v,x,1,z,5,'dead' if x%2 else 'oak')
    scatter(v,-31,-27,31,27,120,PL+[plant('dead_bush')]*3,6)
    show('town','QUARANTINED TOWN',v,14.6,(0,3,0),570,H=1050,bg=('#7a8a6a','#c4cba8'),sub='A sealed-off village soaked in mutagen. Clear out the Failed Experiments and lead the survivors to the Haven')
@scene
def market():
    v=Vox(); X0,X1,Z0,Z1=-23,23,-16,16; WL=mix((k('deepslate_bricks'),.4),(k('mud_bricks'),.4),(k('packed_mud'),.2)); FLR=mix((k('spruce_planks'),.5),(k('dark_oak_planks'),.5))
    for x in range(X0,X1+1):
        for z in range(Z0,Z1+1):
            v.set(x,0,z,k('red_wool') if abs(z)<2 and x>-20 else k('purple_wool') if abs(x)<2 else FLR(x//2,0,z))
            v.set(x,-1,z,k('deepslate'))
            if x==X0 or z==Z1: v.fill(x,1,z,x,11,z,WL)
            elif x==X1 or z==Z0: v.fill(x,1,z,x,1,z,WL)
    for x in(-15,-5,5,15):
        for z in(-9,9): v.fill(x,1,z,x,9,z,k('stripped_dark_oak_log')); v.set(x,10,z,k('dark_oak_planks')); 
        for z in range(-9,10): v.set(x,10,z,k('dark_oak_planks')) if x in(-15,-5) or z>0 else None
    for i in range(24):
        x=-20+int(R(i,1,7)*40); z=-12+int(R(i,2,7)*25); y=7+i%3
        if (x,y,z) not in v.v: v.set(x,y,z,shp('white_concrete',[(4,2,4,8,11,8)],'pl'+str(i%5),tintc=('#ff5a6a','#ffb040','#60e0ff','#d070ff','#70ff90')[i%5],glow=1,light=11)); v.set(x,y+1,z,shp('iron_block',[(7.5,-3,7.5,1,19,1)],'str'))
    cs=['red','purple','lime','orange','cyan','magenta','yellow','blue']
    for i,(x,z) in enumerate(((-20,-13),(-11,-13),(-2+1,-13),(9,-13),(17,-13),(-20,10),(-11,10),(9,10),(17,10),(-20,3),(17,3))):
        c=cs[i%8]; 
        for dx in(0,4):
            v.fill(x+dx,1,z,x+dx,3,z,shp('spruce_planks',[(6,0,6,4,16,4)],'post')); v.fill(x+dx,1,z+3,x+dx,3,z+3,shp('spruce_planks',[(6,0,6,4,16,4)],'post'))
        for dx in range(5):
            for dz in range(4): v.set(x+dx,4,z+dz,sl((c if dx%2==0 else 'black')+'_wool'))
            v.set(x+dx,1,z,k('dark_oak_planks') if dx in(1,2,3) else None)
        v.set(x+1,2,z,spike(('#ff5a6a','#50f0d0','#ffd060','#c070ff')[i%4])); v.set(x+3,2,z,(shp('white_concrete',[(3,0,3,10,9,10)],'jar'+str(i%3),tintc=('#7cff4a','#ff8a30','#6fdcff')[i%3],glow=.8,light=9),k('gold_block'),CHEST)[i%3]); v.set(x+2,1,z+3,k('barrel_side',top='barrel_top'))
    # bar, cage lift under the fake well, fighting pit, vault door
    v.fill(-6,1,12,6,1,12,k('polished_blackstone')); [v.fill(x,2+y,15,x,2+y,15,shp('white_concrete',[(2,2,4,4,10,4),(9,2,4,4,8,4)],'bt'+str((x+y)%4),tintc=('#ff7a5a','#7affb0','#ffe070','#a0a0ff')[(x+y)%4],glow=.6,light=5)) for x in range(-6,7) for y in range(3)]; [v.set(x,1,10,shp('spruce_planks',[(4,0,4,8,9,8)],'stool')) for x in range(-5,6,2)]
    for x in range(-5,6):
        for z in range(-7,4):
            r=math.hypot(x,z+2)
            if r<4.6: v.set(x,0,z,k('sand')); v.set(x,-1,z,k('sand'))
            if 4.6<=r<5.5: v.set(x,1,z,shp('iron_bars',[(0,0,7,16,16,2),(7,0,0,2,16,16)],'pit'))
    v.set(-1,1,-2,glowb('#ff4060',.9,10)); v.set(2,1,-3,glowb('#60c0ff',.9,10))
    v.fill(-23,1,-3,-22,6,3,k('iron_block')); v.fill(-22,2,-2,-22,5,2,k('gold_block')); v.set(-21,3,0,shp('iron_block',[(0,2,2,6,12,12)],'whl'))
    lx,lz=20,-5
    for y in range(1,17): 
        for dx in(0,3):
            for dz in(0,3): v.set(lx-1+dx,y,lz-1+dz,shp('iron_block',[(6,0,6,4,16,4)],'ip'))
    v.fill(lx-1,5,lz-1,lx+2,5,lz+2,k('dark_oak_planks')); v.fill(lx,6,lz,lx+1,16,lz+1,shp('iron_block',[(7,0,7,2,16,2)],'rod'))
    # the surface patch with the well above it
    for x in range(12,24):
        for z in range(-13,4):
            if math.hypot(x-19,z+4)<7: 
                if not(lx-1<x<lx+2 and lz-1<z<lz+2): v.fill(x,16,z,x,17,z,DIRT); v.set(x,18,z,GRASS)
    for dx in range(-1,3):
        for dz in range(-1,3):
            if dx in(-1,2) or dz in(-1,2): v.set(lx+dx,19,lz+dz,k('cobblestone'))
            if dx in(-1,2) and dz in(-1,2): v.fill(lx+dx,20,lz+dz,lx+dx,21,lz+dz,fence('oak_planks'))
            v.set(lx+dx,22,lz+dz,sl('oak_planks'))
    tree(v,16,19,-1,5); scatter(v,12,-13,23,4,14,PL,8)
    show('market','THE BLACK MARKET (opened up)',v,20.5,(0,6,0),600,day=False,H=1080,sub='An ordinary-looking well hides a lift down to stalls, a bar, a fighting pit and a vault of rare gear')
@scene
def arena():
    v=Vox(); A,Bz=27,23; SB=mix((k('sandstone'),.3),(k('smooth_sandstone' if False else 'sandstone'),.2),(k('cut_sandstone'),.3),(k('stone_bricks'),.2)); RD=glowb('#ff4060',.95,12)
    grass(v,-33,-29,33,29,2,cut=lambda x,z:(x/33)**2+(z/29)**2<1.12)
    for x in range(-A-1,A+2):
        for z in range(-Bz-1,Bz+2):
            q=math.sqrt((x/A)**2+(z/Bz)**2); near=(x*.62/A-z*.78/Bz)>.35
            if q>1.02: continue
            if q<.5: v.set(x,-1,z,k('sandstone')); v.set(x,0,z,mix((k('sand'),.72),(k('red_sand'),.18),(k('coarse_dirt'),.1))(x,0,z)); continue
            if q<.555: v.fill(x,0,z,x,4,z,SB); v.set(x,5,z,shp('iron_bars',[(0,0,7,16,16,2),(7,0,0,2,16,16)],'arb')); continue
            t=(q-.555)/.36; 
            if q<.915:
                hh=4+int(t*9); hh=min(hh,13); v.fill(x,0,z,x,hh-1,z,SB); v.set(x,hh,z,st('sandstone','f') if False else (k('red_wool') if (int(t*9)%3==0 and R(x,1,z)<.35) else k('cut_sandstone' if int(t*9)%2 else 'smooth_stone')))
            else:
                T=(17 if near else 21)-(int(R(x//5,1,z//5)*7) if R(x//6,7,z//6)<.45 else 0)
                a=math.degrees(math.atan2(z/Bz,x/A)); arch=(a%12)
                for y in range(0,T): 
                    op_=q>.96 and 3<arch<9 and (y%6 in(1,2,3))
                    if not op_: v.set(x,y,z,SB(x,y,z) if y%6!=5 else k('smooth_stone'))
                if q>.95 and arch<1.6 : v.set(x,T,z,wal('stone_bricks'))
    # gates, glowing sigil, braziers, champion's throne, hanging cages, banners
    for i in range(48): a=i*math.pi/24; v.set(round(math.cos(a)*8),0,round(math.sin(a)*7),RD)
    for i in range(5): 
        a0=i*4*math.pi/5-math.pi/2;a1=(i+1)*4*math.pi/5-math.pi/2
        for t in range(15): f=t/14; v.set(round((math.cos(a0)*(1-f)+math.cos(a1)*f)*8),0,round((math.sin(a0)*(1-f)+math.sin(a1)*f)*7),RD)
    for sx in(-1,1):
        x=sx*13
        for z in range(-2,3):
            for dx in range(0,14): v.fill(x+sx*dx,1,z,x+sx*dx,4,z,None) if dx<3 else None
            v.fill(x,1,z,x,4,z,shp('iron_bars',pane('z'),'gz'))
        for z in(-3,3): v.fill(x,1,z,x,6,z,k('polished_blackstone')); v.set(x,7,z,camp())
    for i in range(8): a=i*math.pi/4+.39; x,z=round(math.cos(a)*12.2),round(math.sin(a)*10.4); v.fill(x,1,z,x,2,z,k('polished_blackstone')); v.set(x,3,z,camp())
    v.fill(-5,8,14,5,9,20,k('polished_blackstone_bricks')); v.fill(-5,10,14,5,10,14,wal('polished_blackstone_bricks')); v.fill(-1,10,18,1,14,18,k('gold_block')); v.fill(-1,10,17,1,10,17,k('red_wool')); v.fill(-4,10,19,4,17,19,k('polished_blackstone')); v.fill(-3,11,18,-3,16,18,shp('red_wool',[(1,0,14,14,16,1)],'rb'));v.fill(3,11,18,3,16,18,shp('red_wool',[(1,0,14,14,16,1)],'rb')); v.fill(-5,18,14,5,18,19,k('dark_oak_planks')); [v.fill(x,10,14,x,17,14,k('polished_blackstone')) for x in(-5,5)]
    for x,z in((-18,9),(-19,0),(18,9)): 
        v.fill(x,21,z,x,25,z,shp('iron_block',[(7,0,7,2,16,2)],'rod')) if False else None
    for i in range(10):
        a=math.pi*.28+i*.24; x,z=round(math.cos(a)*A*.985),round(math.sin(a)*Bz*.985); v.fill(x,16,z,x,25,z,shp('dark_oak_planks',[(6,0,6,4,16,4)],'post')); v.fill(x+1,21,z,x+2,24,z,shp(('red' if i%2 else 'black')+'_wool',[(0,0,7,16,16,1)],'fl'+str(i%2)))
    v.fill(-2,1,-Bz-1,2,6,-Bz+3,None); 
    for x,z,h in((-31,-12,6),(30,-13,6),(-30,14,6),(29,16,6)): tree(v,x,1,z,h,'acacia',3)
    scatter(v,-33,-29,33,29,60,PL,9)
    show('arena','MUTANT ARENA',v,15.6,(0,4,0),600,H=1080,bg=('#d08a5a','#f0cfa0'),sub='Fight wave after wave. Leave any time with your winnings, or stay for wave 10 and the Arena Champion')
@scene
def sunken():
    v=Vox(); W_=k('white_concrete');G=k('prismarine_bricks');D_=k('dark_prismarine'); t=TH['tide']; SND=mix((k('sand'),.55),(k('gravel'),.2),(k('clay'),.12),(k('prismarine'),.13)); hf=lambda x,z:round(math.sin(x*.21)*1.3+math.cos(z*.27)*1.2-max(0,(-z-13))*.45)
    for x in range(-30,31):
        for z in range(-25,25):
            h=hf(x,z); v.fill(x,-9,z,x,h-1,z,k('sandstone')) ; v.set(x,h,z,SND(x,h,z))
    def dome(cx,cz,r,broken=0):
        v.fill(cx-r,1,cz-r,cx+r,1,cz+r,lambda x,y,z:None) 
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                d=math.hypot(x,z)
                if d<=r+.3: v.fill(cx+x,-2,cz+z,cx+x,2,cz+z,G if d>r-1 else D_)
                for y in range(1,r+1):
                    e=math.sqrt(d*d+y*y)
                    if r-.9<e<=r+.2: 
                        rib=(abs(x)<1 or abs(z)<1 or y==1 or abs(abs(x)-abs(z))<1)
                        if broken and R(x,y,z)<broken: continue
                        v.set(cx+x,2+y,cz+z,k('iron_block') if rib else B_GLASS)
                    elif e<r-.9: v.set(cx+x,2+y,cz+z,None)
    dome(0,3,11); dome(-19,-3,7,.16); dome(19,4,7); dome(5,-15,5)
    for a,b_,z in((-13,-10,2),(10,13,3)): 
        v.fill(a,3,z-1,b_,5,z+1,B_GLASS); v.fill(a,3,z,b_,4,z,None); v.fill(a,2,z-1,b_,2,z+1,D_); v.fill(a,6,z-1,b_,6,z+1,k('iron_block'))
    v.fill(2,3,-11,4,5,-7,B_GLASS); v.fill(2,6,-11,4,6,-7,k('iron_block'))
    # inside: central specimen tower, tanks, moon pool, garden
    v.fill(-1,3,2,1,10,4,t.fluidf); v.fill(-1,3,2,1,3,4,k('iron_block')); v.fill(-1,11,2,1,11,4,k('iron_block')); v.fill(0,4,3,0,9,3,glowb('#80fff0',1,15))
    for i in range(6): a=i*math.pi/3; cham(v,t,round(math.cos(a)*7),3,3+round(math.sin(a)*7),i==2)
    for x,z in((19,4),(17,2),(21,6),(17,6),(21,2)): v.set(x,2,z,k('grass_block_top')); v.set(x,3,z,plant('fern','#8fc060')); 
    tree(v,19,3,4,4,'oak',2); v.set(16,3,4,glowb('#ffe8a0',1,14)); v.fill(4,2,-16,6,2,-14,B('white_concrete',tintc='#2060c0',glow=.4,light=6)); v.set(5,8,-15,glowb('#ffd890',1,13))
    for x,z in((-21,-5),(-18,-1),(-20,0)): v.set(x,3,z,COB); 
    v.fill(-22,3,-3,-20,3,-1,k('iron_block'))
    # kelp, coral, wreck, vents, sub
    for i in range(70):
        x,z=int(R(i,1,3)*60)-30,int(R(i,2,3)*49)-25; h=hf(x,z)
        if (x,h+1,z) in v.v: continue
        c=i%7
        if c<3: [v.set(x,h+1+j,z,plant('kelp_plant')) for j in range(3+int(R(i,5,5)*9))]
        elif c<6:
            n_=('tube','brain','bubble','fire','horn')[i%5]+'_coral_block'
            for j in range(4): v.set(x+(j%2),h+1+j//2,z+(j//3),k(n_))
            v.set(x,h+3,z,plant(n_.replace('_block','')))
        else: v.set(x,h+1,z,shp('sea_pickle',[(4,0,4,8,8,8)],'spk',glow=.8,light=9))
    for x,z in((-9,-20),(16,-17),(-25,14)): h=hf(x,z); v.fill(x-1,h+1,z-1,x+1,h+2,z+1,k('basalt_side',top='basalt_top')); v.set(x,h+3,z,k('magma',glow=.9,light=12)); [v.set(x+int(math.sin(j)*.9),h+4+j,z,shp('white_concrete',[(5,5,5,5,5,5)],'bub',tintc='#c0e8ff',glow=.5,alpha=150)) for j in range(9)]
    for i in range(9): r=2 if 0<i<8 else 1; [v.set(-6+i,3+y,-21+z,k('yellow_concrete') if y<2 else k('gray_concrete')) for y in range(-r+1,r+1) for z in range(-r+1,r) ]
    v.set(3,3,-21,glowb('#fff0a0',1,15)); v.fill(-3,6,-21,-1,6,-21,k('yellow_concrete'))
    show('sunken','SUNKEN LAB',v,16,(0,2,-1),580,day=False,H=1100,bg=('#0e3f66','#041424'),sub='A flooded lab on the ocean floor. Some domes still hold air, and something enormous has moved in')
B_GLASS=B('white_concrete',tintc='#6fd0ff',alpha=66,glow=.35,opaque=False)
@scene
def sky():
    v=Vox(); W_=k('white_concrete');L_=k('light_gray_concrete');Q=k('quartz_block_side',top='quartz_block_top'); BL=glowb('#60c8ff',.95,13); GL=B('white_concrete',tintc='#9fdcff',alpha=95,glow=.3,opaque=False); IR=k('iron_block')
    def disc(cx,cz,r,y,b_,ring=None):
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                d=math.hypot(x,z)
                if d<=r+.3: v.set(cx+x,y,cz+z,ring if ring and d>r-.8 else b_)
    disc(0,0,14,0,W_,BL); disc(0,0,13,-1,L_); disc(0,0,10,-2,L_); disc(0,0,7,-3,k('gray_concrete')); disc(0,0,4,-4,BL)
    for y in range(-14,-4): disc(0,0,max(0,round((y+14)*.32)),y,IR if y%3 else BL)
    # rotating ring
    for i in range(360): a=math.radians(i); x,z=round(math.cos(a)*24),round(math.sin(a)*24); v.fill(x,1,z,x,2,z,W_ if i//10%2 else L_); v.set(x,3,z,GL); v.set(x,0,z,BL)
    for i in range(4):
        a=i*math.pi/2+.4
        for r in range(13,25):
            for w in(-1,0,1): x,z=round(math.cos(a)*r-math.sin(a)*w),round(math.sin(a)*r+math.cos(a)*w); v.set(x,1,z,L_ if w else BL)
    # central tower and dome
    for y in range(1,13):
        for x in range(-6,7):
            for z in range(-6,7):
                d=math.hypot(x,z)
                if 4.7<d<=5.7: v.set(x,y,z,BL if y%5==4 else GL if y%5 in(1,2) and (x+z)%3 else Q)
    disc(0,0,7,13,W_,BL)
    for x in range(-7,8):
        for y in range(1,8):
            for z in range(-7,8):
                d=math.sqrt(x*x+y*y*1.2+z*z)
                if 5.9<d<=6.9: v.set(x,13+y,z,Q if x==0 or z==0 else GL)
    v.fill(-1,14,-1,1,14,1,IR); v.fill(0,15,0,0,18,0,glowb('#c0f0ff',1,15)); v.fill(0,20,0,0,28,0,shp('iron_block',[(6,0,6,4,16,4)],'ip')); v.set(0,29,0,glowb('#ff5a4a',1,12))
    # greenhouse, hangar, solar wings
    for cx,cz in((9,-5),):
        for x in range(-4,5):
            for y in range(0,5):
                for z in range(-4,5):
                    d=math.sqrt(x*x+y*y+z*z)
                    if 3.4<d<=4.4: v.set(cx+x,1+y,cz+z,GL if (x and z) else L_)
        v.fill(cx-2,1,cz-2,cx+2,1,cz+2,k('moss_block')); tree(v,cx,2,cz,3,'cherry',1)
    for z in range(-7,8,14):
        pass
    for s in(-1,1):
        for i in range(5):
            x=s*(29+i*4); v.fill(min(x,x+s*2),2,-7,max(x,x+s*2),2,7,shp('blue_concrete',[(0,6,0,16,2,16)],'sol',tintc='#5078d0')); [v.set(x+dx*s,2,z,shp('white_concrete',[(0,6,7,16,2.4,1)],'soll',tintc='#9fdcff')) for dx in range(3) for z in(-7,0,7)]
        v.fill(min(s*25,s*47),2,0,max(s*25,s*47),2,0,IR)
    v.fill(-12,1,-9,-6,1,-5,sl('gray_concrete')); v.fill(-11,2,-8,-8,3,-6,W_); v.fill(-7,2,-7,-6,2,-7,GL); v.fill(-10,2,-11,-9,2,-3,L_); v.fill(-12,3,-7,-12,5,-7,k('orange_concrete'))
    # broken-off island chunks and clouds
    for cx,cy,cz,r in((-20,-9,14,4),(23,-12,-12,3),(8,-16,20,3)):
        for x in range(-r,r+1):
            for y in range(-r-2,1):
                for z in range(-r,r+1):
                    if x*x+z*z<(r+y*.6)**2: v.set(cx+x,cy+y,cz+z,GRASS if y==0 else (DIRT if y>-2 else k('stone')))
        tree(v,cx,cy+1,cz,4,'oak',1)
    CL=B('white_concrete',alpha=120,glow=.35,opaque=False)
    for i in range(16):
        cx,cz=int(R(i,1,9)*92)-46,int(R(i,2,9)*62)-31; cy=-17-int(R(i,3,9)*5); w,d=5+int(R(i,4,9)*8),4+int(R(i,5,9)*6)
        for x in range(w):
            for z in range(d):
                if (x in(0,w-1) and z in(0,d-1)) : continue
                v.set(cx+x,cy,cz+z,CL)
    show('sky','SKY STATION',v,13.6,(0,2,0),540,H=1060,bg=('#4f8fd0','#d6ebfa'),pitch=-24,sub='A research platform above the clouds with a greenhouse, a hangar and a spinning outer ring. The best loot in the mod')
@scene
def temple():
    v=Vox(); SS=mix((k('mud_bricks'),.2),(k('sandstone'),.25),(k('cut_sandstone'),.25),(k('mossy_stone_bricks'),.3)); SD=mix((k('mossy_stone_bricks'),.5),(k('stone_bricks'),.35),(k('cracked_stone_bricks'),.15)); G=k('gold_block'); LT=glowb('#ffcf5a',1,13)
    grass(v,-30,-28,30,28,2); 
    for i in range(7):
        r=20-i*2.6; r=int(r)
        for y in(1+i*2,2+i*2):
            for x in range(-r,r+1):
                for z in range(-r+3,r+4):
                    if y<2+i*2 and max(abs(x),abs(z-3))<r-3: continue
                    if R(x,y,z)<.03 and i<6: continue
                    v.set(x,y,z,SS(x,y,z) if y%2 else SD(x,y,z))
        for x in range(-r+1,r,4): 
            if abs(x)>3: v.set(x,2+i*2,-r+3,LT if i%2 else G)
        for z in range(-r+5,r+3,4): v.set(r,2+i*2,z,LT if i%2 else G)
    for i in range(15):
        z=-20+i; y=1+i; 
        for x in range(-3,4): v.fill(x,1,z,x,y-1,z,SD); v.set(x,y,z,st('stone_bricks','b'))
        for x in(-4,4): v.fill(x,1,z,x,y+1,z,k('cut_sandstone')); 
    # shrine on top
    v.fill(-4,15,-1,4,15,7,k('polished_andesite'))
    for x in(-4,4):
        for z in(-1,7): v.fill(x,16,z,x,21,z,k('chiseled_sandstone')); v.set(x,22,z,camp())
    v.fill(-5,22,-2,5,22,8,k('cut_sandstone')); [v.fill(-5+i,22+i,-2+i,5-i,22+i,8-i,G if i==3 else k('sandstone')) for i in range(1,5)]; v.fill(-3,22,0,3,22,6,k('cut_sandstone'))
    for x in(-4,4): v.set(x,23,-1,camp())
    v.fill(-1,16,2,1,16,4,G); v.fill(0,17,3,0,19,3,glowb('#c0a0ff',1,15))
    # giant statue heads and four elemental trial obelisks
    for sx in(-1,1):
        x=sx*13; v.fill(x-2,1,-22,x+2,9,-18,SD); v.fill(x-3,10,-23,x+3,11,-17,k('cut_sandstone')); v.fill(x-2,12,-22,x+2,13,-18,G); v.set(x-1,7,-23,LT);v.set(x+1,7,-23,LT); v.fill(x-1,3,-23,x+1,3,-23,k('blackstone')); v.fill(x,4,-24,x,6,-23,SD)
    for (x,z,c) in((-25,-14,'#ff7a30'),(-25,10,'#60d0ff'),(25,-14,'#7ae060'),(25,10,'#d070ff')):
        for dx in range(-3,4):
            for dz in range(-3,4):
                if dx*dx+dz*dz<12: v.set(x+dx,0,z+dz,k('polished_andesite'))
        v.fill(x-1,1,z-1,x+1,2,z+1,SD); v.fill(x,3,z,x,8,z,k('chiseled_sandstone')); v.fill(x,4,z-0,x,7,z,glowb(c,.95,13)); v.set(x,9,z,glowb(c,1,15)); [v.set(x+dx,1,z+dz,shp('white_concrete',[(3,2,3,10,10,10)],'cp'+c,tintc=c,glow=1,light=12)) for dx,dz in((2,2),(-2,2),(2,-2),(-2,-2))]
    # fallen pillars, vines, jungle
    for i,(x,z) in enumerate(((-9,-25),(9,-25),(-19,-24),(19,-24))): h=3+i%3*2; v.fill(x,1,z,x,h,z,k('chiseled_sandstone')); 
    v.fill(14,1,-26,18,1,-26,k('cut_sandstone'))
    for i in range(170):
        x,y,z=int(R(i,1,6)*42)-20,1+int(R(i,2,6)*13),int(R(i,3,6)*20)-18
        if (x,y,z+1) in v.v and (x,y,z) not in v.v and abs(x)>4: v.set(x,y,z,shp('vine',[(0,0,15.5,16,16,.2)],'vn',tintc='#5fae30'))
    for x,z,h in((-28,-24,9),(28,-25,8),(-28,0,10),(29,-1,9),(-27,24,10),(27,25,10),(-8,27,11),(9,27,10),(-29,16,9)): tree(v,x,1,z,h,'jungle',3)
    scatter(v,-30,-28,30,28,120,[plant('fern','#60b040')]*5+PL,10)
    show('temple','TEMPLE OF THE FIRST MUTANT',v,15,(0,8,0),650,H=1150,bg=('#6f9a8a','#cfe0c0'),sub='Pass the four elemental trials to open the shrine. The relic inside shortens your Omega ultimate\'s cooldown')
ST_={'Plains':dict(w='oak_planks',f='oak_log',r='spruce_planks',s='cobblestone',tr='oak',g=None,w2='white_terracotta'),
 'Desert':dict(w='sandstone',f='cut_sandstone',r=None,s='smooth_stone',tr=None,g='sand',w2='terracotta'),
 'Savanna':dict(w='acacia_planks',f='acacia_log',r='acacia_planks',s='orange_terracotta',tr='acacia',g=None,w2='orange_terracotta'),
 'Taiga':dict(w='spruce_planks',f='spruce_log',r='dark_oak_planks',s='mossy_cobblestone',tr='spruce',g='podzol',w2='mossy_cobblestone'),
 'Snowy':dict(w='stripped_spruce_log',f='spruce_log',r='snow',s='packed_ice',tr='spruce',g='snow',w2='white_terracotta')}
@scene
def village():
    v=Vox(); grass(v,-37,-31,37,31,2); PTH=mix((k('dirt_path_top'),.75),(k('gravel'),.15),(k('cobblestone'),.1)); FR=k('oak_log',top='oak_log_top')
    for i in range(-37,38): z=round(math.sin(i*.12)*2); v.fill(i,0,z-1,i,0,z+2,PTH)
    for i in range(-31,32): x=round(math.sin(i*.14)*2); v.fill(x-1,0,i,x+2,0,i,PTH)
    WT=mix((k('white_terracotta'),.85),(k('calcite'),.15)); OK=k('oak_planks'); CB=mix((k('cobblestone'),.6),(k('mossy_cobblestone'),.2),(k('stone_bricks'),.2))
    # wall + gate + towers
    for x in range(-35,36):
        for z in range(-29,30):
            if (abs(x)==35 or abs(z)==29) and not(abs(x)<4 and abs(z)==29) and not(abs(z)<4 and abs(x)==35): v.fill(x,1,z,x,3,z,CB); v.set(x,4,z,wal('cobblestone')) if (x+z)%2 else None
    for cx,cz in((-35,-29),(35,-29),(-35,29),(35,29)): shell2(v,cx-2,cz-2,cx+2,cz+2,8,CB); v.fill(cx-3,9,cz-3,cx+3,9,cz+3,OK); [v.set(cx+x,10,cz+z,fence('oak_planks')) for x in range(-3,4) for z in range(-3,4) if 3 in(abs(x),abs(z))]; [v.fill(cx+x,10,cz+z,cx+x,12,cz+z,FR) for x in(-2,2) for z in(-2,2)]; gable(v,cx-2,cx+2,13,cz-2,cz+2,'spruce_planks','x',OK); v.set(cx,10,cz,lamp())
    for x in(-5,4): v.fill(x,1,-30,x+1,8,-28,CB)
    v.fill(-5,7,-30,5,8,-28,CB); gable(v,-5,5,9,-30,-28,'spruce_planks','x',OK); v.set(-3,5,-31,lamp()); v.set(3,5,-31,lamp())
    # square: fountain, market, bell
    for x in range(-8,9):
        for z in range(-7,8):
            r=math.hypot(x,z)
            if r<8: v.set(x,0,z,k('stone_bricks') if int(r)%3 else k('polished_andesite'))
            if 2.6<r<3.6: v.set(x,1,z,k('stone_bricks'))
            if r<=2.6: v.set(x,1,z,WATER)
    v.fill(0,1,0,0,4,0,k('chiseled_stone_bricks')); v.set(0,5,0,B_FALL); [v.fill(dx,2,dz,dx,4,dz,B_FALL) for dx,dz in((1,0),(-1,0),(0,1),(0,-1))]
    for x,z,c in((6,-10,'red'),(-10,-10,'yellow'),(8,6,'blue'),(-12,6,'lime')):
        for dx in(0,4):
            for dz in(0,3): v.fill(x+dx,1,z+dz,x+dx,2,z+dz,fence('oak_planks'))
        for dx in range(5):
            for dz in range(4): v.set(x+dx,3,z+dz,sl((c if dx%2==0 else 'white')+'_wool'))
        v.set(x+1,1,z,k('barrel_side',top='barrel_top_open'));v.set(x+2,1,z,k('melon_side',top='melon_top'));v.set(x+3,1,z,k('hay_block_side',top='hay_block_top'))
    # houses, bigger and in two storeys with chimneys
    def nice(x,z,w,d,up=True,rf='spruce_planks',win='#ffdf90'):
        house(v,x,0,z,w,d,3,CB,'oak_log',None,win=win)
        if up: 
            v.fill(x-1,4,z-1,x+w,4,z+d,OK); house(v,x-1,4,z-1,w+2,d+2,3,WT,'oak_log',rf,'x' if w>=d else 'z',win=win,end=WT if False else OK,floor=OK); v.fill(x+w//2,5,z-1,x+w//2,6,z-1,WT(1,1,1)); y=10
        else: gable(v,x,x+w-1,4,z,z+d-1,rf,'x' if w>=d else 'z',OK); y=5
        v.fill(x+w-2,1,z+d-1,x+w-2,y+5,z+d-1,k('bricks')); v.set(x+w-2,y+6,z+d-1,shp('bricks',[(4,0,4,8,6,8)],'pot')); [v.set(x+i,1,z-2,plant(('poppy','dandelion','cornflower','azure_bluet')[i%4])) for i in range(w) if i!=w//2]
    nice(-30,-24,8,7); nice(-18,-25,7,7,rf='dark_oak_planks'); nice(9,-25,8,7); nice(22,-24,8,7,rf='dark_oak_planks'); nice(-31,8,8,7,rf='dark_oak_planks'); nice(24,7,7,8); nice(-31,20,8,6,False); nice(14,14,7,7,rf='dark_oak_planks'); nice(-29,-11,7,6,False)
    # town hall with clock tower
    nice(-14,14,11,9,rf='deepslate_tiles'); shell2(v,-11,13,-7,17,19,WT); 
    for cx_ in(-11,-7):
        for cz_ in(13,17): v.fill(cx_,1,cz_,cx_,19,cz_,FR)
    v.fill(-10,15,13,-8,17,13,k('white_concrete')); v.set(-9,16,12,shp('black_concrete',[(7,4,14,2,9,1),(7,7,14,7,2,1)],'clk')); [v.fill(-12+i,20+i*2,12+i,-6-i,21+i*2,18-i,k('deepslate_tiles')) for i in range(4)]; v.set(-9,28,15,k('gold_block'))
    # NEW: mutant clinic (teal), sympathiser safehouse sign, hunter recruiter post
    v.fill(23,0,-11,32,0,-4,k('smooth_stone')); shell2(v,23,-11,32,-4,5,lambda x,y,z:k('cyan_concrete') if y==5 else k('white_concrete')); v.fill(23,6,-11,32,6,-4,k('light_gray_concrete')); v.fill(25,2,-11,26,4,-11,glowb('#80fff0',.8,9)); v.fill(30,2,-11,31,4,-11,glowb('#80fff0',.8,9)); v.fill(28,1,-11,28,3,-11,k('iron_block')); v.fill(27,8,-8,29,8,-8,glowb('#50e8a0',1,12)); v.fill(28,7,-8,28,9,-8,glowb('#50e8a0',1,12)); v.fill(32,2,-9,32,4,-6,glowb('#80fff0',.8,9))
    v.fill(-22,1,22,-17,1,27,k('spruce_planks')) if False else None
    # windmill, farm, pond, pens
    cx,cz=27,23
    for y in range(1,14):
        r=4.2-y*.14
        for x in range(-4,5):
            for z in range(-4,5):
                d=math.hypot(x,z)
                if r-1<d<=r: v.set(cx+x,y,cz+z,CB(x,y,z) if y<5 else WT(x,y,z))
    for i in range(4): v.fill(cx-3+i,14+i,cz-3+i,cx+3-i,14+i,cz+3-i,k('spruce_planks'))
    for i in range(4):
        a=i*math.pi/2+.5
        for r in range(1,9): 
            x,y=round(math.cos(a)*r),round(math.sin(a)*r); v.set(cx+x,12+y,cz-5,k('oak_log')); x2,y2=round(math.cos(a)*r-math.sin(a)*1.2),round(math.sin(a)*r+math.cos(a)*1.2); v.set(cx+x2,12+y2,cz-5,shp('white_wool',[(0,0,6,16,16,2)],'sail')) if r>2 else None
    v.set(cx,12,cz-4,k('oak_log'))
    for x in range(4,13):
        for z in range(22,28): v.set(x,0,z,WATER if x==8 else k('farmland_moist')); v.set(x,1,z,plant(('wheat_stage7','carrots_stage3','wheat_stage7')[z%3])) if x!=8 else None
    for x,z in((-5,-13),(6,-14),(-14,-3),(14,4),(-20,4),(20,-1),(-3,11),(5,12),(-26,3),(30,2)): post(v,x,1,z,'oak_planks',3)
    for x,z,h in((-24,-5,5),(17,-17,5),(-8,-23,5),(-21,14,6),(20,26,5),(-7,27,5),(10,9,4),(-37,-10,6),(37,12,6)): tree(v,x,1,z,h,'cherry' if x in(17,10) else 'oak')
    scatter(v,-37,-31,37,31,150,PL,12)
    show('village','PLAINS VILLAGE, UPGRADED',v,13.4,(0,3,0),600,H=1100,sub='Walls and gate towers, two-story houses, a town hall with a clock tower, a windmill, a market square, and a clinic for mutants')
@scene
def biomes():
    s=Scene(1900,820,bg=('#8fb4d8','#c9dcea')); s.text('EVERY VILLAGE TYPE GETS THE UPGRADE',950,38,29,'#16202c')
    for i,(n,q) in enumerate(ST_.items()):
        v=Vox(); g=k(q['g'] if q['g']!='podzol' else 'podzol_side',top='podzol_top' if q['g']=='podzol' else q['g']) if q['g'] else (GRASS if n!='Savanna' else B('grass_block_side',top='grass_block_top',bottom='dirt'))
        grass(v,-8,-8,8,8,2,top=lambda x,y,z:g); W1=mix((k(q['s']),.7),(k('cobblestone' if n!='Desert' else 'cut_sandstone'),.3)); W2=mix((k(q['w2']),.75),(k(q['w']),.25)); fr=k(q['f'],top=q['f']+'_top') if q['f'].endswith('log') else k(q['f'])
        house(v,-5,0,-3,9,8,3,W1,fr,None); v.fill(-6,4,-4,4,4,5,k(q['w'])); house(v,-6,4,-4,11,10,3,W2,fr,q['r'],'x',end=k(q['w']),floor=k(q['w']))
        if not q['r']: v.fill(-6,8,-4,4,8,5,k('smooth_stone' if False else 'cut_sandstone')); crenel(v,-6,4,9,-4,5,wal('sandstone')); v.fill(-3,9,0,1,11,3,k('terracotta')); v.fill(-3,12,0,1,12,3,k('cut_sandstone')); [v.fill(x,3,-6,x,3,-5,sl('red_wool' if x%2 else 'white_wool')) for x in range(-4,4)]
        else: v.fill(2,1,4,2,15,4,k('bricks'))
        v.fill(-1,1,-3,-1,2,-3,shp('dark_oak_planks',pane('x'),'doorx')); [post(v,x,1,-7,'spruce_planks' if n!='Desert' else 'cut_sandstone',2) for x in(-4,2)]; v.fill(-2,0,-8,0,0,-4,k('gravel') if n!='Desert' else k('smooth_stone'))
        if q['tr']: tree(v,7,1,-5,5 if q['tr']!='spruce' else 6,q['tr'],2)
        else: [v.fill(x,1,z,x,h,z,k('cactus_side',top='cactus_top')) for x,z,h in((7,-5,3),(6,3,2),(-7,-6,2))]
        if n=='Snowy': [v.set(x,1,z,shp('snow',[(0,0,0,16,2+int(R(x,1,z)*4),16)],'sn'+str(int(R(x,1,z)*4)))) for x in range(-8,9) for z in range(-8,9) if (x,1,z) not in v.v and not(-3<x<1 and z<-3)]
        else: scatter(v,-8,-8,8,8,16,PL if n!='Desert' else [plant('dead_bush')],i,on=[g])
        x=205+i*373; v.draw(s,x,470,14.6,yaw=38,pitch=-28,center=(0,4,0),lit=False); s.text(n,x,760,24,'#16202c')
    s.save('w_biomes.png',bloom=.4); print('biomes')
if __name__=='__main__':
    lab.grassfix()
    for n in (sys.argv[1:] or SCN): SCN[n]()

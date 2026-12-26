from kit import *
def on(**k):
    """detail per face: on(f=fn, b=fn, sides=fn, all=fn)"""
    def d(p):
        if 'all' in k: k['all'](p)
        if p.f in k: k[p.f](p)
        if 'sides' in k and p.f in 'lrb': k['sides'](p)
    return d
def limb(m,b,x,y,z,w,h,d,mat,**k): m.box(b,x,y,z,w,h,d,mat,**k)
def baton(m,b,x,y,z):
    m.box(b,x-.6,y-.6,z-2,1.2,1.2,4,Mat('#2b2e36',kind='metal')); m.box(b,x-1,y-1,z-3,2,2,1,Mat('#d8a93c',kind='metal'))
    m.box(b,x-.5,y-.5,z-12,1,1,9,Mat('#565d6b',kind='metal'))
    for i in range(4): m.box(b,x-.8,y-.8,z-5.2-i*2,1.6,1.6,.8,Mat('#7dffe0',glow=1,rough=.2))
    m.box(b,x-.9,y-.9,z-13.2,1.8,1.8,1.4,Mat('#c9fff2',glow=1,rough=.1))
def warden():
    m=rig(Model('warden')); coat=Mat('#2c3a42',kind='cloth',rough=.35); dark=Mat('#1b2026',kind='cloth',rough=.3); gold=Mat('#d9a93e',kind='metal',rough=.3); skin=Mat('#c39a7a',rough=.35); steel=Mat('#6b7683',kind='metal',rough=.35); lea=Mat('#15161a',rough=.35); teal=Mat('#66ffdc',glow=1,rough=.2)
    def face(p):
        p.rect(0,0,16,3,'#5a5d63'); p.rect(0,3,2,5,'#5a5d63');p.rect(14,3,2,5,'#5a5d63')
        p.rect(3,5,4,1,'#4a4d52');p.rect(9,5,4,1,'#4a4d52')
        p.rect(10,6,3,2,'#e9e4dc');p.rect(11,6,1,2,'#33526a')
        p.rect(7,7,2,4,'#b1876a');p.rect(7,10,2,1,'#96705a')
        p.rect(4,12,8,1,'#7c4a42'); p.rect(3,14,10,2,'#8a8d92'); p.rect(3,11,10,1,'#9a9da2'); p.rect(3,12,1,3,'#8a8d92');p.rect(12,12,1,3,'#8a8d92')
        for i in range(7): p.px(12-i*.4,3+i*1.6,'#8f4c48')   # scar
    m.box('head',-4,24,-4,8,8,8,skin.but(detail=on(f=face,sides=lambda p:(p.rect(0,0,16,5,'#5a5d63'),p.shade(0,5,16,1,.8)))))
    # cyber monocle
    m.box('head',1.1,28,-4.8,2.6,2.6,1.2,steel); m.box('head',1.7,28.6,-5.1,1.4,1.4,.8,teal); m.box('head',3.6,28.3,-3.6,.8,1.6,4,steel)
    # officer cap
    m.box('head',-4.6,31,-4.6,9.2,1.6,9.2,dark); m.box('head',-4.7,31.6,-4.8,9.4,.8,9.5,gold); m.box('head',-5.4,32.4,-5.6,10.8,2,10.8,coat,rot=(6,0,0)); m.box('head',-4,30.9,-7,8,.7,3,lea,rot=(-14,0,0)); m.box('head',-1.2,32.4,-6.2,2.4,2.4,.8,gold,rot=(6,0,45)); m.box('head',-.5,33,-6.6,1,1,.8,teal)
    # torso
    def chest(p):
        p.rect(7,0,2,24,'#1d272d')
        for y in (4,9,14): p.rect(5,y,2,2,'#e2b448');p.rect(9,y,2,2,'#e2b448')
        for i in range(8): p.px(1+i,20-i*2.4,'#8a6a34')
        p.rect(11,4,4,1,'#c94444');p.rect(11,5,4,1,'#4a8ac9');p.rect(11,6,4,1,'#e2b448')
    m.box('body',-4.2,12,-2.4,8.4,12,4.8,coat.but(detail=on(f=chest)))
    m.box('body',-4.6,12.4,-2.8,9.2,1.8,5.6,lea); m.box('body',-1.3,12.1,-3.3,2.6,2.4,.8,gold); m.box('body',-.6,12.7,-3.6,1.2,1.2,.6,teal)
    m.box('body',-4.8,22.6,-3.2,9.6,3.6,6.4,{'*':coat,'d':None,'u':None}); m.box('body',-4.9,25.8,-3.3,9.8,.6,6.6,{'*':gold,'d':None,'u':None})
    # coat skirts
    for x,rz in ((-4.6,5),(.2,-5)): m.box('body',x,2.5,-2.9,4.4,10,.8,coat.but(detail=on(all=lambda p:p.rect(0,p.h-2,p.w,1,'#d9a93e'))),rot=(-5,0,rz),pivot=(0,12.5,-2.6))
    m.box('body',-4.7,1.5,2.2,9.4,11,.8,coat.but(detail=on(all=lambda p:(p.rect(0,p.h-2,p.w,1,'#d9a93e'),p.rect(p.w//2,4,1,18,'#1b2329')))),rot=(9,0,0),pivot=(0,12.5,2.6))
    for s in (1,-1): m.box('body',4.0*s-(.4 if s>0 else .4),2.5,-2.4,.8,10,4.8,coat.but(detail=on(all=lambda p:p.rect(0,p.h-2,p.w,1,'#d9a93e'))),rot=(0,0,7*s),pivot=(4*s,12.5,0))
    # suppression pack: nullite canisters + hoses
    m.box('body',-3.6,14,2.6,7.2,9,2.6,steel); 
    for x in (-3.2,.6):
        m.box('body',x,13,4.6,2.6,10,2.6,Mat('#58f0cf',glow=.85,kind='crystal',rough=.3)); 
        for y in (12.4,17.4,22.4): m.box('body',x-.3,y,4.3,3.2,1.2,3.2,steel)
    m.box('body',4.0,20,2.4,1,1,4,lea,rot=(0,20,0)); m.box('body',4.3,15.5,-.6,1,5.2,1,lea,rot=(0,0,-6))
    # arms
    for b,x in (('rarm',4.2),('larm',-8.4)):
        s=1 if x>0 else -1
        m.box(b,x,12.6,-2.1,4.2,11.4,4.2,coat); m.box(b,x-.4,11,-2.5,5,4.4,5,steel.but(detail=on(all=lambda p:p.rect(0,2,p.w,1,'#66ffdc',.9)))); m.box(b,x+.2,9.8,-1.9,3.8,1.6,3.8,lea)
        m.box(b,x-.5,23.2,-2.9,5.2,1.5,5.8,gold,rot=(0,0,-6*s))
        for i in range(5): m.box(b,x+(4.4 if s>0 else -.8),20.9,-2.6+i*1.1,.6,2.6,.7,Mat('#f0c860',rough=.3),rot=(0,0,5*s))
    for b,x in (('rleg',.1),('lleg',-4.1)):
        m.box(b,x,4,-2,4,8,4,dark); m.box(b,x-.2,0,-2.3,4.4,6,4.6,lea); m.box(b,x-.3,5.4,-2.5,4.6,1,5,steel); m.box(b,x-.1,0,-3.4,4.2,2.2,1.6,lea.but(detail=on(all=lambda p:p.rect(0,0,p.w,1,'#5b626d'))))
    baton(m,'rarm',6.3,10.6,-2); m.pose(rarm=(28,0,6),larm=(-12,0,-7),rleg=(-10,0,0),lleg=(12,0,0),head=(0,-8,0)); return m
FORMS=dict(blinker=('#6a5878','#4a4058','#c060ff','#e0a0ff'),colossus=('#7d8892','#5a636c','#5af0d0','#9affe8'),stormcaller=('#8a88a0','#5a5f7a','#ffe04a','#fff2a0'),base=('#c9c0b8','#e8e8e4','#9fb4c8','#ff5a5a'),pyro=('#5a3224','#6b4a3a','#ff9a30','#ffd24a'),cryo=('#94bcd6','#cfe2ec','#7fdcff','#7ad4ff'))
def zero(form='base'):
    sk,suit,vein,core=FORMS[form]; m=rig(Model('zero'+form)); S=Mat(sk,rough=.6); C=Mat(suit,kind='cloth',rough=.4); strap=Mat('#4a3a30',rough=.4); steel=Mat('#6e7580',kind='metal',rough=.4); G=Mat(core,glow=1,rough=.3); hot=form!='base'
    vg=.95 if hot else .0; vn=lambda n:(lambda p:p.veins(vein,n,vg))
    if form=='pyro': S=S.but(kind='rock')
    if form=='cryo': S=S.but(kind='crystal')
    Sv=S.but(detail=on(all=vn(2)))
    def face(p):
        p.shade(2,5,12,4,.55); p.rect(3,6,3,2,core,1);p.rect(10,6,3,2,core,1);p.px(4,6,'#ffffff',1);p.px(11,6,'#ffffff',1)
        for i in range(5): p.px(7+i%2,i,'#8c3a3a')
        p.rect(0,3,16,1,'#8c857e')
    m.box('head',-4,24.5,-5,8,8,8,Sv.but(detail=on(f=face)))
    # muzzle
    m.box('head',-3.4,24.2,-6.4,6.8,3.4,2,steel.but(detail=on(f=lambda p:[p.rect(2+i*3,2,1,4,'#22252b') for i in range(4)]))); m.box('head',-4.3,25.4,-5.2,8.6,1.2,8.4,strap)
    m.box('body',-3,22.4,-3.6,6,2.6,6,steel); m.box('body',-.9,22.6,-4.2,1.8,1.8,.8,G)
    def chest(p):
        p.rect(4,3,8,9,'#2a1414'); 
        for y in (3,6,9): p.rect(3,y,3,1,'#e9dccb');p.rect(10,y,3,1,'#e9dccb')
        p.rect(3,15,10,1,'#8f8f8c'); 
        for (x,y) in ((2,18),(5,19),(11,17),(13,20)): p.rect(x,y,2,2,'#7c2626')
    m.box('body',-4.4,12,-2.6,8.8,11.6,5.2,C.but(detail=on(f=chest,b=lambda p:(p.rect(6,5,1,5,'#8c2424'),p.rect(9,5,1,5,'#8c2424'),p.rect(6,4,4,1,'#8c2424'),p.rect(6,10,4,1,'#8c2424')))))
    m.box('body',-1.5,18.4,-3.1,3,3,1.4,G,rot=(0,0,45)); 
    for y,r in ((13.2,0),(16.4,-4)): m.box('body',-4.7,y,-2.9,9.4,1.2,5.8,strap,rot=(0,0,r)); 
    m.box('body',2.6,13,-3.3,1.6,1.6,.7,steel)
    # spines
    for i in range(5): m.box('body',-.8,13+i*2.3,2.2,1.6,1.6,2.6+(i%2)*1.4+(1.6 if hot else 0),(G if hot else Mat('#e6dccd',rough=.4)),rot=(-28,0,0))
    # mutated right arm: huge
    m.box('rarm',3.6,16,-3.4,6.6,9,6.8,Sv); m.box('rarm',4.4,24,-2.4,5,2,4.8,S,rot=(0,0,-14)); m.box('rarm',4,5.4,-3,6,11,6,Sv); m.box('rarm',3.4,9.4,-3.6,7.2,2.2,7.2,steel.but(detail=on(all=lambda p:p.rect(0,1,p.w,1,'#a9b2bd'))))
    m.box('rarm',3.8,2.4,-3.4,6.4,3.6,6.4,S)
    for i in range(4): m.box('rarm',3.9+i*1.6,-1.2,-3.6,1.2,4.2,1.4,(G if hot else Mat('#d8cdbd',rough=.4)),rot=(-14,0,0))
    for i in range(3): m.box('rarm',9.4,17.6+i*2.6,-1+i*.7,2.6,1.6,1.6,(G if hot else Mat('#d9a5a0')),rot=(0,0,28))
    # normal left arm with torn sleeve and shackle chain
    m.box('larm',-8,17,-2,4,7,4,C); m.box('larm',-7.8,12,-1.8,3.6,5.4,3.6,Sv); m.box('larm',-8.4,12.6,-2.4,4.8,1.8,4.8,steel)
    for i in range(4): m.box('larm',-6.4,10.6-i*1.7,-.4,(.5 if i%2 else 1.4),1.7,(1.4 if i%2 else .5),steel)
    for b,x in (('rleg',.1),('lleg',-4.1)):
        m.box(b,x,3.4,-2,4,8.6,4,C.but(detail=on(all=lambda p:[p.clear(i,p.h-1-(i*7%3),1,3) for i in range(p.w)]))); m.box(b,x+.2,0,-1.8,3.6,6,3.6,Sv); m.box(b,x+.1,0,-3,3.8,1.6,1.6,S); m.box(b,x-.2,1.8,-2.2,4.4,1.4,4.4,steel)
    if form=='pyro':
        for x,h,r in ((-3,5,12),(0,8,0),(2.6,6,-14),(-1.6,6,8)): m.box('head',x-.9,31.5,-2+abs(x)*.6,1.8,h,1.8,Mat('#ff8a20',glow=1,rough=1,detail=on(all=lambda p:p.rect(0,0,p.w,max(1,p.h//3),'#ffe27a',1))),rot=(-16,20,r))
    if form=='cryo':
        for x,h,r in ((-3,5,18),(0,7,0),(3,5,-18)): m.box('head',x-.9,31,-1,1.8,h,1.8,Mat('#b9f0ff',kind='crystal',glow=.4),rot=(-16,20,r))
    if form=='colossus': S2=Mat('#8a949e',kind='metal'); m.box('body',-4.8,18,-3.1,9.6,6,6.2,S2); m.box('head',-4.3,30.6,-5.3,8.6,2.4,8.6,S2); m.box('larm',-8.8,19.6,-2.9,5.4,4.8,5.8,S2,rot=(0,0,8)); m.box('rarm',3.4,20.6,-3.9,7.4,5,7.8,S2,rot=(0,0,-8)); m.box('body',-1.3,19.6,-3.8,2.6,2.6,1.2,G,rot=(0,0,45))
    if form=='blinker':
        for x,h,r in ((-3.4,7,24),(3.4,7,-24)): m.box('head',x-.8,30.6,-2,1.7,h,1.7,Mat('#2a1a48',kind='crystal'),rot=(-14,0,r)); 
        for i in range(8): a=i*.8; m.box('body',math.cos(a)*9,12+i*2,math.sin(a)*8,1.6,1.6,1.6,Mat('#c060ff',kind='crystal',glow=.95),rot=(i*31,i*47,0),cen=True)
    if form=='stormcaller':
        for i in range(7): a=i*.9; m.box('head',math.cos(a)*3,34.4+i%2,math.sin(a)*3,4.4,2.8,4.4,Mat('#4a4f6a',rough=1.1),rot=(0,i*30,0),cen=True)
        for s_ in (1,-1): path(m,'head',[(5*s_,33.6,-2),(7*s_,30.4,-3),(5.4*s_,28.6,-3.4),(8*s_,24.6,-4)],1.1,.6,Mat('#ffe04a',glow=1,rough=.1))
    m.pose(body=(7,0,0),head=(-3,10,0),rarm=(22,0,5),larm=(-10,0,-6),rleg=(-14,0,2),lleg=(12,0,-2)); return m
FE=dict(hulking=('#75875a','#d8453a','#f2d84a'),frozen=('#a3c2d2','#6fdcff','#e6fbff'),burning=('#5d4a3c','#ff8b22','#ffd650'),unstable=('#75707e','#c45aff','#f3b0ff'),leeching=('#a08e8c','#a3121e','#ff4a4a'))
def failed(kind):
    sk,v,e=FE[kind]; m=rig(Model('fe'+kind)); G=Mat(v,glow=(.95 if kind!='hulking' else .35),rough=.4); S=Mat(sk,rough=.8,detail=on(all=lambda p:p.veins(v,2,.9 if kind not in('hulking','leeching') else .25))); rag=Mat('#8fa3ad',kind='cloth',rough=.7,detail=on(all=lambda p:[p.clear(i,p.h-1-(i*5%4),1,4) for i in range(p.w)])); steel=Mat('#70757e',kind='metal',rough=.5); bone=Mat('#ddd2b8',rough=.4)
    k=1.35 if kind=='hulking' else 1
    def face(p):
        p.shade(1,5,14,4,.5); p.rect(2,5,4,3,e,1);p.rect(10,6,3,2,e,1);p.px(3,6,'#2a1a10');p.rect(4,11,8,3,'#2a1212')
        for i in range(4): p.px(4+i*2,11,'#e8dfc8');p.px(5+i*2,13,'#e8dfc8')
    hy=22 if kind=='hulking' else 24
    m.box('head',-4,hy,-6 if kind=='hulking' else -4.6,8,8,8,S.but(detail=on(f=face,sides=lambda p:p.veins(v,2,.7)))); m.box('head',-3.4,hy-1,-6.2 if kind=='hulking' else -5,6.8,2,5,S)
    m.box('body',-4.4*k,12,-2.4*k,8.8*k,12*(1.05 if k>1 else 1),4.8*k,rag); m.box('body',-4.2*k,17,-2.6*k,4*k,6,5*k,S)
    # lab harness and port
    m.box('body',-4.7*k,14,-2.7*k,9.4*k,1.2,5.4*k,steel); m.box('body',1,18.5,-2.8*k,2.4,2.4,1,steel); m.box('body',1.5,19,-3*k,1.4,1.4,.8,G)
    for i in range(3): m.box('body',-3.4*k,15.4+i*1.5,-2.8*k,3*k,.7,.7,bone)
    aw=5.6 if k>1 else 3.8
    for b,s in (('rarm',1),('larm',-1)):
        x=4.4*k if s>0 else -4.4*k-aw; big=(s>0)
        w=aw+(1.2 if big and kind!='leeching' else 0); x=x if s>0 else -4.4*k-w
        y0=5 if k>1 else 11
        m.box(b,x,y0+4,-w/2,w,24-y0-4,w,S); m.box(b,x-.3,y0,-w/2-.3,w+.6,5,w+.6,S)
        for i in range(3): m.box(b,x+w*(i+.5)/3-w*.1,y0-2.4,-w/2-.2,w*.2,3,1,bone,rot=(-15,0,0))
    for b,x in (('rleg',.1),('lleg',-4.1)):
        m.box(b,x,4,-2,4,8,4,rag); m.box(b,x+.2,0,-1.9,3.6,5,3.8,S); m.box(b,x+.1,0,-3.2,3.8,1.4,1.6,S)
    if kind=='hulking':
        m.box('body',-5,22,-1,11,5.5,6.5,S); 
        for x,y,z,q in ((-3.4,26.4,2,3.4),(2.4,27,2.4,4),(5.8,22,1,3)): m.box('body',x,y,z,q,q,q,Mat('#a8574a',rough=.7),rot=(12,24,10)); m.box('body',x+q/2-.7,y+q/2-.6,z-.5,1.4,1.4,1,Mat(e,glow=1),rot=(12,24,10))
        m.pose(body=(16,0,0),head=(-8,8,0),rarm=(16,0,8),larm=(6,0,-8),rleg=(-14,0,4),lleg=(10,0,-4))
    if kind=='frozen':
        I=Mat('#9fe6ff',kind='crystal',glow=.35)
        for x,y,h,rx,rz in ((-3,20,7,-38,18),(0,21,10,-34,0),(3,20,8,-38,-20),(-1.5,16,6,-50,10),(2,15,6,-52,-10)): m.box('body',x-1,y,1.4,2,h,2,I,rot=(rx,15,rz),pivot=(x,y,2))
        m.box('rarm',4,9,-3,6,6,6,I); 
        for i in range(3): m.box('rarm',4.6+i*1.8,4.5,-1.6+i,1.4,5.5,1.4,I,rot=(0,20*i,0))
        m.box('head',-3.6,31,-3,2,4,2,I,rot=(0,0,16)); m.box('head',1,31.4,-1,2.4,5,2.4,I,rot=(-10,20,-14))
    if kind=='burning':
        Fm=Mat('#ff8a20',glow=1,rough=1,detail=on(all=lambda p:p.rect(0,0,p.w,max(1,p.h//3),'#ffe27a',1)))
        for x,z,h,r in ((-3,0,5,10),(-1,1,8,4),(1.4,0,7,-6),(3,1,5,-14)): m.box('head',x-.8,31,z-1,1.7,h,1.7,Fm,rot=(-14,18,r))
        for y in (12,15,18): m.box('rarm',7.8,y,-1,1.8,5,1.8,Fm,rot=(0,0,-22))
        for x in (-2.5,0,2.4): m.box('body',x-.8,20,2,1.6,6,1.6,Fm,rot=(-24,0,-x*5))
    if kind=='unstable':
        for i in range(9):
            a=i*2.4; r=8.5+(i%3)*1.6; m.box('body',math.cos(a)*r-.9,12+i*2.2,math.sin(a)*r-.9,1.8,1.8,1.8,Mat('#b35aff',kind='crystal',glow=.9),rot=(i*31,i*47,i*19))
        m.box('body',-4.9,16,-3,3.4,5,1.4,Mat('#1a0a28',detail=on(all=lambda p:p.veins('#f0a0ff',2,1))),rot=(0,0,8))
    if kind=='leeching':
        T=Mat('#a3121e',rough=.5,glow=.15)
        tip=Mat('#ff4a4a',glow=.9)
        for s in (1,-1):
            for pts in ([(1.5,21,3),(5,24.5,6.5),(9,25,6),(11.5,22,2),(11,19,-2)],[(1.5,17,3),(6,17.5,7),(10.5,15,6),(12,11,3),(10.5,8,0)],[(1.5,14,3),(4.5,10,7),(8,6.5,7.5),(11,6,5)]):
                path(m,'body',[(x*s,y,z) for x,y,z in pts],1.7,.9,T,tip)
        m.box('body',-2.6,13,2.2,5.2,8,3,Mat('#7a0d18',kind='scales',glow=.1)); m.box('body',-1.4,15.5,4.6,2.8,2.8,1.4,Mat('#ff5a5a',glow=1))
    if kind!='hulking': m.pose(body=(9,0,0),head=(-6,12,6),rarm=(30,0,5),larm=(18,0,-6),rleg=(-16,0,2),lleg=(12,0,-2))
    return m
if __name__=='__main__':
    s=Scene(1900,1330); K=11.5
    s.text('BOSSES AND MOBS',950,38,30,'#ffffff')
    for i,(f,n) in enumerate(((warden(),'Warden-Director'),(warden(),'Warden-Director (back)'),(zero('base'),'Subject Zero'),(zero('pyro'),'Subject Zero: pyro'),(zero('cryo'),'Subject Zero: cryo'))):
        x=215+i*367; s.add(f,x,590,K*1.13,yaw=(-26 if i!=1 else 152)); s.text(n,x,655,21)
    for i,k in enumerate(FE):
        x=215+i*367; s.add(failed(k),x,1215,K*1.05,yaw=-26); s.text('Failed Experiment: '+k,x,1290,18)
    s.save('p_mobs.png')

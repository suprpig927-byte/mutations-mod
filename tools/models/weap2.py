from weap import *
import weap
R=lambda c,**k:Mat(c,glow=1,rough=.3,**k); Mt=lambda c,**k:Mat(c,kind='metal',**k); Wd=lambda c='#5a4030':Mat(c,kind='wood'); Cr=lambda c,g=.4:Mat(c,kind='crystal',glow=g); Cl=lambda c:Mat(c,kind='cloth')
def ring(m,cx,cy,r,n,w,t,mat,alt=None,z=0,every=3):
    for i in range(n): a=i*2*math.pi/n; m.box('root',cx+math.cos(a)*r,cy+math.sin(a)*r,z,2*math.pi*r/n+.35,w,t,(alt if alt and i%every==0 else mat),rot=(0,0,math.degrees(a)+90),cen=True)
def chakram():
    m=W('chak'); v=Mt('#5b4a9a'); G=R('#d8a0ff'); e=Mat('#f0e4ff',glow=.4)
    ring(m,0,8,7.4,18,2.4,1.5,v,Mt('#8a78d0')); ring(m,0,8,8.9,18,.9,.7,e); ring(m,0,8,5.9,14,.7,1.8,G)
    for i in range(6): a=i*math.pi/3; m.box('root',math.cos(a)*10,8+math.sin(a)*10,0,4,1.5,.9,e,rot=(0,0,math.degrees(a)+48),cen=True); m.box('root',math.cos(a)*7.4,8+math.sin(a)*7.4,0,1.5,1.5,2.4,G.but(kind='crystal'),rot=(0,0,math.degrees(a)+45),cen=True)
    m.box('root',-6,7.1,-.8,12,1.8,1.6,Cl('#2c2450')); m.box('root',-1.3,6.7,-1.3,2.6,2.6,2.6,Cr('#d8a0ff',.9),rot=(0,0,45)); return m
def daggers():
    m=W('dag'); st=Mt('#c8d4e4'); B=R('#40a0ff'); d=Mt('#28364e')
    for s in (1,-1):
        k=len(m.boxes); haft(m,-7,0,Cl('#1c2436'),1.5,d); m.box('root',-1.2,-8.6,-1.2,2.4,1.8,2.4,B); m.box('root',-3.4,-.2,-1.1,6.8,1.4,2.2,d); m.box('root',-4.2,.6,-.8,1.4,2.4,1.6,B); m.box('root',2.8,.6,-.8,1.4,2.4,1.6,B); blade(m,1.4,13.5,2.4,st,Mat('#eef6ff',glow=.3),B,2)
        for i in range(3): m.box('root',-3.6-i*1.5,3.6+i*3.2,-.2,2.6-i*.5,.6,.4,Mat('#60b8ff',alpha=150,glow=.9))
        for b in m.boxes[k:]:
            q=rotm((0,0,-26*s)); c=b['pivot']; n=q@c+np.array([4.2*s,1.5,.9*s]); b['o']=b['o']+(n-c); b['pivot']=n; b['rot']=(b['rot'][0],b['rot'][1],b['rot'][2]-26*s)
    return m
def riftknife():
    m=W('rift'); o=Mat('#2a1a48',kind='rock',edge=0,grad=0,detail=on(all=V('#c060ff',1,1))); e=Mat('#d890ff',glow=.95,rough=.2); g=Mt('#4a3a6a')
    haft(m,-7,0,Cl('#201634'),1.6,g); m.box('root',-1.5,-9.2,-1.5,3,2.6,3,Cr('#50e8b0',.9),rot=(0,45,0)); path(m,'root',[(0,0,0),(3.4,.4,0),(5,3,0)],1.5,.8,g,e); path(m,'root',[(0,0,0),(-3.4,.4,0),(-5,3,0)],1.5,.8,g,e)
    blade(m,1.6,6,3,o,e); blade(m,8.6,5,2.4,o,e,None,1.2); blade(m,14.6,4,1.6,o,e,None,.8)
    for i,(x,y) in enumerate(((3.6,7),(-3.4,10),(3.4,13),(-2.6,16.4))): m.box('root',x,y,0,1.1,1.1,1.1,e,rot=(i*30,40,i*25),cen=True)
    return m
def echobow(pull=0):
    m=W('bow'); w=Mat('#7a4aa0',kind='wood',rough=.5); g=Mt('#e0c070'); P=R('#ff90d0'); 
    pts=[(2.2,0,0),(3,5,0),(1.4,9.5,0),(-2+pull*1.2,13,0),(-2.6+pull*2.4,16,0)]; pts=[(-x,y,z) for x,y,z in pts]
    for s in (1,-1):
        path(m,'root',[(x,y*s,z) for x,y,z in pts],2.4,1.2,w,P); x,y,_=pts[2]; m.box('root',x-.6,y*s-1.2,-1.5,2.2,2.4,3,g,rot=(0,0,-20*s)); m.box('root',pts[1][0]-1.6,pts[1][1]*s-.6,-1.6,3.4,1.2,3.2,g)
        for i in range(3): m.box('root',pts[1][0]-1.9-i*1.2,(6+i*1.8)*s-.4,-.4,1.6+i*.5,.8,.8,P.but(alpha=190))
        sx,sy,_=pts[4]; seg(m,'root',(sx,sy*s,0),(pull*9+sx*.0+ (sx if not pull else 0),0,0),.45,R('#ffd0f0'))
    m.box('root',-3.4,-2.6,-1.5,2.6,5.2,3,Cl('#3a2450')); m.box('root',-4,-1.2,-1.8,1.2,2.4,3.6,P.but(kind='crystal'))
    if pull: seg(m,'root',(pull*9,0,0),(pull*9-19,0,0),.7,Wd('#c8a878')); m.box('root',pull*9-21,-.9,-.9,2.6,1.8,1.8,P); [m.box('root',pull*9-2.6,-1.5+i*2.6,-.3,3,.5,.6,Mat('#ffffff')) for i in (0,1)]; [ring(m,pull*9-20-j*1.6,0,2+j,10,.5,.4,P.but(alpha=170)) for j in range(int(pull*2)) if 0]
    return m
def capacitor():
    m=W('cap'); s=Mt('#505e70'); d=Mt('#2a3440'); Y=R('#ffb030'); c=Mt('#c8744a')
    haft(m,-9,0,Cl('#20262e'),1.7,c); m.box('root',-1.5,-11,-1.5,3,2.4,3,Y); m.box('root',-4.4,-.4,-2,8.8,3.4,4,d); m.box('root',-2.8,.4,-2.4,5.6,1.8,4.8,Y)
    for x in (-2.6,1.6): m.box('root',x,3,-.7,1.1,19,1.4,s)
    m.box('root',-1,3,-.35,2,18,.7,Mat('#ffd070',glow=1,alpha=180,rough=.8)); m.box('root',-2,21.4,-.6,4,1.4,1.2,s); m.box('root',-1.1,22.6,-.5,2.2,2.6,1,Y)
    for i in range(5): m.box('root',-3.1,5+i*3.4,-1.2,6.2,1.1,2.4,c if i%2 else d)
    for x in (-3.4,2.7): m.box('root',x,4.6,-.4,.7,16,.8,Mat('#e8f0f8',glow=.2))
    return m
def shadefang():
    m=W('shade'); g=Mat('#2f5a4a',kind='scales',edge=0); e=Mat('#9af0c0',glow=.7); b=Mat('#d8e8d0',rough=.4)
    haft(m,-7,0,Mat('#26382e',kind='scales'),1.6,b); path(m,'root',[(0,-7,0),(1.4,-9.6,0),(.2,-11.6,0),(-1.6,-10.4,0)],1.4,.8,g,e); m.box('root',-2.6,-.4,-1.5,5.2,2.6,3,g); m.box('root',-2,.4,-1.8,1.2,1.2,3.6,R('#ffe060')); m.box('root',.8,.4,-1.8,1.2,1.2,3.6,R('#ffe060'))
    blade(m,2,15,2.7,g,e,None,4.4,1,.6); [m.box('root',-1.9+i*.5,4+i*2.7,-.4,1.6,.9,.8,b,rot=(0,0,-24)) for i in range(4)]; return m
def whip():
    m=W('whip'); O=Mat('#1d1826',rough=.7,detail=on(all=V('#8a3ac8',1,.8))); T=Mat('#352846',rough=.6); G=R('#d070ff')
    haft(m,-9,1,O,2.1,T); m.box('root',-1.6,-11,-1.6,3.2,2.6,3.2,O); m.box('root',-.8,-10.4,-2,1.6,1.6,4,G); [path(m,'root',[(0,1,0),(3*s,2.4,0),(3.6*s,5,0)],1.3,.7,T,G) for s in (1,-1)]
    pts=[(0,1,0),(.8,6,0),(-1.6,10.6,0),(-1.2,15.4,.8),(2.6,18.4,1),(6.6,16.6,.6),(7.4,12.4,0),(4.8,9.6,-.6),(3.4,12.6,-.8)]
    path(m,'root',pts,2.3,.9,O,G); [m.box('root',pts[i][0],pts[i][1],pts[i][2],2.6-i*.22,1,2.6-i*.22,T,cen=True,rot=(0,0,20*i)) for i in range(1,8)]; [seg(m,'root',pts[i],(pts[i][0]+(2.2 if i%2 else -2.2),pts[i][1]+1.4,0),.6,G) for i in range(2,7)]; return m
def gunblade():
    m=W('gun'); s=Mt('#5a6270'); d=Mt('#2e333c'); O=R('#ff8a30'); w=Wd('#6a3e28'); br=Mt('#d0a040')
    m.box('root',-1.1,-8.6,-1.2,2.4,8,2.4,w,rot=(0,0,-14),pivot=(0,0,0)); m.box('root',-2,-1,-1.5,4.4,5.4,3,d); ring(m,0,2,1.7,6,1.7,3.8,br); m.box('root',-.5,1.5,-2.2,1,1,4.4,d); path(m,'root',[(1.6,-.6,0),(3.4,-1.6,0),(2.6,-4,0),(.6,-4.2,0)],.7,.7,br)
    m.box('root',.4,4.4,-1,2,14,2,s); m.box('root',.8,18.4,-.6,1.2,.6,1.2,O); m.box('root',2.3,5,-.5,.6,11,1,d); [m.box('root',.2,6+i*3,-1.2,2.4,.8,2.4,br) for i in range(4)]
    blade(m,3.6,20,2.2,Mt('#c4ccd8'),Mat('#ffd0a0',glow=.4),None,-.6); 
    for b in m.boxes[-24:]: pass
    m.box('root',-1.9,6,-.9,.7,9,1.8,O); return m
def glaive():
    m=W('glaive'); w=Wd('#5a3c28'); g=Mt('#d8a040'); s=Mt('#c8ced6'); F=Mat('#6e4a2c',kind='feather'); f2=Mat('#a87840',kind='feather'); e=Mat('#fff4d8',glow=.25)
    haft(m,-18,11,w,1.5,g); path(m,'root',[(0,-17.6,0),(.6,-20,0),(-.8,-22,0)],1.4,.8,g); m.box('root',-1.6,10,-1.6,3.2,2.2,3.2,g); blade(m,12,16,3,s,e,None,3.6,1,.6); path(m,'root',[(-.6,12,0),(-3.8,14.6,0),(-4,18,0)],1.5,.8,s,e)
    for i in range(5): m.box('root',-2.4+i*1.1,4.4-abs(i-2)*.4,-1.1+i%2*1.7,1.4,5.4,.4,F if i%2 else f2,rot=(0,0,(i-2)*13),pivot=(0,10,0))
    m.box('root',-.9,12.6,-1.4,1.8,1.8,2.8,R('#ffb040'),rot=(0,0,45)); return m
def cleaver():
    m=W('clv'); s=Mt('#5a6050'); G=R('#9dff4a'); Y=Mat('#d9b62c',rough=.4,detail=on(all=lambda p:[p.px(x,y,'#1d1d18') for x in range(p.w) for y in range(p.h) if (x+y)//3%2]))
    haft(m,-9,1,Wd('#3a3a30'),1.8,Y); m.box('root',-1.6,-11,-1.6,3.2,2.4,3.2,G); m.box('root',-2.4,.6,-1.5,4.8,2.2,3,s); m.box('root',-1.6,2.6,-.9,7,17,1.8,s.but(detail=on(all=V('#9dff4a',2,1)))); m.box('root',5.3,3.2,-.4,1,16,.8,Mat('#e4ffc0',glow=.7)); m.box('root',-1.8,3,-1.2,1.6,16.6,2.4,Y)
    for x in (-1.6,2): m.box('root',x,19.4,-.9,2.4,1.6+(x>0)*1.4,1.8,s)
    m.box('root',1.2,8,-1.5,3,3,3,s); m.box('root',1.8,8.6,-1.8,1.8,1.8,3.6,G,rot=(0,0,45)); [m.box('root',-2.7,5+i*4.6,-1.5,1.6,2.6,3,G.but(kind='crystal')) for i in range(3)]; return m
def dawnsaber():
    m=W('dawn'); g=Mt('#f0c850'); Lc=R('#fff2b0'); w=Mt('#fbf6e8')
    haft(m,-9,0,Cl('#f0e8d8'),1.5,g); m.box('root',-1.3,-11,-1.3,2.6,2.4,2.6,Cr('#ffd860',.9),rot=(0,45,0)); 
    for i in range(9): a=math.radians(180-i*22.5); seg(m,'root',(math.cos(a)*2,1+math.sin(a)*1.4,0),(math.cos(a)*(5.6 if i%2==0 else 4),1.4+math.sin(a)*(4.4 if i%2==0 else 3),0),1.1,g if i%2 else Lc)
    m.box('root',-2.2,0,-1.7,4.4,3,3.4,g); m.box('root',-1.1,.5,-2.1,2.2,2.2,4.2,Lc,rot=(0,0,45)); blade(m,3,21,2.5,w,Lc,R('#ffdf70'),-2.6); return m
def flail():
    m=W('flail'); d=Mt('#3c4250'); r=Mat('#c83a3a',kind='metal'); b=Mat('#3a6ac8',kind='metal'); s=Mt('#a8b0bc'); G=Mat('#8ac8ff',glow=.9)
    haft(m,-12,6,Wd('#4a3428'),1.8,d); m.box('root',-1.5,-14,-1.5,3,2.4,3,r); m.box('root',-1.6,6,-1.6,3.2,2.2,3.2,s)
    P_=[(0,8.6),(1.4,10.6),(3.2,12),(5,12.6),(6.6,11.8)]
    for i,(x,y) in enumerate(P_): m.box('root',x,y,0,1.9,1,(.6 if i%2 else 1.7),s,cen=True,rot=(0,0,40-i*18))
    x,y=8,6.6; m.box('root',x-3,y-3,-3,6,6,6,d); m.box('root',x-3.4,y-1.4,-3.4,3.2,2.8,6.8,r); m.box('root',x+.2,y-1.4,-3.4,3.2,2.8,6.8,b); m.box('root',x-1,y+2.6,-1,2,1.6,2,s)
    for dx,dy,dz in ((1,0,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)): seg(m,'root',(x+dx*3,y+dy*3,dz*3),(x+dx*5.2,y+dy*5.2,dz*5.2),1.2,s)
    [m.box('root',x+math.cos(a)*5.4,y+math.sin(a)*5.4,math.sin(a*2)*2,.8,.8,.8,G,cen=True) for a in (.8,2.4,4,5.5)]; return m
def kukri():
    m=W('kuk'); s=Mt('#7a9a80'); e=Mat('#b8ff70',glow=.8); g=Mat('#3f6a34',kind='scales')
    haft(m,-8,0,g,1.7,Mt('#c8b050')); m.box('root',-1.6,-10,-1.4,3.4,2.4,2.8,g); m.box('root',-.6,-9.4,-1.7,1,1,3.4,R('#ffe060')); m.box('root',-2.4,-.2,-1.3,4.8,1.5,2.6,Mt('#c8b050'))
    pts=[(0,1),(1,5),(3,8.6),(3.6,12),(2.4,16),(-.4,19.4)]; ws=[2.4,2.8,3.8,4.4,3.4,1.4]
    for i in range(5):
        a,b=np.array(pts[i]+(0,),float),np.array(pts[i+1]+(0,),float); d=b-a; n=np.array([d[1],-d[0],0])/np.linalg.norm(d); w=(ws[i]+ws[i+1])/2; L_=np.linalg.norm(d); c=(a+b)/2; z=math.degrees(math.atan2(-d[0],d[1])); m.box('root',c[0],c[1],0,w,L_+.7,1.1,s.but(edge=0,grad=0),rot=(0,0,z),cen=True); q=c+n*(w/2+.2); m.box('root',q[0],q[1],0,.8,L_+.5,.6,e,rot=(0,0,z),cen=True)
    [m.box('root',5+i*.4,7.4-i*2.4,-.4,.8,1.4,.8,R('#9aff50')) for i in range(3)]; return m
def staff():
    m=W('staff'); b=Mat('#6a4a30',kind='bark'); L_=Mat('#5aa83a',rough=1,cell=1); F=Mat('#ff8ac0',rough=.6); G=R('#d8ff70'); t=Mat('#c8b080')
    path(m,'root',[(.6,-17,0),(-.5,-9,.3),(.5,-1,0),(-.4,7,-.3),(0,13,0)],1.9,1.7,b); path(m,'root',[(0,12,0),(3.6,14,0),(5,17.6,0),(3.4,21,0),(.6,21.4,0)],1.7,.9,b); path(m,'root',[(0,12,0),(-3.4,14.4,0),(-4.4,18,0)],1.6,.9,b)
    m.box('root',-1.6,15.6,-1.6,3.2,3.6,3.2,Cr('#b0ff60',.9),rot=(20,45,0)); [seg(m,'root',(0,y,0),(s*2.4,y+1.6,0),.8,t) for y,s in ((-12,1),(-6,-1),(0,1),(5,-1),(9,1))]
    [m.box('root',x,y,z,2.6,.6,2.6,L_,rot=(20,i*40,r),cen=True) for i,(x,y,z,r) in enumerate(((5.6,17.8,0,30),(-5,18.6,0,-30),(3.8,22,0,10),(-1.6,3,1.4,20),(1.6,8,-1.4,-20),(5,13.6,1,-30)))]
    for dx,dy in ((0,0),(1.2,0),(-1.2,0),(0,1.2),(0,-1.2)): m.box('root',-4.6+dx,19.6+dy,0,1.2,1.2,1.2,(R('#ffe070') if not(dx or dy) else F),cen=True)
    return m
def quarry():
    m=W('qua'); r=Mat('#8a6a4a',kind='rock'); g=Mat('#6e7278',kind='rock'); o=Mt('#c8a050'); G=R('#ffb050')
    haft(m,-14,14,Wd('#5a4028'),1.9,o); m.box('root',-1.7,-16,-1.7,3.4,2.4,3.4,r); m.box('root',-3,11,-3,6,7.6,6,g); m.box('root',-3.4,13,-3.4,6.8,1.4,6.8,o); m.box('root',-9,11,-3.8,6.4,7.6,7.6,r.but(detail=on(all=V('#ffb050',1,.9)))); m.box('root',-10.4,12,-3,1.6,5.6,6,g)
    for i in range(5): m.box('root',2.8+i*1.9,13.2-i*i*.32,-1.7+i*.25,2.2,3.4-i*.5,3.4-i*.5,(g if i<4 else o),rot=(0,0,-i*9))
    m.box('root',-1.3,13.6,-3.9,2.6,2.6,7.8,G,rot=(0,0,45)); return m
def packspear():
    m=W('pack'); w=Wd('#6a4a2c'); bo=Mat('#e8dcc0',rough=.4); fu=Mat('#8a7460',rough=1.3,cell=1); C=R('#7af0ff'); le=Mat('#5a3420')
    haft(m,-18,12,w,1.5,le); m.box('root',-1.8,9,-1.8,3.6,3.4,3.6,fu); m.box('root',-2.4,12,-2,4.8,4.4,4,bo); m.box('root',-1.6,10.4,-3,3.2,2.4,2.4,bo); [m.box('root',x,14,-2.3,1.2,1,.6,C) for x in (-1.8,.6)]; [m.box('root',x,16,-.6,1.5,2.6,1.4,bo,rot=(0,0,-x*8)) for x in (-2.4,.9)]
    blade(m,16.4,11.5,2.8,Mt('#b8c4cc'),Mat('#e0fbff',glow=.5),C,0,1.1,.6); [seg(m,'root',(s*1.2,10,0),(s*(2.4+i*.6),4.4-i*1.2,(i-1)*.8),.7,(le if i%2 else fu)) for s in (1,-1) for i in range(3)]; [m.box('root',s*2.9,2.4,-.4,.9,2.4,.9,bo,cen=True) for s in (1,-1)]; return m
def rapier():
    m=W('rap'); y=Mat('#e8a820',kind='metal'); k_=Mt('#241c14'); s=Mt('#d8d4c0'); G=R('#ffc040'); wi=Mat('#e8f4ff',alpha=140,rough=.8)
    haft(m,-8,0,k_,1.4,y); m.box('root',-1.4,-10.2,-1.4,2.8,2.6,2.8,y); path(m,'root',[(1.4,.4,0),(3.6,-1.4,0),(3.4,-5,0),(1,-7.6,0)],.8,.6,y); m.box('root',-2.6,-.3,-2.6,5.2,1.4,5.2,k_); m.box('root',-2,.9,-2,4,1.6,4,y); 
    for i in range(3): m.box('root',-1.2+i*.12,2.4+i*1.7,-1.2+i*.12,2.4-i*.3,1.7,2.4-i*.3,(k_ if i%2 else y))
    seg(m,'root',(0,7,0),(0,24,0),.95,s); seg(m,'root',(0,23.6,0),(0,26.4,0),.55,G); m.box('root',-.25,8,-.65,.5,14,1.3,G)
    for q in (1,-1): m.box('root',(.8 if q>0 else -6.8),2.2,-.2,6,2.8,.4,wi,rot=(0,0,24*q),pivot=(q,2.6,0)); m.box('root',(.8 if q>0 else -4.8),.6,.4,4,2,.4,wi,rot=(0,0,6*q),pivot=(q,1.6,0))
    return m
def recoil():
    m=W('rec'); p=Mat('#e85a8a',rough=.3); p2=Mat('#ff9ac0',rough=.3); s=Mt('#b0b8c4'); d=Mt('#4a5060')
    haft(m,-13,8,Mat('#3a3f4a',rough=.4),1.8,p); m.box('root',-1.6,-15,-1.6,3.2,2.6,3.2,p)
    for i in range(6): y=8+i*1.15; m.box('root',-1.9,y,-1.9,3.8,.6,3.8,s,rot=(0,i*30,5*(-1)**i))
    m.box('root',-1,8,-1,2,8,2,d); m.box('root',-4.8,14.8,-3.4,9.6,7.4,6.8,p); [m.box('root',x,14.2,-4,2.2,8.6,8,d) for x in (-5.4,3.2)]; [m.box('root',x,15,-3.4,2.4,7,6.8,p2) for x in (-7.6,5.2)]; m.box('root',-2,15.6,-3.8,4,5.6,7.6,p2); m.box('root',-1.1,17,-4.2,2.2,2.8,8.4,R('#fff0a0')); return m
def sickle():
    m=W('sic'); b=Mat('#d8d0bc',rough=.5); d=Mt('#2e4648'); G=R('#50f0d8')
    path(m,'root',[(.6,-13,0),(-.4,-5,0),(.4,3,0),(0,9,0)],1.7,1.6,Mat('#2c3a3c',kind='bark')); m.box('root',-1.8,8.4,-1.8,3.6,3.6,3.6,b); [m.box('root',x,9.8,-2.1,1.1,1.2,.6,G) for x in (-1.3,.3)]; m.box('root',-1,8.8,-2,2,.6,.4,Mat('#1a1a1a')); m.box('root',-1.2,-15,-1.2,2.4,2.4,2.4,G.but(kind='crystal'),rot=(0,45,0))
    pts=[(0,11.4),(3,15),(7,16.6),(11,15.2),(13.4,11.6),(13.6,7.4)]
    for i in range(5): a,c=pts[i]+(0,),pts[i+1]+(0,); seg(m,'root',a,c,2.4-i*.38,d); a2=(a[0]-.4,a[1]-1.3+i*.1,0); c2=(c[0]-.7,c[1]-1.2+i*.1,0); seg(m,'root',a2,c2,1.1-i*.1,G)
    [m.box('root',2+i*3,19-i%2*1.4,0,1,1,1,G.but(alpha=170),cen=True,rot=(i*20,45,0)) for i in range(4)]; return m
def scalehammer():
    m=W('sch'); b=Mt('#5a86c0'); w=Mt('#dfe8f4'); G=R('#70d0ff'); d=Mt('#34506e')
    haft(m,-13,12,Mat('#34506e',rough=.3,detail=on(all=lambda p:[p.rect(0,y,p.w//2+(y%8==0),1,'#dfe8f4') for y in range(0,p.h,2)])),1.8,b); m.box('root',-1.5,-15,-1.5,3,2.4,3,G)
    m.box('root',-9,10.6,-4.4,7.4,9.4,8.8,b); m.box('root',-9.6,11.4,-3.6,1.2,7.8,7.2,w); m.box('root',-1.8,12,-2.8,4,6.6,5.6,w); m.box('root',2,13,-2,3.2,4.6,4,b); m.box('root',5,13.9,-1.2,1.8,2.8,2.4,w); m.box('root',6.6,14.6,-.6,1,1.4,1.2,G)
    [m.box('root',-8+i*2.3,10.2,-4.7,.7,10.2,9.4,G) for i in range(3)]; m.box('root',-1,14,-3.2,2.2,2.6,6.4,G,rot=(0,0,45)); return m
def baton_():
    m=W('baton'); haft(m,-7,1,Mt('#2b2e36'),1.7,Mat('#15161a')); m.box('root',-1.6,.6,-1.6,3.2,1.4,3.2,Mt('#d8a93c')); m.box('root',-.8,2,-.8,1.6,17,1.6,Mt('#565d6b')); [m.box('root',-1.2,4+i*3.4,-1.2,2.4,1.2,2.4,R('#7dffe0')) for i in range(4)]; m.box('root',-1.3,18.6,-1.3,2.6,2.4,2.6,R('#c9fff2')); [seg(m,'root',(s*1.2,20,0),(s*2.6,22.6,0),.6,R('#7dffe0')) for s in (1,-1)]; return m
def spellquill():
    m=W('sq'); g=Mt('#e0b040'); wh=Mat('#f0ead8',kind='feather',rough=.4,edge=0,grad=0); bl=Mat('#22345e',kind='feather',edge=0,grad=0); A=R('#ffc24a')
    # nib up, plume below the hand
    m.box('root',-.65,-6,-.65,1.3,17,1.3,g); m.box('root',-1.5,9,-1.5,3,2,3,Mat('#5a2a1c')); m.box('root',-1.1,11,-.7,2.2,7,1.4,Mt('#d8b050')); m.box('root',-.7,18,-.5,1.4,3.4,1,A); m.box('root',-.3,12,-.9,.6,5,1.8,Mat('#2a1c10')); m.box('root',-.9,2,-.9,1.8,1.2,1.8,A)
    for i in range(12):
        h=1.6+3.6*math.sin((i+1)/13*math.pi); y=-5-i*1.15; q=wh if i<8 else bl; m.box('root',0,y,-.35,h,1.5,.7,q,rot=(0,0,-24),pivot=(0,y,0)); m.box('root',-h*.75,y,-.35,h*.75,1.5,.7,q,rot=(0,0,24),pivot=(0,y,0))
    seg(m,'root',(0,-5,0),(0,-19.6,0),.9,g); [m.box('root',x,14+i*2.6,0,.9,.9,.9,A,cen=True,rot=(45,45,0)) for i,x in enumerate((2.6,-2.6,2.2))]; return m
ALL=dict(bloodthorn_blade=bloodthorn,orbit_chakram=chakram,thunderhead_maul=maul,blur_daggers=daggers,glacier_halberd=halberd,rift_knife=riftknife,earthbreaker=earthbreaker,capacitor_blade=capacitor,shade_fang=shadefang,ember_scythe=scythe,symbiote_whip=whip,gunblade=gunblade,talon_glaive=glaive,duskblade=duskblade,isotope_cleaver=cleaver,dawn_saber=dawnsaber,lodestone_flail=flail,viper_kukri=kukri,thornbranch_staff=staff,quarry_maul=quarry,packleaders_spear=packspear,hourglass_blade=hourglass,stinger_rapier=rapier,event_horizon=horizon,coral_trident=trident,geode_blade=geode,recoil_hammer=recoil,reapers_sickle=sickle,scale_hammer=scalehammer,gavel_of_collections=gavel,master_key=masterkey,spellquill=spellquill,shock_baton=baton_,echo_bow=echobow)
if __name__=='__main__':
    new=[k for k,f in ALL.items() if f.__module__=='__main__']; cw,ch=270,330; c=7; s=Scene(cw*c+30,ch*4+60)
    for i,n in enumerate(new):
        q=ALL[n](); q.bone('w',(0,2,0),(0,0,-32)); 
        for b in q.boxes: b['bone']='w'
        x=15+cw*(i%c)+cw/2;y=40+ch*(i//c); s.add(q,x-5,y+ch/2+10,6.6,yaw=-24,pitch=-10,shadow=False); s.text(n,x,y+ch-14,16)
    s.save('p_weapons2.png')

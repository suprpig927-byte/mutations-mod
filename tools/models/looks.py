from kit import *
from mobs import on
GLOWF=lambda c,t:Mat(c,glow=1,rough=1,detail=on(all=lambda p:p.rect(0,0,p.w,max(1,p.h//3),t,1)))
def player(name,skin='#b98a68',shirt='#59616e',pants='#363a45',hair='#3a2a20',eye='#ffffff',iris='#3d5a80',eg=0,skinD=None,head=True,bodyD=None,legD=None):
    m=rig(Model(name)); sk=Mat(skin,rough=.35,detail=on(all=skinD) if skinD else None); sh=Mat(shirt,kind='cloth',rough=.3,detail=on(all=bodyD) if bodyD else None); pt=Mat(pants,kind='cloth',rough=.3,detail=on(all=legD) if legD else None)
    def face(p):
        if skinD: skinD(p)
        p.rect(0,0,16,4,hair);p.rect(0,4,2,3,hair);p.rect(14,4,2,3,hair);p.px(4,4,hair);p.px(5,4,hair);p.px(9,4,hair)
        for x in (3,10): p.rect(x,7,3,2,eye,eg)
        p.rect(5,7,1,2,iris,eg);p.rect(10,7,1,2,iris,eg); p.shade(7,9,2,2,.85); p.shade(5,12,6,1,.65)
    def side(p):
        if skinD: skinD(p)
        p.rect(0,0,p.w,5,hair); p.rect((0 if p.f=='r' else p.w-7),5,7,4,hair)
    def back(p): p.rect(0,0,16,11,hair)
    if head: m.box('head',-4,24,-4,8,8,8,sk.but(detail=on(f=face,l=side,r=side,b=back,u=lambda p:p.rect(0,0,16,16,hair))))
    m.box('body',-4,12,-2,8,12,4,sh)
    for b,x in (('rarm',4),('larm',-8)):
        m.box(b,x,12,-2,4,8,4,sk); m.box(b,x,18.6,-2,4,5.4,4,sh,inf=.15)
    for b,x in (('rleg',0),('lleg',-4)): m.box(b,x,0,-2,4,12,4,pt.but(detail=on(all=lambda p:(legD(p) if legD else None,p.rect(0,p.h-5,p.w,5,'#24262e') if p.f!='u' else None))))
    m.pose(rarm=(14,0,5),larm=(-14,0,-5),rleg=(-10,0,1),lleg=(10,0,-1),head=(0,-6,0)); m.sk=sk; m.base=len(m.boxes); m.eye=(eye,iris,eg); return m
def both(m,fn):
    n=len(m.boxes); fn(); m.mirror(n,SW)
V=lambda c,n=1,g=.9:(lambda p:p.veins(c,n,g))
def shadow():
    m=player('shadow','#4a4358','#2a2536','#1c1926','#15121e','#d9b8ff','#ffffff',1); D=Mat('#231c33',kind='cloth',rough=.6,alpha=235); W=Mat('#5b4488',alpha=120,rough=1)
    m.box('head',-4.6,24.5,-4.4,9.2,8.2,9.2,{'*':D,'f':None,'d':None}); m.box('head',-4.6,31,-5.6,9.2,1.7,2,D,rot=(14,0,0)); m.box('head',-1.8,29.8,4,3.6,3,3.4,D,rot=(-28,0,0))
    tatter=D.but(detail=on(all=lambda p:[p.clear(i,p.h-2-(i*7%9),1,12) for i in range(p.w)]))
    m.box('body',-5,3,2.6,10,20.5,.7,tatter,rot=(12,0,0),pivot=(0,23,2.6)); m.box('body',-4.7,21.6,-2.8,9.4,3,5.8,{'*':D,'d':None})
    both(m,lambda:(m.box('body',3.6,8,1.4,3.4,15,.7,tatter,rot=(8,40,6),pivot=(4,23,2)),[m.box('rarm',4.2+i*1.25,9,-2,.9,3.4,.9,Mat('#9a6bff',glow=.7),rot=(-10,0,0)) for i in range(3)]))
    for i in range(9): m.box('root',math.cos(i*.7)*7-1.4,.2+(i%3)*1.6,math.sin(i*.7)*6-1.4,2.8,2.8,2.8,W,rot=(i*30,i*50,0))
    return m
def radiation():
    v='#9dff4a'; m=player('rad','#8a9468','#4a4f3e','#33362c','#6b7a3a','#e8ff9a','#ffffff',1,V(v,1)); G=Mat(v,glow=1,rough=.4); st=Mat('#4b4f46',kind='metal'); Y=Mat('#d9b62c',rough=.4,detail=on(all=lambda p:[p.px(x,y,'#1d1d18') for x in range(p.w) for y in range(p.h) if (x+y)//3%2]))
    m.box('body',-3,15.5,-3.4,6,6,1.6,st); m.box('body',-1.9,16.6,-4,3.8,3.8,1,G,rot=(0,0,45)); 
    for i in range(3): m.box('body',-.7,18.3,-4.5,1.4,3.2,.8,Mat('#20241a'),rot=(0,0,i*120),pivot=(0,18.5,-4))
    m.box('body',-4.4,12.6,-2.4,8.8,1.6,4.8,Y)
    both(m,lambda:(m.box('body',1,13,2,2.6,9,2.6,G.but(kind='crystal',glow=.8)),m.box('body',.7,21.6,1.8,3.2,1.4,3.2,st),m.box('body',.7,12.4,1.8,3.2,1.4,3.2,st),m.box('rarm',3.7,12.6,-2.3,4.6,4,4.6,st.but(detail=on(all=lambda p:p.rect(0,3,p.w,2,v,1)))),m.box('rarm',4.4,23.6,-1.4,2.8,2.6,2.8,G,rot=(20,30,0)),seg(m,'body',(2.4,22.6,3.2),(4.6,24.6,1),1,Mat('#22241e'))))
    return m
def luminary():
    m=player('lum','#e8c9a0','#f0ead8','#cbb98e','#ffe9a8','#fff8d0','#ffd24a',1); G=Mat('#ffe27a',glow=1,rough=.3); W=Mat('#fff6d0',glow=.8,rough=.2); go=Mat('#e0b04a',kind='metal')
    for i in range(12):
        a=i*math.pi/6; r=7.4; m.box('head',math.cos(a)*r-.9,28+math.sin(a)*r-.9,4.6,1.8,1.8,.9,G,rot=(0,0,math.degrees(a)))
        if i%2==0: m.box('head',math.cos(a)*(r+2.4)-.5,28+math.sin(a)*(r+2.4)-1.6,4.6,1,3.2,.7,W,rot=(0,0,math.degrees(a)-90))
    m.box('body',-4.3,21.6,-2.5,8.6,2.8,5,go); m.box('body',-1.4,18.6,-3,2.8,2.8,1.2,G,rot=(0,0,45)); m.box('body',-.5,12.5,-2.6,1,6,.6,go); m.box('body',-4.3,12.2,-2.4,8.6,1.2,4.8,go)
    both(m,lambda:(m.box('rarm',3.7,12.4,-2.3,4.6,3,4.6,go),m.box('rarm',4,22.8,-2.6,5,1.8,5.2,go,rot=(0,0,-12)),[m.box('body',1.6+i*.5,20-i*2.4,2.6,8-i*1.6,1.2,.6,W,rot=(0,-24,24-i*20),pivot=(1.6,20-i*2.4,2.6)) for i in range(3)]))
    return m
def magnetar():
    m=player('mag','#b98a68','#5a2a30','#2e2a30','#5a5e66','#ffd0d0','#ff4a4a',1); st=Mat('#767d8a',kind='metal'); rd=Mat('#b8323c',kind='metal'); G=Mat('#ff5a5a',glow=1,rough=.3)
    m.box('body',-4.4,16,-2.8,8.8,8,5.6,st.but(detail=on(f=lambda p:(p.rect(8,5,2,8,'#b8323c'),p.rect(4,3,1,10,'#4a4f58'),p.rect(13,3,1,10,'#4a4f58'))))); m.box('body',-2.6,17.6,-3.6,1.5,4.4,1.2,rd);m.box('body',1.1,17.6,-3.6,1.5,4.4,1.2,rd);m.box('body',-2.6,20.6,-3.6,5.2,1.6,1.2,rd);m.box('body',-2.6,17,-3.7,1.5,1.4,1.3,Mat('#f0f4fa',rough=.2));m.box('body',1.1,17,-3.7,1.5,1.4,1.3,Mat('#f0f4fa',rough=.2))
    both(m,lambda:(m.box('rarm',3.8,20,-2.8,5.4,4.6,5.6,rd,rot=(0,0,-8)),m.box('rarm',4,18.8,-3,5.6,1.4,6,st,rot=(0,0,-8)),m.box('rarm',3.6,11.4,-2.5,4.8,4.6,5,rd),m.box('rarm',3.4,15.2,-2.7,5.2,1.2,5.4,st),m.box('head',3.9,26.4,-1.6,1.4,3.6,3.2,st),m.box('head',5.1,27.4,-.8,.6,1.6,1.6,G)))
    r=np.random.default_rng(4)
    for i in range(16):
        a=i*math.pi/8; q=10+r.random()*1.6; s=.9+r.random()*1.6; m.box('root',math.cos(a)*q,14+math.sin(a*2)*2.4+r.random(),math.sin(a)*q*.9,s,s*1.3,s*.7,(st if i%3 else rd),rot=tuple(r.random(3)*180),cen=True)
    return m
def venom():
    m=player('ven','#7ba04a','#3b4430','#2a3024','#2f5a24','#f4ff6a','#1c2410',1); sc=Mat('#4f8f36',kind='scales'); be=Mat('#c7d98a',kind='scales'); G=Mat('#b6ff3a',glow=.9,rough=.4); fa=Mat('#f3f0dc',rough=.2)
    m.box('head',-4.4,29.4,-4.4,8.8,3,8.8,sc); m.box('head',-3,24,-6.2,6,3.4,2.4,sc.but(detail=on(f=lambda p:p.rect(1,4,10,1,'#24381a')))); 
    both(m,lambda:(m.box('head',1.2,22.6,-6,1,2.6,.9,fa),m.box('head',3.6,25,-1,4.6,7,1,sc,rot=(0,24,-8),pivot=(3.6,28,0)),m.box('head',3.8,26,-.4,3.4,5,.6,be,rot=(0,24,-8),pivot=(3.6,28,0)),m.box('rarm',3.8,12.4,-2.2,4.4,6,4.4,sc),[m.box('rarm',4.1+i*1.4,9.6,-2,.9,3,.9,fa) for i in range(3)],m.box('body',1,19,2,2.6,3.4,2,G)))
    m.box('body',-2.4,12.2,-2.4,4.8,11.6,1,be); m.box('body',-4.3,21.4,-2.3,8.6,2.8,4.6,sc)
    path(m,'body',[(0,13,2),(0,8,5),(1,4,8),(3.5,2,11),(7,1.6,12),(9.5,3,10.5)],3,1,sc,G); return m
def verdant():
    m=player('verd','#8a6a48','#4e6a35','#4a3a28','#3f7a34','#d8ffb0','#3f8a3a',1); ba=Mat('#6a4a30',kind='bark'); le=Mat('#58a040',rough=1.2); fl=Mat('#ff8ac0',rough=.4,glow=.25); mo=Mat('#6f9a3e',rough=1.2)
    m.box('head',-4.8,29.6,-4.8,9.6,3.6,9.6,le); r=np.random.default_rng(2)
    for i in range(12): a=i*.52; m.box('head',math.cos(a)*4.6,31+r.random()*2.4,math.sin(a)*4.6,2.6,2.6,2.6,le,rot=tuple(r.random(3)*90),cen=True)
    for x,z in ((-3.8,-4.6),(3.6,-4.4),(0,4.8),(4.8,1)): m.box('head',x,33,z,1.7,1.7,1.7,fl,rot=(30,40,10),cen=True)
    both(m,lambda:(path(m,'head',[(2.4,32,1),(4.4,36,1.4),(4,39.4,.6)],1.4,.8,ba),seg(m,'head',(4.4,36,1.4),(7.4,37.6,1),.8,ba),m.box('rarm',3.7,12.2,-2.3,4.6,6,4.6,ba),m.box('rarm',3.8,21.4,-2.6,5,3.4,5.2,mo,rot=(0,0,-8)),[seg(m,'rarm',(8.2,13+i*2,-1+i),(10.4,14.6+i*2,-1.4+i),.9,ba) for i in range(3)],m.box('rleg',-.1,0,-2.2,4.4,5,4.4,ba),m.box('rleg',1,0,-4,1,1,2.4,ba,rot=(0,20,0)),m.box('rleg',2.8,0,-3.8,1,1,2.2,ba,rot=(0,-20,0))))
    for i in range(7): m.box('body',-4.4+i*1.2,12.6+i*1.5,-2.8,1.5,1.7,1,(fl if i==4 else le),rot=(0,0,35))
    m.box('body',-4.4,12,-2.4,8.8,1.6,4.8,ba); return m
def earthshaper():
    m=player('earth','#a07c5c','#6a5a48','#4a4036','#3a2c22','#ffd08a','#8a5a2a',1); R=Mat('#80766a',kind='rock'); D=Mat('#6b4c34',kind='rock'); G=Mat('#ffa04a',glow=.9,rough=.4); gr=Mat('#6fa03e',rough=1.1)
    m.box('body',-4.6,15,-3,9.2,8.6,6,R.but(detail=on(f=V('#ffa04a',2,.95)))); m.box('body',-3,12,-2.7,6,3.4,5.4,D)
    both(m,lambda:(m.box('rarm',3.8,19.6,-3.4,6,5.2,6.8,R,rot=(8,12,-10)),m.box('rarm',4.6,24,-2.6,4.8,1.2,5.2,gr,rot=(8,12,-10)),m.box('rarm',3,9.4,-3.2,6,7,6.4,R.but(detail=on(all=V('#ffa04a',1,.95)))),m.box('rarm',7.6,12,-2,2.4,3,3,D,rot=(20,20,30)),m.box('rleg',-.3,0,-2.6,4.8,5.6,5.2,R),m.box('body',2,21,2,3,5,3,R,rot=(-24,0,-16))))
    m.box('body',-1.6,20,2.2,3.2,6.4,3,R,rot=(-26,0,0)); m.box('head',-4.3,30.6,-4.3,8.6,1.8,8.6,D); return m
def beastcaller():
    m=player('beast','#a87a56','#6a4a30','#4a3626','#5a3a22','#ffe08a','#5a3a10',1,skinD=None); fu=Mat('#8a6238',rough=1.4,cell=1); lf=Mat('#cdb088',rough=1.2,cell=1); bo=Mat('#e8dfc8',rough=.4); le=Mat('#4a3020',rough=.5); rd=Mat('#c0392b',rough=.4)
    m.box('head',-4.6,29.4,-4.8,9.2,3.6,9.4,fu); m.box('head',-2.4,29.6,-8,4.8,2.8,3.6,fu); m.box('head',-1.2,31.4,-8.5,2.4,1.2,1.2,Mat('#1d1512'))
    for i in range(4): m.box('head',-2+i*1.2,28.6,-7.6,.6,1.3,.6,bo)
    both(m,lambda:(m.box('head',2.2,32.6,-1.6,2.6,3,1.4,fu,rot=(0,0,-12)),m.box('head',2.8,32.8,-1.9,1.4,1.8,.6,Mat('#d99a8a'),rot=(0,0,-12)),m.box('head',1.6,31,-7.2,1,1,.8,Mat('#ffcf4a',glow=.9)),m.box('head',4.2,24,-3.6,1,6.4,7.4,fu),m.box('rarm',3.6,20.6,-2.9,5.4,4.2,5.8,lf,rot=(0,0,-8)),m.box('rarm',3.8,11.8,-2.3,4.4,3.4,4.4,le),m.box('rarm',3.7,15,-2.4,4.6,1.2,4.6,lf),[m.box('rarm',4.2+i*1.3,9.6,-2.2,.8,2.8,.8,bo,rot=(-12,0,0)) for i in range(3)],m.box('rleg',-.2,0,-2.4,4.5,5.6,4.7,fu),m.box('head',4.7,26,-4.2,.6,.8,1.4,rd)))
    m.box('body',-5,8,2.2,10,16,1.6,fu.but(detail=on(all=lambda p:[p.clear(i,p.h-1-(i*5%5),1,6) for i in range(p.w)])),rot=(8,0,0),pivot=(0,24,2))
    for i in range(7): x=-3.6+i*1.2; m.box('body',x-.35,20.6-abs(3-i)*-.7-1,-2.8,.8,2,.8,(rd if i==3 else bo),rot=(0,0,(i-3)*8))
    m.box('body',-4.3,12.4,-2.4,8.6,1.8,4.8,le); return m
def chrono():
    m=player('chrono','#c8a080','#2c4a58','#22303a','#d8e8ec','#bff8ff','#2a8aa0',1); br=Mat('#d0a040',kind='metal'); G=Mat('#7af0ff',glow=1,rough=.3); wh=Mat('#eef4f0',rough=.15)
    def dial(p):
        for i in range(12): a=i*math.pi/6; p.px(p.w/2+math.cos(a)*(p.w*.38),p.h/2+math.sin(a)*(p.h*.38),'#23343c')
        p.rect(p.w//2,3,1,p.h//2-2,'#23343c');p.rect(p.w//2,p.h//2,4,1,'#c0392b')
    m.box('body',-3.4,15.4,-3.2,6.8,6.8,1.4,br); m.box('body',-2.8,16,-3.7,5.6,5.6,.8,wh.but(detail=on(f=dial)))
    for i in range(8): a=i*math.pi/4; m.box('body',math.cos(a)*3.9,18.8+math.sin(a)*3.9,-2.7,1.4,1.4,1.2,br,rot=(0,0,math.degrees(a)),cen=True)
    for k,(r,n,rx,rz) in enumerate(((10.5,20,14,10),(8.8,16,-26,-14))):
        R=rotm((rx,0,rz))
        for i in range(n):
            a=i*2*math.pi/n; q=R@np.array([math.cos(a)*r,0,math.sin(a)*r]); m.box('root',q[0],17+q[1],q[2],1,1,1.9 if i%4 else 3,(G if i%4 else br),rot=(rx,-math.degrees(a),rz),cen=True)
    both(m,lambda:(m.box('rarm',3.7,12,-2.3,4.6,3.6,4.6,br),m.box('rarm',5,12.8,-2.9,2,2,.8,G),m.box('rarm',3.9,22.6,-2.5,4.8,2,5,br,rot=(0,0,-10)),m.box('head',3.8,27,-4.6,1,3,3,br)))
    m.box('head',.9,26.9,-4.9,3,3,1,br); m.box('head',1.5,27.5,-5.2,1.8,1.8,.6,G); return m
def swarm():
    m=player('swarm','#c09050','#3a3022','#2a241a','#2a2016','#ffb020','#1a1208',.8); am=Mat('#e8a820',rough=.6,detail=on(all=lambda p:[p.rect(0,y,p.w,2,'#241a10') for y in range(3,p.h,6)])); ho=Mat('#f0b430',glow=.35,rough=.5,detail=on(all=lambda p:[p.rect(x+(y//4%2)*2,y,3,3,'#8a5a10') for y in range(1,p.h,4) for x in range(1,p.w,5)])); bk=Mat('#241c14',kind='metal'); wi=Mat('#e8f4ff',alpha=130,rough=.8)
    both(m,lambda:(m.box('head',.6,26.6,-4.9,3.2,3.4,1.4,Mat('#a3301a',kind='scales',glow=.5)),path(m,'head',[(1.6,32,-3),(2.6,35.4,-4.6),(3.8,36.8,-7)],.9,.7,bk,Mat('#ffb020',glow=.8)),m.box('rarm',3.7,19.8,-2.6,5,4.8,5.2,ho,rot=(0,0,-6)),m.box('rarm',3.8,12,-2.2,4.4,5,4.4,bk),m.box('body',1,13,2.8,9,9,.5,wi,rot=(0,-30,24),pivot=(1,20,2.8)),m.box('body',1,8,3,7,8,.5,wi,rot=(0,-26,-10),pivot=(1,16,3))))
    m.box('body',-4.3,17,-2.5,8.6,7,5,ho); m.box('body',-2.8,8,2,5.6,7.4,5,am,rot=(-26,0,0),pivot=(0,15,2)); m.box('body',-.6,5.6,6.6,1.2,3.4,1.2,bk,rot=(-26,0,0)); r=np.random.default_rng(8)
    for i in range(22):
        a=r.random()*6.3;q=8+r.random()*4; x,y,z=math.cos(a)*q,8+r.random()*24,math.sin(a)*q; m.box('root',x,y,z,1.3,.9,.9,am.but(detail=on(all=lambda p:p.rect(1,0,1,2,'#241a10'))),cen=True,rot=(0,r.random()*360,0)); m.box('root',x,y+.7,z,.8,.2,1.8,wi,cen=True,rot=(0,r.random()*360,0))
    return m
def graviton():
    m=player('grav','#7a6aa0','#2a2244','#1c1830','#c8b8ff','#ffffff','#a070ff',1,V('#a070ff',1)); vo=Mat('#0c0818',rough=.2); G=Mat('#a878ff',glow=1,rough=.3); ro=Mat('#544a6e',kind='rock')
    m.box('body',-2.4,16.4,-3.2,4.8,4.8,1.6,vo); 
    for i in range(12): a=i*math.pi/6; m.box('body',math.cos(a)*3.1,18.8+math.sin(a)*3.1,-3.2,1.3,1,1,G,rot=(0,0,math.degrees(a)+90),cen=True)
    both(m,lambda:(m.box('rarm',3.7,12.2,-2.3,4.6,4,4.6,Mat('#3a3058',kind='metal',detail=on(all=lambda p:p.rect(0,3,p.w,1,'#a878ff',1)))),m.box('rarm',4,21.8,-2.4,4.8,2.6,4.8,Mat('#3a3058',kind='metal'),rot=(0,0,-8))))
    r=np.random.default_rng(3); R=rotm((18,0,-14))
    for i in range(15):
        a=i*2*math.pi/15; q=10.5+r.random()*2; P_=R@np.array([math.cos(a)*q,0,math.sin(a)*q]); s=1+r.random()*2; m.box('root',P_[0],17+P_[1],P_[2],s,s,s,(G if i%5==0 else ro),rot=tuple(r.random(3)*180),cen=True)
    for i in range(5): m.box('root',-5+i*2.6,-1.6-(i%2),-2+i%3*2,1.6,1.6,1.6,ro,rot=(i*30,i*40,0))
    return m
def tidecaller():
    m=player('tide','#5fa0b8','#1f5a78','#173f58','#174a5a','#c8fff4','#0f6a8a',1,V('#7af0e0',1,.6)); sc=Mat('#2f8a9a',kind='scales'); fi=Mat('#48c8c0',alpha=190,rough=.6,detail=on(all=lambda p:[p.rect(x,0,1,p.h,'#1f6a78') for x in range(1,p.w,4)])); co=Mat('#ff7a6a',rough=.9); pe=Mat('#e8fff8',glow=.7,rough=.2); wa=Mat('#58b8ff',alpha=125,rough=.8)
    m.box('head',-.4,31,-3.6,.8,5,8.4,fi); 
    both(m,lambda:(m.box('head',3.9,25.4,-1.4,4.4,5,.6,fi,rot=(0,28,14),pivot=(4,28,-1)),m.box('head',4,26.4,.6,3,3.6,.6,fi,rot=(0,40,-4),pivot=(4,28,1)),m.box('rarm',7.8,12.6,-.3,3.6,6.4,.6,fi,rot=(0,0,-10)),m.box('rarm',3.8,12,-2.2,4.4,5.6,4.4,sc),m.box('rarm',3.9,21.8,-2.6,4.9,2.8,5.2,co,rot=(0,0,-8)),seg(m,'rarm',(6,24.4,0),(7.4,27.6,.6),1.1,co),seg(m,'rarm',(7.2,24,.8),(9.4,26,1),1,co),m.box('rleg',3.8,2,-.3,2.6,6,.6,fi)))
    m.box('body',-4.3,20.8,-2.5,8.6,3.4,5,sc); m.box('body',-1.2,20.6,-3.1,2.4,2.4,1.2,pe)
    pts=[]
    for i in range(17): a=i*.62; pts.append((math.cos(a)*(8.6+i*.12),3+i*1.35,math.sin(a)*(8.6+i*.12)))
    path(m,'root',pts,2.6,1.3,wa); return m
def crystalline():
    m=player('crys','#b088d0','#5a3f78','#3f2f58','#8a5ab8','#ffffff','#e070ff',1); A=Mat('#c07af0',kind='crystal',glow=.25); B=Mat('#e8c0ff',kind='crystal',glow=.45)
    m.box('body',-4.4,14,-2.7,8.8,10,5.4,A); m.box('body',-1.6,17.6,-3.5,3.2,4.4,1.4,B,rot=(0,0,45)); m.box('head',.2,24,-4.3,4.1,8.3,8.6,A.but(detail=on(f=lambda p:p.rect(2,7,3,2,'#ffffff',1))))
    both(m,lambda:([m.box('rarm',4.4+i*1.6,22,-1.6+i*.8,2,h,2,(B if i==1 else A),rot=(-8+i*12,20,-10-i*20),pivot=(5+i,22,0)) for i,h in enumerate((8,6.4,4.6))],m.box('rarm',3.6,11.6,-2.4,4.8,6,4.8,A),m.box('rarm',7.6,13,-1,1.6,6,1.6,B,rot=(0,20,-26)),m.box('rleg',-.2,0,-2.3,4.5,5.4,4.6,A)))
    for x,h,r in ((-3,6,20),(0,9,0),(3,7,-18)): m.box('body',x-1.1,18,2,2.2,h,2.2,B,rot=(-34,20,r),pivot=(x,19,2))
    for x,h,r in ((1,4.6,6),(2.8,3.4,-14)): m.box('head',x-.8,31.4,-1,1.7,h,1.7,B,rot=(-10,30,r))
    return m
def elastic():
    m=player('ela','#f08ab8','#e85a9a','#5a2a4a','#c03a78','#ffffff','#7a1a4a',.2); K=Mat('#f590c0',rough=.12,grad=2); Q=Mat('#c8407e',rough=.12); W=Mat('#ffe0f0',rough=.1)
    m.boxes=[b for b in m.boxes if b['bone'] not in('rarm',)]
    pts=[(6,22,0),(9.6,21,-1),(12,17.6,-2),(11.4,13.6,-3),(8.4,12.4,-5),(7,14.6,-8),(8.4,17.6,-10)]; path(m,'body',pts,3.6,2.8,K); 
    for i in (1,3,5): a,b=np.array(pts[i]),np.array(pts[i+1]); seg(m,'body',a+(b-a)*.35,a+(b-a)*.6,4,Q)
    m.box('body',8.4,18.6,-10.6,5.6,5.6,5.6,K,cen=True); [m.box('body',6.4+i*1.4,18.4,-13.7,1.2,3,1,W,cen=True) for i in range(4)]
    m.box('body',-4.3,12,-2.4,8.6,12,4.8,K.but(detail=on(f=lambda p:[p.rect(0,y,p.w,2,'#c8407e') for y in (6,14)]))); m.box('body',-1.5,18,-2.9,3,3,.8,W)
    for b,x in (('larm',-8.2),): m.box(b,x,11.6,-2.2,4.4,3,4.4,Q);m.box(b,x,17,-2.2,4.4,1.4,4.4,Q)
    for b,x in (('rleg',-.2),('lleg',-4.2)):
        for i in range(3): m.box(b,x-.1,1+i*3,-2.3,4.6,1.4,4.6,Q)
    path(m,'head',[(0,32,0),(1,35,1),(-1,37.4,2.4),(1.6,39,4)],2.4,1.4,Q); return m
def soulbinder():
    m=player('soul','#8aa09a','#2a3436','#1d2426','#0f1416','#6affe8','#ffffff',1); bo=Mat('#dcd8c4',rough=.5); cl=Mat('#1c2a2c',kind='cloth',detail=on(all=lambda p:[p.clear(i,p.h-1-(i*5%7),1,8) for i in range(p.w)])); G=Mat('#4affe0',glow=1,rough=.6); wh=Mat('#4affe0',alpha=120,glow=.7,rough=1); st=Mat('#48525a',kind='metal')
    def mask(p): p.rect(2,4,5,5,'#0c1416');p.rect(9,4,5,5,'#0c1416');p.rect(4,6,2,2,'#4affe0',1);p.rect(10,6,2,2,'#4affe0',1);p.rect(7,9,2,2,'#0c1416');[p.rect(3+i*2,12,1,3,'#6a6656') for i in range(5)]
    m.box('head',-4.3,24.4,-4.9,8.6,7.6,1.2,bo.but(detail=on(f=mask))); m.box('head',-4.8,24,-4.4,9.6,8.8,9.4,{'*':cl.but(detail=None),'f':None,'d':None})
    m.box('body',-4.8,2.6,2.3,9.6,21,.8,cl,rot=(8,0,0),pivot=(0,23,2.4)); m.box('body',-2,15,-3.2,4,5.6,1.8,st); m.box('body',-1.4,15.8,-3.6,2.8,3.8,1.2,G)
    for i in range(3): m.box('body',-4.2,16+i*2.3,-2.5,8.4,.9,5,bo)
    both(m,lambda:(m.box('rarm',3.8,21,-2.8,5.2,3.6,5.6,bo,rot=(0,0,-10)),seg(m,'rarm',(8,24,0),(10,27,0),1.2,bo),[m.box('rarm',8+(i%2)*.1,20-i*1.8,-3,.6+(i%2)*.8,1.7,1.4-(i%2)*.8,st) for i in range(5)],m.box('rarm',3.8,12,-2.2,4.4,3,4.4,bo)))
    for i,(x,y,z) in enumerate(((-10,26,2),(10.5,21,3),(-9,13,-5))):
        m.box('root',x,y,z,3.2,3.4,3.2,G.but(detail=on(f=lambda p:(p.rect(1,2,2,2,'#06302c'),p.rect(4,2,2,2,'#06302c')))),cen=True); m.box('root',x,y-2.6,z+1,2.2,3,2.2,wh,rot=(30,0,0),cen=True); m.box('root',x,y-4.8,z+2.6,1.2,2.6,1.2,wh,rot=(40,0,0),cen=True)
    return m
def micro():
    m=player('micro','#c49a78','#d8e4ec','#3a5a78','#5a4030','#ffffff','#2a7ac0'); su=Mat('#3a86c8',kind='metal'); G=Mat('#6ae0ff',glow=1,rough=.3); gl=Mat('#a8ecff',alpha=95,rough=.4); st=Mat('#8b96a4',kind='metal')
    m.box('body',-4.3,12,-2.4,8.6,12,4.8,Mat('#e4ecf2',rough=.2,detail=on(f=lambda p:(p.rect(0,0,3,24,'#3a86c8'),p.rect(14,0,3,24,'#3a86c8'),p.rect(3,17,11,1,'#8b96a4')))))
    m.box('body',-1.8,17.4,-3,3.6,3.6,1.2,st); m.box('body',-1.1,18.1,-3.4,2.2,2.2,.8,G); m.box('body',-4.4,12.6,-2.6,8.8,1.6,5.2,su)
    m.box('head',-4.5,26.4,-5,9,3,1.6,st); both(m,lambda:(m.box('head',.4,26.7,-5.5,3.4,2.4,.9,G),m.box('rarm',3.7,12,-2.3,4.6,4,4.6,su.but(detail=on(all=lambda p:p.rect(0,3,p.w,2,'#6ae0ff',1)))),m.box('rarm',3.9,22,-2.4,4.8,2.4,4.8,su,rot=(0,0,-8)),m.box('rleg',-.2,0,-2.3,4.5,4.6,4.6,su),m.box('body',1,14,2,2.8,7,2.8,st),m.box('body',1.5,14.8,4.5,1.8,5.4,.8,G)))
    n=len(m.boxes); t=micro_mini(); 
    for q,(s,dx,dz) in enumerate(((.34,11.5,-5),)):
        for b in t.boxes:
            M,tt=t.xf(b['bone']); c=dict(b); c['o']=b['o']*s+np.array([dx,0,dz]); c['s']=b['s']*s; c['pivot']=b['pivot']*s+np.array([dx,0,dz]); c['bone']='root'; c['id']=900+len(m.boxes); m.boxes.append(c)
    m.box('root',7.3,-.1,-9.2,8.4,13.4,8.4,gl); return m
def micro_mini():
    return player('mini','#c49a78','#3a86c8','#3a5a78','#5a4030','#ffffff','#2a7ac0')
def tax_man():
    m=player('tax','#c8a284','#262b30','#1d2126','#1c1614','#ffffff','#2a6a3a'); su=Mat('#262d30',kind='cloth',rough=.25); gd=Mat('#e0b040',kind='metal'); gr=Mat('#1f7a48',kind='cloth',rough=.3); em=Mat('#3ae080',kind='crystal',glow=.5); wh=Mat('#ece8dc',rough=.2); pa=Mat('#e8dcb8',rough=.3,detail=on(all=lambda p:[p.rect(1,y,p.w-2,1,'#8a7a58') for y in range(2,p.h-1,2)]))
    m.box('body',-4.3,12,-2.5,8.6,12,5,su.but(detail=on(f=lambda p:(p.rect(6,0,5,12,'#ece8dc'),p.rect(7,1,3,11,'#1f7a48'),[p.rect(6-i//3,i,1,1,'#3a4448') for i in range(12)],p.rect(8,15,2,2,'#e0b040'),p.rect(8,19,2,2,'#e0b040')))))
    both(m,lambda:(m.box('body',.3,4,-2.8,4.4,9,.8,su,rot=(-5,0,4),pivot=(0,13,-2.6)),m.box('rarm',3.8,12.6,-2.2,4.4,11.4,4.4,su),m.box('rarm',3.7,11.8,-2.3,4.6,1.4,4.6,wh),m.box('rarm',7.8,14,-.5,.8,1.2,1.2,gd)))
    m.box('body',-4.8,3,2.2,9.6,10,.8,su,rot=(8,0,0),pivot=(0,13,2.4)); m.box('head',-5.6,31.4,-5.6,11.2,1.2,11.2,su); m.box('head',-4,32,-4,8,6.4,8,su); m.box('head',-4.2,32.4,-4.2,8.4,1.6,8.4,gr); m.box('head',-1,32.2,-4.8,2,2,.8,em)
    m.box('head',.9,27.2,-4.6,2.8,2.8,.8,gd); m.box('head',1.5,27.8,-4.9,1.6,1.6,.6,Mat('#d8fff0',glow=.6)); seg(m,'head',(3.6,27.4,-4.2),(4.8,23.6,-2.4),.4,gd)
    m.box('larm',-9.6,8,-6.4,3,8.4,7,gr); m.box('larm',-9.8,8.2,-6.2,.6,8,6.6,gd); m.box('larm',-9.2,8.4,-6.7,2.4,7.6,.6,pa); m.box('rarm',5.4,9,-5,1,6,1,gd,rot=(60,0,0)); m.box('rarm',4.6,8.6,-8.2,2.6,2.6,2.6,gd)
    for i in range(8): a=i*.8; m.box('root',math.cos(a)*(9+i%2*1.5),6+i*3.1,math.sin(a)*8.5,1.8,1.8,.5,gd.but(glow=.35),rot=(i*20,i*60,0),cen=True)
    return m
def landlord():
    m=player('land','#b8866a','#7a3a2a','#3a3028','#6a5a4a','#ffffff','#5a3a1a'); br=Mat('#8a4a38',kind='woodh',rough=.6); fu=Mat('#e0d0b0',rough=1.3,cell=1); gd=Mat('#dba83c',kind='metal'); wd=Mat('#7a5232',kind='wood'); ro=Mat('#a83a30',rough=.5,detail=on(all=lambda p:[p.rect(0,y,p.w,1,'#6a201c') for y in range(2,p.h,3)])); br2=Mat('#9a5a44',rough=.4,detail=on(all=lambda p:([p.rect(0,y,p.w,1,'#c8b8a0') for y in range(2,p.h,3)],[p.rect((x+(y//3%2)*2),y,1,2,'#c8b8a0') for y in range(0,p.h,3) for x in range(1,p.w,5)])))
    ct=Mat('#5a2c22',kind='cloth',rough=.3)
    m.box('body',-4.4,12,-2.6,8.8,12,5.2,ct.but(detail=on(f=lambda p:(p.rect(6,0,6,24,'#d8c8a0'),p.rect(8,3,2,2,'#dba83c'),p.rect(8,9,2,2,'#dba83c'),p.rect(8,15,2,2,'#dba83c'))))); m.box('body',-5,21,-3.2,10,4,6.6,{'*':fu,'d':None}); m.box('body',-1.6,20,-3.6,3.2,1,.8,gd)
    both(m,lambda:(m.box('body',.4,2.4,-2.9,4.4,10.4,.8,ct,rot=(-6,0,5),pivot=(0,12.6,-2.6)),m.box('rarm',3.8,13,-2.2,4.4,11,4.4,ct),m.box('rarm',3.5,11.8,-2.5,5,2.2,5,fu),
        m.box('rarm',3.4,23.6,-2.8,5.6,3,5.6,br2),m.box('rarm',2.8,26.4,-3.4,6.8,1.2,6.8,ro),m.box('rarm',3.8,27.4,-2.4,4.8,1.2,4.8,ro),m.box('rarm',5,28.4,-1.2,2.4,1,2.4,ro),m.box('rarm',5.4,24.4,-3.1,1.6,1.5,.6,Mat('#ffd86a',glow=1)),m.box('rleg',-.2,0,-2.3,4.5,5,4.6,Mat('#2a1c14',kind='metal'))))
    m.box('body',-5,2.4,2.4,10,11,.8,ct,rot=(9,0,0),pivot=(0,13,2.4)); m.box('head',-5,31,-5,10,1.2,10,ct); m.box('head',-4.2,32,-4.2,8.4,3.2,8.4,ct); m.box('head',-4.4,32,-4.4,8.8,1.2,8.8,gd)
    for i in range(4): seg(m,'body',(-4+i*.9,12.6,-3.2),(-4.6+i*1.1,8.6,-3.6),.6,gd); m.box('body',-4.9+i*1.1,7.6,-4,1.2,1.6,.5,gd)
    seg(m,'rarm',(6.2,20,-3.2),(6.2,-1,-3.2),1.2,wd); m.box('rarm',5,19.6,-4.4,2.4,2.4,2.4,gd); m.box('rarm',6.6,-1,-3.6,2.4,2.4,.8,gd); return m
NEW=[('Shadow',shadow),('Radiation',radiation),('Luminary',luminary),('Magnetar',magnetar),('Venom',venom),('Verdant',verdant),('Earthshaper',earthshaper),('Beastcaller',beastcaller),('Chrono',chrono),('Swarm',swarm),('Graviton',graviton),('Tidecaller',tidecaller),('Crystalline',crystalline),('Elastic',elastic),('Soulbinder',soulbinder),('Micro',micro),('Tax Man',tax_man),('Landlord',landlord)]
def sheet(title,items,cols,out,cw=300,ch=470,k=8.6,yaw=-26):
    rows=-(-len(items)//cols); s=Scene(cols*cw+40,rows*ch+80); s.text(title,s.W/2,38,30,'#ffffff')
    for i,(n,f) in enumerate(items): x=20+cw*(i%cols)+cw/2;y=80+ch*(i//cols); s.add(f() if callable(f) else f,x,y+ch-85,k,yaw=yaw); s.text(n,x,y+ch-24,21)
    s.save(out)
if __name__=='__main__': sheet('THE 18 NEW MUTATIONS: BODY LOOKS',NEW,6,'p_new18.png')

from conjurer import *
TC='#ff5aa8'; G_=lambda c=TC:GL(c); flesh=lambda c,n=2:Mat(c,rough=.6,detail=on(all=V(TC,n,.95)))
def T_eyes(m,x,y,z,w=1.5): eyes(m,x,y,z,'#ffd0e6',w)
def wolf():
    m=rig(Model('wolf')); F=fur('#4a4a56'); D=fur('#2a2a34'); C=flesh('#5a5a68')
    legs(m,(-2.8,2.8),(-6,6),7.6,2.4,D,D); m.box('root',-3.8,7,-8,7.6,7,16,C); m.box('root',-4.8,7,-10,9.6,8.8,6.6,F)
    for i in range(7): m.box('root',-.9,14.4-(i>2)*1,-9+i*2.6,1.8,4.6-i*.4,1.4,D,rot=(28,0,0),pivot=(0,14,-9+i*2.6))
    m.box('root',-3.6,12,-16.4,7.2,6.6,6.8,F); m.box('root',-1.9,12,-21,3.8,3.2,5,F); m.box('root',-2,10.8,-20,4,1.2,4,D); m.box('root',-.9,14.4,-21.5,1.8,1.2,.8,Mat('#101014')); T_eyes(m,2.3,15.4,-16.8)
    for s in(1,-1): m.box('root',s*2.4-1.1,18,-12.6,2.2,3.6,1.3,F,rot=(0,0,-s*10),pivot=(s*2.4,18,-12)); m.box('root',s*1.5-.35,11,-21.1,.7,1.8,.7,ivory())
    path(m,'root',[(0,12,7),(0,13,12),(1,10,17)],3,2.4,D); return m
def spider():
    m=rig(Model('spid')); B_=flesh('#2e2830',3); D=Mat('#1c181e',rough=.5)
    m.box('root',-3,6,-3,6,5,6,D); m.box('root',-5.6,5.6,2.6,11.2,9.4,12,B_); m.box('root',-3.8,5.6,-10,7.6,6.4,7.2,D)
    for x,y in((-2.8,9.8),(1.4,9.8),(-1.3,8.2),(.2,8.2),(-3.4,8),(2.4,8)): m.box('root',x,y,-10.5,1.3,1.2,.6,G_())
    for s in(1,-1):
        for i in range(4): z=-2+i*1.5; o=(i-1.5)*6; path(m,'root',[(s*2.6,8,z),(s*9,14.6,z+o*.6),(s*14.5,8,z+o*1.2),(s*16.5,0,z+o*1.5)],2,1,D); m.box('root',s*9-.7,14.4,z+o*.6-.7,1.4,1.4,1.4,G_())
        path(m,'root',[(s*1.6,6.4,-9.6),(s*2,3.6,-11.6)],1.1,.7,ivory())
    return m
def phantom():
    m=rig(Model('phan')); B_=flesh('#33406e',2); W=Mat('#4a5a96',alpha=225,rough=.5); O=12
    m.box('root',-2.8,O,-6,5.6,4,14,B_); m.box('root',-3.2,O+.4,-12.6,6.4,4,7,B_); T_eyes(m,2.1,O+2,-13); m.box('root',-2.4,O-.6,-13,4.8,1,3,ivory())
    for s in(1,-1):
        for (a,b_,w,z0) in((2.6,12,12,-5),(12,20,9,-3)):
            m.box('root',s*a if s>0 else -b_,O+2.4+(a>5)*3.4,z0,b_-a,.8,w,W,rot=(0,0,s*(20 if a<5 else 4)),pivot=(s*a,O+2.6+(a>5)*3.2,0))
        for i in range(3): path(m,'root',[(s*(4+i*6),O+4+i*1.6,-5),(s*(4.6+i*6.6),O+3+i*1.6,7-i)],.9,.5,G_())
    path(m,'root',[(0,O+2,8),(0,O+2.6,14),(0,O+4,20)],2.6,1.2,B_); m.box('root',-3,O+4,19,6,.8,3,W)
    for s in(1,-1): m.box('root',s*2.2-.6,O+4,-9,1.2,3.4,1.2,B_,rot=(-20,0,-s*18),pivot=(s*2.2,O+4,-9))
    return m
def ender():
    m=rig(Model('end')); B_=flesh('#1a1624',2); 
    for s in(1,-1): path(m,'root',[(s*1.6,17,0),(s*2,9,-1.2),(s*1.8,0,.4)],2,1.7,B_); path(m,'root',[(s*4.2,30,0),(s*6.4,21,-1),(s*6.6,12,-4.4)],2,1.6,B_); [m.box('root',s*6.6-1.1+i*.8,9.2,-5.2,.6,3,.6,G_()) for i in range(3)]
    m.box('root',-3.8,17,-2,7.6,14,4.2,B_); m.box('root',-4,31.6,-4,8,7.4,8,B_); m.box('root',-3.6,34,-4.4,2.6,1.2,.6,G_('#ff9aff')); m.box('root',1,34,-4.4,2.6,1.2,.6,G_('#ff9aff'))
    for i in range(12): a=i*1.9; m.box('root',math.cos(a)*(7+i%3*2),4+i*2.8,math.sin(a)*7,1.2,1.2,1.2,G_('#d86aff'),cen=True,rot=(i*20,i*30,0))
    return m
def blaze():
    m=rig(Model('blz')); R_=Mat('#e0901c',rough=.4,detail=on(all=V('#fff0a0',2,.9))); H=GLOWF('#ff7a20','#ffe27a')
    m.box('root',-3.4,8,-3.4,6.8,12,6.8,Mat('#4a2010',rough=.7,detail=on(all=V('#ff9a30',3,1)))); m.box('root',-4.2,21,-4.2,8.4,8.2,8.4,R_); m.box('root',-3,24.4,-4.6,2.2,1.6,.6,GL('#fff6d0')); m.box('root',.8,24.4,-4.6,2.2,1.6,.6,GL('#fff6d0'))
    for j,(y,r,n) in enumerate(((3,6,4),(10,9.6,5),(17,8.4,4))):
        for i in range(n): a=i*2*math.pi/n+j*.6; m.box('root',math.cos(a)*r,y+4,math.sin(a)*r,2.2,8.4,2.2,R_,cen=True,rot=(0,-math.degrees(a),(j-1)*10))
    for i in range(8): m.box('root',-3.4+(i*3%7),28.6+(i%3)*1.4,-3+(i*5%7),2,3.4,2,H,rot=(0,i*20,(i%3-1)*14),pivot=(0,29,0))
    for i in range(5): m.box('root',(i*1.7)%3-1.6,7-i*1.7,(i*2.3)%3-1.6,2.8-i*.4,2.4,2.8-i*.4,H,rot=(0,i*25,0))
    return m
def golem():
    m=rig(Model('gol')); I_=Mat('#b8b4ac',kind='metal',rough=.5,detail=on(all=V(TC,2,.9))); D=Mat('#6c6862',kind='metal'); Vn=Mat('#5a8a3a',rough=.9)
    for s in(1,-1):
        m.box('root',s*3.6-2.4,0,-2.8,4.8,13,5.4,D); m.box('root',s*11-2.8,20,-3.4,5.6,11,6.8,I_); m.box('root',s*11.4-2.4,8,-3.6,4.8,13,6,D); m.box('root',s*11.4-3.4,2.6,-4.4,6.8,7,7.6,I_)
        for i in range(3): m.box('root',s*12-2+i*1.7,30.4,-1,1.3,3+i%2*2,1.3,ivory())
    m.box('root',-8.6,18,-4.6,17.2,13,9.6,I_); m.box('root',-5,12,-3.2,10,7,6.4,D); m.box('root',-3.6,30,-6.6,7.2,8,6.6,I_); m.box('root',-1.1,31,-8.2,2.2,4,2,D); T_eyes(m,2,34.6,-7,1.6); m.box('root',-2,23,-5.2,4,4,.8,G_())
    for x,y,h in((-7,19,10),(5,18,7),(7.4,22,8)): m.box('root',x,y,-5.1,1,h,.6,Vn)
    return m
def guardian():
    m=rig(Model('gua')); B_=Mat('#4f8f82',rough=.5,detail=on(all=V(TC,1,.9))); S=Mat('#e08a4a',rough=.5); O=9
    m.box('root',-6.4,O,-6.4,12.8,12.8,12.8,B_); m.box('root',-3.2,O+3.6,-7,6.4,6,.9,Mat('#f4ece0')); m.box('root',-1.6,O+4.6,-7.5,3.2,4,.9,G_()); m.box('root',-.6,O+5.6,-7.9,1.2,2,.6,Mat('#180810'))
    for x in(-1,0,1):
        for y in(-1,0,1):
            for z in(-1,0,1):
                if abs(x)+abs(y)+abs(z)==2: c=np.array([x,y,z],float); p=np.array([0,O+6.4,0]); seg(m,'root',tuple(p+c*6),tuple(p+c*10.4),1.4,S)
    path(m,'root',[(0,O+6,6),(1.4,O+6.6,11),(-1,O+7.4,16),(0,O+8.6,21)],3.6,1.8,B_); m.box('root',-.5,O+4.6,20,1,9,5,S)
    for i in range(6): m.box('root',(i*5%19)-9,O+1+i*2.8,-9+(i*7%15),1.3,1.3,1.3,Mat('#c8f4ff',alpha=120,glow=.5))
    return m
def creeper():
    m=rig(Model('cre')); B_=Mat('#5aa050',rough=.8,cell=1,detail=on(all=V(TC,3,1))); D=Mat('#2f6a34',rough=.8)
    for x in(-2.3,2.3):
        for z in(-3.4,3.4): m.box('root',x-2,0,z-2,4,6,4,D)
    m.box('root',-4,6,-2.2,8,12.6,4.6,B_); m.box('root',-4.6,18.4,-4.6,9.2,8.8,9.2,B_)
    for s in(-1,1): m.box('root',s*2.3-1.2,22.4,-5,2.4,2.4,.7,G_())
    m.box('root',-1.1,19.6,-5,2.2,3,.7,G_()); m.box('root',-2.2,18.6,-5,1.2,2.4,.7,G_()); m.box('root',1,18.6,-5,1.2,2.4,.7,G_())
    for i in range(7): m.box('root',-3.6+(i*3%8),26.6,-3+(i*5%7),1,2+i%3,1,G_('#ffd24a'))
    for i in range(8): a=i*.8; m.box('root',math.cos(a)*8.6,6+i*2,math.sin(a)*8.6,.6,3.4,.6,GL('#a8e8ff'),cen=True,rot=(i*40,i*30,40))
    return m
def trans(back=False):
    m=player('trans','#c08a68','#3a3040','#2a2632','#2a1a28','#ffe0ee',TC,1,V(TC,2,.9),bodyD=V(TC,1,.7)); J=Mat('#2c2432',kind='leather',rough=.6); A_=fur('#4a4a56')
    m.box('body',-4.7,11.6,-2.7,9.4,12.6,5.4,{'*':J,'f':None}); m.box('body',-4.8,12,-2.9,2.6,12,.8,J); m.box('body',2.2,12,-2.9,2.6,12,.8,J); m.box('body',-4.8,11.4,-3,9.6,1.8,6,lc()); m.box('body',-1.1,11.2,-3.6,2.2,2.2,.9,G_())
    # one arm caught mid-change: a beast claw; the other scaled; a tail; one horn
    m.box('rarm',3.5,11,-2.9,5.4,9,5.8,A_); [m.box('rarm',3.8+i*1.5,7.4,-3.2,1.1,4.2,1.1,ivory(),rot=(-14,0,0)) for i in range(4)]; [m.box('rarm',8.2,12.4+i*2.2,-1.4,1.8,1.1,1.1,ivory(),rot=(0,0,24)) for i in range(3)]
    S=Mat('#3f8a78',rough=.4); m.box('larm',-8.4,11.8,-2.4,4.8,7,4.8,S); [m.box('larm',-9,12.6+i*1.7,-1.4+(i%2),1,1.4,1.6,G_()) for i in range(4)]
    path(m,'head',[(3,32,-2),(5.6,34.6,-1.6),(5.8,38,-3.4)],1.9,.9,ivory()); m.box('head',-4.9,30.6,-1.6,1.4,4.6,2.4,A_,rot=(0,0,14)); 
    for i in range(6): m.box('head',-3.6+i*1.3,31.6,-3+i%2*1.4,1.5,2.4+(i*3%4),1.7,Mat('#2a1a28',rough=.9),rot=(-12,0,(i-2.5)*7),pivot=(-3+i*1.3,31.6,0))
    path(m,'body',[(0,12.5,2.6),(1,9,7),(4,6.6,11),(8,8.4,14)],2.4,1.2,S,G_()); [m.box('body',-.6,14+i*2.7,2.6,1.2,1.6,2.4,ivory(),rot=(-20,0,0)) for i in range(4)]
    for i in range(7): a=i*.9; m.box('root',math.cos(a)*11,8+i*3.2,math.sin(a)*11,1.3,1.3,1.3,G_(),cen=True,rot=(i*30,i*40,0))
    m.pose(rarm=(20,0,10),larm=(-10,0,-10)); return m
def chimera():
    m=rig(Model('chi')); F=fur('#4a4a56'); I_=Mat('#b8b4ac',kind='metal',rough=.5,detail=on(all=V(TC,2,.9))); S=Mat('#3f8a78',rough=.4,detail=on(all=V(TC,1,.9))); W=Mat('#4a5a96',alpha=230,rough=.5); D=Mat('#1c181e',rough=.5); H=GLOWF('#ff5aa8','#ffd0e6')
    for s in(1,-1):
        path(m,'root',[(s*5.4,20,2),(s*7.6,12,-3.4),(s*6.4,6,3),(s*6.6,0,-1)],6,4.4,F); [m.box('root',s*6.6-2.6+i*2,0,-5.4,1.2,1.8,3.4,ivory()) for i in range(3)]
        path(m,'root',[(s*11,42,-2),(s*18,32,-5),(s*18,18,-13)],8,7.4,I_ if s>0 else S); [m.box('root',s*18-3.6+i*2.3,11,-17.6,1.4,6.4,1.8,ivory(),rot=(-24,0,0)) for i in range(4)]
        for i in range(3): path(m,'root',[(s*5,33-i*4,6),(s*(17+i*3),41-i*7,13),(s*(24+i*2),24-i*9,8)],2.2,1,D,G_())
        for i,(a,b_,z,w) in enumerate(((5,21,8,17),(20,38,10,13))): m.box('root',s*a if s>0 else -b_,44+i*11,z,b_-a,1,w,W,rot=(0,-s*12,s*(36-i*24)),pivot=(s*a,44+i*11,z))
        for i in range(3): path(m,'root',[(s*5,43,8),(s*(17+i*4),53+i*3,8+i*4),(s*(30+i*3),58+i*2,9+i*6)],1.3,.7,F)
        path(m,'root',[(s*4,57,-6),(s*9.6,62,-3),(s*10,69,-9)],3,1.4,ivory(),G_())
    m.box('root',-10,28,-6.4,20,17,13,F); m.box('root',-7.6,18,-4.6,15.2,11,10,S); m.box('root',-3.4,33,-7.2,6.8,6.8,1.2,G_()); m.box('root',-5.4,46,-14,10.8,11,12,F); m.box('root',-3.4,46,-20.6,6.8,5.4,7,F); m.box('root',-3.2,43.8,-19,6.4,2,6,D)
    for s in(1,-1): m.box('root',s*2.6-.6,43.8,-20.9,1.2,3.4,1.2,ivory()); m.box('root',s*3-1.2,52.4,-14.5,2.4,1.5,.7,G_('#ffe6f2')); m.box('root',s*4.4-.6,55,-14.4,1.4,1.1,.7,G_('#ffe6f2'))
    for i in range(8): m.box('root',-1.3,57-i*3,-4+i*1.7+3,2.6,5-i*.3,2.4,H,rot=(30,0,0),pivot=(0,57-i*3,0))
    path(m,'root',[(0,22,5),(0,14,14),(6,8,22),(16,10,28),(22,18,30)],6,2.6,S,H); return m
if __name__=='__main__':
    s=Scene(1900,1540); s.text('TRANSFORMER',950,40,34,'#ffffff')
    s.add(trans(),250,570,10.5,yaw=-28); s.text('Front',250,640,20); s.add(trans(),670,570,10.5,yaw=152); s.text('Back',670,640,20)
    s.add(chimera(),1400,585,6.6,yaw=-28,pitch=-10); s.text('Ultimate: Apex Chimera, every form at once',1400,640,20)
    for i,(f,n,t,k_) in enumerate(((wolf,'Wolf','fast, pounces',8.6),(spider,'Spider','climbs walls, shoots webs',7.8),(creeper,'Creeper','explodes and survives',8.4),(phantom,'Phantom','flies and swoops',7.6),(guardian,'Guardian','breathes underwater, laser',7.6),(golem,'Iron Golem','tough, hurls enemies',7),(blaze,'Blaze','hovers, throws fireballs',8.2),(ender,'Enderman','long reach, teleports',7))):
        x=250+(i%4)*467; y=1000+(i//4)*400; s.add(f(),x,y,k_,yaw=-32,pitch=-14); s.text(n,x,y+42,22,'#ffffff'); s.text(t,x,y+68,17,'#b8c4d4',bold=False)
    s.save('out/30_transformer.png')

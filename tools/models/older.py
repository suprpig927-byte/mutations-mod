from looks import *
def colossus():
    v='#5af0d0'; m=player('col','#8a939c','#4a525a','#3a4148','#5a626a','#c8fff2','#ffffff',1,V(v,1,.8)); st=Mat('#7d8892',kind='metal',rough=.5); dk=Mat('#4d565f',kind='metal'); C=st.but(detail=on(all=V(v,1,1))); G=Mat(v,glow=1,rough=.3); rv=Mat('#c0cad2',rough=.1)
    m.box('body',-5,15.6,-3.4,10,8.6,6.8,C); m.box('body',-4.6,12,-3,9.2,4,6,dk); m.box('body',-1.2,18.6,-3.9,2.4,2.4,1,G,rot=(0,0,45)); m.box('body',-4,23.4,-2.6,8,2.4,5.6,dk)
    m.box('head',-4.4,29.4,-4.5,8.8,3,8.8,st); m.box('head',-.7,31.8,-4.2,1.4,1.4,8.2,dk); m.box('head',-4.4,24,-4.6,8.8,2.2,5,dk)
    both(m,lambda:(m.box('rarm',3.6,18.8,-3.6,7,6.6,7.2,C,rot=(0,0,-6)),m.box('rarm',4.2,25,-2.6,5.4,1.2,5.2,dk,rot=(0,0,-6)),m.box('rarm',3.2,9.6,-3.4,6.2,7.4,6.8,C),m.box('rarm',3,15.4,-3.6,6.6,1.6,7.2,dk),[m.box('rarm',3.5+i*1.5,9,-3.9,1.2,2.4,1.2,rv) for i in range(4)],m.box('rleg',-.4,0,-2.8,5,6.6,5.6,C),m.box('rleg',.2,6,-3,3.8,2.8,1.8,dk),[m.box('body',3.4,16.6+i*3,-3.8,.9,.9,.6,rv) for i in range(3)]))
    for i in range(3): m.box('body',-1.2,14+i*3.4,3,2.4,2.6,2,G if i==1 else dk,rot=(-18,0,0))
    m.pose(rarm=(14,0,10),larm=(-14,0,-10)); return m
def cryo():
    v='#a8ecff'; m=player('cryo','#a8c4d8','#4a7a9a','#345a78','#e8f6ff','#ffffff','#5ad0ff',1,V('#e8fbff',1,.5)); I=Mat('#8fd8ff',kind='crystal',glow=.3); W=Mat('#e4f7ff',kind='crystal',glow=.4); sn=Mat('#f0f8ff',rough=.6)
    for x,h,rx,rz in ((-3.4,4,-4,18),(-1.3,6,-8,6),(1.3,7,-8,-6),(3.4,4.6,-4,-18)): m.box('head',x-.8,31.2,-3.4,1.6,h,1.6,W,rot=(rx,20,rz),pivot=(x,31,-3))
    m.box('head',-4.4,30.6,-4.4,8.8,1.6,8.8,sn); m.box('body',-4.5,15,-2.8,9,9,5.6,I); m.box('body',-4.8,21.6,-3.2,9.6,3,6.4,sn)
    both(m,lambda:([m.box('rarm',4+i*1.7,21,-1.8+i,2,h,2,(W if i==0 else I),rot=(-6+i*8,20,-8-i*22),pivot=(4.6+i,21.6,0)) for i,h in enumerate((9,7,5))],m.box('rarm',3.4,10.6,-2.8,5.2,7,5.6,I),m.box('rarm',5,8,-1.4,2,3.4,2,W),[m.box('rarm',4+i*1.5,9.4-i%2,2.4,.8,2.6,.8,W) for i in range(3)],m.box('rleg',-.3,0,-2.5,4.8,5,5,I),m.box('rleg',2.6,4,-2.8,1.4,3.6,1.4,W,rot=(0,0,-14))))
    for x,h,r in ((-2.4,8,16),(1,10,-8),(3.6,6,-26)): m.box('body',x-1,18,2.2,2,h,2,W,rot=(-32,20,r),pivot=(x,18,2.6))
    r=np.random.default_rng(5)
    for i in range(12): a=r.random()*6.3; m.box('root',math.cos(a)*10,4+i*2.3,math.sin(a)*9,.9,.9,.9,sn.but(glow=.6),rot=(45,45,i*20),cen=True)
    return m
def pyro():
    v='#ff8a20'; m=player('pyro','#4a2a20','#2c1a16','#22140f','#ff9a30','#fff0a0','#ff6a10',1,V(v,2,1),bodyD=V(v,2,1),legD=V(v,1,1)); R=Mat('#33221e',kind='rock',detail=on(all=V('#ffb040',1,1))); Fm=GLOWF('#ff7a18','#ffe27a'); H=GLOWF('#ffb030','#fff4b0')
    r=np.random.default_rng(11)
    for x in range(4):
        for z in range(4):
            h=3+r.random()*5+(1.5-abs(x-1.5))*1.6; m.box('head',-4+x*2.05,31.4,-3.9+z*2.05,1.9,h,1.9,(H if (x+z)%3==0 else Fm),rot=(-10-z*4,0,(1.5-x)*6))
    m.box('body',-4.6,16,-2.9,9.2,8,5.8,R)
    both(m,lambda:(m.box('rarm',3.7,19.6,-2.8,5.4,4.6,5.6,R,rot=(0,0,-8)),[m.box('rarm',4.2+i*1.7,23.4,-1.6+i,1.7,h,1.7,(H if i==1 else Fm),rot=(-16,0,-8-i*14)) for i,h in enumerate((4,6,4))],m.box('rarm',3.6,11.4,-2.6,4.8,5,5.2,R),[m.box('rarm',3.8+i*1.5,8.4-i%2*1.4,-2+i%2*2,1.4,4,1.4,(H if i==1 else Fm)) for i in range(3)],m.box('rleg',-.3,0,-2.4,4.7,5,4.8,R),m.box('rleg',4,1,0,1.4,5,1.4,Fm,rot=(0,0,-14))))
    for x,h,z in ((-3,9,8),(0,12,0),(3,8,-8)): m.box('body',x-1.1,15,2.2,2.2,h,1.8,Fm,rot=(-26,0,z),pivot=(x,16,2.4)); m.box('body',x-.6,14.6,3.4,1.2,h*.7,1.2,H,rot=(-26,0,z),pivot=(x,16,2.4))
    return m
def storm():
    v='#ffe04a'; m=player('storm','#a8a0b8','#3a3f5a','#2a2e44','#d8dcf0','#ffffff','#ffe04a',1); cl=Mat('#5a5f7a',rough=1.1); cd=Mat('#3f4460',rough=1.1); B=Mat(v,glow=1,rough=.1); cu=Mat('#c8744a',kind='metal'); r=np.random.default_rng(6)
    for i in range(17):
        a=i*.74; q=2+r.random()*4.6; s=3.4+r.random()*2.6; m.box('head',math.cos(a)*q,35.6+r.random()*2,math.sin(a)*q,s,s*.72,s,(cl if i%3 else cd),cen=True,rot=(0,i*30,0))
    def bolt(bone,p,L=B):
        path(m,bone,p,1.1,.6,L)
    bolt('head',[(5.4,35,-3),(7.6,31.5,-4),(6,29.6,-4.4),(9,25,-5)]); bolt('head',[(-5.6,35,-2),(-8,32,-3),(-6.6,30,-3.4),(-8.6,26.6,-4)])
    m.box('body',-4.4,19.4,-2.7,8.8,4.8,5.4,cu); path(m,'body',[(1.6,22.6,-3.2),(-.8,19.6,-3.2),(1,19,-3.2),(-1.4,14.6,-3.2)],1.3,.8,B)
    both(m,lambda:(m.box('rarm',3.8,21,-2.8,5.4,3.6,5.6,cl,rot=(0,20,-8)),m.box('rarm',5.4,23.6,-1.6,3.4,2.4,3.4,cd,rot=(0,40,-8)),m.box('rarm',3.7,11.6,-2.3,4.6,4.4,4.6,cu),[m.box('rarm',3.5,12.4+i*1.4,-2.5,5,.6,5,B) for i in range(2)],m.box('body',1.4,13,2,2,12,2,cu),m.box('body',1.1,24.6,1.7,2.6,2.6,2.6,B),bolt('rarm',[(6,11,0),(7.4,8.6,-1),(5.6,7,-1.4),(6.8,4.4,-2)])))
    return m
def host():
    m=player('host','#a88870','#3a3438','#2a262c','#2a2024','#ffffff','#7a3a9a'); O=Mat('#1d1826',rough=.7,spread=.9,detail=on(all=V('#8a3ac8',1,.75))); Oh=Mat('#2c2438',rough=.6); G=Mat('#d070ff',glow=1,rough=.3); T=Mat('#241c30',rough=.6); tip=Mat('#a050e0',glow=.7)
    m.box('head',-4.4,24,-4.4,4.2,8.6,8.8,O); m.box('head',-3.6,28,-5,2.2,1.6,.8,G); m.box('head',-2.2,30.6,-4.8,2.4,2,1,O); m.box('head',-1.4,26,-4.7,1.6,2,.7,O)
    m.box('body',-4.6,12,-2.7,7,12.2,5.4,O); m.box('body',1.8,19,-2.6,1.8,4.4,1,Oh); m.box('body',2,14,-2.6,1.4,3,1,Oh); 
    m.box('body',-2.4,17.6,-3.4,3,3,1.2,Oh); m.box('body',-1.6,18.4,-3.8,1.4,1.4,.8,G)
    m.box('larm',-8.6,9.6,-2.6,5,14.6,5.2,O); 
    for i in range(3): m.box('larm',-8.2+i*1.5,5.6-i%2,-2.8,1.1,4.6,1.2,T,rot=(-10,0,0)); m.box('larm',-8.1+i*1.5,4.4-i%2,-3.2,.8,1.6,.8,tip,rot=(-10,0,0))
    m.box('larm',-9.4,22,-2.8,5.6,3,5.6,Oh,rot=(0,0,10)); m.box('lleg',-4.4,0,-2.4,4.7,9,4.8,O); m.box('rarm',3.9,18,-2.3,2,3,4.6,O)
    for pts in ([(-3,22,3),(-7,27,7),(-12,30,6),(-14.6,27,1.6),(-13,24.6,-3)],[(-2.6,18,3),(-8,18,8),(-13,14,7),(-15,9.6,2.4),(-13.4,7.6,-2)],[(2,22,3),(5.6,28.6,7),(10,32,5),(12.6,30,.6),(11.6,28,-3)],[(1.6,17,3),(7,16,8),(11.6,11,6),(13,6.6,1.6),(12,5,-2)]): path(m,'body',pts,2.1,1,T,tip)
    return m
def wings():
    m=player('wing','#b98a68','#4a3a2c','#3a3028','#4a3020','#ffe9a0','#8a5a10',.6); f1=Mat('#4a3322',kind='feather'); f2=Mat('#6e4a2c',kind='feather'); f3=Mat('#a87840',kind='feather'); cr=Mat('#e2cfa4',kind='feather'); le=Mat('#5a3a24',rough=.5); ta=Mat('#e0a030',rough=.4)
    def wing(s):
        A=[(1.5,22,2.6),(8,28,5.4),(15,27,6.6),(20,23.6,6.4)]
        path(m,'body',[(x*s,y,z) for x,y,z in A],2.4,1.6,f2)
        for i in range(15):
            t=i/14; k=t*3; j=min(2,int(k)); a,b=np.array(A[j]),np.array(A[j+1]); q=a+(b-a)*(k-j); L_=9+t*9.5-max(0,t-.8)*18; ang=-4+t*46
            m.box('body',q[0]*s-1.05,q[1]-L_,q[2]+.4+i%2*.35,2.1,L_,.45,(f1 if t>.35 else f2).but(detail=on(all=lambda p:p.rect(0,p.h-3,p.w,3,'#2a1c12'))),rot=(6,0,ang*s),pivot=(q[0]*s,q[1],q[2]))
            m.box('body',q[0]*s-1,q[1]-L_*.52,q[2]-.5-i%2*.3,2,L_*.52,.45,(f3 if i%2 else f2),rot=(6,0,ang*.85*s),pivot=(q[0]*s,q[1],q[2]))
            if i<13: m.box('body',q[0]*s-1,q[1]-L_*.25,q[2]-1.1-i%2*.3,2,L_*.25,.45,(cr if i%3==0 else f3),rot=(6,0,ang*.7*s),pivot=(q[0]*s,q[1],q[2]))
    wing(1); wing(-1)
    m.box('body',-4.4,13,-2.6,8.8,1.4,5.2,le); seg(m,'body',(-4,23.4,-2.5),(4,13.4,-2.5),1.3,le); seg(m,'body',(4,23.4,-2.6),(-4,13.4,-2.6),1.3,le); m.box('body',-1,17.4,-3.2,2,2,.9,ta,rot=(0,0,45))
    both(m,lambda:(m.box('rarm',3.7,12,-2.3,4.6,4.4,4.6,le),[m.box('rarm',7.6,13+i*1.4,-1.6+i*.8,.5,4.6,1.4,(f3 if i%2 else f2),rot=(0,0,-24)) for i in range(3)],m.box('rleg',-.1,0,-2.2,4.3,3,4.4,ta),[m.box('rleg',.3+i*1.4,0,-4,.9,1.2,2.2,ta) for i in range(3)],m.box('body',3.4,22,-2,3,2.6,4.4,f3,rot=(0,0,-14))))
    m.box('head',-4.2,31.6,-2.6,8.4,1.4,7,f2); 
    for i in range(3): m.box('head',-2.6+i*1.9,31.6,2.8,1.5,1,4.4+i%2*1.4,f1,rot=(-22,0,0))
    return m
OLD=[('Colossus',colossus),('Cryo',cryo),('Pyro',pyro),('Stormcaller',storm),('Host',host),('Fierce Wings',wings)]
if __name__=='__main__': sheet('OLDER MUTATIONS, REWORKED',OLD,3,'p_older.png',cw=590,ch=560,k=11.2)

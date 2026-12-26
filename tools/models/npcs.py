from looks import *
gd=lambda:Mat('#e0b040',kind='metal'); le=lambda c='#5a3a24':Mat(c,rough=.5); st=lambda c='#7a828e':Mat(c,kind='metal'); cl=lambda c,**k:Mat(c,kind='cloth',rough=.4,**k)
hem=lambda c:on(all=lambda p:p.rect(0,p.h-2,p.w,1,c))
def coat(m,c,trim,L=9):
    M=cl(c,detail=hem(trim)); n=cl(c)
    m.box('body',-4.4,12,-2.5,8.8,12,5,n); both(m,lambda:(m.box('body',.3,12.6-L,-2.8,4.4,L+.6,.8,M,rot=(-5,0,4),pivot=(0,13,-2.6)),m.box('rarm',3.8,13,-2.2,4.4,11,4.4,n),m.box('rarm',3.7,12,-2.4,4.6,1.4,4.8,Mat(trim,rough=.3)))); m.box('body',-4.8,12.4-L,2.3,9.6,L+1,.8,M,rot=(8,0,0),pivot=(0,13,2.4))
def beard(m,c,L=5): m.box('head',-3.2,24.6-L,-5,6.4,L+1.4,1.6,Mat(c,rough=.9,cell=1)); m.box('head',-1.8,22.6-L,-4.9,3.6,3,1.4,Mat(c,rough=.9,cell=1))
def elder():
    m=player('elder','#8fa6b8','#4a3a6a','#33284a','#e8eef4','#d8f4ff','#6ad0ff',1,V('#7af0ff',1,.6)); coat(m,'#46367a','#7af0ff',11); beard(m,'#e8eef4',7); A=Mat('#c8b490',kind='bark'); C=Mat('#7af0ff',kind='crystal',glow=.8)
    both(m,lambda:(path(m,'head',[(2.6,31.6,1),(5,35,2),(5.4,39,1),(8,41.4,.4)],1.6,.9,A,C),seg(m,'head',(5.2,36.4,2),(8.4,36.8,2.4),1,A),m.box('rarm',3.7,22,-2.8,5.4,2.6,5.6,gd(),rot=(0,0,-10)))); m.box('body',-1.2,18.6,-3.3,2.4,2.4,1,C,rot=(0,0,45))
    seg(m,'rarm',(6.4,28,-3.4),(6.4,-1,-3.4),1.2,Mat('#6a4a30',kind='wood')); [m.box('rarm',6.4-1.6+i*1.1,27.4+(i%2)*1.4,-4,1.2,3.6,1.2,C,rot=(0,20,(1-i)*18)) for i in range(3)]; return m
def quarter():
    m=player('quart','#a87a56','#6a4a2a','#463a2a','#2a1a12','#ffffff','#40c070',1); lb=le(); G=Mat('#50e090',glow=.9)
    m.box('body',-4.6,12,-2.6,9.2,12,5.2,cl('#3f6a48')); m.box('body',-4.8,12.4,-2.9,9.6,2,5.8,lb); [m.box('body',-4.2+i*2.2,11.6,-3.8,1.8,2.4,1.4,le('#7a5232')) for i in range(4)]
    m.box('body',-5.4,12.6,2.6,10.8,13,5,le('#6e4c30')); m.box('body',-5.8,25.4,3,11.6,3,4,cl('#8a3a30')); m.box('body',-3,14,7.4,6,6,1.6,le('#8a6238')); seg(m,'body',(6,15,5),(6,28,5),1,st()); m.box('body',-7.4,14,3.4,2.2,5,3.4,Mat('#50e090',kind='crystal',glow=.5))
    n=len(m.boxes)   # extra pair of arms
    for s in (1,-1): path(m,'body',[(4.4*s,16.5,0),(8.8*s,14.4,-1.6),(8*s,16.4,-6)],3,2.6,m.sk); 
    m.box('body',5.6,16.6,-9.4,5,4,4,le('#8a6238')); m.box('body',-10.2,17.6,-8,4.6,.6,6,Mat('#e8dcb8')); m.box('head',-4.4,30.4,-4.6,8.8,2,9,cl('#3f6a48')); m.box('head',-4.4,30.4,-7,8.8,.8,3,cl('#3f6a48')); return m
def archivist():
    m=player('arch','#cfa888','#5a3a80','#3a2858','#d8d0e8','#ffffff','#b080ff',1); coat(m,'#5a3a86','#e8c860',11); E=Mat('#c090ff',glow=.9); pg=Mat('#f0e6c8',rough=.2,detail=on(all=lambda p:[p.rect(1,y,p.w-2,1,'#a89870') for y in range(1,p.h,2)])); bc=le('#6a2a3a')
    m.box('head',-1.2,29.4,-4.6,2.4,2,.9,Mat('#ffffff',glow=.6)); m.box('head',-.5,29.8,-4.9,1,1.2,.6,E); both(m,lambda:(m.box('head',.8,27.2,-4.7,2.8,2.4,.6,gd()),m.box('head',1.3,27.6,-4.9,1.8,1.5,.6,Mat('#e8f8ff',glow=.4))))
    m.box('body',-4.9,21.4,-3,9.8,4.6,6,{'*':cl('#7a52b0'),'d':None}); 
    for i,(x,y,z,r) in enumerate(((-10,25,1,20),(10.4,28,2,-30),(11,17,-3,14),(-11,14,-3,-24),(3,38,3,8))): m.box('root',x-2,y,z-.6,4,5,1.4,(bc,le('#2a5a4a'),le('#3a4a8a'))[i%3],rot=(-14,r,r*.6)); m.box('root',x-1.7,y+.3,z-.3,3.8,4.4,.8,pg,rot=(-14,r,r*.6))
    m.box('larm',-9.2,10,-7,6,.8,7,bc); m.box('larm',-8.9,10.8,-6.7,5.4,.8,6.4,pg); m.pose(larm=(38,0,-6)); return m
def keeper():
    m=player('keep','#7c98a0','#20303a','#18222a','#10181c','#80fff0','#ffffff',1,V('#50e8d8',1,.7)); coat(m,'#1e2a34','#50e8d8',10); T=Mat('#50e8d8',glow=.7,kind='crystal',alpha=170); I=st('#55606c')
    m.box('body',-3.6,13,2.8,7.2,11,5,T); m.box('body',-4,12,2.6,8,1.6,5.6,I); m.box('body',-4,23.6,2.6,8,1.8,5.6,I); m.box('body',-1.2,16,4.4,2.4,4,1.8,Mat('#1a3a38')); m.box('body',-1.6,20,4.2,3.2,2.4,2.2,Mat('#1a3a38'))
    m.box('head',-3.6,24.2,-6,7.2,3.6,2,I); both(m,lambda:(m.box('head',1.4,23.6,-7,2,2.4,2.4,I),path(m,'body',[(2.4,24.8,5),(5,27,2),(4,24.4,-4.4)],1,.9,Mat('#2a3a40')),m.box('rarm',3.6,12,-2.6,4.8,5,5.2,I))); m.box('head',-4.4,30,-4.5,8.8,2.8,9,cl('#1e2a34')); return m
def carto():
    m=player('carto','#b88a68','#2f568a','#4a3c2a','#6a4a30','#ffffff','#4aa0ff',1); coat(m,'#2f5a92','#e8dcb4',8); mp=Mat('#e8d8a8',rough=.4,detail=on(all=lambda p:(p.veins('#8a5a3a',2,0),p.px(p.w//2,p.h//2,'#d03030')))); W=Mat('#dfe9f4',kind='feather')
    m.box('head',-6,31,-6,12,1.2,12,le('#7a5636')); m.box('head',-4,32,-4,8,3,8,le('#7a5636')); m.box('head',-4.2,32,-4.2,8.4,1,8.4,le('#3a2618')); seg(m,'head',(3.6,33,1),(7,39,4),.9,W)
    for i in range(4): seg(m,'body',(-4+i*2.4,13,4+i%2),(-5+i*3,28+i%3*1.4,5),1.8,Mat('#e0cc94',rough=.4))
    m.box('body',-5,13.6,2.8,10,8,3.4,le()); m.box('root',-9,14.4,-10.4,16,.4,9,mp,rot=(24,0,0)); both(m,lambda:m.box('head',3.9,25.6,-1,1,5.4,3.4,W,rot=(0,20,-10))); m.pose(rarm=(52,0,2),larm=(52,0,-2)); return m
def cook():
    m=player('cook','#c08a64','#e8e4dc','#4a4440','#c85a2a','#ffffff','#ff9a30',1); ap=Mat('#f0ece2',rough=.3,detail=on(f=lambda p:([p.rect(p.r.integers(0,p.w),p.r.integers(4,p.h),2,1,'#b8603a') for _ in range(5)],p.rect(3,8,p.w-6,1,'#c0b8a8'))))
    m.box('body',-6,10.6,-4.6,12,12.4,8.4,cl('#c84a38')); m.box('body',-5,6,-5.2,10,16,.9,ap); m.box('body',-6.2,14.4,-4.9,12.4,1.2,9,Mat('#c0b8a8')); m.box('head',-4.6,31.2,-4.6,9.2,2,9.2,Mat('#f4f2ec',rough=.2)); [m.box('head',x,33,z,4.6,4.4,4.6,Mat('#f8f6f0',rough=.2)) for x in (-5.4,.8) for z in (-5.4,.8)]; m.box('head',-3.4,25.4,-5,6.8,1.6,1.4,Mat('#c85a2a',rough=1,cell=1))
    seg(m,'rarm',(6,11,-2),(6,11,-12),1,Mat('#8a6238',kind='wood')); m.box('rarm',4,10,-16,4,2.6,4,st('#50555c')); [m.box('rarm',5+i*.9,12.4,-14.4+i%2,1.2,3+i%2,1.2,GLOWF('#ff8a20','#ffe27a')) for i in range(2)]; seg(m,'larm',(-6,11,-2),(-6,19,-6),.8,Mat('#8a6238',kind='wood')); m.box('larm',-7.4,19,-7,2.8,3.4,1.4,Mat('#8a6238',kind='wood')); m.pose(rarm=(30,0,8),larm=(34,0,-10)); return m
def smith():
    m=player('smith','#8a5a40','#4a3a34','#2e2a2a','#1a1414','#ffd080','#ff8020',1); I=st('#6c747e'); H=Mat('#ff8a30',glow=.9,rough=.6)
    m.box('body',-5,12,-3,10,12,6,m.sk); m.box('body',-4.4,4,-3.6,8.8,18,.9,le('#4a3020')); m.box('body',-5.2,12.6,-3.3,10.4,1.6,6.6,le('#2a1c14')); beard(m,'#1a1414',4)
    m.box('rarm',3.4,17,-4,7.6,9,8,I); m.box('rarm',3.6,6,-3.6,7.2,11.4,7.2,st('#525a64').but(detail=on(all=V('#ff8a30',1,1)))); m.box('rarm',3.2,15.4,-4.2,8,2.2,8.4,gd()); m.box('rarm',4,3,-3.4,6.4,4,6.8,I); m.box('rarm',5.4,25,-1.6,2,4,2,st('#3a4048')); m.box('rarm',8,25,-1.6,2,3,2,st('#3a4048')); m.box('rarm',5.6,29,-1.4,1.6,1.4,1.6,H)
    seg(m,'larm',(-6,10.6,3),(-6,10.6,-9),1.2,Mat('#6a4a30',kind='wood')); m.box('larm',-9.4,8.6,-13,6.8,4.4,4.4,I); m.box('head',-4.4,29.4,-5,8.8,2.6,1.6,le()); both(m,lambda:m.box('head',.6,29.6,-5.8,3,2.2,1.2,Mat('#5a3a10',glow=.3))); m.pose(rarm=(20,0,8),larm=(30,0,-8)); return m
def healer():
    m=player('heal','#e0b898','#e8f0e4','#7a9a7a','#f0c860','#ffffff','#50d080',1); coat(m,'#eef4ea','#58c878',11); G=Mat('#80ffa8',glow=.8,alpha=170); L=Mat('#58a848',rough=1); 
    m.box('body',-1,17,-3,2,6,.8,Mat('#58c878')); m.box('body',-3,19,-3,6,2,.8,Mat('#58c878')); [m.box('head',math.cos(i*.7)*4.6,31.4,math.sin(i*.7)*4.6,2,1.4,2,(L if i%2 else Mat('#ff9ac8',glow=.2)),cen=True,rot=(0,i*40,0)) for i in range(9)]; m.box('head',-4.3,22,3.4,8.6,9,1.4,Mat('#f0c860',rough=.8))
    m.box('body',-7.8,8.6,-2,3.4,5,5,le('#7a9a6a')); seg(m,'body',(-6,13,0),(3.6,24,0),.9,le()); 
    for i in range(10): a=i*.63; m.box('root',math.cos(a)*9.4,8+i*1.6,math.sin(a)*8.6,1.3,1.3,1.3,G,rot=(45,45,0),cen=True)
    m.box('rarm',4.4,8.4,-3.6,4,4,4,G.but(alpha=255)); m.pose(rarm=(60,0,4)); return m
def beast():
    m=player('bh','#a07850','#5a6a3a','#4a3c2a','#3a2416','#ffffff','#c08a30',1); m.box('body',-4.5,12,-2.5,9,12,5,le('#7a5a38')); both(m,lambda:(m.box('rarm',3.7,20,-2.6,5,4.6,5.2,Mat('#cdb088',rough=1.2,cell=1)),m.box('rarm',3.7,12,-2.4,4.6,4,4.8,le()),m.box('head',3.6,29,-1,1.4,4.6,3,Mat('#8a6238',rough=1.2,cell=1),rot=(0,0,-20)))); path(m,'body',[(0,13,2),(1,9,6),(4,8,9),(8,10.6,10),(9,14.6,9)],2.4,1.6,Mat('#8a6238',rough=1.2,cell=1))
    f=Mat('#6a7a90',rough=1.1,cell=1); W=Mat('#dfe6ee',rough=1,cell=1); x=-11.4   # wolf cub with crystal horns
    m.box('root',x-2,3,-4,4.4,4.4,8,f); m.box('root',x-2.2,5.4,-8.4,4.8,4.6,4.8,f); m.box('root',x-1.2,5.6,-10.6,2.8,2,2.6,W); [m.box('root',x-2+i%2*3,0,-3.4+i//2*5.4,1.4,3.4,1.4,f) for i in range(4)]; seg(m,'root',(x,6.6,3.8),(x,9.6,7.6),1.8,f); [m.box('root',x-1.8+i*2.8,9.6,-6.6,1.2,3,1.2,Mat('#7af0ff',kind='crystal',glow=.8),rot=(0,0,10-i*20)) for i in range(2)]; [m.box('root',x-1.6+i*2.2,8,-8.7,1,.9,.6,Mat('#7af0ff',glow=1)) for i in range(2)]
    seg(m,'root',(-7,12,-3),(x+1.4,7,-5),.4,le()); m.pose(larm=(16,0,-14)); return m
def guard():
    m=player('guard','#6a7a68','#3a4a44','#2a3230','#1a2420','#ffb040','#ffffff',1,V('#ffb040',1,.7)); R=Mat('#4f5f5a',kind='rock'); C=Mat('#50e8c8',kind='crystal',glow=.6); I=st('#5c6862')
    m.box('body',-4.9,13,-3.1,9.8,11,6.2,R); m.box('body',-1.4,17,-3.8,2.8,4,1.2,C); m.box('head',-4.6,28.6,-4.8,9.2,4.2,9.4,I); m.box('head',-.8,28.4,-5.4,1.6,4.6,1,I); m.box('head',-.7,32.4,-4,1.4,2.6,8,C); both(m,lambda:(m.box('rarm',3.6,19.4,-3.2,6,5.6,6.4,R,rot=(0,0,-8)),m.box('rarm',5,24.4,-1.4,2,4,2,C,rot=(0,0,-22)),m.box('rarm',3.6,11.6,-2.6,4.8,5,5.2,I),m.box('rleg',-.3,0,-2.5,4.7,6,5,R)))
    m.box('larm',-10.4,6,-6.6,1.4,16,11,I.but(detail=on(l=lambda p:(p.rect(p.w//2-2,8,4,14,'#50e8c8',.9),p.rect(p.w//2-5,13,10,4,'#50e8c8',.9))))); seg(m,'rarm',(6.2,-1,-3),(6.2,34,-3),1.1,Mat('#4a3a2c',kind='wood')); m.box('rarm',5.4,34,-3.8,1.8,6,1.8,C); m.pose(rarm=(6,0,6),larm=(10,0,-4)); return m
def trainer():
    m=player('train','#7a4a34','#8a2a2a','#2a2224','#141010','#ffffff','#ff4040',1); G=gd(); R=cl('#a02c2c')
    m.box('body',-4.8,12,-2.8,9.6,12,5.6,m.sk); seg(m,'body',(-4,23.6,-2.6),(4.4,13.4,-2.8),2.4,le('#3a2018')); m.box('body',-5,12.2,-3,10,2.4,6,G); m.box('body',-1.6,12,-3.6,3.2,3,1,Mat('#ff5a4a',glow=.6)); m.box('body',-5,2.6,2.6,10,21,.9,R.but(detail=hem('#e0b040')),rot=(10,0,0),pivot=(0,23,2.6)); both(m,lambda:(m.box('rarm',3.7,20.6,-2.8,5.4,4.4,5.6,G,rot=(0,0,-8)),m.box('body',.3,5,-3.2,4,8,.8,R,rot=(-5,0,3)),[m.box('rarm',3.7,12+i*1.6,-2.4,4.6,1.1,4.8,R) for i in range(3)],m.box('rleg',-.2,0,-2.3,4.5,6,4.6,G),path(m,'head',[(3.8,30,0),(6.8,31.6,-1),(8,35,-2)],2,1,Mat('#e8dcc0')))); m.box('head',-1,31.6,-4.4,2,3,8.8,Mat('#141010',rough=.8)); m.pose(rarm=(-6,0,14),larm=(-6,0,-14)); return m
def kid():
    m=player('kid','#d8a888','#e8b040','#4a6a9a','#c84a7a','#ffffff','#e070ff',1); W=Mat('#ff9ad8',alpha=170,glow=.5); both(m,lambda:(m.box('body',1,16,2.6,8,8,.5,W,rot=(0,-26,20),pivot=(1,20,2.6)),m.box('body',1,10,2.8,6,7,.5,W.but(col='#ffd070'),rot=(0,-22,-14),pivot=(1,16,2.8)),path(m,'head',[(1.4,32,-2),(2.4,35.6,-3.4),(4,37,-4.4)],.8,.7,Mat('#c84a7a'),Mat('#ffe070',glow=1)))); m.box('body',-1.6,17,-2.6,3.2,3.2,.6,Mat('#ffffff'),rot=(0,0,45))
    for b in m.boxes:
        if b['bone']!='head':
            pass
    m.scale=.66; return m
def hunter(cap=False):
    c='#2e3a34' if not cap else '#3a2a2a'; m=player('hunt'+str(cap),'#c8a080','#3a4a3e','#2a322c','#2a2018','#ffffff','#3a5a3a'); A=st('#4a5650') if not cap else st('#4a4448'); N=Mat('#48e070',kind='crystal',glow=.85); B=le('#1c2220'); red=Mat('#c03030',rough=.3)
    m.box('body',-4.7,13.6,-3,9.4,10.4,6,A); m.box('body',-3.4,20,-3.5,2.6,2.6,.8,red if cap else N); m.box('body',-4.6,12.2,-2.8,9.2,1.8,5.6,B); [m.box('body',-4+i*2.8,11.4,-3.7,2.2,2.6,1.2,B) for i in range(3)]; m.box('head',-4.5,28.4,-4.7,9,4.4,9.2,A); m.box('head',-4.6,24,-4.7,9.2,4.2,1.6,B); m.box('head',-1.4,24.2,-6.2,2.8,2.4,2,st('#3a4440')); m.box('head',-3.6,27.2,-5.2,7.2,2,1.2,Mat('#48e070' if not cap else '#ff4a3a',glow=1,rough=.2))
    both(m,lambda:(m.box('rarm',3.6,20.4,-2.7,5.2,4.2,5.4,A,rot=(0,0,-8)),m.box('rarm',3.7,12,-2.4,4.6,4.6,4.8,A),m.box('rleg',-.2,0,-2.4,4.5,5.6,4.8,B),m.box('rleg',.4,5.6,-2.9,3.2,2.6,1.4,A)))
    m.box('body',-3,14,3,6,9,3,B); m.box('body',-1.6,15,5.8,3.2,7,1.4,N); 
    if cap: m.box('body',-5,3,3,10,20,.8,cl('#7a2424',detail=hem('#e0b040')),rot=(10,0,0),pivot=(0,23,3)); m.box('head',-.8,32.6,-4.4,1.6,3,9,red); path(m,'larm',[(-6,12.6,0),(-6,10,-1),(-8,5,-4),(-7,1,-8),(-10,.6,-12)],1,.7,st('#5a5a60'),N)
    seg(m,'rarm',(6,11,6),(6,11,-15),1.4,st('#3a4440')); m.box('rarm',5,9.6,-6,2,2,7,A); m.box('rarm',4.4,10.4,-19,3.2,1.4,4,N); m.box('rarm',5.4,10,-22.4,1.2,2,4,N); m.pose(rarm=(34,0,4),larm=(44 if not cap else 8,0,-8)); return m
def dealer():
    m=player('deal','#6a8a5a','#2a2430','#1e1a24','#120e16','#ffe040','#201800',1); C=cl('#33283e'); C2=cl('#4a3858',detail=on(all=lambda p:[p.clear(i,p.h-1-(i*5%4),1,5) for i in range(p.w)]))
    m.box('head',-4.8,24,-4.8,9.6,8.8,9.6,{'*':C,'f':None,'d':None}); m.box('head',-5,31,-6,10,2,3,C,rot=(16,0,0)); m.box('head',-3.6,24.4,-5.4,7.2,3.2,1.2,cl('#8a2a4a')); m.box('body',-5,3,-2.9,3.6,20,.8,C2,rot=(-6,0,-6)); m.box('body',1.4,3,-2.9,3.6,20,.8,C2,rot=(-6,0,6)); m.box('body',-5.2,2,2.4,10.4,21.6,.8,C2,rot=(8,0,0),pivot=(0,23,2.4)); both(m,lambda:(m.box('rarm',3.7,12.6,-2.4,4.8,11.4,4.8,C),m.box('head',4.6,27,-.6,5,3,.8,m.sk,rot=(0,24,14))))
    for i,c in enumerate(('#ff5a5a','#5affb0','#ffd04a','#7a9aff')): m.box('body',-3.6+i*2.1,14+i%2*3.4,-3.4,1.3,2.8,1.3,Mat(c,glow=.8,kind='crystal')); 
    m.box('rarm',4.6,8,-4,3.4,3.4,3.4,gd(),rot=(20,30,0)); m.pose(rarm=(58,0,6)); return m
def sentinel():
    m=rig(Model('sent')); S=Mat('#b8a888',kind='rock',detail=on(all=V('#ffcf5a',1,1))); D=Mat('#8a7a60',kind='rock'); G=gd(); L=Mat('#ffcf5a',glow=1,rough=.3)
    m.box('body',-6,11,-3.6,12,14,7.2,S); m.box('body',-2.4,16.6,-4.4,4.8,4.8,1.4,L,rot=(0,0,45)); m.box('head',-4,26,-4,8,8,8,D); m.box('head',-3,29,-4.5,6,1.6,.8,L); m.box('head',-5,32.6,-5,10,2,10,G); [m.box('head',-4+i*2,34,-1,1.6,3+(2-abs(i-2))*1.6,2,G) for i in range(5)]
    both(m,lambda:(m.box('rarm',6,18,-4,7,8,8,S),m.box('rarm',7,3,-3.4,6,14,6.8,D),m.box('rarm',6.6,12,-3.8,6.8,2.4,7.6,G),m.box('rleg',.4,0,-3,5,11,6,S),m.box('rleg',0,0,-3.6,5.8,3,7.2,D)))
    seg(m,'rarm',(10,2,4),(10,2,-14),1.6,G); m.box('rarm',9.2,-4,-20,1.6,12,6,L.but(kind='crystal',glow=.7)); m.pose(rarm=(20,0,6),larm=(-6,0,-6)); return m
def leviathan():
    m=Model('lev'); S=Mat('#1f5a68',kind='scales'); B=Mat('#a8d8c8',kind='scales'); F_=Mat('#40e0d0',alpha=190,glow=.4,detail=on(all=lambda p:[p.rect(x,0,1,p.h,'#107a80') for x in range(1,p.w,3)])); L=Mat('#80fff0',glow=1); T=Mat('#f0f0dc',rough=.2)
    P_=[(0,34,-10),(0,37,0),(3,34,9),(8,26,14),(9,16,12),(3,8,8),(-6,5,8),(-14,7,10),(-20,12,8),(-23,18,3)]
    for i in range(len(P_)-1): t=9.5-i*.95; seg(m,'root',P_[i],P_[i+1],t,S,1.6); a=np.array(P_[i],float);b_=np.array(P_[i+1],float); c=(a+b_)/2; m.box('root',c[0],c[1]+(t*.5+1.6 if i<4 else t*.5+1),c[2]+(t*.4 if i<5 else 0),1,4.6-i*.3,4.6,F_,cen=True,rot=(20*i,0,0)); m.box('root',c[0]+t*.52,c[1],c[2],.6,1.4,1.4,L,cen=True)
    m.box('root',-6,31,-22,12,8,13,S); m.box('root',-5,29.4,-32,10,5,11,S); m.box('root',-4.6,25.4,-30,9.2,2.6,12,B,rot=(16,0,0),pivot=(0,27,-20)); 
    for i in range(5):
        for s in (1,-1): m.box('root',(4.2 if s>0 else -5.2),27.4,-31+i*2.2,1,2.4,1,T); 
        m.box('root',-4+i*1.9,27.2,-31.6,1,2.6,1,T)
    for s in (1,-1): m.box('root',(5.2 if s>0 else -6.8),34.6,-21,1.6,2.4,3,L); path(m,'root',[(4*s,39,-14),(8*s,44,-9),(9*s,48,-3)],2.2,1,T); m.box('root',(6 if s>0 else -14),30,-13,8,8,.8,F_,rot=(0,-34*s,14*s),pivot=(6*s,34,-13)); m.box('root',(8 if s>0 else -17),12,8,9,1,8,F_,rot=(0,0,20*s))
    path(m,'root',[(0,39,-24),(0,46,-29),(0,45,-35)],1.2,.8,S,L); m.box('root',-1.4,42.6,-36.6,2.8,2.8,2.8,L); m.box('root',-28,17,-1,8,9,1,F_,rot=(0,30,30)); return m
def champion():
    m=player('champ','#5a4a5a','#2a1a24','#1c141a','#0e0a0c','#ff4060','#ffffff',1,V('#ff4060',1,.9)); G=gd(); D=st('#3a2c34'); L=Mat('#ff4060',glow=1,rough=.4)
    m.box('body',-5.4,12,-3.2,10.8,12.6,6.4,D.but(detail=on(all=V('#ff4060',1,1)))); m.box('body',-2,17,-4,4,5,1.2,G); m.box('body',-1,18.4,-4.4,2,2.4,.8,L); m.box('head',-4.6,24,-5,9.2,8.8,9.6,D.but(detail=on(f=lambda p:(p.rect(3,7,5,2,'#ff4060',1),p.rect(11,7,5,2,'#ff4060',1),p.rect(8,9,2,8,'#0a0608'))))); [m.box('head',-.8,32.6,-4.4+i*2.2,1.6,3.6+(i%2)*1.6,1.8,L) for i in range(5)]
    both(m,lambda:(m.box('rarm',4,18.4,-3.8,7.4,7,7.6,G,rot=(0,0,-10)),[m.box('rarm',5+i*2.2,25,-1,1.6,4,1.6,D,rot=(0,0,-12-i*8)) for i in range(3)],m.box('rarm',3.4,9.6,-3,6,8,6,D),m.box('rleg',-.4,0,-2.7,5,7,5.4,D)))
    m.box('body',-5.4,3,3.2,10.8,21,.9,cl('#6a1424',detail=on(all=lambda p:[p.clear(i,p.h-1-(i*5%6),1,7) for i in range(p.w)])),rot=(12,0,0),pivot=(0,24,3)); seg(m,'rarm',(6.4,8,8),(6.4,8,-16),1.6,D); m.box('rarm',5.8,1,-20,1.2,15,7,D); m.box('rarm',5.6,.4,-21,1.6,16,1.6,L); m.pose(rarm=(26,0,10),larm=(-6,0,-12)); return m
def small(f,s):
    m=f()
    for b in m.boxes: pass
    m.scale=s; return m
HAVEN=[('Elder (leader, quests)',elder),('Quartermaster',quarter),('Archivist',archivist),('Keeper',keeper),('Cartographer',carto),('Cook',cook),('Gene-Smith (new)',smith),('Healer (new)',healer),('Beast Handler (new)',beast),('Haven Guard (new)',guard),('Trainer (new)',trainer),('Mutant Kids (new)',kid)]
FOES=[('Mutant Hunter',hunter),('Hunter Captain',lambda:hunter(True)),('Black Market Dealer',dealer),('Arena Champion (boss)',champion),('Temple Sentinel',sentinel),('Leviathan (Sunken Lab boss)',leviathan)]
def sheet2(title,items,cols,out,cw,ch,k):
    rows=-(-len(items)//cols); s=Scene(cols*cw+40,rows*ch+80); s.text(title,s.W/2,38,30,'#ffffff')
    for i,(n,f) in enumerate(items):
        m=f(); x=20+cw*(i%cols)+cw/2;y=80+ch*(i//cols); kk=k*getattr(m,'scale',1)*(.84 if 'Lev' in n else 1); s.add(m,x+(26 if 'Beast H' in n else 0),y+ch-85,kk,yaw=(-42 if 'Lev' in n else -26)); s.text(n,x,y+ch-26,20)
    s.save(out)
if __name__=='__main__':
    sheet2('MUTANT HAVEN: THE PEOPLE',HAVEN,6,'p_npc.png',310,500,9.2); sheet2('NEW ENEMIES AND CHARACTERS',FOES,3,'p_foes.png',600,540,9.6)

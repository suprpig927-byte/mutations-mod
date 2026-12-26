from kit import *
from looks import V,GLOWF
from mobs import on
W=lambda n:Model(n)
def haft(m,y0,y1,mat,th=1.6,wrap=None):
    m.box('root',-th/2,y0,-th/2,th,y1-y0,th,mat)
    if wrap:
        for y in np.arange(y0+1.5,y1-1,3.2): m.box('root',-th/2-.2,y,-th/2-.2,th+.4,1.3,th+.4,wrap)
def blade(m,y0,L,w,mat,edge,core=None,curve=0,th=1.1,taper=.35):
    n=max(4,int(L/2.2)); mat=mat.but(edge=0,grad=0,cell=3); edge=edge.but(edge=0,grad=0)
    for i in range(n):
        t=i/n; ww=w*(1-taper*t*t) if i<n-1 else w*.5; x=curve*t*t; y=y0+L*t
        m.box('root',x-ww/2,y,-th/2,ww,L/n+.05,th,mat); m.box('root',x+ww/2-.1,y+.1,-th/4,.8,L/n-.1,th/2,edge)
        if i<n-1: m.box('root',x-ww/2-.7,y+.1,-th/4,.8,L/n-.1,th/2,edge)
        if core and i<n-2: m.box('root',x-w*.13,y,-th/2-.2,w*.26,L/n+.05,th+.4,core)
    m.box('root',curve-.5,y0+L,-th/4,1,1.4,th/2,edge)
def bloodthorn():
    m=W('blood'); r=Mat('#a01828',kind='crystal',rough=.6); e=Mat('#ff5a6a',glow=.35); v=Mat('#2f7a3a',kind='bark'); t=Mat('#e8d8b0'); G=Mat('#ff2a44',glow=.95)
    haft(m,-9,1,Mat('#3a2a20',kind='wood'),1.7,v); m.box('root',-1.6,-11.4,-1.6,3.2,2.8,3.2,G.but(kind='crystal'),rot=(0,45,0)); blade(m,2,22,3.6,r,e,G)
    path(m,'root',[(0,1,0),(4,2,0),(6,4.4,0),(5.4,7,0)],1.7,1,v,t);path(m,'root',[(0,1,0),(-4,2,0),(-6,4.4,0),(-5.4,7,0)],1.7,1,v,t); path(m,'root',[(1.4,2,-1),(-2,6,-1.2),(2,10,-1.2),(-1.6,14,-1),(1.4,17.6,-.9)],1,.6,v)
    for x,y,d in ((2.4,6,1),(-2.4,9.4,-1),(2.3,13,1),(-2.2,16.4,-1)): seg(m,'root',(x,y,0),(x+2.4*d,y+1.8,0),.8,t)
    return m
def maul():
    m=W('maul'); s=Mat('#5a6884',kind='metal'); d=Mat('#3a445c',kind='metal'); B=Mat('#ffe04a',glow=1,rough=.1); c=Mat('#c8744a',kind='metal')
    haft(m,-13,14,Mat('#5a4030',kind='wood'),1.8,c); m.box('root',-1.4,-15,-1.4,2.8,2.4,2.8,c); m.box('root',-6.5,13,-3.6,13,7.6,7.2,s); 
    for x in (-8.4,5.4): m.box('root',x,12.2,-4.3,3,9.2,8.6,d)
    for x in (-3.2,1.8): m.box('root',x,12.6,-4,1.4,8.4,8,c)
    path(m,'root',[(1.6,20.4,-3.9),(-.8,17,-3.9),(1,16.6,-3.9),(-1.2,13.2,-3.9)],1.2,.8,B); path(m,'root',[(1.6,20.4,3.9),(-.8,17,3.9),(1,16.6,3.9),(-1.2,13.2,3.9)],1.2,.8,B); m.box('root',-.8,20,-.8,1.6,5.4,1.6,c); m.box('root',-1.3,25,-1.3,2.6,2.6,2.6,B)
    for x in (-8.9,8.2): m.box('root',x,14.6,-2.2,.8,4.4,4.4,B.but(glow=.8))
    return m
def halberd():
    m=W('halb'); I=Mat('#8fd8ff',kind='crystal',glow=.25); Ib=Mat('#8fd8ff',glow=.25,edge=0,grad=0,rough=.9); w=Mat('#e4f9ff',kind='crystal',glow=.45); st=Mat('#8a9ab0',kind='metal')
    haft(m,-18,14,Mat('#6a86a0',kind='wood'),1.5,Mat('#d8eef8',rough=.8)); seg(m,'root',(0,-18,0),(0,-21.6,0),1.1,w); m.box('root',-1.6,12,-1.6,3.2,2.4,3.2,st); m.box('root',-1.5,18.6,-1.5,3,1.8,3,st)
    for i,(y,l) in enumerate(((13.4,6),(14.8,8.4),(16.2,9.4),(17.6,8.4),(19,5.8))): m.box('root',.8,y-.5,-.8,l,1.6,1.6,Ib); m.box('root',.8+l,y-.5,-.4,1.2,1.6,.8,w)
    seg(m,'root',(-.8,17,0),(-6.4,18.6,0),1.8,I); seg(m,'root',(-6,18.6,0),(-8.4,16.6,0),1.1,w); blade(m,20,8.5,2.2,I,w); 
    for a in (30,150,270): m.box('root',math.cos(math.radians(a))*2-.6,9,math.sin(math.radians(a))*2-.6,1.2,4,1.2,w,rot=(0,0,-math.cos(math.radians(a))*20))
    return m
def scythe():
    m=W('scy'); H=Mat('#2a1c18',kind='bark',detail=on(all=V('#ff7a18',1,.9))); st=Mat('#4a3a36',kind='metal'); O=Mat('#ff8a20',glow=.9,rough=.5); Y=Mat('#ffe27a',glow=1,rough=.2)
    path(m,'root',[(1,-17,0),(-.4,-8,0),(.4,2,0),(-.4,11,0),(0,17,0)],1.8,1.8,H); m.box('root',-2,14.6,-2,4,4.2,4,st); m.box('root',-1,16,-2.6,2,2,5.2,Y)
    pts=[(1,17.4,0),(5,19.6,0),(9.4,19.6,0),(13.4,17.2,0),(16.4,13,0),(17.6,8.4,0)]; n=len(pts)-1
    for i in range(n):
        a,b=np.array(pts[i],float),np.array(pts[i+1],float); seg(m,'root',a,b,3-i*.45,st if i<2 else O.but(glow=.6)); seg(m,'root',a-[.8,1.9-i*.2,0],b-[.9,1.6-i*.2,0],1.5-i*.12,O if i<3 else Y)
    for x,y,h in ((-2.4,18,4),(3,21,4.6),(7,21.4,3.6),(-.4,18.6,6)): m.box('root',x-.7,y,-.7,1.4,h,1.4,GLOWF('#ff7a18','#ffe27a'),rot=(0,20,8))
    return m
def earthbreaker():
    m=W('eb'); s=Mat('#5e6b70',kind='rock'); T=Mat('#5af0d0',glow=1,rough=.3); d=Mat('#3f484e',kind='metal'); C=s.but(detail=on(all=V('#5af0d0',2,1)))
    haft(m,-14,13,Mat('#6a4e36',kind='wood'),2,d); m.box('root',-1.8,-16.4,-1.8,3.6,2.8,3.6,s); m.box('root',-8,11.4,-5,16,10.4,10,C); m.box('root',-9.4,13,-3.8,18.8,7,7.6,C); m.box('root',-3.4,10.6,-5.6,6.8,12,11.2,d); m.box('root',-2,14.4,-6.3,4,4,12.6,T.but(kind='crystal')); 
    for x,y,z,q in ((-6,21,-2,3),(5,21.4,1,2.6),(-8,10.6,2,2.4)): m.box('root',x,y,z,q,q,q,s,rot=(20,30,10))
    return m
def horizon():
    m=W('hor'); d=Mat('#5c4c8c',kind='metal'); G=Mat('#a878ff',glow=1,rough=.3); v=Mat('#06040e',rough=.15); o=Mat('#ffb0f0',glow=1,rough=.2)
    haft(m,-14,9,Mat('#1e1a30',kind='metal'),1.7,d); m.box('root',-1.6,-16,-1.6,3.2,2.4,3.2,G.but(kind='crystal'),rot=(0,45,0)); 
    path(m,'root',[(0,8,0),(-5,10,0),(-7,14.6,0),(-5.6,19.4,0)],1.8,1,d,G);path(m,'root',[(0,8,0),(5,10,0),(7,14.6,0),(5.6,19.4,0)],1.8,1,d,G); m.box('root',-3,12,-3,6,6,6,v,rot=(20,45,0)); m.box('root',-2.4,11,-2.4,4.8,8,4.8,v); m.box('root',-4,12.6,-2.4,8,4.8,4.8,v)
    R=rotm((24,0,16))
    for i in range(20): a=i*math.pi/10; p=R@np.array([math.cos(a)*6,0,math.sin(a)*6]); m.box('root',p[0],15+p[1],p[2],1,.7,2.1,(o if i%3 else G),rot=(24,-math.degrees(a),16),cen=True)
    return m
def geode():
    m=W('geo'); A=Mat('#a860e0',kind='crystal',glow=.25); B=Mat('#f0d0ff',kind='crystal',glow=.55); r=Mat('#6a6470',kind='rock'); g=Mat('#d8b050',kind='metal')
    haft(m,-9,1,Mat('#4a3a5a',kind='wood'),1.7,g); m.box('root',-1.8,-11.6,-1.8,3.6,3,3.6,r); m.box('root',-.9,-11,-2.1,1.8,1.8,.6,B); m.box('root',-5,.6,-1.8,10,3,3.6,r); 
    for x,z in ((-5.4,30),(5.4,-30)): m.box('root',x-1,.8,-1,2,4.6,2,A,rot=(0,20,z))
    m.box('root',-1.7,3,-1,3.4,16,2,A,rot=(0,0,0)); m.box('root',-2.7,3,-.7,1.6,11,1.4,B,rot=(0,0,3)); m.box('root',1.1,3,-.7,1.6,13,1.4,A,rot=(0,0,-3)); m.box('root',-1.2,18,-.8,2.4,5,1.6,B); m.box('root',-.6,22.6,-.5,1.2,3,1,B)
    for x,y,rz,h in ((2.4,7,-38,5),(-2.4,10,40,5.4),(2.2,13.4,-34,4)): m.box('root',x-.7,y,-.7,1.4,h,1.4,B,rot=(0,20,rz),pivot=(x,y,0))
    return m
def gavel():
    m=W('gav'); w=Mat('#6e3f26',kind='woodh',rough=.5); g=Mat('#e8b840',kind='metal'); E=Mat('#3ae080',kind='crystal',glow=.6); d=Mat('#4a2a1a',kind='wood')
    haft(m,-13,12,d,1.7,g); m.box('root',-1.5,-15,-1.5,3,2.4,3,g); m.box('root',-6,12,-3.4,12,7,6.8,w); m.box('root',-6,11.4,-2.6,12,8.2,5.2,w)
    for x in (-8.2,5): m.box('root',x,11,-4.2,3.2,9,8.4,w); m.box('root',x-.2,12.6,-4.5,3.6,1,9,g); m.box('root',x-.2,17.2,-4.5,3.6,1,9,g)
    m.box('root',-2,13,-4.1,4,5,8.2,g); m.box('root',-1.2,13.9,-4.5,2.4,3.2,9,E); return m
def duskblade():
    m=W('dusk'); d=Mat('#2a2140',kind='metal'); p=Mat('#9a6bff',glow=.9,rough=.3); g=Mat('#4a4058',kind='metal'); haft(m,-9,1,Mat('#1a1626',kind='cloth'),1.6,g); m.box('root',-1.3,-11,-1.3,2.6,2.4,2.6,p.but(kind='crystal'),rot=(0,45,0))
    path(m,'root',[(0,1.4,0),(4,1,0),(6.6,3.4,0),(7,6.4,0)],1.6,.8,g,p);path(m,'root',[(0,1.4,0),(-4,1,0),(-6.6,3.4,0),(-7,6.4,0)],1.6,.8,g,p); m.box('root',-1.4,.4,-1.6,2.8,2.6,3.2,g); m.box('root',-.8,1,-2,1.6,1.6,4,p); blade(m,3,21,3,d,p,None,2.4)
    for i in range(6): m.box('root',(-3.4 if i%2 else 3.6)+i*.3,6+i*3.2,-.6,1.2,1.2,1.2,Mat('#5b4488',alpha=150,glow=.4),rot=(i*30,i*40,0))
    return m
def trident():
    m=W('tri'); c=Mat('#ff7a6a',rough=.9,kind='rock'); s=Mat('#2f8a9a',kind='scales'); pe=Mat('#e8fff8',glow=.7,rough=.2); t=Mat('#ffc8b8',rough=.4)
    haft(m,-18,12,s,1.6,Mat('#e0b050',kind='metal')); seg(m,'root',(0,-18,0),(0,-21,0),1,t); m.box('root',-2,11,-2,4,3,4,c); m.box('root',-1.2,11.6,-2.6,2.4,2.4,5.2,pe); path(m,'root',[(0,13,0),(0,19,0),(0,25,0)],1.7,1.1,c,t)
    for q in (1,-1): path(m,'root',[(0,13,0),(4*q,14.4,0),(5.4*q,18,0),(4.8*q,22.6,0)],1.7,1,c,t); seg(m,'root',(5.2*q,17,0),(7.6*q,19,0),1,c); seg(m,'root',(3.6*q,14,0),(5.6*q,11.8,0),1,c)
    seg(m,'root',(0,19,0),(1.8,20.6,1),.9,c); return m
def hourglass():
    m=W('hg'); br=Mat('#d0a040',kind='metal'); st=Mat('#bcd4da',kind='metal',spread=.8); G=Mat('#7af0ff',glow=.9,rough=.3); gl=Mat('#c8f4ff',alpha=110); sa=Mat('#ffd88a',glow=.5,rough=1)
    haft(m,-9,0,Mat('#2c4a58',kind='cloth'),1.6,br); m.box('root',-1.6,-11.2,-1.6,3.2,2.6,3.2,br); 
    for y in (0,8): m.box('root',-3.6,y,-2.4,7.2,1.3,4.8,br)
    for x in (-3.2,2.2): m.box('root',x,1.2,-.5,1,7,1,br)
    m.box('root',-2,1.3,-1.6,4,2.4,3.2,gl);m.box('root',-1,3.6,-.9,2,2,1.8,gl);m.box('root',-2,5.6,-1.6,4,2.4,3.2,gl); m.box('root',-1.7,1.4,-1.3,3.4,1.4,2.6,sa);m.box('root',-.3,2.6,-.3,.6,3.4,.6,sa);m.box('root',-1.4,5.7,-1.2,2.8,1,2.4,sa)
    blade(m,9.3,17,2.8,st,G,None); 
    for i in range(5): m.box('root',-.5,11+i*2.8,-.9,1,1,1.8,G)
    return m
def masterkey():
    m=W('key'); g=Mat('#e8b840',kind='metal'); d=Mat('#a87820',kind='metal'); E=Mat('#7dffb0',kind='crystal',glow=.7); w=Mat('#6a3a28',kind='wood')
    for i in range(12): a=i*math.pi/6; m.box('root',math.cos(a)*4.6,-9+math.sin(a)*4.6,0,2.7,1.8,1.9,(g if i%3 else d),rot=(0,0,math.degrees(a)+90),cen=True)
    m.box('root',-1.5,-10.5,-1.2,3,3,2.4,E,rot=(0,0,45)); m.box('root',-1.9,-4.4,-1.5,3.8,2,3,d); m.box('root',-1.1,-3,-1.1,2.2,25,2.2,g); 
    for y in (0,8): m.box('root',-1.6,y,-1.6,3.2,1.3,3.2,d)
    for y,l in ((13,5),(15.6,3.6),(18.4,6)): m.box('root',1,y,-.7,l,1.8,1.4,g)
    m.box('root',1,12.6,-.6,1.4,8.4,1.2,d); m.box('root',-1.5,21.6,-1.5,3,1.6,3,d); m.box('root',-.8,23,-.8,1.6,1.6,1.6,E); return m
WEAP=[('Bloodthorn Blade',bloodthorn),('Thunderhead Maul',maul),('Glacier Halberd',halberd),('Ember Scythe',scythe),('Earthbreaker',earthbreaker),('Duskblade',duskblade),('Event Horizon',horizon),('Geode Blade',geode),('Coral Trident',trident),('Hourglass Blade',hourglass),('Gavel of Collections',gavel),('Master Key',masterkey)]
if __name__=='__main__':
    cw,ch=305,430; s=Scene(cw*6+40,ch*2+90); s.text('3D WEAPONS (12 OF 32)',s.W/2,38,30,'#ffffff')
    for i,(n,f) in enumerate(WEAP):
        m=f(); m.bones['root']=(None,np.array([0,2,0.]),(0,0,0)); x=20+cw*(i%6)+cw/2; y=80+ch*(i//6)
        C=rotm((0,0,-24))
        for b in m.boxes: pass
        q=Model(m.name); q.boxes=m.boxes; q.bone('w',(0,2,0),(0,0,-32)); 
        for b in q.boxes: b['bone']='w'
        s.add(q,x-5,y+ch/2+5,8.0 if n not in('Glacier Halberd','Coral Trident') else 7.2,yaw=-24,pitch=-10,shadow=False); s.text(n,x,y+ch-26,19)
    s.save('p_weapons.png')

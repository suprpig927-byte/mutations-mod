from npcs import *
IN='#1c2a4a'; AM='#ffc24a'; pg=lambda:Mat('#f2e6c4',rough=.2,detail=on(all=lambda p:[p.rect(1,y,max(1,p.w-2-(y*5%4)),1,'#7a6a50') for y in range(1,p.h,2)])); lc=lambda:Mat('#5a2a1c',rough=.45); GL=lambda c=AM:Mat(c,glow=1,rough=.3)
def glyph(m,b,x,y,z,s=.7,c=AM,r=(0,0,0),k=0):
    S=((0,0),(0,1),(0,2),(1,2),(1,0)),((0,0),(1,1),(0,2),(2,2),(2,1)),((0,1),(1,0),(1,1),(1,2),(2,1)),((0,0),(0,1),(1,1),(2,1),(2,2),(1,3))
    for a,b_ in S[k%4]: m.box(b,x+a*s,y+b_*s,z,s,s,.35,GL(c),rot=r,pivot=(x,y,z))
def book(m,bone,x,y,z,s=1,r=(0,0,0),c=AM):
    pv=(x,y,z)
    for q in(1,-1):
        rr=(r[0],r[1],r[2]+q*14); X=x if q>0 else x-6*s
        m.box(bone,X,y,z-4.6*s,6*s,.9*s,9.2*s,lc(),rot=rr,pivot=pv); m.box(bone,X+(.1 if q>0 else .5)*s,y+.8*s,z-4.2*s,5.4*s,1.1*s,8.4*s,pg(),rot=rr,pivot=pv)
        for i in range(3): m.box(bone,X+(1.4)*s,y+1.9*s,z-3+i*2.2*s,3.2*s,.25,.7*s,GL(c),rot=rr,pivot=pv)
        m.box(bone,X+(4.9 if q>0 else 0)*s,y-.15,z-4.8*s,1.3*s,1.2*s,1.5*s,gd(),rot=rr,pivot=pv)
def keeper_(pose=0,c=AM):
    m=player('lore','#c89a78','#24345c','#1a2338','#3a2a22','#ffffff',AM,1,V(AM,1,.6))
    coat(m,'#22345e','#e0b040',11); P=cl('#e6d8b0')
    m.box('body',-1.9,3,-3.5,3.8,20,.8,P.but(detail=on(f=lambda p:([p.rect(p.w//2-1,y,2,3,'#b07818') for y in range(3,p.h-3,6)],[p.rect(1,y,p.w-2,1,'#c8a860') for y in range(1,p.h,6)]))))
    m.box('body',-5,21.6,-3.2,10,2.8,6.6,{'*':P,'d':None}); m.box('body',-4.9,12,-3,9.8,1.8,6,lc()); m.box('body',-1.2,11.8,-4,2.4,2.2,1,gd())
    # hood down, quill behind ear, round monocle, ink-stained hands
    m.box('body',-4.6,22,2.2,9.2,4,3.4,cl('#22345e'),rot=(-14,0,0),pivot=(0,22,2.4)); W=Mat('#f4f0e4',kind='feather'); path(m,'head',[(4.4,25.6,-3),(5,29.6,.4),(5.4,34,5)],.8,2,Mat('#e8dcc0'),W); m.box('head',4.3,24.8,-3.8,.6,1.4,.8,Mat('#101828'))
    m.box('head',.6,26.6,-4.7,3.2,3.2,.7,gd()); m.box('head',1.2,27.2,-4.95,2,2,.6,GL('#ffe2a0'))
    both(m,lambda:(m.box('rarm',3.8,12,-2.2,4.4,2.6,4.4,Mat('#141c30',rough=.6)),m.box('rarm',3.6,14.4,-2.6,4.8,1.2,5.2,gd()),m.box('rarm',3.5,20.8,-2.8,5.4,3.6,5.6,P,rot=(0,0,-8))))
    # scroll case and book satchel on the back
    for i in range(3): seg(m,'body',(-3+i*2.6,14,4.2),(-3.6+i*3,25.4,5.4),2.2,P); m.box('body',-4.4+i*2.8,24.6,4,2.6,1,2.6,gd()) if 0 else None
    m.box('body',-4.6,13,2.7,9.2,6,3.8,lc()); m.box('body',-1,15,6.2,2,2,.6,gd())
    # ring of floating pages
    for i in range(14):
        a=i*2*math.pi/14; y=15+math.sin(a*2)*2.4; r=12.4
        if pose and i%2: continue
        m.box('root',math.cos(a)*r,y,math.sin(a)*r,3,4,.35,pg() if i%3 else GL(c).but(alpha=200),cen=True,rot=(8,90-math.degrees(a),(i%3-1)*14))
    if pose==0: book(m,'root',-8,13.6,-11,1,(24,0,0)); glyph(m,'root',-8.4,18.4,-11,.8,k=1); glyph(m,'root',-11,20.8,-10.6,.6,k=2); glyph(m,'root',-6,21.6,-11.2,.6,k=3); m.pose(rarm=(8,0,8),larm=(46,0,-4))
    return m
def wand(m,bone='rarm',o=(6,11,-2)):   # Spellquill: giant quill blade
    x,y,z=o; W=Mat('#f0ead8',kind='feather',rough=.4); seg(m,bone,(x,y,z+5),(x,y,z-5),1.1,gd()); m.box(bone,x-1.4,y-1.4,z-6.4,2.8,2.8,1.6,lc()); m.box(bone,x-.6,y-.9,z-12,1.2,1.8,6,st('#d8b050')); m.box(bone,x-.4,y-.6,z-15,.8,1.2,3.4,GL())
    for i in range(9): h=1.6+3.4*math.sin((i+1)/10*math.pi); m.box(bone,x-.35,y-.5,z+4+i*1.7,.7,h,1.9,W if i<6 else Mat('#22345e',kind='feather'),rot=(-20,0,0),pivot=(x,y,z+4+i*1.7)); m.box(bone,x-.35,y-h*.6,z+4+i*1.7,.7,h*.6,1.9,W if i<6 else Mat('#22345e',kind='feather'))
def selfc():
    m=keeper_(1,'#7ad0ff'); m.pose(rarm=(150,0,10),larm=(150,0,-10)); book(m,'root',0,35.5,-3,.8,(20,0,0),'#7ad0ff'); G=Mat('#7ad0ff',alpha=95,glow=.6)
    for i in range(10):
        a=i*math.pi/5
        for j,y in enumerate((6,14,22)): m.box('root',math.cos(a+j*.3)*13.5,y,math.sin(a+j*.3)*13.5,6.4,6.6,.5,G,cen=True,rot=(0,90-math.degrees(a+j*.3),0))
    for i in range(6): a=i*math.pi/3; glyph(m,'root',math.cos(a)*15,14,math.sin(a)*15-.5,.9,'#d8f4ff',k=i)
    return m
def other():
    m=keeper_(1,'#ff8a30'); wand(m); m.pose(rarm=(12,0,-2),larm=(30,0,-12)); book(m,'root',-10,16,-8,.8,(24,0,0),'#ff8a30'); h=GLOWF('#ff7a20','#ffe27a')
    for i in range(9): r=1.6+i*.34; a=i*1.1; m.box('root',6+math.cos(a)*1.2,15.4+i*.3+math.sin(a)*1.2,-20-i*3.8,r*1.5,r*1.5,r*1.7,h if i%3 else GL('#ffd24a'),cen=True,rot=(i*30,i*24,0))
    Z=Mat('#5a8a48',rough=.6); T=cl('#2a8a8a'); L=cl('#3a3a80'); X,D=6,-62
    m.box('root',X-4,24,D-4,8,8,8,Z); m.box('root',X-2.8,27.4,D+3.7,2,1.4,.6,Mat('#101010')); m.box('root',X+.8,27.4,D+3.7,2,1.4,.6,Mat('#101010')); m.box('root',X-4,12,D-2,8,12,4,T); m.box('root',X-8,20,D+1,4,4,11,Z); m.box('root',X+4,20,D+1,4,4,11,Z); m.box('root',X-4,0,D-2,8,12,4,L)
    for i in range(14): m.box('root',X-7+(i*5%14),3+i*2.2,D+2+(i*3%5),2.6,3.4,2.6,h,cen=True,rot=(0,i*30,20))
    return m
def world_():
    m=keeper_(1,'#8ae8ff'); wand(m); m.pose(rarm=(48,0,4),larm=(30,0,-12)); book(m,'root',-10,16,-8,.8,(24,0,0),'#8ae8ff'); I=Mat('#a8dcff',kind='crystal',alpha=235,glow=.15); W=Mat('#2f6fd0',alpha=190,rough=.3); D=Mat('#7a5638',rough=.8); G=Mat('#6aa84a',rough=.7)
    for x in range(-2,3):
        for z in range(-5,2):
            X,Zz=x*13-6.5,z*13-6.5
            if z>=0: m.box('root',X,-13,Zz,12.9,10,12.9,D); m.box('root',X,-3.4,Zz,12.9,3.3,12.9,G)
            else: m.box('root',X,-13,Zz,12.9,12.6 if abs(x)<2 else 11,12.9,I if abs(x)<2 else W)
    for i,(x,z,h) in enumerate(((-14,-20,12),(15,-26,16),(-16,-44,18),(16,-52,13),(2,-60,20))): m.box('root',x-2,-1,z-2,4.4,h,4.4,I,rot=(i*7-14,20,10-i*5)); m.box('root',x+2,-1,z+1,3,h*.6,3,I,rot=(8,30,-16))
    for i in range(12): glyph(m,'root',-12+(i*7%25),2+i%4*3,-16-i*3.6,.6,'#e8fbff',k=i)
    return m
def quill(): m=rig(Model('q')); wand(m,'root',(0,16,0)); return m
if __name__=='__main__':
    s=Scene(1900,1240); s.text('LORE KEEPER',950,40,32,'#ffffff')
    for f,x,yaw,n,k_ in((keeper_,330,-28,'Front',11.5),(keeper_,860,152,'Back',11.5)): s.add(f(),x,600,k_,yaw=yaw); s.text(n,x,672,20)
    s.add(quill(),1470,560,15,yaw=-68,pitch=-16,shadow=False); s.text('Spellquill (weapon)',1470,672,20)
    s.add(selfc(),300,1130,7.6,yaw=-26); s.text('Protection on YOURSELF',300,1212,20)
    s.add(other(),1010,1110,6.4,yaw=-62); s.text('Flame on SOMEONE ELSE',890,1212,20)
    s.add(world_(),1640,985,4.5,yaw=-46,pitch=-26,shadow=False); s.text('Frost Walker on THE WORLD',1560,1212,20)
    s.save('out/25_lore_keeper.png')

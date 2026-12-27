from lore import *
SP='#8affc8'; fur=lambda c:Mat(c,rough=.8,cell=1); ivory=lambda:Mat('#ece2c8',rough=.4)
def A(x,z,r=0): return (x,0,z)
def legs(m,xs,zs,h,w,mat,foot=None):
    for i,x in enumerate(xs):
        for j,z in enumerate(zs): b='leg%d'%((i+j)%2+2*j); m.bone(b,(x,h+1,z)); m.box(b,x-w/2,0,z-w/2,w,h,w,mat); m.box(b,x-w/2-.3,0,z-w/2-.6,w+.6,1.6,w+.9,foot) if foot else None
def part(m,name,pivot,pred):
    '''move every root box whose middle passes `pred` onto its own moving part'''
    m.bone(name,pivot)
    for b in m.boxes:
        if b['bone']!='root': continue
        c=rotm(b['rot'])@(np.array(b['o'])+np.array(b['s'])/2-np.array(b['pivot']))+np.array(b['pivot'])
        if pred(*c): b['bone']=name
    return m
def eyes(m,x,y,z,c,w=1.3): m.box('root',x-w/2,y,z,w,1.2,.4,GL(c)); m.box('root',-x-w/2,y,z,w,1.2,.4,GL(c))
def fox():
    m=rig(Model('fox')); F=fur('#c8502a'); D=fur('#3a1a18'); C=fur('#f2dcc0'); H=GLOWF('#ff7a20','#ffe27a')
    legs(m,(-2.2,2.2),(-4.5,5),6,1.9,D,D); m.box('root',-3,5.4,-6.5,6,5.6,13,F); m.box('root',-3.4,5,-8,6.8,6,4.4,C); m.box('root',-3.4,9,-13.4,6.8,5.8,6,F); m.box('root',-1.5,9,-17.2,3,2.4,4.2,C); m.box('root',-.7,10.6,-17.6,1.4,1,.8,D); eyes(m,2.1,12,-13.8,'#ffd24a')
    for s in(1,-1): m.box('root',s*2.2-1.1,14.4,-11,2.2,4.6,1.4,F,rot=(0,0,-s*12),pivot=(s*2.2,14.4,-11)); m.box('root',s*2.4-.6,16.6,-11.3,1.2,3.4,.8,GL('#ff8a30'),rot=(0,0,-s*12),pivot=(s*2.2,14.4,-11))
    for k,(dx,up) in enumerate(((-5,4),(0,8),(5,4))):
        path(m,'root',[(0,9,6),(dx*.5,11+up*.4,11),(dx,14+up,15),(dx*1.2,18+up,16)],3.4,1.6,F,H)
        for j in range(4): m.box('root',dx*1.2-.9+(j%2)*.8,18+up+j*1.3,15.4+(j%3)*.7,2.3-j*.35,2.6,2.3-j*.35,H,rot=(j*9,j*22,8),pivot=(dx*1.2,19+up,16))
    for i in range(5): m.box('root',-.8,10.8,-5+i*2.3,1.6,2+(i%2),1.4,H)
    return m
def ram():
    m=rig(Model('ram')); S=Mat('#6d7076',kind='stone',rough=.9); M_=Mat('#5f8a48',rough=.95); G=GL('#8affc8')
    legs(m,(-4.6,4.6),(-6,7),8,4,S,Mat('#474a50',kind='stone')); m.box('root',-7,7,-9,14,11,19,S); m.box('root',-7.4,17,-8,14.8,2.4,16,M_); m.box('root',-5,18.8,-5,10,1.6,9,M_)
    m.box('root',-5,9,-17,10,10,8.6,S); m.box('root',-3.6,8,-20,7.2,5.4,4,Mat('#83868c',kind='stone')); eyes(m,3.2,14.4,-17.4,SP,1.6)
    for s in(1,-1): path(m,'root',[(s*4.6,17,-13),(s*9.5,19.5,-11),(s*11.5,15,-9.5),(s*10.5,10,-13),(s*10,10.5,-18)],4,1.6,ivory())
    for x,y,z,w,d in((-7.3,11,-5,.5,6),(6.8,9,0,.5,7),(-7.3,9,3,.5,5),(6.8,13,-6,.5,5)): m.box('root',x,y,z,w,.9,d,G)
    for i in range(4): m.box('root',-4+i*2.5,20,-4+(i%2)*5,.6,3,.6,M_)
    return m
def owl():
    m=rig(Model('owl')); F=Mat('#dfe8f2',kind='feather'); B_=Mat('#7fa6d8',kind='feather'); O=14
    m.box('root',-3.6,O,-3,7.2,9,6.4,F); m.box('root',-3,O+1,-3.5,6,6.4,1,B_); m.box('root',-4,O+8.4,-4.4,8,6.6,7,F); m.box('root',-3.5,O+9.6,-4.9,3.2,3.6,.7,B_); m.box('root',.3,O+9.6,-4.9,3.2,3.6,.7,B_); eyes(m,1.9,O+10.8,-5.2,'#7ae8ff',1.7); m.box('root',-.6,O+9.4,-5.7,1.2,1.8,1.2,gd())
    for s in(1,-1):
        m.box('root',s*2.6-.7,O+14.6,-3,1.4,3.4,1.2,B_,rot=(0,0,-s*24),pivot=(s*2.6,O+14.6,-3)); m.box('root',s*1.6-.6,O-1.6,-1.4,1.2,1.8,2,gd())
        for i in range(7): L=13-i*1.1; m.box('root',s*3.4 if s>0 else -3.4-L,O+6.4-i*.5,-2.4+i*1.5,L,.7,1.8,F if i<4 else B_,rot=(0,-s*i*7,s*(26-i*3)),pivot=(s*3.4,O+7,0))
    for i in range(5): m.box('root',-3+i*1.3,O-.6,3,1.1,.6,6,B_,rot=(18,(i-2)*7,0),pivot=(0,O+1,3))
    for i in range(12): a=i*.8; r=9+i*.3; m.box('root',math.cos(a)*r,2+i*.9,math.sin(a)*r,3.6,.5,.7,Mat('#c8f0ff',alpha=150,glow=.7),cen=True,rot=(0,90-math.degrees(a),0))
    return m
def serpent():
    m=rig(Model('serp')); W=Mat('#4aa8b8',rough=.35,kind='scale') if False else Mat('#3f9aae',rough=.35); L_=Mat('#c8f0ea',rough=.4); G=GL('#a8fff0')
    P_=[(9,2.2,9),(1,2.2,12),(-8,2.2,8),(-9,2.2,-1),(-2,2.2,-6),(7,2.4,-4),(9,5,3),(3,8,6),(-3,12,4),(-4,17,-1),(-1,21,-5)]
    path(m,'root',P_,2.2,5,W)
    for i,(x,y,z) in enumerate(P_[1:-1]): m.box('root',x-.8,y+2,z-.8,1.6,2.6,1.6,G,rot=(0,i*30,0),pivot=(x,y,z))
    m.box('root',-4.4,19.4,-12.4,7,5,9,W); m.box('root',-3.6,18.6,-13.6,5.4,1.8,8,L_); m.box('root',-3.9,21.4,-12.8,1.4,1.3,.5,GL('#ffe27a')); m.box('root',-.3,21.4,-12.8,1.4,1.3,.5,GL('#ffe27a'))
    for s in(1,-1):
        for i in range(3): m.box('root',-.9+s*3.4-.3,20+i*1.4,-6,.7,1.6,6.4+i,Mat('#a8fff0',alpha=170,glow=.5),rot=(-10+i*14,s*(24+i*8),0),pivot=(-.9+s*3.4,21,-6))
    for i in range(9): a=i*.7; m.box('root',math.cos(a)*13,1.4+i%3,math.sin(a)*12,5.5,1.8,3,Mat('#d8fff8',alpha=70,glow=.5),cen=True,rot=(0,i*33,0))
    return m
def stag():
    m=rig(Model('stag')); F=fur('#e8e0d0'); D=fur('#a89878'); G=GL('#ffe08a'); W=Mat('#7a5a3a',rough=.8)
    legs(m,(-2.8,2.8),(-5,6),12,1.9,F,Mat('#5a4630')); m.box('root',-4,11,-7,8,7.4,15,F); m.box('root',-4.3,16,-6,8.6,2.7,12,D); m.box('root',-2.4,15,-11.6,4.8,10,5.2,F,rot=(16,0,0),pivot=(0,15,-8)); m.box('root',-2.8,23,-16.4,5.6,5,6.4,F); m.box('root',-1.8,22.6,-19.6,3.6,3.2,4,D); eyes(m,2.4,25.4,-16.7,'#ffe08a')
    for s in(1,-1):
        pts=[(s*1.6,27.6,-12.6),(s*5,31.5,-11.6),(s*7.4,37,-12.4),(s*6,42,-14)]; path(m,'root',pts,1.7,.9,W)
        for (x,y,z),(dx,dy) in((pts[1],(4.4,2.6)),(pts[2],(4,2.6)),(pts[2],(-3,3.6)),(pts[3],(-2,2.6))):
            seg(m,'root',(x,y,z),(x+s*dx,y+dy,z),.9,W); m.box('root',x+s*dx-.9,y+dy-3,z-.9,1.8,2.6,1.8,G); m.box('root',x+s*dx-1.2,y+dy-.6,z-1.2,2.4,.6,2.4,gd())
        m.box('root',s*3.2-.7,26,-12.4,1.4,1.4,3.4,F,rot=(0,s*50,0),pivot=(s*3,26,-12))
    for i in range(4): m.box('root',-4.3,13+i%2*2,-5+i*3.4,.4,1.4,1.4,G); m.box('root',3.9,13+i%2*2,-5+i*3.4,.4,1.4,1.4,G)
    return m
def bear():
    m=rig(Model('bear')); F=fur('#4a3a30'); T=Mat('#5a7a38',rough=.8); R_=Mat('#c0405a',rough=.6)
    legs(m,(-6,6),(-7,8),8,5.4,F,Mat('#2c221c')); m.box('root',-8.6,7,-10,17.2,13.6,21,F); m.box('root',-7.6,19,-7,15.2,3,14,Mat('#4e6a34',rough=.95)); m.box('root',-5.8,11,-19,11.6,10.4,9.4,F); m.box('root',-3,11,-22.4,6,5,4.4,fur('#8a7058')); m.box('root',-1.2,14.6,-22.9,2.4,1.5,.8,Mat('#141010')); eyes(m,3.4,17,-19.4,'#ff9a8a',1.5)
    for s in(1,-1):
        m.box('root',s*4.4-1.6,20.6,-14.6,3.2,3,1.8,F)
        for i in range(3): m.box('root',s*6-2.2+i*1.6,0,-11.4,.9,1.4,2.4,ivory())
    for i in range(16):
        x=-6+(i*5%13); z=-5+(i*7%13); h=4+(i*3%4); m.box('root',x,21,z,1.3,h,1.3,T,rot=((i%5-2)*12,0,(i%3-1)*18),pivot=(x,21,z)); m.box('root',x-.1,21+h-.6,z-.1,1.5,1.6,1.5,ivory() if i%4 else R_,rot=((i%5-2)*12,0,(i%3-1)*18),pivot=(x,21,z))
    return m
def wyrm():
    m=rig(Model('wyrm')); W=Mat('#1f7a68',rough=.4); L_=Mat('#d8c890',rough=.5); G=GL(SP); Mm=Mat('#a8ffe0',alpha=190,glow=.6)
    P_=[]
    for i in range(26): t=i/25; a=t*7.4+2.6; r=30-t*15; P_.append((math.cos(a)*r,6+t*52,math.sin(a)*r*.75))
    P_+= [(P_[-1][0]*.3,66,-10),(0,66,-22)]
    path(m,'root',P_,3,10,W)
    for i,(x,y,z) in enumerate(P_[2:-1]):
        m.box('root',x-1.3,y+3.4+i*.1,z-1.3,2.6,4.4,2.6,G if i%3==0 else Mm,rot=(0,i*24,18),pivot=(x,y,z))
    hx_,hy,hz=0,62,-38; m.box('root',-7,hy,hz,14,9,17,W); m.box('root',-5.4,hy+.6,hz-9,10.8,5.6,10,W); m.box('root',-5,hy-3.4,hz-7,10,3,20,L_); m.box('root',-5.7,hy+4.6,hz-9.5,2,2,1.2,G); m.box('root',3.7,hy+4.6,hz-9.5,2,2,1.2,G)
    m.box('root',-6.6,hy+5.6,hz-.6,3.6,2.4,1,GL('#fff2a0')); m.box('root',3,hy+5.6,hz-.6,3.6,2.4,1,GL('#fff2a0'))
    for s in(1,-1):
        path(m,'root',[(s*4.6,hy+8.6,hz+9),(s*7,hy+15,hz+15),(s*6.4,hy+22,hz+24),(s*9,hy+27,hz+30)],2.8,1.2,ivory(),G); path(m,'root',[(s*5,hy+1.4,hz-8),(s*13,hy-2,hz-10),(s*18,hy-10,hz-4),(s*22,hy-12,hz+6)],1.1,.5,Mm)
        for i in range(4): m.box('root',s*6.6-.5,hy+1+i*2,hz+12,1,2.4,10+i*2,Mm,rot=(-8+i*9,s*(30-i*4),0),pivot=(s*6.6,hy+4,hz+12))
        for i in range(5): m.box('root',s*(4.4)-.5,hy-1.2,hz-6+i*3,1,2,1,ivory())
    for j in(6,15):
        x,y,z=P_[j]
        for s in(1,-1): path(m,'root',[(x,y-2,z),(x+s*7,y-6,z-4),(x+s*8,y-12,z-7)],3,2,W); [m.box('root',x+s*8-2+i*1.6,y-14,z-9,.9,2.4,2.4,ivory()) for i in range(3)]
    return m
def bell(m,bone,o):
    x,y,z=o; W=Mat('#5a3a26',rough=.8); seg(m,bone,(x,y,z+16),(x,y,z-14),1.4,W); path(m,bone,[(x,y,z-13),(x,y+4,z-17),(x,y+7,z-13.5),(x,y+4,z-10)],1.4,1,W)
    m.box(bone,x-.3,y+.2,z-14.2,.6,3.4,.6,gd()); m.box(bone,x-1.8,y-2.8,z-15.8,3.6,3.2,3.6,gd()); m.box(bone,x-2.5,y-3.9,z-16.5,5,1.3,5,gd()); m.box(bone,x-.8,y-5.2,z-14.8,1.6,1.8,1.6,GL(SP))
    for i,c in enumerate(('#ff8a30','#8affc8','#7ae8ff')): m.box(bone,x-.9,y-1-i*.4,z-7+i*3.4,1.8,1.8,1.2,GL(c)); 
def conj(pose=0):
    m=player('conj','#a87858','#2a4a44','#22302e','#e6eef0','#ffffff',SP,1,V(SP,1,.6)); coat(m,'#23524a','#c8a050',9); C=cl('#e6dcc0')
    m.box('body',-5.4,19.6,-3.4,10.8,4,6.8,fur('#d8ccb0')); m.box('body',-4.9,11.6,-3,9.8,2,6,lc()); m.box('body',-1.2,11.4,-3.7,2.4,2.4,1,GL(SP))
    for i,(x,c) in enumerate(((-4.2,'#ff8a30'),(-2.7,'#b8c0c8'),(2.7,'#7ae8ff'),(4.2,'#a8fff0'))): seg(m,'body',(x,11.6,-3.4),(x,8,-3.7),.3,gd()); m.box('body',x-.7,6.6,-4.2,1.4,1.7,1,GL(c))
    # spirit-mask pushed up on the head, long braid, small antlers of light
    m.box('head',-4.4,29.4,-5,8.8,4.2,1.4,ivory(),rot=(-24,0,0),pivot=(0,30,-4)); m.box('head',-2.8,30.6,-5.5,1.7,1.2,.6,GL(SP),rot=(-24,0,0),pivot=(0,30,-4)); m.box('head',1.1,30.6,-5.5,1.7,1.2,.6,GL(SP),rot=(-24,0,0),pivot=(0,30,-4))
    for s in(1,-1): path(m,'head',[(s*3,32.6,-1),(s*5,36,0),(s*4.6,39.6,-1)],1,.6,GL(SP)); seg(m,'head',(s*5,36,0),(s*7.6,38,-.6),.7,GL(SP))
    path(m,'head',[(0,29,4.2),(.6,24,5.4),(0,18,5.6),(.8,13,5.4)],2.4,1.4,Mat('#e6eef0',rough=.6)); m.box('head',-.4,12,4.6,2.2,1.4,1.8,gd())
    both(m,lambda:(m.box('rarm',3.6,12.4,-2.5,4.8,5,5,fur('#d8ccb0')),m.box('rarm',3.7,18,-2.4,4.6,1,4.8,GL(SP))))
    if pose==0: bell(m,'rarm',(6,11.4,-2)); m.pose(rarm=(66,0,6),larm=(30,0,-14))
    for i in range(3): a=i*2.1+.4; m.box('root',math.cos(a)*11,19+i*3.4,math.sin(a)*11,2.2,2.2,2.2,GL(('#ff8a30','#7ae8ff',SP)[i]),cen=True,rot=(30,i*40,30)); m.box('root',math.cos(a-.25)*11,18.4+i*3.4,math.sin(a-.25)*11,1.2,1.2,1.2,Mat(SP,alpha=130,glow=.8),cen=True,rot=(30,i*40,30))
    return m
if __name__=='__main__':
    s=Scene(1900,1500); s.text('CONJURER',950,40,34,'#ffffff')
    s.add(conj(),250,560,10.5,yaw=-28); s.text('Front',250,630,20); s.add(conj(1),640,560,10.5,yaw=152); s.text('Back',640,630,20)
    s.add(wyrm(),1420,560,5.3,yaw=-30,pitch=-12); s.text('Ultimate: the Great Wyrm',1420,630,20)
    for i,(f,n,t,k_) in enumerate(((fox,'Emberfox','sets enemies on fire',10),(ram,'Stonehorn','draws attacks to itself',8.4),(owl,'Gale Owl','dives and knocks back',10),(serpent,'Mist Serpent','wraps up and holds',9),(stag,'Lantern Stag','heals you',7.4),(bear,'Thornback Bear','heavy hits, hurts attackers',7.8))):
        x=330+(i%3)*620; y=960+(i//3)*400; s.add(f(),x,y,k_,yaw=-34,pitch=-14); s.text(n,x,y+42,22,'#ffffff'); s.text(t,x,y+68,17,'#b8c4d4',bold=False)
    s.save('out/29_conjurer.png')

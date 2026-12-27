"""Exports the Conjurer's spirits and the Transformer's forms: meshes with moving parts."""
import export as X
from export import *
import conjurer as C, transformer as T
from conjurer import part
def fox():
    m=C.fox(); part(m,'head',(0,11,-8.5),lambda x,y,z:z<-8.8 and y>8); 
    for k,c in((0,-5),(1,0),(2,5)): part(m,f'tail{k}',(0,9,6),lambda x,y,z,c=c:z>7 and (x<-1.6 if c<0 else x>1.6 if c>0 else True) if c else z>7 and abs(x)<=1.6)
    return m
def ram(): m=C.ram(); return part(m,'head',(0,14,-9.5),lambda x,y,z:z<-9.4 and y>7)
def owl():
    m=C.owl(); part(m,'spin0',(0,8,0),lambda x,y,z:y<13 and math.hypot(x,z)>6.5); part(m,'wingl',(3.4,20,0),lambda x,y,z:x>3.7 and y<26); return part(m,'wingr',(-3.4,20,0),lambda x,y,z:x<-3.7 and y<26)
def serpent():
    m=C.serpent(); part(m,'head',(-1,20,-4.6),lambda x,y,z:y>18.4 and z<-4.8); part(m,'neck',(3,8,6),lambda x,y,z:y>9.5); return part(m,'spin0',(0,2,0),lambda x,y,z:y<5 and math.hypot(x,z)>11.4)
def stag(): m=C.stag(); return part(m,'head',(0,16,-8),lambda x,y,z:z<-7.2 and y>13.5)
def bear(): m=C.bear(); return part(m,'head',(0,15,-10),lambda x,y,z:z<-10.6 and y>7)
def wyrm():
    m=C.wyrm(); part(m,'head',(0,64,-20),lambda x,y,z:z<-19 and y>44); 
    for i in range(7): lo,hi=5+i*8.4,5+(i+1)*8.4; part(m,f'seg{i}',(0,(lo+hi)/2,0),lambda x,y,z,lo=lo,hi=hi:(lo<=y<hi) or (y<lo and lo==5) or (y>=hi and hi>63))
    return m
def wolf(): m=T.wolf(); part(m,'head',(0,14,-10),lambda x,y,z:z<-10.4 and y>10); return part(m,'tail0',(0,12.5,7.5),lambda x,y,z:z>8.4 and y>8)
def spider():
    m=T.spider(); 
    for s in(1,-1):
        for i in range(4): zz=-2+i*1.5; o=(i-1.5)*6; part(m,f'sleg{i if s>0 else i+4}',(s*2.6,8,zz),lambda x,y,z,s=s,i=i:(x*s>3 and (z<9 or i>2) and z>-10 and min(range(4),key=lambda j:abs(z-((-2+j*1.5)+(j-1.5)*6*min(1.5,max(0,(x*s-2.6)/9)))))==i) and (abs(x)>5.8 or y>8.4) and not(z>2.6 and abs(x)<5.7))
    return m
def phantom(): m=T.phantom(); part(m,'tail0',(0,14,7.4),lambda x,y,z:z>8.4 and abs(x)<3.4); part(m,'wingl',(2.6,14.6,0),lambda x,y,z:x>3.2); return part(m,'wingr',(-2.6,14.6,0),lambda x,y,z:x<-3.2)
def ender():
    m=T.ender(); part(m,'head',(0,31.6,0),lambda x,y,z:y>31.7 and abs(x)<4.5)
    for s,l,a in((1,'leg0','arm0'),(-1,'leg1','arm1')): part(m,a,(s*4.2,30,0),lambda x,y,z,s=s:x*s>4 and y>8 and (y<31) and z>-6.5 and z<2 and x*s<7.8); part(m,l,(s*1.6,17,0),lambda x,y,z,s=s:x*s>.6 and y<17.2 and x*s<3.4 and abs(z)<3)
    return m
def blaze():
    m=T.blaze(); part(m,'head',(0,21,0),lambda x,y,z:y>21.5 and math.hypot(x,z)<5.8)
    for j,(y0,r) in enumerate(((7,6),(14,9.6),(21,8.4))): part(m,f'spin{j}',(0,y0,0),lambda x,y,z,y0=y0,r=r:abs(y-y0)<2 and abs(math.hypot(x,z)-r)<1.2)
    return m
def golem():
    m=T.golem(); part(m,'head',(0,31,-2),lambda x,y,z:y>30.5 and abs(x)<4 and z<-1.5)
    for s,l,a in((1,'leg0','arm0'),(-1,'leg1','arm1')): part(m,a,(s*11,30,0),lambda x,y,z,s=s:x*s>8.7); part(m,l,(s*3.6,13,0),lambda x,y,z,s=s:x*s>0.4 and y<12.2)
    return m
def guardian(): m=T.guardian(); part(m,'tail0',(0,15,6),lambda x,y,z:z>7 and abs(x)<3 and y>8 and z>9.8); return m
def creeper(): 
    m=T.creeper(); part(m,'head',(0,18.6,0),lambda x,y,z:y>18.5 and abs(x)<5 and abs(z)<5.6); 
    for i,(x0,z0) in enumerate(((-2.3,-3.4),(2.3,-3.4),(2.3,3.4),(-2.3,3.4))): part(m,'leg%d'%((0,1,2,3)[i]),(x0,6,z0),lambda x,y,z,x0=x0,z0=z0:y<5 and abs(x-x0)<1 and abs(z-z0)<1)
    return m
def chimera():
    m=T.chimera(); part(m,'head',(0,47,-4),lambda x,y,z:y>43.5 and z<-3.6 and abs(x)<11 or (y>58 and abs(x)<11 and z<0)); part(m,'tail0',(0,21,5),lambda x,y,z:z>7.6 and y<23 and x>-3 and not(abs(x)>15 and y>20))
    for s,w,a,l in((1,'wingl','arm0','leg0'),(-1,'wingr','arm1','leg1')): part(m,w,(s*5,44,8),lambda x,y,z,s=s:x*s>4 and z>6.4 and y>42); part(m,a,(s*11,42,-2),lambda x,y,z,s=s:x*s>9 and z<0 and y<46); part(m,l,(s*5.4,20,2),lambda x,y,z,s=s:x*s>2 and y<20.5 and z<5 and x*s<10.5)
    return m
def levi():
    import npcs as N
    m=N.leviathan(); P=[(0,34,-10),(0,37,0),(3,34,9),(8,26,14),(9,16,12),(3,8,8),(-6,5,8),(-14,7,10),(-20,12,8),(-26,18,1)]
    part(m,'head',(0,35,-10),lambda x,y,z:(z<-11.5 and y>24) or (z<-2 and y>41) or (abs(x)>6 and z<-8 and y>26))
    for i in range(9):
        part(m,f'seg{i}',P[i],lambda x,y,z,i=i:min(range(9),key=lambda j:(x-(P[j][0]+P[j+1][0])/2)**2+(y-(P[j][1]+P[j+1][1])/2)**2+(z-(P[j][2]+P[j+1][2])/2)**2)==i)
    return m
def beast(name,m):
    piv=dict(X.PIV); vb=dict(X.VB); fl=X.flames; X.flames=lambda *a:None
    for b,v in m.bones.items(): X.PIV[b]=tuple(v[1]); X.VB[b]=b
    for b in set(q['bone'] for q in m.boxes):
        if b not in X.PIV: X.PIV[b]=(0,0,0); X.VB[b]=b
    X.PIV['root']=(0,0,0); X.VB['root']='root'
    r=X.mesh(name,m,m.boxes,lean=False,rest=False); X.PIV.clear(); X.PIV.update(piv); X.VB.clear(); X.VB.update(vb); X.flames=fl
    n={}; [n.__setitem__(b['bone'],n.get(b['bone'],0)+1) for b in m.boxes]; print(name,r,n)
def claw():
    m=rig(Model('claw')); D=Mat('#2c2432',kind='leather',rough=.6); S_=Mat('#8d8a98',kind='metal',rough=.4); G=C.GL(T.TC); I=C.ivory()
    m.box('root',-2.6,0,-2.6,5.2,6.4,5.2,D); m.box('root',-3,5.6,-3,6,1.4,6,S_); m.box('root',-3,-.6,-3,6,1.4,6,S_); m.box('root',-3.2,6.8,-3.4,6.4,4.4,6.6,S_); m.box('root',-1.2,2,-3.2,2.4,2.4,.8,G)
    for i in range(3):
        x=-2.6+i*2.6; m.box('root',x-.7,10.6,-2.8,1.4,2.2,2.6,D); m.box('root',x-.45,12,-2.6,.9,9.4,1.9,S_,rot=(-7,0,(i-1)*-6),pivot=(x,12,-2)); m.box('root',x-.28,12.6,-3.1,.56,8.8,.7,G,rot=(-7,0,(i-1)*-6),pivot=(x,12,-2)); m.box('root',x-.4,21,-2.3,.8,2.4,1.2,I,rot=(-7,0,(i-1)*-6),pivot=(x,12,-2))
    for i in range(3): m.box('root',2.6,1+i*2,-1,1.4,1,1.4,I)
    return m
def bellw():
    m=rig(Model('bell')); W=Mat('#5a3a26',rough=.8); seg(m,'root',(0,-9,0),(0,20,0),1.4,W); path(m,'root',[(0,19.6,0),(0,24,-3.4),(0,23.4,-7),(0,20.6,-7.4)],1.4,1,W)
    m.box('root',-.3,17.8,-7.7,.6,2.8,.6,gd()); m.box('root',-1.9,14.2,-9.3,3.8,3.8,3.8,gd()); m.box('root',-2.6,13,-10,5.2,1.4,5.2,gd()); m.box('root',-.8,11.6,-8.2,1.6,1.7,1.6,C.GL(C.SP))
    for i,c in enumerate(('#ff8a30','#8affc8','#7ae8ff')): m.box('root',-1,5+i*3.6,-1,2,1.4,2,C.GL(c))
    m.box('root',-1.1,-2.4,-1.1,2.2,5,2.2,lc()); return m
from lore import lc,gd
def pix():
    import cv2,json
    def tx(n,rows,pal):
        a=np.zeros((16,16,4),np.uint8)
        for y,r in enumerate(rows):
            for x,c in enumerate(r):
                if c in pal: h=pal[c]; a[y,x]=[int(h[i:i+2],16) for i in(4,2,0)]+[255]
        cv2.imwrite(X.RES+f'textures/item/{n}.png',a); json.dump({'parent':'minecraft:item/generated','textures':{'layer0':f'mutations:item/{n}'}},open(X.RES+f'models/item/{n}.json','w'),indent=1); json.dump({'model':{'type':'minecraft:model','model':f'mutations:item/{n}'}},open(X.RES+f'items/{n}.json','w'),indent=1)
    tx('spirit_mask',['..g..........g..','..gg........gg..','...g..g..g..g...','...gg.g..g.gg...','....gwwwwwwg....','...wwwwwwwwww...','..wwwwwwwwwwwW..','..wwrwwwwwwrwW..','..wggGwwwwGggW..','..wwgGwwwwGgwW..','..wwwwwWWwwwwW..','...wwwwWWwwwW...','...wwkkkkkkwW...','....wwkwwkwW....','.....wwwwwW.....','......WWWW......'],dict(g='8affc8',w='efe6cd',W='b8a988',G='e8fff4',k='4a3426',r='c84a4a'))
    tx('helix_vial',['.....cccccc.....','.....cCCCCc.....','......cccc......','......l..l......','.....lp..ql.....','....l..pq..l....','....l..qp..l....','...l..q..p..l...','...l.q....p.l...','...lPq....pPl...','...lPPqPPpPPl...','...lPPPqpPPPl...','...lPPPpqPPPl...','...lPPpPPqPPl...','....lllllllll...'[:16],'................'],dict(c='6a4a34',C='9a7050',l='d8e4ee',p='ff5aa8',q='ffd0e6',P='8a2a5c'))
def main():
    beast('leviathan',levi())
    for n,f in dict(emberfox=fox,stonehorn=ram,gale_owl=owl,mist_serpent=serpent,lantern_stag=stag,thornback_bear=bear,great_wyrm=wyrm).items(): beast('spirit_'+n,f())
    for n,f in dict(wolf=wolf,spider=spider,creeper=creeper,phantom=phantom,guardian=guardian,iron_golem=golem,blaze=blaze,enderman=ender,chimera=chimera).items(): beast('form_'+n,f())
    
    for n,f in dict(calling_bell=bellw,gene_claw=claw).items(): print(n,X.weapon(n,f())); X.icon(n,f()); X.item(n)
    pix()
    print('conjurer',X.look('conjurer',C.conj(1))); print('transformer',X.look('transformer',T.trans()))
if __name__=='__main__': main()

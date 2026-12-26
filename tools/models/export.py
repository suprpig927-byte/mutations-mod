"""Exports the preview models into the mod: entity meshes (.mesh + 2 textures) and item models."""
import struct, json, os, sys, cv2, numpy as np, math, zlib
from kit import *
import looks, older, lore, mobs, npcs, weap2
RES='/home/claude/mutations-mod/src/main/resources/assets/mutations/'
for d in('mesh','textures/entity/mesh','textures/item/weapon','textures/item/icon'): os.makedirs(RES+d,exist_ok=True)
def pack(imgs):
    """shelf-pack a list of (h,w,4) images -> (atlas size, positions)"""
    order=sorted(range(len(imgs)),key=lambda i:(-imgs[i].shape[0],-imgs[i].shape[1])); area=sum(i.shape[0]*i.shape[1] for i in imgs)
    W=16
    while W*W<area*1.12: W*=2
    for w,h in ((W,W//2),(W,W),(W*2,W),(W*2,W*2)):
        x=y=row=0; pos={}; ok=True
        for i in order:
            a,b=imgs[i].shape[:2]
            if x+b>w: x=0;y+=row;row=0
            if y+a>h or b>w: ok=False;break
            pos[i]=(x,y); x+=b; row=max(row,a)
        if ok: return w,h,pos
    raise Exception('pack')
def faces(m,b):
    """yields (face,o,u,v,img,glow) in model rest space incl. the box's own rotation"""
    R=rotm(b['rot']); w,h,d=b['s']; tw,th,td=b['ts']; X,Y,Z=np.eye(3); o=b['o']; pv=b['pivot']
    D={'f':(o+[w,h,0],-X*w,-Y*h,tw,th),'b':(o+[0,h,d],X*w,-Y*h,tw,th),'r':(o+[w,h,d],-Z*d,-Y*h,td,th),'l':(o+[0,h,0],Z*d,-Y*h,td,th),'u':(o+[w,h,d],-X*w,-Z*d,tw,td),'d':(o+[w,0,0],-X*w,Z*d,tw,td)}
    for f in b['faces']:
        q,u,v,a,c=D[f]; mt=b['mat']; mt=mt.get(f,mt.get('*')) if isinstance(mt,dict) else mt
        if mt is None: continue
        img,g=mt.paint(f,max(1,round(a*b['dens'])),max(1,round(c*b['dens'])),zlib.crc32(f"{m.name}{b['id']}{f}".encode()))
        yield f,R@(q-pv)+pv,R@u,R@v,img,g
VB={'head':'head','body':'body','rarm':'right_arm','larm':'left_arm','rleg':'right_leg','lleg':'left_leg','root':'floor','rwing':'right_wing','lwing':'left_wing'}
PIV={'head':(0,24,0),'body':(0,24,0),'rarm':(5,22,0),'larm':(-5,22,0),'rleg':(1.9,12,0),'lleg':(-1.9,12,0),'root':(0,0,0),'rwing':(1.5,22,2.6),'lwing':(-1.5,22,2.6)}
def atlas(fs):
    keys={}; imgs=[]; idx=[]
    for f in fs:
        k=(f[4].shape,f[4].tobytes(),np.round(f[5],2).tobytes()); 
        if k not in keys: keys[k]=len(imgs); imgs.append((f[4],f[5]))
        idx.append(keys[k])
    w,h,pos=pack([i for i,_ in imgs]); A=np.zeros((h,w,4),np.uint8); G=np.zeros((h,w,4),np.uint8)
    for i,(im,g) in enumerate(imgs):
        x,y=pos[i]; a,b=im.shape[:2]; A[y:y+a,x:x+b]=im; q=im.copy(); q[...,:3]=np.clip(q[...,:3].astype(float)*1.12,0,255); q[...,3]=np.clip(im[...,3]*np.clip(g,0,1),0,255); q[q[...,3]<20]=0; G[y:y+a,x:x+b]=q
    return w,h,A,G,[pos[i] for i in idx]
def png(p,a): cv2.imwrite(p,cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA))
def mesh(name,m,boxes,lean=True,rest=True):
    """write name.mesh; geometry is in vanilla model space (x,y flipped), one group per humanoid bone"""
    lb=m.bones['body'][2] if lean else (0,0,0); Rb=rotm(lb); pb=np.array([0,12,0.]); up={'head','body','rarm','larm','rwing','lwing'}
    flames(m,boxes); fs=[];own=[]
    for b in boxes:
        for f in faces(m,b): fs.append(f); own.append(b['bone'])
    for k in set(own):
        if k.endswith('_f'): v=np.array([[b['pivot'][0],b['o'][1],b['pivot'][2]] for b in boxes if b['bone']==k]); PIV[k]=tuple(v.mean(0)*[1,1,1]-[0,0,0])[:1]+(float(v[:,1].min()),)+tuple(v.mean(0))[2:]; up.add(k); VB[k]=VB[k[:-2]]+'.flame'
    w,h,A,G,pos=atlas(fs); out={b:([],[],[]) for b in dict.fromkeys(own)}
    pv={b:(Rb@(np.array(PIV[b],float)-pb)+pb if b in up else np.array(PIV[b],float)) for b in out}
    for f,bn,(x,y) in zip(fs,own,pos):
        _,o,u,v,im,g=f; P=[o+u,o,o+v,o+u+v]
        if bn in up and lean: P=[Rb@(q-pb)+pb for q in P]
        P=[(q-pv[bn])*[-1,-1,1] for q in P]; n=np.cross(P[2]-P[1],P[0]-P[1]); ln=np.linalg.norm(n)
        if ln<1e-6: continue
        n=n/ln*1.0
        a,b_=im.shape[:2]; e=.03; U=((x+b_-e)/w,(x+e)/w,(x+e)/w,(x+b_-e)/w); V=((y+e)/h,(y+e)/h,(y+a-e)/h,(y+a-e)/h)
        rec=b''.join(struct.pack('>5f',*P[i],U[i],V[i]) for i in range(4)); 
        tr=((im[...,3]<250)&(im[...,3]>8)).any(); out[bn][1 if tr else 0].append((rec,n)); 
        if (np.clip(g,0,1)*im[...,3]).max()>=20: out[bn][2].append((rec,n))
    with open(RES+f'mesh/{name}.mesh','wb') as F_:
        F_.write(struct.pack('>i',len(out)))
        for b,L_ in out.items():
            nm=VB[b].encode(); F_.write(struct.pack('>H',len(nm))+nm); q=pv[b]; q0=(Rb@(np.array(PIV[b[:-2]],float)-pb)+pb) if b.endswith('_f') else None; F_.write(struct.pack('>3f',*((-q[0],24-q[1],q[2]) if q0 is None else (-(q-q0)[0],-(q-q0)[1],(q-q0)[2])))); r=m.bones[b][2] if rest and b in m.bones and b not in('root','body') else (0,0,0); F_.write(struct.pack('>3f',-math.radians(r[0]),-math.radians(r[1]),math.radians(r[2])))
            for l in L_:
                F_.write(struct.pack('>i',len(l)))
                for rec,n in l: F_.write(rec+struct.pack('>3f',*n))
    png(RES+f'textures/entity/mesh/{name}.png',A); png(RES+f'textures/entity/mesh/{name}_glow.png',G); return len(fs),(w,h)
def flames(m,boxes):
    '''fire boxes hang on their own part so they can flicker'''
    for b in boxes:
        q=b['mat']
        if isinstance(q,Mat) and q.glow==1 and q.rough==1 and q.detail and b['bone'] in('head','body','rarm','larm'): b['bone']+='_f'
def eyes(m):
    e,i,g=m.eye
    if not g: return []
    n=len(m.boxes); E=Mat(e,glow=1,rough=.05,edge=0,grad=0); I=Mat(i,glow=.8,rough=.05,edge=0,grad=0)
    for s in(1,-1): m.box('head',(2 if s>0 else -3),27,-4.12,1,1,.1,E,faces='f'); m.box('head',(1 if s>0 else -2),27,-4.12,1,1,.1,I,faces='f')
    return m.boxes[n:]
CORE={'rarm':((4,8),(-2,2)),'larm':((-8,-4),(-2,2)),'rleg':((0,4),(-2,2)),'lleg':((-4,0),(-2,2)),'body':((-4,4),(-2,2)),'head':((-4,4),(-4,4))}
def wrap(bs,g=.42):
    '''coats and plates that go all the way round a limb must clear the skin's outer layer (sleeves, jacket)'''
    for b in bs:
        c=CORE.get(b['bone'].replace('_f',''))
        if not c or any(b['rot']): continue
        if b['bone']=='head': g2=.62
        else: g2=g
        (x0,x1),(z0,z1)=c; o,s_=b['o'],b['s']
        if o[0]<=x0+.05 and o[0]+s_[0]>=x1-.05 and o[2]<=z0+.05 and o[2]+s_[2]>=z1-.05:
            h=(b['id']%5)*.012; lo=np.array([min(o[0],x0-g2-h),o[1],min(o[2],z0-g2-h)]); hi=np.array([max(o[0]+s_[0],x1+g2+h),o[1]+s_[1],max(o[2]+s_[2],z1+g2+h)]); b['o']=lo; b['s']=hi-lo
def look(name,m,drop=lambda b:False,lean=False):
    wrap(m.boxes[m.base:] if m.base<len(m.boxes) else [])
    bs=[b for b in m.boxes if b['id']>=m.base and not drop(b)]+eyes(m); return mesh('look_'+name,m,bs,lean=False,rest=False)
def elastic_game():
    m=looks.elastic(); keep=[b for b in m.boxes if b['bone']!='body' or b['o'][0]+b['s'][0]<4.6]; m.boxes=[b for b in keep if abs(b['pivot'][0])<4.6 or b['bone']!='body']
    K=Mat('#f590c0',rough=.12,grad=2); Q=Mat('#c8407e',rough=.12); W=Mat('#ffe0f0',rough=.1)
    m.box('rarm',3.8,11.6,-2.2,4.4,12.4,4.4,K); [m.box('rarm',3.6,y,-2.4,4.8,1.4,4.8,Q) for y in (17,20.4)]; m.box('rarm',3.1,8.6,-3,5.8,5.6,6,K); [m.box('rarm',3.3+i*1.4,9,-3.4,1.2,3,1,W) for i in range(4)]; return m
def looks_all():
    for n,f in looks.NEW:
        k=n.lower().replace(' ','_'); m=elastic_game() if k=='elastic' else f(); print(k,look(k,m))
    m=lore.keeper_()
    for b in m.boxes[m.base:]:   # the open book and its glyphs stay in front; only the pages circle
        if b['bone']=='root' and b['pivot'][2]<-10 and b['pivot'][0]<-4 and b['s'][2]!=.35 or (b['bone']=='root' and b['s'][0]<1): b['bone']='body'
    print('lore',look('lore_keeper',m))
    for k,f in (('colossus',older.colossus),('cryo',older.cryo),('pyro',older.pyro),('stormcaller',older.storm)): print(k,look(k,f()))
    m=older.host(); n=len(m.boxes); print('host',look('host',m,lambda b:b['id']>=n-16))
    m=older.wings()
    for b in m.boxes:
        i=b['id']-m.base
        if 0<=i<46: b['bone']='rwing'
        elif 46<=i<92: b['bone']='lwing'
    m.bone('rwing',(1.5,22,2.6)); m.bone('lwing',(-1.5,22,2.6)); print('wings',look('fierce_wings',m))
def mobs_all():
    print(mesh('warden_director',(m:=mobs.warden()),m.boxes)) if 0 else None
    m=mobs.warden(); print('warden',mesh('warden_director',m,m.boxes[:-8]))
    for f in mobs.FORMS: m=mobs.zero(f); print('zero',f,mesh('subject_zero' if f=='base' else 'subject_zero_'+f,m,m.boxes))
    for k in mobs.FE: m=mobs.failed(k); print(k,mesh('failed_'+k,m,m.boxes))
    for n,f in npcs.HAVEN+npcs.FOES[:5]:
        k=n.split(' (')[0].lower().replace(' ','_').replace('-','_'); m=f(); print(k,mesh('npc_'+k,m,m.boxes))
DIR={'f':'north','b':'south','l':'west','r':'east','u':'up','d':'down'}
def weapon(name,m,bow=False):
    fs=[];own=[]
    lo=np.full(3,9e9);hi=-lo
    for b in m.boxes:
        lo=np.minimum(lo,b['o']);hi=np.maximum(hi,b['o']+b['s'])
        for f in faces(m,b): fs.append(f);own.append(b)
    for i,(f,b) in enumerate(zip(fs,own)):
        if np.mean(f[5])>=.5: im=f[4].copy(); im[...,:3]=np.clip(im[...,:3]*.62+255*.38,0,255); fs[i]=f[:4]+(im,f[5])   # held items are shaded, so glowing parts start brighter
    w,h,A,_,pos=atlas(fs); png(RES+f'textures/item/weapon/{name}.png',A)
    gy=8 if bow else 1.6; s=min(1,(31.9-gy)/hi[1],(gy+15.9)/max(.1,-lo[1]),23.9/max(abs(lo[0]),abs(hi[0])),23.9/max(abs(lo[2]),abs(hi[2]))); T=np.array([8,gy,8]); el={}
    for f,b,(x,y) in zip(fs,own,pos):
        e=el.setdefault(id(b),dict(b=b,faces={},g=[])); im=f[4]; a,c=im.shape[:2]; x0,y0,x1,y1=[q*16 for q in(x/w,y/h,(x+c)/w,(y+a)/h)]
        uv=[x1,y1,x0,y0] if f[0] in'ud' else [x0,y0,x1,y1]; e['faces'][DIR[f[0]]]=dict(uv=[round(q,4) for q in uv],texture='#0'); e['g'].append(float(np.mean(f[5])))
    E=[]
    for e in el.values():
        b=e['b']; q=dict(**{'from':[round(float(v),3) for v in b['o']*s+T],'to':[round(float(v),3) for v in (b['o']+b['s'])*s+T]}); 
        if any(b['rot']): q['rotation']=dict(origin=[round(float(v),3) for v in b['pivot']*s+T],x=round(float(b['rot'][0]),2),y=round(float(b['rot'][1]),2),z=round(float(b['rot'][2]),2))
        g=round(15*min(1,np.mean(e['g'])*1.1)); 
        if g>1: q['light_emission']=int(g)
        if g>=8: q['shade_direction_override']='up'
        q['faces']=e['faces']; E.append(q)
    fp=round(.56*min(1,19/hi[1],7/max(3,(hi[0]-lo[0])*.62)),3)
    tp=round(.85*min(1,14/max(3,(hi[0]-lo[0]))+.12),3)
    if bow: D=dict(thirdperson_righthand=dict(rotation=[-80,260,-85],translation=[-1,-2,2.5],scale=[.8]*3),thirdperson_lefthand=dict(rotation=[-80,-280,85],translation=[-1,-2,2.5],scale=[.8]*3),firstperson_righthand=dict(rotation=[0,-90,-20],translation=[1.13,3.2,1.13],scale=[.6]*3),firstperson_lefthand=dict(rotation=[0,90,20],translation=[1.13,3.2,1.13],scale=[.6]*3))
    else: D=dict(thirdperson_righthand=dict(rotation=[0,-90,10],translation=[0,4,.5],scale=[tp]*3),thirdperson_lefthand=dict(rotation=[0,90,-10],translation=[0,4,.5],scale=[tp]*3),firstperson_righthand=dict(rotation=[0,-90,-20],translation=[1.13,3.2,1.13],scale=[fp]*3),firstperson_lefthand=dict(rotation=[0,90,20],translation=[1.13,3.2,1.13],scale=[fp]*3))
    D['ground']=dict(rotation=[0,0,-45 if not bow else 0],translation=[0,2,0],scale=[.5]*3)
    json.dump(dict(textures={'0':f'mutations:item/weapon/{name}','particle':f'mutations:item/weapon/{name}'},display=D,elements=E),open(RES+f'models/item/{name}.json','w'),separators=(',',':')); return len(E),(w,h),round(s,2)
def icon(name,m,bow=False,size=64):
    q=Model(m.name); q.boxes=[dict(b) for b in m.boxes]; q.bone('w',(0,0,0),(0,0,-45)); 
    if not bow: 
        for b in q.boxes: b['bone']='w'
        q.bones['w']=(None,np.zeros(3),(0,0,45))
    else:
        for b in q.boxes: b['bone']='w'
        q.bones['w']=(None,np.zeros(3),(0,0,45))
    C=rotm((-10,0,0))@rotm((0,-20,0)); pts=np.array([C@p for o,u,v,_,_ in q.quads() for p in(o,o+u,o+v,o+u+v)]); lo,hi=pts.min(0),pts.max(0); k=(size*4-14)/max(hi[0]-lo[0],hi[1]-lo[1]); cx=size*2+(lo[0]+hi[0])/2*k; cy=size*2+(lo[1]+hi[1])/2*k
    r=[]
    for bg in('#000000','#ffffff'):
        s=Scene(size*4,size*4,(bg,bg)); s.add(q,cx,cy,k,yaw=-20,pitch=-10,shadow=False); im=cv2.resize(s.rgb+s.em*.25,(size,size),interpolation=cv2.INTER_AREA); r.append(np.clip(im,0,1))
    a=np.clip(1-(r[1]-r[0]).mean(-1),0,1); a[a<.12]=0; c=np.where(a[...,None]>0,r[0]/np.maximum(a[...,None],1e-3),0); png(RES+f'textures/item/icon/{name}.png',(np.dstack([np.clip(c*1.06,0,1),np.where(a>.55,1,a)])*255).astype(np.uint8))
    json.dump(dict(parent='minecraft:item/generated',textures=dict(layer0=f'mutations:item/icon/{name}')),open(RES+f'models/item/{name}_icon.json','w'))
def item(name,inner=None):
    mo=lambda n:{'type':'minecraft:model','model':f'mutations:item/{n}'}
    json.dump({'model':{'type':'minecraft:select','property':'minecraft:display_context','cases':[{'when':['gui','fixed'],'model':mo(name+'_icon')}],'fallback':inner or mo(name)}},open(RES+f'items/{name}.json','w'),indent=1)
def weapons_all():
    mo=lambda n:{'type':'minecraft:model','model':f'mutations:item/{n}'}
    for n,f in weap2.ALL.items():
        bow=n=='echo_bow'; print(n,weapon(n,f(),bow)); icon(n,f(),bow)
        if bow:
            for i,p in enumerate((.35,.7,1.0)): weapon(f'echo_bow_pulling_{i}',weap2.echobow(p),True)
            item(n,{'type':'minecraft:condition','property':'minecraft:using_item','on_false':mo(n),'on_true':{'type':'minecraft:range_dispatch','property':'minecraft:use_duration','scale':.05,'entries':[{'model':mo(n+'_pulling_1'),'threshold':.65},{'model':mo(n+'_pulling_2'),'threshold':.9}],'fallback':mo(n+'_pulling_0')}})
        else: item(n)
if __name__=='__main__':
    a=sys.argv[1:] or ['looks','mobs','weapons']
    for q in a: globals()[q+'_all']()

import pickle,sys,numpy as np,cv2
# quick top-down slice viewer: python3 bpview.py name y0 y1 ... : height map between y0..y1 (looking down)
name=sys.argv[1]; d,m,o=pickle.load(open(f'bpout/{name}.pkl','rb')); y0,y1=int(sys.argv[2]),int(sys.argv[3])
import lab as L
def col(b):
    n=b.split('[')[0].replace('mutations:','').replace('minecraft:','').replace('@','')
    for c in(n,n.replace('_stairs','_planks'),n.replace('_stairs','s'),n.replace('_slab','_planks'),n.replace('_slab','s'),n.replace('_fence','_planks'),n+'_top',n+'_side',n+'_front',n.replace('_bed','_wool'),n.replace('_carpet','_wool')):
        try: t=L.tex(c); a=t[...,3:]/255.; return (t[...,:3]*a).sum((0,1))/max(a.sum(),1)
        except Exception: pass
    return dict(water=(50,110,210),ground=(110,160,70),soil=(120,85,60),heart_crystal=(70,230,190),chest=(200,140,60),specimen_chamber=(80,240,120)).get(n,(230,60,230) if 'glow' not in n else (90,240,210))
C={}
xs=[p[0] for p in d];zs=[p[2] for p in d];X0,X1,Z0,Z1=min(xs),max(xs),min(zs),max(zs); H=np.zeros((Z1-Z0+1,X1-X0+1,3)); Y=np.full(H.shape[:2],-999)
for (x,y,z),b in d.items():
    if y0<=y<=y1 and b!='air' and y>Y[z-Z0,x-X0]:
        Y[z-Z0,x-X0]=y; C.setdefault(b,col(b)); H[z-Z0,x-X0]=np.array(C[b])*(.45+.55*(y-y0+1)/(y1-y0+1))
for x,y,z,k in m:
    if y0<=y<=y1: H[z-Z0,x-X0]=(255,0,0) if k.startswith(('npc','boss')) else (255,160,0)
s=int(1500/max(H.shape[:2])); im=cv2.resize(H[...,::-1].clip(0,255).astype(np.uint8),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
for i in range(0,X1-X0+1,10): cv2.putText(im,str(X0+i),(i*s,12),0,.45,(255,255,255),1)
for i in range(0,Z1-Z0+1,10): cv2.putText(im,str(Z0+i),(0,i*s+12),0,.45,(255,255,255),1)
cv2.imwrite(sys.argv[4],im)

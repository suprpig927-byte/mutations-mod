"""Decor blocks: textures, models, states, items, loot, recipes, lang, tags."""
import json,os,cv2,numpy as np
M='/home/claude/mutations-mod/src/main/resources/'; A=M+'assets/mutations/'; D=M+'data/'
r=np.random.RandomState(5)
def jw(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w'),indent=1)
def tw(n,a): cv2.imwrite(A+f'textures/block/{n}.png',cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
def rd(n): 
    i=cv2.imread(A+f'textures/block/{n}.png',-1); i=cv2.cvtColor(i,cv2.COLOR_BGR2BGRA) if i.shape[2]==3 else i; return cv2.cvtColor(i,cv2.COLOR_BGRA2RGBA).astype(float)
def solid(c,n=6): a=np.zeros((16,16,4)); a[...,:3]=np.array(c)+r.randint(-n,n+1,(16,16,1)); a[...,3]=255; return a
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
LANG={}; PICK=[]; RAISE=[]
def cube(n,tex=None,em=0,**t): 
    f={d:{'texture':'#'+(d if d in t else 'all'),'uv':[0,0,16,16],'cullface':d} for d in('north','south','east','west','up','down')}
    T={'all':f'mutations:block/{tex or n}','particle':f'mutations:block/{tex or n}'}; T.update({k:f'mutations:block/{v}' for k,v in t.items()})
    e={'from':[0,0,0],'to':[16,16,16],'faces':f}
    if em: e['light_emission']=em
    jw(A+f'models/block/{n}.json',{'parent':'minecraft:block/block','textures':T,'elements':[e]})
def reg(n,name,facing=False,pick=True,recipe=None,drop=True):
    jw(A+f'blockstates/{n}.json',{'variants':{'':{'model':f'mutations:block/{n}'}} if not facing else {f'facing={d}':dict(model=f'mutations:block/{n}',**({'y':y} if y else {})) for d,y in(('north',0),('east',90),('south',180),('west',270))}})
    jw(A+f'items/{n}.json',{'model':{'type':'minecraft:model','model':f'mutations:block/{n}'}})
    jw(D+f'mutations/loot_table/blocks/{n}.json',{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'mutations:{n}'}]}]} if drop else {'type':'minecraft:block'})
    LANG[f'block.mutations.{n}']=name
    if pick: PICK.append('mutations:'+n)
    if recipe: jw(D+f'mutations/recipe/{n}.json',recipe)
def shaped(pat,key,res,n): return {'type':'minecraft:crafting_shaped','category':'building','key':key,'pattern':pat,'result':{'id':'mutations:'+res,'count':n}}
def sless(ing,res,n): return {'type':'minecraft:crafting_shapeless','category':'building','ingredients':ing,'result':{'id':'mutations:'+res,'count':n}}
for k,(c,nm_,dye) in dict(teal=('58f0cf','Teal','cyan'),white=('fff0c8','Warm','white'),red=('ff4a42','Red','red'),amber=('ffb04a','Amber','orange'),purple=('c060ff','Purple','purple'),green=('58e878','Green','lime')).items():
    n=f'{k}_glow_panel'; a=solid(hx(c),5); y,x=np.mgrid[:16,:16]; e=np.minimum.reduce([x,y,15-x,15-y]); a[...,:3]*=np.where(e==0,.62,np.where(e==1,.86,1.))[...,None]; a[4:12,4:12,:3]=a[4:12,4:12,:3]*.6+255*.4
    tw(n,a); cube(n,em=15); reg(n,f'{nm_} Glow Panel',recipe=shaped(['GDG','DSD','GDG'],{'G':'minecraft:glass','D':f'minecraft:{dye}_dye','S':'minecraft:glowstone'},n,8))
side=solid((62,66,74),5); side[0]=side[-1]=side[:,0]=side[:,-1]=(40,43,50,255); tw('monitor_side',side)
for n,c,nm_ in(('monitor','58f0cf','Monitor'),('amber_monitor','ffb04a','Amber Monitor')):
    a=side.copy(); C=hx(c); a[2:13,2:14,:3]=C*.16
    for yy,l in((3,7),(5,9),(7,4),(8,6)): a[yy,3:3+l,:3]=C*(.6+.4*(yy%3==0))
    for xx,h in((8,3),(9,2),(10,4),(11,1),(12,3)): a[11-h:12,xx,:3]=C
    a[14,3,:3]=(80,230,110); a[14,5,:3]=(230,80,70); tw(n+'_front',a)
    jw(A+f'models/block/{n}.json',{'parent':'minecraft:block/block','textures':{'side':'mutations:block/monitor_side','front':f'mutations:block/{n}_front','particle':'mutations:block/monitor_side'},'elements':[
     {'from':[0,0,0],'to':[16,16,16],'faces':{d:{'texture':'#side','uv':[0,0,16,16],'cullface':d} for d in('south','east','west','up','down')}},
     {'from':[0,0,0],'to':[16,16,0.01],'light_emission':12,'faces':{'north':{'texture':'#front','uv':[0,0,16,16],'cullface':'north'}}}]})
    reg(n,nm_,True,recipe=shaped(['III','GPR','III'],{'I':'minecraft:iron_ingot','G':'minecraft:glass_pane','P':f'mutations:{"teal" if n=="monitor" else "amber"}_glow_panel','R':'minecraft:redstone'},n,1))
a=rd('mutagen_crystal_block')[:16]; g=a[...,:3].max(2,keepdims=True)/255; b=a.copy(); b[...,:3]=hx('50f0d0')*(.35+.75*g)+np.clip(g-.8,0,1)*300; tw('heart_crystal',b); cube('heart_crystal',em=11); reg('heart_crystal','Heart Crystal')
m=rd('meteorite')[:16].copy(); C=hx('58f080'); p=[(0,5),(1,5),(2,6),(3,7),(4,7),(5,8),(6,8),(7,9),(8,8),(9,7),(10,7),(11,6),(12,6),(13,5),(14,5),(15,5),(5,9),(4,10),(3,11),(2,12),(2,13),(1,14),(1,15),(9,8),(10,9),(11,10),(11,11),(12,12),(13,13),(13,14),(14,15),(8,0),(8,1),(7,2),(7,3),(8,4),(8,5),(7,6)]
for y,x in p:
    m[y,x,:3]=C
    for dy,dx in((0,1),(1,0),(0,-1)):
        Y,X=(y+dy)%16,(x+dx)%16
        if (Y,X) not in p: m[Y,X,:3]=m[Y,X,:3]*.45+C*.42
tw('irradiated_meteorite',m); cube('irradiated_meteorite',em=9); reg('irradiated_meteorite','Irradiated Meteorite')
stem=solid((214,205,180),10); tw('glowcap_stem',stem)
for k,c,nm_ in(('pink','ff7ad0','Pink Glowcap'),('teal','6affd0','Teal Glowcap'),('gold','ffd060','Golden Glowcap')):
    n='glowcap_'+k; a=solid(hx(c),10); 
    for yy,xx in((3,3),(4,10),(9,6),(11,12),(13,2)): a[yy:yy+2,xx:xx+2,:3]=255*.6+hx(c)*.4
    tw(n,a); F=lambda t,x0,y0,z0,x1,y1,z1:{d:{'texture':t,'uv':[0,0,x1-x0 if d in('north','south','up','down') else z1-z0,y1-y0 if d not in('up','down') else z1-z0]} for d in('north','south','east','west','up','down')}
    jw(A+f'models/block/{n}.json',{'parent':'minecraft:block/block','textures':{'s':'mutations:block/glowcap_stem','c':f'mutations:block/{n}','particle':f'mutations:block/{n}'},'elements':[
     {'from':[6.5,0,6.5],'to':[9.5,9,9.5],'faces':F('#s',6,0,6,9,9,9)},{'from':[2.5,8,2.5],'to':[13.5,12,13.5],'light_emission':13,'faces':F('#c',2,8,2,13,12,13)},{'from':[4.5,12,4.5],'to':[11.5,14.5,11.5],'light_emission':13,'faces':F('#c',4,12,4,11,14,11)},
     {'from':[11.5,0,3],'to':[13,4,4.5],'faces':F('#s',0,0,0,2,4,2)},{'from':[10.5,4,2],'to':[14,6,5.5],'light_emission':13,'faces':F('#c',0,0,0,4,2,4)}]})
    reg(n,nm_,pick=False)
v=solid((90,250,215),14); tw('heart_vine',v); F2=lambda w,h:{d:{'texture':'#v','uv':[0,0,w,h if d not in('up','down') else w]} for d in('north','south','east','west','up','down')}
jw(A+'models/block/heart_vine.json',{'parent':'minecraft:block/block','textures':{'v':'mutations:block/heart_vine','particle':'mutations:block/heart_vine'},'elements':[{'from':[7.2,0,7.2],'to':[8.8,16,8.8],'light_emission':12,'faces':F2(2,16)},{'from':[5.5,9,7],'to':[7.5,11,9],'light_emission':14,'faces':F2(2,2)},{'from':[8.5,3,7],'to':[10.5,5,9],'light_emission':14,'faces':F2(2,2)}]}); reg('heart_vine','Heart Vine',pick=False)
# the thing in the tank: three blocks tall, one block down from the middle
f=solid((38,46,44),7); f[:, :, 1]+=6; tw('tank_specimen',f); e_=solid((230,255,240),4); tw('tank_eyes',e_)
B=lambda x0,y0,z0,x1,y1,z1,t='#b',em=0,rot=None:dict({'from':[x0,y0,z0],'to':[x1,y1,z1],'faces':{d:{'texture':t,'uv':[0,0,min(16,(x1-x0) if d in('north','south','up','down') else (z1-z0)),min(16,(y1-y0) if d not in('up','down') else (z1-z0))]} for d in('north','south','east','west','up','down')}},**({'light_emission':em} if em else {}),**({'rotation':rot} if rot else {}))
R=lambda ang,ax,o:{'angle':ang,'axis':ax,'origin':o}
jw(A+'models/block/tank_specimen.json',{'parent':'minecraft:block/block','textures':{'b':'mutations:block/tank_specimen','e':'mutations:block/tank_eyes','particle':'mutations:block/tank_specimen'},'elements':[
 B(4,3,5.5,12,15,10.5),B(4.5,15.5,4.5,11.5,22.5,11.5),B(5.6,18.4,4.3,7.2,19.6,4.6,'#e',15),B(8.8,18.4,4.3,10.4,19.6,4.6,'#e',15),
 B(.8,2,6,3.6,15,10,rot=R(-10,'z',[3,14,8])),B(12.4,-1,5.5,15.6,15,10.5,rot=R(12.5,'z',[13,14,8])),B(4.4,-11,6,7.4,3.5,10,rot=R(-7.5,'x',[6,3,8])),B(8.6,-11,6,11.6,3.5,10,rot=R(9,'x',[10,3,8])),
 B(6.5,22,6,8,26,7.5,rot=R(-22.5,'z',[7,22,7])),B(9,22,7,10.5,25,8.5,rot=R(22.5,'z',[9,22,8])),B(7.4,15,10.5,8.6,31,11.7)]}); reg('tank_specimen','Tank Specimen',True)
L=A+'lang/en_us.json'; o=json.load(open(L)); LANG['chat.haven']='Haven'; LANG.pop('chat.haven'); o.update(LANG); json.dump(o,open(L,'w'),indent=2,ensure_ascii=False)
p=D+'minecraft/tags/block/mineable/pickaxe.json'; o=json.load(open(p)); o['values']+= [x for x in PICK if x not in o['values']]; json.dump(o,open(p,'w'),indent=2)
# loot for the crater camp
it=lambda n,w=1,lo=1,hi=1:{'type':'minecraft:item','name':n,'weight':w,**({'modifier':{'type':'minecraft:set_count','count':{'type':'minecraft:uniform','min':lo,'max':hi}}} if hi>1 else {})}
U=lambda a,b_:{'type':'minecraft:uniform','min':a,'max':b_}
jw(D+'mutations/loot_table/chests/crater_camp.json',{'type':'minecraft:chest','pools':[
 {'rolls':U(3,5),'entries':[it('minecraft:iron_ingot',5,2,5),it('minecraft:redstone',4,3,8),it('minecraft:bread',5,2,4),it('minecraft:torch',4,4,12),it('minecraft:coal',4,3,8),it('minecraft:paper',3,2,5),it('minecraft:copper_ingot',3,3,8)]},
 {'rolls':U(1,2),'entries':[it('mutations:mutagen_crystal',4,1,3),it('mutations:meteorite',3,2,5),it('mutations:nullite_shard',1)]},
 {'rolls':1,'entries':[it('minecraft:iron_pickaxe',3),it('mutations:mutagen_ingot',2),it('mutations:mastery_tome',1),{'type':'minecraft:empty','weight':4}]}]})
for s,st in(('containment_prison',),('gene_lab',),('meteor_crater',),('mutant_haven',)) if False else []: pass
for n,ad in(('containment_prison','beard_thin'),('gene_lab','beard_thin'),('meteor_crater','beard_thin'),('mutant_haven','none')):
    o={'type':'mutations:'+n,'biomes':'#minecraft:is_overworld','spawn_overrides':{} if n=='meteor_crater' else {'monster':{'bounding_box':'piece','spawns':[]}},'step':'vegetal_decoration','terrain_adaptation':ad}; jw(D+f'mutations/worldgen/structure/{n}.json',o)
print(len(LANG),'blocks')

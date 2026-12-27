import json,os,sys,cv2,numpy as np,math
os.environ['OPENCV_LOG_LEVEL']='OFF'
M='/home/claude/mutations-mod/src/main/resources/'; A=M+'assets/mutations/'; D=M+'data/mutations/'
def jw(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w'),indent=1)
rs=np.random.RandomState(9); hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
def solid(c,n=6): a=np.zeros((16,16,4)); a[...,:3]=hx(c)+rs.randint(-n,n+1,(16,16,1)); a[...,3]=255; return a
def tw(n,a,k='block'): cv2.imwrite(A+f'textures/{k}/{n}.png',cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
def frame(a,f=.6): a[[0,-1],:,:3]*=f; a[:,[0,-1],:3]*=f; return a
LANG={}
def el(f,t,tex,em=0,**kw):
    x0,y0,z0=f;x1,y1,z1=t
    uv=dict(north=[16-x1,16-y1,16-x0,16-y0],south=[x0,16-y1,x1,16-y0],east=[16-z1,16-y1,16-z0,16-y0],west=[z0,16-y1,z1,16-y0],up=[x0,z0,x1,z1],down=[x0,16-z1,x1,16-z0])
    e={'from':f,'to':t,'faces':{d:{'texture':'#'+(tex if isinstance(tex,str) else tex.get(d,tex['all'])),'uv':[min(16,max(0,q)) for q in u]} for d,u in uv.items()}}
    if em: e['light_emission']=em
    if kw: e['rotation']=kw
    return e
def model(n,tex,els): jw(A+f'models/block/{n}.json',{'parent':'minecraft:block/block','textures':{k:(v if ':' in v else 'mutations:block/'+v) for k,v in tex.items()},'elements':els})
def item(n,m=None): jw(A+f'items/{n}.json',{'model':{'type':'minecraft:model','model':f'mutations:block/{m or n}'}})
def state(n,v): jw(A+f'blockstates/{n}.json',{'variants':v})
# lift: dark plate with a lit up/down arrow
s=frame(solid('4a505a')); s[7:9,:,:3]=hx('58f0cf'); tw('lift_side',s)
t=frame(solid('3a4048',4)); T=hx('58f0cf'); t[2,2:14,:3]=t[13,2:14,:3]=T*.6; t[2:14,2,:3]=t[2:14,13,:3]=T*.6
for i in range(4): t[7-i if False else 4+i,8-1-i:8+1+i,:3]=T; t[11-i,8-1-i:8+1+i,:3]=T*1.0 if i<4 else 0
t[7:9,3:13,:3]=hx('3a4048'); tw('lift_top',t)
model('lift',{'all':'lift_side','top':'lift_top','particle':'lift_side'},[el([0,0,0],[16,16,16],{'all':'all','up':'top','down':'top'}),el([2.5,16,2.5],[13.5,16.02,13.5],{'all':'top'},12)]); state('lift',{'':{'model':'mutations:block/lift'}}); item('lift'); LANG['block.mutations.lift']='Lift'
jw(D+'loot_table/blocks/lift.json',{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':'mutations:lift'}]}]})
jw(D+'recipe/lift.json',{'type':'minecraft:crafting_shaped','category':'redstone','key':{'I':'minecraft:iron_ingot','P':'minecraft:ender_pearl','G':'mutations:teal_glow_panel','R':'minecraft:redstone'},'pattern':['IGI','RPR','IGI'],'result':{'id':'mutations:lift','count':2}})
# gong and bell
g=solid('d8a030',10); y,x=np.mgrid[:16,:16]; r=np.hypot(x-7.5,y-7.5); g[...,:3]*=np.where((r>5.2)&(r<6.2),.6,1)[...,None]; g[r<2.4,:3]=hx('ff5060'); g[(r>7.6)]*=.75; g[...,3]=255; tw('gong',g); w=solid('2c2430',5); w[:,::4,:3]*=.75; tw('gong_frame',w)
F={'f':'gong_frame','g':'gong','particle':'gong'}
model('arena_gong',F,[el([0,0,5],[3,16,11],'f'),el([13,0,5],[16,16,11],'f'),el([0,14,5],[16,16,11],'f'),el([-1,15,4],[17,17,12],'f'),el([3,2,7],[13,13,9],'g',6),el([6,5.5,6],[10,9.5,10],'g',9)]); state('arena_gong',{'':{'model':'mutations:block/arena_gong'}}); item('arena_gong'); LANG['block.mutations.arena_gong']='Arena Gong'
model('pit_bell',F,[el([6,0,6],[10,2,10],'f'),el([7,2,7],[9,16,9],'f'),el([7,14,1],[9,16,9],'f'),el([5.5,6,-.5],[10.5,7.5,4.5],'g',4),el([6,7.5,0],[10,12,4],'g',4),el([7,12,1],[9,14,3],'f'),el([7.2,4.6,1.2],[8.8,6,2.8],'f')]); state('pit_bell',{'':{'model':'mutations:block/pit_bell'}}); item('pit_bell'); LANG['block.mutations.pit_bell']='Pit Bell'
# trial altars, unlit and lit
st=solid('8a8f86',9); st[5,:,:3]*=.75; st[11,:,:3]*=.75; st[:5,8,:3]*=.8; st[6:11,4,:3]*=.8; st[6:11,12,:3]*=.8; tw('altar_stone',st)
v={}
for e,c in dict(fire='ff7a30',frost='60d0ff',earth='7ae060',storm='d070ff').items():
    for lit in(0,1):
        q=st.copy()*(1 if lit else .9); q[...,3]=255; C=hx(c)*(1 if lit else .55)
        G=dict(fire=[(4,8),(5,7),(5,8),(6,7),(6,9),(7,6),(7,8),(7,9),(8,6),(8,8),(8,10),(9,6),(9,7),(9,9),(9,10),(10,7),(10,8),(10,9)],frost=[(4,8),(5,8),(6,8),(7,8),(8,8),(9,8),(10,8),(11,8),(7,5),(7,6),(7,7),(7,9),(7,10),(7,11),(5,6),(5,10),(9,6),(9,10)],earth=[(4,8),(5,7),(5,9),(6,6),(6,10),(7,5),(7,11),(8,4),(8,12),(9,4),(9,12),(10,4),(10,5),(10,6),(10,7),(10,8),(10,9),(10,10),(10,11),(10,12),(8,8),(9,8)],storm=[(3,9),(4,8),(5,8),(6,7),(7,6),(7,7),(7,8),(7,9),(8,9),(9,8),(10,8),(11,7),(12,6)])[e]
        for yy,xx in G: q[yy,xx,:3]=C
        n=f'trial_altar_{e}'+('_lit' if lit else ''); tw(n+'_side',q); cap=solid(c,8); cap[...,:3]*=1 if lit else .45; tw(n+'_top',cap)
        els=[el([1,0,1],[15,3,15],'s'),el([3,3,3],[13,12,13],{'all':'side','up':'s','down':'s'},9 if lit else 0),el([1,12,1],[15,15,15],'s'),el([4,15,4],[12,15.6,12],'t',15 if lit else 3)]
        if lit: els+=[el([6,15.6,6],[10,20,10],'t',15),el([7,20,7],[9,23,9],'t',15)]
        model(n,{'s':'altar_stone','side':n+'_side','t':n+'_top','particle':'altar_stone'},els); v[f'element={e},lit={str(bool(lit)).lower()}']={'model':f'mutations:block/{n}'}
state('trial_altar',v); item('trial_altar','trial_altar_fire'); LANG['block.mutations.trial_altar']='Trial Altar'
gd=solid('e0b040',12); gd[3::5,:,:3]*=.8; tw('relic_gold',frame(gd,.7)); re=solid('b080ff',14); tw('relic_glow',re)
base=[el([0,0,0],[16,4,16],'g'),el([3,4,3],[13,9,13],'g'),el([1,9,1],[15,11,15],'g')]
model('relic_altar',{'g':'relic_gold','r':'relic_glow','particle':'relic_gold'},base+[el([6,13,6],[10,17,10],'r',15,angle=45,axis='y',origin=[8,15,8]),el([7,17,7],[9,19,9],'r',15),el([7,11.4,7],[9,13,9],'r',15)]); model('relic_altar_empty',{'g':'relic_gold','particle':'relic_gold'},base)
state('relic_altar',{'full=true':{'model':'mutations:block/relic_altar'},'full=false':{'model':'mutations:block/relic_altar_empty'}}); item('relic_altar'); LANG['block.mutations.relic_altar']='Relic Altar'
# relic item and eggs
rows=['................','......gggg......','.....g....g.....','.....g....g.....','......gggg......','.....gGGGGg.....','....gGppppGg....','...gGpPPPPpGg...','...gGpPwwPpGg...','...gGpPwwPpGg...','...gGpPPPPpGg...','....gGppppGg....','.....gGGGGg.....','......gggg......','.......gg.......','................']
pal=dict(g='b07a20',G='f0c850',p='7a40d0',P='b080ff',w='f4e8ff'); a=np.zeros((16,16,4))
for yy,rr in enumerate(rows):
    for xx,c in enumerate(rr):
        if c in pal: a[yy,xx,:3]=hx(pal[c]); a[yy,xx,3]=255
tw('first_relic',a,'item')
def flat(n,name): jw(A+f'models/item/{n}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'mutations:item/{n}'}}); jw(A+f'items/{n}.json',{'model':{'type':'minecraft:model','model':f'mutations:item/{n}'}}); LANG['item.mutations.'+n]=name
flat('first_relic','Relic of the First Mutant')
egg=cv2.cvtColor(cv2.imread(A+'textures/item/haven_mutant_spawn_egg.png',-1),cv2.COLOR_BGRA2RGBA).astype(float); gr=egg[...,:3].max(2); 
for n,nm,c1,c2 in(('mutant_hunter','Mutant Hunter','3c4a34','48e070'),('hunter_captain','Hunter Captain','5a1e24','48e070'),('arena_champion','Arena Champion','3a2c34','ff4060'),('temple_sentinel','Temple Sentinel','8a8f86','ffcf5a'),('leviathan','Leviathan','1f5a68','80fff0')):
    q=egg.copy(); f=(gr/max(1,gr.max()))[...,None]; q[...,:3]=hx(c1)*(.5+.7*f); 
    for yy,xx in((4,7),(4,8),(6,5),(7,10),(8,6),(8,7),(10,9),(10,10),(11,5),(12,8)):
        if q[yy,xx,3]>0: q[yy,xx,:3]=hx(c2)
    tw(n+'_spawn_egg',q,'item'); flat(n+'_spawn_egg',nm+' Spawn Egg'); LANG['entity.mutations.'+n]=nm
p=A+'lang/en_us.json'; o=json.load(open(p)); o.update(LANG); json.dump(o,open(p,'w'),indent=2,ensure_ascii=False)
p=M+'data/minecraft/tags/block/mineable/pickaxe.json'; o=json.load(open(p)); o['values']+=[q for q in('mutations:lift',) if q not in o['values']]; json.dump(o,open(p,'w'),indent=1)
# ---- loot
mod=lambda a,b:{'type':'minecraft:set_count','count':{'type':'minecraft:uniform','min':a,'max':b}}
def E(n,w=1,a=1,b=1): 
    e={'type':'minecraft:item','name':n if ':' in n else 'minecraft:'+n,'weight':w}
    if b>1: e['modifier']=mod(a,b)
    return e
none=lambda w:{'type':'minecraft:empty','weight':w}
def pool(r,*es): return {'rolls':r if isinstance(r,int) else {'type':'minecraft:uniform','min':r[0],'max':r[1]},'entries':list(es)}
def table(n,*pools,kind='chest',d='chests'): jw(D+f'loot_table/{d}/{n}.json',{'type':'minecraft:'+kind,'pools':list(pools)})
m='mutations:'; cr,ing,tome,nul,rod=m+'mutagen_crystal',m+'mutagen_ingot',m+'mastery_tome',m+'nullite_shard',m+'containment_rod'
cats=[k.split('.')[-1] for k in ()]
import re
J='/home/claude/mutations-mod/src/main/java/com/mutationsmod/mutations/'; CAT=[m+x.lower() for x in re.findall(r'BY_MUTATION\.put\(Mutation\.\w+, ModContent\.(\w+)::get\)',open(J+'item/Catalysts.java').read())]; WEP=[m+x for x in re.findall(r'melee\("(\w+)"',open(J+'registry/ModWeapons.java').read())]
print(len(CAT),'catalysts',len(WEP),'weapons')
cat=lambda w=1:[E(c,w) for c in CAT]; food=[E('bread',5,2,4),E('cooked_beef',3,1,3),E('golden_carrot',2,2,4)]
table('transport',pool((3,5),*food,E('iron_ingot',5,2,6),E('redstone',4,3,8),E('gunpowder',3,2,5),E('leather',2,1,4),E('map',2)),pool((1,2),E(cr,5,1,3),E(ing,2),none(2)))
table('transport_log',pool(1,{'type':'minecraft:item','name':'minecraft:map','modifier':[{'type':'minecraft:exploration_map','decoration':'minecraft:red_x','destination':'#mutations:on_lab_maps','skip_existing_chunks':False,'zoom':2},{'type':'minecraft:filtered','item_filter':{'predicates':{'minecraft:map_id':{}}},'on_fail':{'type':'minecraft:discard'}},{'type':'minecraft:set_name','target':'item_name','name':'Flight Log: Gene Lab'}]}),pool((2,3),E('compass',2),E('paper',3,2,6),E(cr,4,2,4),E('spyglass',1)))
table('outpost',pool((3,5),*food,E('arrow',5,6,16),E('iron_ingot',4,2,5),E('emerald',3,1,4),E('leather_boots',1),E('crossbow',2)),pool(1,E(nul,2),none(3)))
table('outpost_armory',pool((2,4),E('crossbow',3),E('iron_chestplate',2),E('iron_helmet',2),E('shield',2),E('spectral_arrow',3,4,10),E('iron_sword',2)),pool(1,E(m+'containment_helmet'),E(m+'containment_boots'),E(m+'inhibitor_collar',2),none(3)),pool(1,E(nul,1,1,3)))
table('outpost_command',pool(1,E(nul,1,2,4)),pool((2,4),E('emerald',4,3,8),E(cr,3,2,4),E(ing,2,1,3),E('name_tag',1),E('golden_apple',1)),pool(1,E(tome,1),none(1)))
table('town',pool((3,6),*food,E('emerald',3,1,3),E('wheat',4,2,6),E('book',2),E('candle',2,1,4),E('string',3,1,5),E('apple',3,1,4),E('iron_ingot',2,1,3)),pool(1,E(cr,3,1,2),E('golden_apple',1),none(3)))
table('market',pool((2,4),E('emerald',5,2,6),E('gold_ingot',4,2,5),E('ender_pearl',2,1,3),E('phantom_membrane',1,1,2),E(cr,3,1,3)),pool(1,E(m+'crystal_candy',2,2,5),none(2)))
table('black_vault',pool((3,4),E('diamond',4,2,5),E('emerald',4,6,14),E('gold_block',2,1,2),E(ing,3,2,4),E('netherite_scrap',1)),pool(1,*cat()),pool(1,*[E(w) for w in WEP],none(len(WEP))))
table('arena',pool((2,3),E('golden_apple',2),E('cooked_beef',4,3,6),E('shield',1),E('emerald',3,2,5),E('iron_ingot',3,2,5)))
table('sunken',pool((3,5),E('prismarine_crystals',4,2,6),E('nautilus_shell',2),E('gold_ingot',3,2,5),E('lapis_lazuli',3,3,8),E('glow_ink_sac',2,1,3),*food[:1]),pool((1,2),E(cr,4,2,4),E(ing,3,1,3),E(tome,1),none(1)))
table('sunken_deep',pool(1,E('trident',1),E(m+'coral_trident',1),E('heart_of_the_sea',1)),pool(2,E('diamond',2,1,3),E(ing,3,2,4),E(tome,2)))
table('sky',pool((3,5),E('gold_ingot',3,3,7),E('diamond',3,1,3),E('phantom_membrane',2,1,3),E('firework_rocket',3,6,14),E('ender_pearl',2,1,3),E('emerald',3,3,8)),pool((1,2),E(ing,3,2,4),E(cr,3,3,6),E(tome,2),E(rod,1)))
table('sky_vault',pool(1,E('elytra',1),E('netherite_ingot',1)),pool(1,*cat()),pool(2,E('diamond',3,3,6),E(tome,3,1,2),E(m+'heart_crystal',1),E('enchanted_golden_apple',1)))
table('temple',pool((3,5),E('gold_ingot',4,3,8),E('emerald',4,2,6),E('lapis_lazuli',2,3,8),E('bone',2,2,5),E('golden_apple',1)),pool(1,E(tome,2),E(ing,2,2,4),E(cr,3,2,5)))
ent=lambda n,*p:table(n,*p,kind='entity',d='entities')
ent('mutant_hunter',pool(1,E('arrow',1,1,3)),pool(1,E('emerald',2),E(nul,1),none(9))); ent('temple_sentinel',pool(1,E('gold_nugget',1,2,5)),pool(1,E('gold_ingot',1),none(3)))
ent('hunter_captain',pool(1,E(nul,1,3,6)),pool(1,E(tome)),pool(1,E('emerald',1,8,16)),pool(1,E(m+'nullite_spear',1),E(m+'containment_chestplate',1),E(m+'containment_leggings',1)))
ent('arena_champion',pool(1,E('emerald',1,10,20)),pool(1,E('gold_block',1,2,4)),pool(1,E('netherite_scrap',1,1,3)))
ent('leviathan',pool(1,E('heart_of_the_sea')),pool(1,E(tome,1,1,2)),pool(1,E('diamond',1,3,7)),pool(1,E(m+'tide_pearl',2),E(m+'coral_trident',1),none(1)))
# ---- worldgen
def struct(n,bp,slope,level,where='ground'): jw(D+f'worldgen/structure/{n}.json',{'type':'mutations:placed','blueprint':bp,'max_slope':slope,'level':level,'where':where,'biomes':'#minecraft:is_overworld' if where!='ocean' else '#minecraft:is_deep_ocean' if False else '#minecraft:is_ocean','spawn_overrides':{'monster':{'bounding_box':'piece','spawns':[]}},'step':'vegetal_decoration','terrain_adaptation':'beard_thin' if where=='ground' else 'none'})
for n,s in dict(crashed_transport=9,hunter_outpost=12,quarantined_town=13,black_market=12,mutant_arena=14,mutant_temple=14).items(): struct(n,n,s,n!='black_market')
struct('sunken_lab','sunken_lab',14,False,'ocean'); struct('sky_station','sky_station',99,False,'sky')
W=[('gene_lab',10),('crashed_transport',7),('hunter_outpost',5),('quarantined_town',4),('meteor_crater',4),('mutant_haven',4),('containment_prison',3),('black_market',3),('mutant_arena',3),('mutant_temple',3)]
jw(D+'worldgen/structure_set/mutant_structures.json',{'placement':{'type':'minecraft:random_spread','salt':71830215,'separation':9,'spacing':13},'structures':[{'structure':m+n,'weight':w} for n,w in W]})
jw(D+'worldgen/structure_set/sunken_labs.json',{'placement':{'type':'minecraft:random_spread','salt':50117733,'separation':14,'spacing':34},'structures':[{'structure':m+'sunken_lab','weight':1}]})
jw(D+'worldgen/structure_set/sky_stations.json',{'placement':{'type':'minecraft:random_spread','salt':90332181,'separation':40,'spacing':120},'structures':[{'structure':m+'sky_station','weight':1}]})
for n in('mutant_structures','sunken_labs','sky_stations'): f=D+f'worldgen/structure_set/{n}.json'; o=json.load(open(f)); o['placement']['exclusion_zone']={'chunk_count':11,'other_set':'minecraft:villages'}; jw(f,o)
jw(D+'tags/worldgen/structure/on_wonder_maps.json',{'values':[m+n for n in('hunter_outpost','quarantined_town','black_market','mutant_arena','mutant_temple','sunken_lab','sky_station')]})

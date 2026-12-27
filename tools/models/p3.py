import bp as _b
from bp import *
import bp
TINT={'#ff7a30':'amber','#e8ffd8':'white','#a8ff4a':'green','#ff5a3a':'red','#ff4060':'red','#60c0ff':'teal','#80fff0':'teal','#ffe8a0':'white','#ffd890':'white','#fff0a0':'white','#60c8ff':'teal','#c0f0ff':'white','#ff5a4a':'red','#ffcf5a':'amber','#c0a0ff':'purple','#d070ff':'purple','#60d0ff':'teal','#7ae060':'green','#50e8a0':'green'}
SIDE2={'dirt_path_top':'dirt_path','farmland_moist':'farmland[moisture=7]','wheat_stage7':'wheat[age=7]','carrots_stage3':'carrots[age=7]','target_side':'target','quartz_block_side':'quartz_block','grass_block_top':'grass_block'}
SH={'pl0':'lantern[hanging=true]','pl1':'lantern[hanging=true]','pl2':'soul_lantern[hanging=true]','pl3':'lantern[hanging=true]','pl4':'soul_lantern[hanging=true]','tip':'spruce_fence','bm':'spruce_fence','flag':'red_wool','gt':'lantern','cgbTrue':'iron_bars','cgbFalse':'iron_bars','vn':'vine[south=true]','qfTrue':'iron_bars','qfFalse':'iron_bars','str':'iron_chain','stool':'spruce_slab','pit':'iron_bars','arb':'iron_bars','gz':'iron_bars','whl':'iron_trapdoor[facing=east,open=true]','fl0':'black_wool','fl1':'red_wool','bub':None,'sol':'daylight_detector','soll':'smooth_quartz_slab','pot':'brick_wall','sail':'white_wool','clk':'chiseled_quartz_block','rbe':None,
 'jar0':'mutations:glowcap_gold','jar1':'mutations:glowcap_pink','jar2':'mutations:glowcap_teal','bt0':'red_stained_glass','bt1':'lime_stained_glass','bt2':'yellow_stained_glass','bt3':'light_gray_stained_glass','cp#ff7a30':'campfire','cp#60d0ff':'soul_campfire','cp#7ae060':'lantern','cp#d070ff':'amethyst_cluster[facing=up]'}
_old=_b.conv
def conv3(b):
    t,ky=KEY.get(id(b),(b.side,None)); full=b.shape is L.FULL or not ky or isinstance(ky,bool)
    if full and b.side=='white_concrete' and b.t and b.alpha is None and b.t.lower() in TINT: return P+TINT[b.t.lower()]+'_glow_panel'
    if full and b.side=='gray_concrete' and b.alpha is not None: return None      # smoke
    if full and b.side=='white_concrete' and b.alpha is not None and not b.t: return None   # clouds
    if full and b.t and b.t.lower()=='#2060c0': return 'water'
    if not full:
        if ky in SH: return SH[ky]
        if ky=='rb': return '!rb'
        if ky=='spk': return 'sea_pickle[pickles=2,waterlogged=true]'
        if ky.startswith('doorx'): return '!doorx'
        if ky.startswith('doorz'): return '!doorz'
    if b.side in SIDE2: return SIDE2[b.side]
    r=_old(b)
    if r=='iron_block_slab': return 'smooth_stone_slab[type=top]' if b.shape and b.shape[0][1]>=8 else 'smooth_stone_slab'
    if r and nm(r).endswith('_slab') and b.shape is not L.FULL and b.shape and b.shape[0][1]>=8: return r.split('[')[0]+'[type=top]'
    return r
_b.conv=conv3
def sc(name,*subs,ret='v',trees=False):
    t=W.tree
    if not trees: W.tree=lambda *a,**k:None
    try: return scene(name,*subs,ret=ret)
    finally: W.tree=t
def tidy(bp,wood='dark_oak',faces=None):
    """doors, banners, chests and loose ends"""
    d=bp.d
    for (x,y,z),b in list(d.items()):
        if b in('!doorx','!doorz'):
            low=d.get((x,y-1,z)) != b and not str(d.get((x,y-1,z))).startswith(wood+'_door')
            f='south' if b=='!doorx' else 'west'
            d[(x,y,z)]=f'{wood}_door[facing={f},half={"lower" if low else "upper"},hinge=left,open=false]'
        elif b=='!rb':
            top=not str(d.get((x,y+1,z))).startswith(('!rb','red_wall')); d[(x,y,z)]='red_wall_banner[facing=north]' if top else 'air'
    # chain doors sorted bottom-up
def yard(bp,x0,z0,x1,z1,h,cond=lambda x,z:True):
    d=bp.d
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if not cond(x,z): continue
            for y in range(1,h+1): d.setdefault((x,y,z),'air')
            d.setdefault((x,0,z),'@ground')
def surface(x,y,z,b):
    if b.side=='dirt': return '@soil'
    return False
def chests(bp,table,pick=lambda x,y,z:True):
    for (x,y,z),b in list(bp.d.items()):
        if nm(b)=='chest' and not any(m[:3]==(x,y,z) for m in bp.m): bp.chest(x,y,z,table,'north')
def free(bp,x,y,z): return soft(bp.d.get((x,y,z))) and soft(bp.d.get((x,y+1,z))) and not soft(bp.d.get((x,y-1,z)))
def mob(bp,x,y,z,k):
    if not free(bp,x,y,z): 
        for r in range(1,4):
            for a in range(-r,r+1):
                for c in range(-r,r+1):
                    if free(bp,x+a,y,z+c): return mob(bp,x+a,y,z+c,k)
        raise AssertionError(('no room',x,y,z,k,bp.d.get((x,y-1,z)),bp.d.get((x,y,z))))
    bp.mark(x,y,z,k)
def lone(bp):   # plants and lamps need something under them
    d=bp.d
    for (x,y,z),b in list(d.items()):
        n=nm(b)
        if n in('short_grass','fern','poppy','dandelion','cornflower','dead_bush','azure_bluet') and nm(d.get((x,y-1,z),''))not in('@ground','grass_block','coarse_dirt','@soil','moss_block','podzol'): d[(x,y,z)]='air'
HUNT='mob|mutations:mutant_hunter'; EXP='mob|mutations:failed_experiment'; SENT='mob|mutations:temple_sentinel'

def transport():
    v=sc('transport'); bp=BP(); bp.add(v,f=surface); d=bp.d
    for x in range(-5,16):      # a floor to walk on and clear air inside the hull
        c=1+int((x+6)*.08)
        for z in range(-2,3):
            if x<13 or abs(z)<2: bp.set(x,c-2,z,'gray_concrete')
            for y in range(c-1,c+2):
                if math.hypot(y-c,z)<2.35: bp.set(x,y,z,'air')
    yard(bp,-24,-15,22,16,10,lambda x,z:(x,0,z) in d or (x,-1,z) in d or (x,-2,z) in d or (x,-3,z) in d)
    for i,(x,z) in enumerate(((-1,-1),(2,7),(-4,-8),(-14,3),(-17,-4),(12,-9))):      # tanks: real chambers, mostly smashed
        for a in(-1,0,1):
            for c in(-1,0,1):
                if abs(x+a)<30:
                    for y in range(1,5): 
                        if (x+a,y,z+c) in d and nm(d[(x+a,y,z+c)]) in('iron_block','light_blue_stained_glass','amber_glow_panel','lime_concrete_slab'): d[(x+a,y,z+c)]='air'
        g=max(y for y in range(-3,2) if (x,y,z) in d and nm(d[(x,y,z)]) in('@ground','@soil','coarse_dirt','gray_concrete'))
        bp.chamber(x,g+1,z,('north','east','south','west')[i%4],i not in(2,5)); bp.set(x+1,g+1,z,'lime_concrete_slab') if d.get((x+1,g+1,z))=='air' and not soft(d.get((x+1,g,z),'')) and d.get((x+1,g,z)) else None
    for x in range(-24,5):
        for z in range(-8,9):
            for y in(-1,0):
                if (x,y,z) not in d and ((x,y-1,z) in d): d[(x,y,z)]='air'
    for p,f in(((-8,1,9),'north'),((-13,1,-7),'east'),((6,1,9),'south')): 
        if free(bp,*p): bp.chest(*p,'transport',f)
    chests(bp,'transport'); tidy(bp); lone(bp)
    bp.chest(12,1,1,'transport_log','west'); bp.set(11,1,-1,'lectern[facing=west,has_book=true]'); bp.mark(11,1,-1,'lectern|general'); bp.set(9,1,2,'barrel[facing=up]'); bp.chest(7,1,-2,'transport','south')
    bp.set(13,3,0,P+'red_glow_panel') if (13,3,0) not in d or True else 0
    bp.set(9,1,-1,'air'); bp.spawner(-3,0,1)
    for p in((-10,1,6),(14,1,8),(-16,1,-8)): mob(bp,*p,EXP)
    return bp,(-20,1,-10)

def outpost():
    v=sc('outpost'); bp=BP(); bp.add(v,f=surface); d=bp.d; tidy(bp,'spruce')
    yard(bp,-24,-22,24,22,20,lambda x,z:(x,0,z) in d); lone(bp)
    for x in(-20,20):
        for z in(-18,18):
            sx=-1 if x>0 else 1; sz=-1 if z>0 else 1; f='west' if sx>0 else 'east'
            bp.fill(x-2,10,z-2,x+2,13,z+2,'air'); [bp.fill(x+a,10,z+c,x+a,13,z+c,'spruce_log') for a in(-2,2) for c in(-2,2)]
            for y in range(1,10): bp.set(x+sx,y,z+sz*2,f'ladder[facing={f}]')
            bp.set(x,10,z,'spruce_fence'); bp.set(x,11,z,P+'white_glow_panel'); mob(bp,x-sx,10,z,HUNT)
            if z>0 or True:
                for a in range(0,4): bp.fill(x+sx*a,1,z+sz*3,x+sx*a,3,z+sz*3,'air') if False else None
    # gate stays open; pylons get a live core
    for x,z in((-9,-14),(9,-14),(9,14),(-14,12)): bp.set(x,2,z,P+'inhibitor_field'); bp.set(x,3,z,P+'inhibitor_field') if False else bp.set(x,3,z,'iron_block')
    for i,x in enumerate((8,12,16)):
        bp.fill(x-1,2,-9,x+1,3,-7,'air')
        for a in(-1,0,1):
            for c in(-9,-8,-7):
                if a or c!=-8: bp.fill(x+a,2,c,x+a,3,c,'iron_bars')
                bp.set(x+a,1,c,'smooth_stone'); bp.set(x+a,4,c,'smooth_stone')
        for a in(-1,1): bp.fill(x+a,2,-9,x+a,3,-9,'iron_block')
        bp.door(x,2,-9,'south','iron'); bp.set(x+1,2,-10,'stone_button[face=wall,facing=north]'); bp.npc(x,2,-8,'npc|CAPTIVE'); bp.set(x,1,-10,'smooth_stone_slab'); bp.set(x,1,-11,'air')
    # command hall
    bp.fill(-5,0,6,5,0,13,'dark_oak_planks'); bp.fill(-5,1,6,5,6,13,'air'); bp.fill(-3,1,11,3,1,11,'spruce_planks'); bp.set(0,2,11,'lantern'); bp.set(-3,2,11,P+'amber_monitor[facing=north]'); bp.set(3,1,11,'air')
    bp.chest(-5,1,13,'outpost_command','north'); bp.chest(5,1,13,'outpost_command','north'); bp.set(5,1,7,'lectern[facing=west,has_book=true]'); bp.mark(5,1,7,'lectern|general'); bp.set(-5,1,7,'cartography_table'); bp.set(-5,1,9,'barrel[facing=up]')
    for x,z in((-4,8),(4,8),(0,12)): bp.set(x,6,z,'lantern[hanging=true]'); bp.set(x,7,z,'spruce_planks')
    bp.fill(-4,1,8,4,1,9,'air'); bp.fill(-1,0,7,1,0,10,'red_wool'); mob(bp,0,1,9,'boss|captain'); mob(bp,-3,1,8,HUNT)
    # barracks and armoury
    for z in(-11,-3):
        bp.fill(-16,1,z+1,-11,3,z+4,'air')
        for x in(-16,-14): bp.bed(x,1,z+3,'south','gray')
        bp.chest(-11,1,z+4,'outpost','west'); bp.set(-11,1,z+1,'barrel[facing=up]'); bp.set(-15,3,z+2,'lantern[hanging=true]'); bp.set(-15,4,z+2,'spruce_planks'); mob(bp,-12,1,z+2,HUNT)
    bp.fill(12,1,3,16,4,8,'air'); bp.set(12,1,8,'anvil[facing=north]'); bp.set(13,1,8,'smithing_table'); bp.set(14,1,8,'grindstone[face=floor,facing=north]'); bp.chest(16,1,8,'outpost_armory','west'); bp.chest(16,1,6,'outpost','west'); bp.set(16,1,4,'fletching_table'); bp.set(14,4,5,P+'white_glow_panel')
    for p in((3,1,-8),(-3,1,-2),(8,1,-13),(-8,1,1)): mob(bp,*p,HUNT)
    bp.chest(-17,1,8,'outpost','east')
    return bp,(0,1,-21)

def town():
    v=sc('town'); bp=BP(); bp.add(v,f=surface); d=bp.d; tidy(bp,'oak')
    yard(bp,-31,-27,31,27,14,lambda x,z:(x,0,z) in d)
    H=[(-25,-19,9,8,4),(-13,-20,8,8,7),(7,-20,10,8,5),(20,-18,8,8,4),(-26,6,9,8,6),(-13,7,8,9,4),(6,7,9,8,8),(19,7,8,9,4),(-14,20,9,6,3),(9,20,8,6,3)]
    for i,(x,z,w,dd,h) in enumerate(H):
        bp.fill(x,0,z,x+w-1,0,z+dd-1,lambda a,b,c:'oak_planks' if R(a,b,c)<.8 else 'coarse_dirt')
        dx=x+w//2
        for y in(1,2): bp.set(dx,y,z,'air')          # doorways: some doors are long gone
        if i%2==0: bp.door(dx,1,z,'south','oak',open_=i%4==0)
        bp.fill(dx,1,z-2,dx,2,z-1,'air'); bp.set(dx,0,z-1,'dirt_path'); bp.set(dx,0,z-2,'dirt_path')
        X,Z=x+w-2,z+dd-2; bp.fill(x+1,1,z+1,X,min(3,h),Z,'air')
        bp.bed(x+1,1,Z-1,'south',('white','light_gray','brown')[i%3]); bp.set(x+1,1,z+1,'crafting_table' if i%2 else 'furnace[facing=south]'); bp.chest(X,1,Z,'town','north'); bp.set(X,1,z+1,'cobweb'); bp.set(X-1,1,Z,'barrel[facing=up]')
        if i in(1,4,6,8): bp.npc(x+3,1,Z-1,'npc|SURVIVOR')
        elif i in(2,7): bp.spawner(x+3,1,Z)
        else: mob(bp,x+3,1,z+3,EXP)
    lone(bp)
    for p in((-6,1,5),(6,1,-5),(-14,1,0),(16,1,0),(0,1,14),(0,1,-13),(22,1,-3),(-22,1,2)): mob(bp,*p,EXP)
    bp.set(8,1,-24,'lectern[facing=north,has_book=true]'); bp.mark(8,1,-24,'lectern|general'); bp.chest(10,1,-23,'town','north'); bp.fill(-2,1,-25,2,4,-22,'air'); 
    for x in(-3,3): bp.set(x,1,-23,'black_concrete')
    return bp,(0,1,-26)

def market():
    v=sc('market'); bp=BP(); bp.add(v,oy=-18,f=lambda x,y,z,b:'@ground' if b.side=='grass_block_side' else '@soil' if b.side=='dirt' else False); d=bp.d; Y=-18; WL=lambda x,y,z:('deepslate_bricks','mud_bricks','deepslate_bricks','packed_mud')[int(R(x,y,z)*3.99)]
    for x in range(-24,25):
        for z in range(-17,18):
            e=max(abs(x)-23,abs(z)-16)
            bp.fill(x,Y+12,z,x,Y+12,z,'deepslate_tiles' if (x+z)%5 else 'dark_oak_planks')
            for y in range(1,12):
                if e>=0 : bp.set(x,Y+y,z,WL(x,y,z)) if e==0 or True else None
                else: d.setdefault((x,Y+y,z),'air')
            d.setdefault((x,Y,z),'deepslate_tiles'); d.setdefault((x,Y-1,z),'deepslate')
    # lanterns: hang from the ceiling on chains
    for (x,y,z),b in list(d.items()):
        if nm(b)=='iron_chain':
            for k in range(y+1,Y+12): 
                if d.get((x,k,z))=='air': d[(x,k,z)]='iron_chain'
    lx,lz=20,-5
    bp.fill(lx-1,Y+1,lz-1,lx+2,Y+11,lz+2,'air')
    for a in(-1,2):
        for c in(-1,2): bp.fill(lx+a,Y+1,lz+c,lx+a,Y+11,lz+c,'iron_bars')
    bp.fill(lx,Y,lz,lx+1,Y,lz+1,P+'lift'); bp.fill(lx,Y+12,lz,lx+1,Y+12,lz+1,P+'red_glow_panel')
    for y in range(13,18): bp.fill(lx-2,Y+y,lz-2,lx+3,Y+y,lz+3,'deepslate')
    bp.fill(lx,0,lz,lx+1,0,lz+1,P+'lift'); bp.fill(lx,1,lz,lx+1,3,lz+1,'air'); 
    bp.set(lx,1,lz-1,'cobblestone_slab'); bp.set(lx+1,1,lz-1,'cobblestone_slab')
    yard(bp,12,-12,24,3,8,lambda x,z:(x,0,z) in d and d[(x,0,z)]!='air')
    S=[(-20,-13),(-11,-13),(-1,-13),(9,-13),(-20,10),(-11,10),(9,10)]
    for i,(x,z) in enumerate(S): bp.fill(x+1,Y+1,z+1,x+3,Y+3,z+2,'air'); bp.npc(x+2,Y+1,z+(2 if z<0 else 1),'npc|BLACK_MARKET_DEALER')
    for (x,y,z),b in list(d.items()):
        if nm(b)=='chest': bp.chest(x,y,z,'market','south')
    for x in range(-5,6): bp.set(x,Y+1,14,'air'); bp.set(x,Y+1,13,'air')
    bp.npc(0,Y+1,14,'npc|BLACK_MARKET_DEALER'); bp.fill(6,Y+1,12,6,Y+1,14,'air')
    bp.chest(-5,Y+1,14,'market','south'); bp.chest(5,Y+1,14,'market','south'); bp.chest(22,Y+1,9,'market','west')
    # the pit: a sunken ring with a bell to ring
    for x in range(-5,6):
        for z in range(-7,4):
            r=math.hypot(x,z+2)
            if r<5.5: bp.fill(x,Y+1,z,x,Y+3,z,'air')
            if 4.6<=r<5.5: bp.set(x,Y+1,z,'iron_bars')
    for x in(-1,0,1): bp.set(x,Y+1,3,'air')
    for x in(-1,0,1): bp.set(x,Y+1,-7,'air')
    bp.set(4,Y+1,5,P+'pit_bell'); 
    # the vault, behind a gate that wants a Director's Keycard
    bp.fill(-32,Y-1,-4,-22,Y+6,4,'deepslate_tiles'); bp.fill(-31,Y+1,-3,-25,Y+4,3,'air'); bp.fill(-31,Y,-3,-25,Y,3,'gold_block'); bp.fill(-24,Y+1,-1,-22,Y+3,1,P+'containment_gate'); bp.fill(-23,Y+1,-3,-22,Y+4,-2,'iron_block'); bp.fill(-23,Y+1,2,-22,Y+4,3,'iron_block')
    for z in(-3,0,3): bp.chest(-31,Y+1,z,'black_vault','east')
    bp.set(-28,Y+4,0,P+'amber_glow_panel'); bp.set(-28,Y+1,-3,'gold_block'); bp.set(-28,Y+1,3,'gold_block')
    lone(bp); return bp,(lx+4,1,lz) if (lx+4,1,lz) in d else (18,1,-9)

def arena():
    v=sc('arena'); bp=BP(); bp.add(v,f=surface); d=bp.d; tidy(bp)
    yard(bp,-34,-29,33,29,26,lambda x,z:(x,0,z) in d or (x,1,z) in d); lone(bp)
    bp.fill(-2,1,-25,2,4,-11,'air'); bp.fill(-2,0,-25,2,0,-11,'red_sand'); 
    for z in range(-23,-12):
        for x in(-3,3): 
            for y in range(1,5): bp.set(x,y,z,'stone_bricks')
        if (0,5,z) not in d or d[(0,5,z)]=='air': bp.fill(-3,5,z,3,5,z,'stone_bricks')
        if z%4==0: bp.set(0,5,z,P+'amber_glow_panel')
    for x in(-2,2): bp.fill(x,1,-24,x,4,-24,'polished_blackstone')
    bp.set(3,1,-9,P+'arena_gong'); bp.chest(-2,1,-20,'arena','east')
    # beast pens behind the side gates
    for s in(-1,1): bp.fill(s*14,1,-1,s*16,3,1,'air')
    # stairs to the seats from the tunnel mouth
    return bp,(0,1,-28) if soft(d.get((0,1,-28))) else (1,1,-27)

def sunken():
    v,hf=(lambda q:(q['v'],q['hf']))(sc('sunken',ret='locals()',trees=True)); bp=BP(); bp.add(v); d=bp.d; DOMES=[(0,3,11,0),(-19,-3,7,1),(19,4,7,0),(5,-15,5,0)]
    for p in [p for p,b in d.items() if p[1]<-4]: del d[p]
    ins=lambda x,y,z:any(math.sqrt((x-a)**2+(z-c)**2+(y-2)**2)<r-.9 and y>=3 and not br for a,c,r,br in DOMES)
    ins2=lambda x,y,z:any(math.sqrt((x-a)**2+(z-c)**2+(y-2)**2)<r-.9 and y>=3 and br for a,c,r,br in DOMES)
    for x in range(-30,31):
        for z in range(-25,25):
            h=hf(x,z); edge=math.hypot(x/30,z/25)
            for y in range(h+1,16):
                if (x,y,z) in d: continue
                if ins(x,y,z): d[(x,y,z)]='air'
                elif edge<1.12: d[(x,y,z)]='water'
            for y in range(-4,h): d.setdefault((x,y,z),'sandstone')
    for p,b in list(d.items()):
        x,y,z=p
        if ins(*p) and nm(b) in('kelp_plant','sea_pickle','water') and p[1]>=3: d[p]='air'
        elif nm(b)=='kelp_plant' and nm(d.get((x,y+1,z),''))!='kelp_plant': d[p]='kelp[age=25]'
        elif nm(b).endswith('_coral'): d[p]=nm(b)+'[waterlogged=true]' if nm(d.get((x,y-1,z),'')).endswith('_coral_block') else 'water'
    for p,b in list(d.items()):          # nothing from the seabed inside the dry domes or growing on their roofs
        x,y,z=p; n=nm(b)
        if y>=3 and ins(x,y,z) and ('coral' in n or n in('kelp','kelp_plant','sea_pickle')): d[p]='air'
        elif y>=3 and any(math.hypot(x-a,z-c)<=rr+.6 for a,c,rr,_ in DOMES) and ('coral' in n or n in('kelp','kelp_plant','sea_pickle')): d[p]='water'
    for i in range(6):                   # real specimen chambers in a ring round the tower
        a=i*math.pi/3; x,z=round(math.cos(a)*7),3+round(math.sin(a)*7)
        for u in(-1,0,1):
            for w in(-1,0,1):
                for y in range(3,8):
                    if ins(x+u,y,z+w) and math.hypot(x+u,z+w-3)>3.2: d[(x+u,y,z+w)]='air'
        bp.chamber(x,3,z,('west','north','north','east','south','south')[i],i in(2,4))
    # tunnels
    for (x0,x1,z,s) in((9,14,3,1),): bp.fill(x0,3,z,x1,4,z,'air'); bp.fill(x0,2,z,x1,2,z,'dark_prismarine')
    bp.fill(3,3,-12,3,4,-6,'air'); bp.fill(3,2,-12,3,2,-6,'dark_prismarine')
    for x in(2,4): bp.fill(x,3,-12,x,5,-7,'light_blue_stained_glass'); 
    bp.fill(3,5,-12,3,5,-7,'light_blue_stained_glass')
    # moon pool: the way in, up through the floor of the small dome
    bp.fill(4,-3,-23,6,2,-14,lambda x,y,z:'water' if (y<=2 and z>=-16) or (-2<=y<=0) else d.get((x,y,z),'prismarine_bricks'))
    bp.fill(3,-3,-23,7,-3,-13,'prismarine_bricks'); [bp.fill(x,-2,-22,x,0,-13,'prismarine_bricks') for x in(3,7)]; bp.fill(4,1,-20,6,1,-17,'prismarine_bricks'); bp.fill(3,-2,-13,7,1,-13,'prismarine_bricks')
    bp.fill(4,-2,-25,6,4,-21,'water'); [bp.set(x,-2,-24,P+'teal_glow_panel') for x in(3,7)]
    for z in(-21,-18,-15): bp.set(5,-3,z,P+'teal_glow_panel')
    # the main lab
    bp.chest(-8,3,3,'sunken','east'); bp.chest(8,3,8,'sunken','west'); bp.set(0,3,-6,'lectern[facing=north,has_book=true]'); bp.mark(0,3,-6,'lectern|lab')
    for i,(x,z) in enumerate(((-4,11),(-2,11),(2,11),(4,11))): bp.set(x,3,z,P+('monitor' if i%2 else 'amber_monitor')+'[facing=north]') if ins(x,3,z) else None
    bp.spawner(6,3,-2); mob(bp,-5,3,6,EXP); mob(bp,4,3,8,EXP)
    bp.bed(22,3,2,'south','cyan'); bp.chest(23,3,5,'sunken','west'); bp.set(15,3,2,'crafting_table'); bp.chest(2,3,-17,'sunken','east'); bp.set(8,3,-13,'barrel[facing=up]')
    for (x,y,z),b in list(d.items()):
        if nm(b)=='chest' and not any(m[:3]==(x,y,z) for m in bp.m): bp.chest(x,y,z,'sunken','south')
    bp.chest(-21,4,-2,'sunken_deep','east'); d[(-21,4,-2)]='chest[facing=east,waterlogged=true]'
    for p in((-18,3,-4),(-21,3,-6)): bp.set(*p,'water'); bp.set(p[0],p[1]+1,p[2],'water'); bp.mark(*p,'mob|minecraft:drowned')
    bp.set(-14,9,15,'water'); bp.mark(-14,9,15,'boss|leviathan')
    return bp,(5,3,-12)

def sky():
    v=sc('sky',trees=True); bp=BP(); bp.add(v,f=lambda x,y,z,b:'grass_block' if b.side=='grass_block_side' else 'dirt' if b.side=='dirt' else False); d=bp.d
    for x in range(-13,14):
        for z in range(-13,14):
            if math.hypot(x,z)<=13.3:
                for y in(1,2,3): d.setdefault((x,y,z),'air')
    # rails so nobody walks off by accident
    for x in range(-14,15):
        for z in range(-14,15):
            if 13.2<math.hypot(x,z)<=14.3 and d.get((x,1,z)) is None: bp.set(x,1,z,'iron_bars')
    for i in range(4):
        a=i*math.pi/2+.4
        for r in range(12,24): x,z=round(math.cos(a)*r),round(math.sin(a)*r); [bp.set(x,y,z,'air') for y in(2,3)]
    # tower
    for x in range(-5,6):
        for z in range(-5,6):
            if math.hypot(x,z)<=4.7: bp.fill(x,1,z,x,12,z,'air')
    for x in(-1,0,1): bp.fill(x,1,-6,x,3,-4,'air')
    for x in range(-4,5):
        for z in range(-4,5):
            if math.hypot(x,z)<=4.7: bp.set(x,7,z,'smooth_quartz' if (x+z)%2 else 'light_gray_concrete')
    bp.fill(-1,1,5,1,13,5,'quartz_block')
    for y in range(1,14): bp.set(0,y,4,'ladder[facing=north]')
    for x in range(-6,7):
        for z in range(-6,7):
            for y in range(14,21):
                if math.sqrt(x*x+(y-13)**2*1.2+z*z)<=5.9 and (x,y,z) not in d: d[(x,y,z)]='air'
    for x,z in((-3,-2),(3,-2),(-3,2),(3,2)): bp.set(x,1,z,P+'monitor[facing=%s]'%('east' if x<0 else 'west')); bp.set(x,8,z,P+'amber_monitor[facing=%s]'%('east' if x<0 else 'west'))
    bp.chest(-4,1,0,'sky','east'); bp.chest(4,1,0,'sky','west'); bp.chest(-4,8,0,'sky','east'); bp.set(4,8,0,'lectern[facing=west,has_book=true]'); bp.mark(4,8,0,'lectern|lab')
    bp.chest(-3,14,-3,'sky_vault','south'); bp.chest(3,14,-3,'sky_vault','south'); bp.set(0,6,0,P+'white_glow_panel'); bp.set(0,12,0,P+'white_glow_panel')
    bp.spawner(2,8,3); mob(bp,2,14,2,EXP); mob(bp,-2,8,2,EXP)
    # greenhouse door, hangar crates, landing pad lift
    bp.fill(4,2,-5,6,3,-5,'air'); bp.set(4,1,-5,'quartz_slab'); bp.chest(10,2,-3,'sky','west'); 
    bp.fill(0,0,-10,0,0,-10,P+'lift'); [bp.set(a,0,-10+c,P+'teal_glow_panel') for a in(-1,0,1) for c in(-1,0,1) if a or c]
    bp.chest(-5,1,-9,'sky','south') if soft(d.get((-5,1,-9))) else None; bp.set(-4,1,-10,'barrel[facing=up]')
    for p in((8,1,5),(-8,1,5),(0,1,10),(-10,1,1)): mob(bp,*p,HUNT)
    lone(bp); return bp,(0,1,-9)

def temple():
    v=sc('temple'); bp=BP(); bp.add(v,f=surface); d=bp.d; tidy(bp)
    bp.fill(-3,1,-5,3,14,-2,lambda x,y,z:'mossy_stone_bricks' if R(x,y,z)<.5 else 'stone_bricks'); bp.fill(-3,15,-5,3,15,-2,'polished_andesite'); 
    for x in(-4,4): bp.fill(x,1,-5,x,16,-2,'cut_sandstone')
    for i in range(15):
        z=-20+i; bp.fill(-3,2+i,z,3,5+i,z,'air')
    bp.fill(-3,16,-5,3,19,-2,'air'); bp.fill(-3,16,-1,3,21,7,'air'); bp.fill(-1,16,2,1,16,4,'gold_block'); bp.set(0,17,3,P+'relic_altar'); bp.chest(-3,16,6,'temple','north'); bp.chest(3,16,6,'temple','north')
    yard(bp,-30,-28,30,28,28,lambda x,z:(x,0,z) in d); lone(bp)
    bp.fill(-2,1,-28,2,4,-21,'air')
    for i,(x,z) in enumerate(((-25,-14),(-25,10),(25,-14),(25,10))):
        s=1 if x<0 else -1; bp.fill(x+s*2,1,z-1,x+s*4,3,z+1,'air'); bp.set(x+s*2,1,z,P+'trial_altar[element=%s]'%('fire','frost','earth','storm')[i]); bp.set(x+s*2,0,z,'chiseled_stone_bricks')
    # a tomb inside the pyramid, entered from behind
    bp.fill(-5,1,4,5,6,14,'stone_bricks'); bp.fill(-4,1,5,4,5,13,'air'); bp.fill(-1,1,14,1,3,24,'air'); bp.fill(-1,4,14,1,4,23,'stone_bricks'); bp.fill(-4,0,5,4,0,13,lambda x,y,z:'polished_andesite' if (x+z)%2 else 'chiseled_sandstone')
    for z in range(14,24): bp.set(-2,2,z,'stone_bricks') if d.get((-2,2,z))=='air' and z<23 else None
    bp.spawner(0,1,9); [bp.fill(x,1,z,x,5,z,'chiseled_sandstone') for x in(-3,3) for z in(6,12)]; [bp.set(x,3,z,P+'amber_glow_panel') for x in(-3,3) for z in(6,12)]
    bp.chest(-4,1,9,'temple','east'); bp.chest(4,1,9,'temple','west'); bp.set(0,1,5,'lectern[facing=south,has_book=true]'); bp.mark(0,1,5,'lectern|general')
    for p in((-10,1,-22),(10,1,-24),(-27,1,-2),(27,1,-2),(0,16,-3)): mob(bp,*p,SENT)
    return bp,(0,1,-26)

ALL=dict(transport=transport,outpost=outpost,town=town,market=market,arena=arena,sunken=sunken,sky=sky,temple=temple)
NAMES=dict(transport='crashed_transport',outpost='hunter_outpost',town='quarantined_town',market='black_market',arena='mutant_arena',sunken='sunken_lab',sky='sky_station',temple='mutant_temple')
IDS.update()
if __name__=='__main__':
    for n in sys.argv[1:] or ALL:
        q,start=ALL[n](); print('==',n)
        s=checkmarks(q,start); q.write(NAMES[n],(0,0,0))

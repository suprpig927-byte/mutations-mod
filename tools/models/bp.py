"""Turns preview scenes into in-game blueprints (block states + markers)."""
import inspect, collections, struct, gzip, math, random, sys, os
import world as W, lab as L
from lab import rngat as R
L.grassfix()
IDS=set(open('/tmp/blockids.txt').read().split())
OUT='/home/claude/mutations-mod/src/main/resources/data/mutations/blueprint/'
def scene(name,*subs,ret='locals()'):
    src=inspect.getsource(W.SCN[name]).split('\n',1)[1]
    lines=[l for l in src.split('\n') if not l.strip().startswith('show(')]
    src='\n'.join(lines)+f'\n    return {ret}\n'
    for a,b in subs:
        assert a in src,(name,a); src=src.replace(a,b)
    g=dict(W.__dict__); exec(src,g); return g[name]()
KEY={}
def keys():
    KEY.clear(); KEY.update({id(o):kk[:2] for kk,o in W._sh.items()}); KEY.update({id(o):(kk[0],'') for kk,o in W.C_.items()})
D4={'n':'north','s':'south','e':'east','w':'west'}
OPP=dict(north='south',south='north',east='west',west='east'); VEC=dict(north=(0,-1),south=(0,1),east=(1,0),west=(-1,0))
FACE=dict(f='north',b='south',l='west',r='east')
P='mutations:'
PANEL={'#58f0cf':'teal','#fff4c8':'white','#ffd9a0':'white','#ffc070':'white','#ff4a4a':'red','#ff5a5a':'red','#ff6040':'red','#ff4a3a':'red','#ffb050':'amber','#ff8a30':'amber','#ff7a20':'amber','#c45aff':'purple','#48e070':'green','#7cff4a':'green'}
SIDE={'grass_block_side':'@ground','dirt':'@soil','barrel_side':'barrel[facing=up]','hay_block_side':'hay_block','mycelium_side':'mycelium','basalt_side':'basalt','smoker_side':'smoker','furnace_side':'furnace','smithing_table_side':P+'gene_splicer','verdant_froglight_side':'verdant_froglight','pumpkin_side':'pumpkin','melon_side':'melon','magma':'magma_block','bone_block_side':'bone_block','redstone_lamp_on':'redstone_lamp[lit=true]','m:mutagen_crystal_block':P+'heart_crystal','m:meteorite':P+'meteorite','copper_block':'waxed_copper_block','copper_grate':'waxed_copper_grate','spawner':'!spawner'}
def wood(t): return t.replace('_planks','')
def base(t):
    for a in('_planks','s'): 
        if t.endswith(a) and t!='glass': return t[:-len(a)]
    return t
def conv(b):
    """block state for a preview block, or None to leave it out"""
    t,ky=KEY.get(id(b),(b.side,None)); 
    if isinstance(ky,bool): ky=''
    if b.shape is L.FULL or not ky:
        if b.side=='white_concrete' and b.t:
            c=b.t.lower()
            if b.alpha is not None:
                if c=='#2f6fd0': return 'water'
                if c=='#7fc4ff': return 'water[level=8]'
                return 'light_blue_stained_glass'
            if c in('#80d0ff',): return 'light_blue_stained_glass'
            if c=='#6fdcff': return P+'teal_glow_panel'
            if c in PANEL: return P+PANEL[c]+'_glow_panel'
            raise KeyError(('tint',c))
        if b.side in SIDE: return SIDE[b.side]
        if b.side=='spruce_leaves': return 'spruce_leaves[persistent=true]'
        if b.side.endswith('_leaves'): return b.side+'[persistent=true]'
        if b.side=='iron_bars': return 'iron_bars'
        return b.side
    if ky in FACE: 
        if t.endswith('_wool'): return t
        return {'dark_prismarine':'dark_prismarine_stairs','prismarine_bricks':'prismarine_brick_stairs','stone_bricks':'stone_brick_stairs'}.get(t,base(t)+'_stairs')+f'[facing={FACE[ky]}]'
    if ky=='s': return {'gray_concrete':'polished_blackstone_slab','yellow_concrete':'yellow_wool'}.get(t, t if t.endswith('_wool') else base(t)+'_slab')
    if ky in('fence','post'): return base(t)+'_fence'
    if ky=='wall': return base(t)+'_wall'
    if ky.startswith('lamp'): return 'soul_lantern' if '80ffe8' in ky else 'lantern'
    if ky=='ol': return 'lantern'
    if ky=='camp': return 'campfire'
    if ky.startswith('win'): return ('yellow' if 'ffdf90' in ky else 'light_blue')+'_stained_glass_pane'
    if ky.startswith('door'): return '!door'
    if ky=='vine': return P+'heart_vine'
    if ky=='ms': return '!glowcap'
    if ky.startswith('cap'): return None
    if ky.startswith('spk'): return P+('nullite_cluster' if '48e070' in ky else 'mutagen_cluster')+'[facing=up]'
    if ky.startswith('pl'): return t
    if ky=='anv': return 'anvil'
    if ky in('ip','ib'): return 'iron_bars'
    if ky=='rod': return 'lightning_rod'
    if ky=='hb': return 'iron_chain[axis=x]'
    if ky in('gr','g8'): return 'waxed_copper_grate'
    if ky=='cgt': return 'iron_trapdoor[half=top]'
    if ky in('wirex','wirez','cgx','cgz','port','bx','bz'): return 'iron_bars'
    if ky in('ban','bane','bed','lnk'): return '!'+ky
    raise KeyError((t,ky))
SOFT={'air','short_grass','fern','allium','azure_bluet','dead_bush','poppy','dandelion','cornflower','vine','cobweb','water','lantern','soul_lantern','ladder','lever','torch','wall_torch','stone_button','heart_vine','oak_leaves','campfire'}
def nm(s): return s.split('[')[0].replace('mutations:','').replace('minecraft:','')
def soft(s):
    if s is None: return False
    n=nm(s); return n in SOFT or n.endswith('_door') or n.endswith('_carpet') or n.endswith('_banner') or n.startswith('glowcap') or n.endswith('_cluster') or n.endswith('_sign')
class BP:
    def __init__(s): s.d={}; s.m=[]
    def set(s,x,y,z,b):
        if b is None: s.d.pop((x,y,z),None)
        else: s.d[(x,y,z)]=b
    def get(s,x,y,z): return s.d.get((x,y,z))
    def fill(s,x0,y0,z0,x1,y1,z1,b):
        for x in range(min(x0,x1),max(x0,x1)+1):
            for y in range(min(y0,y1),max(y0,y1)+1):
                for z in range(min(z0,z1),max(z0,z1)+1): s.set(x,y,z,b(x,y,z) if callable(b) else b)
    def add(s,v,ox=0,oy=0,oz=0,f=None):
        """bring a preview scene in; f may swap a block (return False = use default)"""
        keys(); cache={}
        for (x,y,z),b in v.v.items():
            r=f(x,y,z,b) if f else False
            if r is False:
                if id(b) not in cache: cache[id(b)]=conv(b)
                r=cache[id(b)]
            if r is not None: s.set(x+ox,y+oy,z+oz,r)
    def mark(s,x,y,z,k): s.m=[q for q in s.m if q[:3]!=(x,y,z)]; s.m.append((x,y,z,k))
    def chest(s,x,y,z,loot,facing): s.set(x,y,z,f'chest[facing={facing}]'); s.mark(x,y,z,'loot|'+loot)
    def spawner(s,x,y,z): s.set(x,y,z,'spawner'); s.mark(x,y,z,'spawner')
    def npc(s,x,y,z,k): s.set(x,y,z,'air'); s.set(x,y+1,z,'air'); s.mark(x,y,z,k)
    def door(s,x,y,z,facing,wood='dark_oak',hinge='left',open_=False):
        for i,h in enumerate(('lower','upper')): s.set(x,y+i,z,f'{wood}_door[facing={facing},half={h},hinge={hinge},open={str(open_).lower()}]')
    def bed(s,x,y,z,facing,c='red'):
        dx,dz=VEC[facing]; s.set(x,y,z,f'{c}_bed[facing={facing},part=foot]'); s.set(x+dx,y,z+dz,f'{c}_bed[facing={facing},part=head]')
    def chamber(s,x,y,z,facing,broken=False):
        for i,h in enumerate(('lower','upper')): s.set(x,y+i,z,f'mutations:specimen_chamber[facing={facing},half={h},broken={str(broken).lower()},variant=0]')
    def spiral(s,cx,cz,top,bottom,wall,step,core,start=0,lamp='mutations:white_glow_panel'):
        """5x5 shaft; steps wind down round a pillar from `top` to `bottom`, first step in ring cell `start`"""
        ring=[(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]; up=['south','west','west','north','north','east','east','south']
        blk=step.replace('_brick','_bricks')
        for y in range(bottom,top+4):
            for x in range(-2,3):
                for z in range(-2,3):
                    if max(abs(x),abs(z))==2:
                        if y<=top: s.set(cx+x,y,cz+z,lamp if y%5==0 and (x,z) in((2,0),(-2,0)) else wall(cx+x,y,cz+z) if callable(wall) else wall)
                    else: s.set(cx+x,y,cz+z,core if (x,z)==(0,0) and y<=top else 'air')
        for i,y in enumerate(range(top,bottom-1,-1)):
            x,z=ring[(start+i)%8]; s.set(cx+x,y,cz+z,f'{step}_stairs[facing={up[(start+i)%8]}]')
            if y-1>=bottom: s.set(cx+x,y-1,cz+z,blk)
        for i in(1,2,3): x,z=ring[(start-i)%8]; s.set(cx+x,top,cz+z,blk)
        s.fill(cx-2,bottom-1,cz-2,cx+2,bottom-1,cz+2,blk)
        e=ring[(start-1)%8]; return (cx+e[0],top+1,cz+e[1])
    # ---- walkability
    def solid(s,p):
        b=s.d.get(p); return b is None or not soft(b)
    def reach(s,start,jump=True):
        d=s.d; pas=lambda x,y,z: (x,y,z) in d and soft(d[(x,y,z)]); lad=lambda x,y,z: nm(d.get((x,y,z),''))in('ladder','water','vine')
        tall=lambda x,y,z: nm(d.get((x,y,z),'')).endswith(('_fence','_wall','iron_bars','_pane'))
        def stand(x,y,z): return pas(x,y,z) and pas(x,y+1,z) and (lad(x,y,z) or ((x,y-1,z) in d and not soft(d[(x,y-1,z)]) and not tall(x,y-1,z)))
        seen={start}; q=collections.deque([start]); assert stand(*start),('start',start,[d.get((start[0],start[1]+i,start[2])) for i in(-1,0,1)])
        while q:
            x,y,z=q.popleft(); nx=[]
            if lad(x,y,z) or lad(x,y+1,z):
                if pas(x,y+1,z) and pas(x,y+2,z): nx.append((x,y+1,z))
            if pas(x,y-1,z) and (lad(x,y-1,z) or True): nx.append((x,y-1,z))
            for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
                a,c=x+dx,z+dz
                if pas(a,y,c) and pas(a,y+1,c):
                    if stand(a,y,c): nx.append((a,y,c))
                    else:
                        for k in range(1,4):
                            if stand(a,y-k,c): nx.append((a,y-k,c)); break
                            if not pas(a,y-k,c): break
                elif pas(x,y+2,z) and stand(a,y+1,c): nx.append((a,y+1,c))
            for p in nx:
                if p not in seen: seen.add(p); q.append(p)
        return seen
    # ---- finishing
    def connect(s):
        d=s.d; O={}
        full=lambda b: b is not None and b[0]!='!' and not soft(b) and not any(nm(b).endswith(e) for e in('_fence','_wall','_pane','iron_bars','_slab','_stairs','_bed','chest','_leaves','_trapdoor','anvil','lectern','lightning_rod','chain','stand','specimen_chamber','spawner','tank_specimen','_door','_gate')) or (b is not None and nm(b)=='containment_gate')
        for (x,y,z),b in d.items():
            n=nm(b)
            if n.endswith('_fence'): ok=lambda q:q is not None and (nm(q).endswith('_fence') or full(q))
            elif n.endswith('_pane') or n=='iron_bars': ok=lambda q:q is not None and (nm(q).endswith('_pane') or nm(q)in('iron_bars',) or nm(q).endswith('_wall') or (n.endswith('_pane') and nm(q).endswith('_door')) or full(q))
            elif n.endswith('_wall') and not 'banner' in n:
                cs=[(k,d.get((x+dx,y,z+dz))) for k,(dx,dz) in VEC.items()]; on=[k for k,q in cs if q is not None and (nm(q).endswith('_wall') or nm(q).endswith('_pane') or nm(q)=='iron_bars' or full(q))]
                O[(x,y,z)]=b.split('[')[0]+'['+','.join(f'{k}={"low" if k in on else "none"}' for k in VEC)+',up=true]'; continue
            else: continue
            on=[k for k,(dx,dz) in VEC.items() if ok(d.get((x+dx,y,z+dz)))]
            if n=='iron_bars' and False: pass
            O[(x,y,z)]=b.split('[')[0]+'['+','.join(f'{k}={str(k in on).lower()}' for k in VEC)+']'
        d.update(O)
        for p,b in list(d.items()):
            if nm(b)in('lantern','soul_lantern') and 'hanging' not in b:
                below=d.get((p[0],p[1]-1,p[2])); above=d.get((p[0],p[1]+1,p[2]))
                if (below is None or soft(below)) and above is not None and not soft(above): d[p]=nm(b)+'[hanging=true]'
    def write(s,name,origin,check=True):
        s.connect(); d=s.d; ox,oy,oz=origin
        bad=sorted({b for b in d.values() if b[0]=='!' or (b[0]!='@' and not b.startswith('mutations:') and nm(b) not in IDS|{'air'})}); assert not bad,bad
        xs,ys,zs=zip(*d); x0,x1,y0,y1,z0,z1=min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)
        pal=[b for b,_ in collections.Counter(d.values()).most_common()]; ix={b:i+1 for i,b in enumerate(pal)}
        buf=bytearray(struct.pack('>iiiiiii',0x4D425031,x0-ox,y0-oy,z0-oz,x1-x0+1,y1-y0+1,z1-z0+1))
        U=lambda t: struct.pack('>H',len(t.encode()))+t.encode()
        buf+=struct.pack('>i',len(pal)); 
        for b in pal: buf+=U(b if ':' in b or b[0]=='@' else 'minecraft:'+b)
        run=0;cur=None
        def fl():
            nonlocal buf
            if run: buf+=struct.pack('>Hi',cur,run)
        for y in range(y0,y1+1):
            for z in range(z0,z1+1):
                for x in range(x0,x1+1):
                    i=ix.get(d.get((x,y,z)),0)
                    if i==cur: run+=1
                    else: fl(); cur=i; run=1
        fl(); buf+=struct.pack('>i',len(s.m))
        for x,y,z,k in s.m: buf+=struct.pack('>iii',x-ox,y-oy,z-oz)+U(k)
        os.makedirs(OUT,exist_ok=True); open(OUT+name+'.mbp','wb').write(gzip.compress(bytes(buf),9,mtime=0))
        import pickle; pickle.dump((d,s.m,origin),open(f'bpout/{name}.pkl','wb'))
        print(f'{name}: {len(d)} blocks, {len(pal)} states, {len(s.m)} markers, box {x0-ox,y0-oy,z0-oz} .. {x1-ox,y1-oy,z1-oz}, {os.path.getsize(OUT+name+".mbp")//1024} KB')
def checkmarks(bp,start,extra=()):
    seen=bp.reach(start); bad=[]
    for x,y,z,k in bp.m:
        near=[(x+a,y+b,z+c) for a in range(-2,3) for b in(-2,-1,0,1) for c in range(-2,3)] if not k.startswith(('npc','boss','mob')) else [(x,y,z)]
        if not any(p in seen for p in near): bad.append((x,y,z,k))
    for n,p in extra:
        if p not in seen: bad.append((n,p))
    print('reachable cells',len(seen),'UNREACHED',bad); return seen

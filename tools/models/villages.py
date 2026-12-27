"""Village upgrades: seven buildings in five biome styles, written as vanilla structure templates that slot into the village street system."""
import json,os,subprocess,math,sys
import nbt; from bp import BP,R,soft,nm,IDS
M='/home/claude/mutations-mod/src/main/resources/data/'; P='mutations:'
def mix(*w):
    def f(x,y,z):
        r=R(x,y,z)
        for b,p in w:
            if r<p: return b
            r-=p
        return w[-1][0]
    return f
S=dict(
 plains=dict(w1=mix(('cobblestone',.55),('mossy_cobblestone',.2),('stone_bricks',.25)),fr='oak_log',w2=mix(('white_terracotta',.85),('calcite',.15)),pl='oak_planks',wd='oak',roof='spruce',ends='spruce_planks',path='dirt_path',ground='grass_block',c=('red','white'),bed=('red','blue'),chim='bricks',base='cobblestone',fl=('poppy','dandelion','cornflower','azure_bluet')),
 desert=dict(w1=mix(('sandstone',.7),('cut_sandstone',.3)),fr='chiseled_sandstone',w2=mix(('smooth_sandstone',.75),('terracotta',.25)),pl='acacia_planks',wd='jungle',roof=None,ends='smooth_sandstone',path='smooth_sandstone',ground='sand',c=('orange','white'),bed=('lime','orange'),chim='terracotta',base='smooth_sandstone',fl=('dead_bush','cactus','dead_bush','dead_bush')),
 savanna=dict(w1=mix(('orange_terracotta',.6),('terracotta',.4)),fr='acacia_log',w2=mix(('yellow_terracotta',.6),('white_terracotta',.4)),pl='acacia_planks',wd='acacia',roof='acacia',ends='acacia_planks',path='dirt_path',ground='grass_block',c=('orange','yellow'),bed=('orange','yellow'),chim='mud_bricks',base='smooth_stone',fl=('short_grass','orange_tulip','short_grass','dandelion')),
 taiga=dict(w1=mix(('mossy_cobblestone',.55),('cobblestone',.45)),fr='spruce_log',w2=mix(('stripped_spruce_wood',.6),('spruce_planks',.4)),pl='spruce_planks',wd='spruce',roof='dark_oak',ends='dark_oak_planks',path='dirt_path',ground='grass_block',c=('blue','white'),bed=('blue','purple'),chim='cobblestone',base='cobblestone',fl=('fern','sweet_berry_bush[age=2]','fern','poppy')),
 snowy=dict(w1=mix(('stone_bricks',.6),('cobblestone',.4)),fr='stripped_spruce_log',w2=mix(('white_terracotta',.6),('light_blue_terracotta',.12),('snow_block',.28)),pl='spruce_planks',wd='spruce',roof='spruce',ends='stripped_spruce_wood',path='dirt_path',ground='grass_block',c=('cyan','white'),bed=('cyan','light_blue'),chim='stone_bricks',base='stone_bricks',fl=('fern','fern','short_grass','azure_bluet')))
class B(BP):
    def __init__(s,st,W,H,D): super().__init__(); s.st=st; s.W,s.H,s.D=W,H,D; s.jig=[]; s.ents=[]
    def entrance(s,x): s.jig.append((x,1,0,'north_up',P,'entrance'))
    def folk(s,x,y,z,b,pool=None): s.jig.append((x,y,z,'up_north',pool or f'minecraft:village/{b}/villagers','floor'))
def ground(q,x0=0,z0=0,x1=None,z1=None): q.fill(x0,0,z0,q.W-1 if x1 is None else x1,0,q.D-1 if z1 is None else z1,q.st['ground'])
def walls(q,x0,z0,x1,z1,y0,y1,w,fr,win=True):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            ex,ez=x in(x0,x1),z in(z0,z1)
            if not(ex or ez): q.fill(x,y0,z,x,y1,z,'air'); continue
            for y in range(y0,y1+1):
                if ex and ez: b=fr
                else:
                    a=x-x0 if ez else z-z0; L=x1-x0 if ez else z1-z0
                    b='glass_pane' if win and y==y0+1 and a%3==2 and a<L-1 else w(x,y,z) if callable(w) else w
                q.set(x,y,z,b)
def gable(q,x0,x1,y,z0,z1):
    """ridge along x, eaves one block out; a flat, walled roof where the style has none"""
    st=q.st
    if not st['roof']:
        q.fill(x0,y,z0,x1,y,z1,'cut_sandstone')
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                if x in(x0,x1) or z in(z0,z1): q.set(x,y+1,z,'cut_sandstone' if (x+z)%2 else 'sandstone_wall')
        return y+1
    r=st['roof']; n=(z1-z0+2)//2+1; top=y
    for i in range(n):
        a,b=z0-1+i,z1+1-i; Y=y+i-1 if False else y+i
        if a>b: break
        for x in range(x0-1,x1+2):
            if a==b: q.set(x,Y,a,f'{r}_slab')
            else: q.set(x,Y,a,f'{r}_stairs[facing=south]'); q.set(x,Y,b,f'{r}_stairs[facing=north]')
            for z in range(a+1,b): q.set(x,Y,z,'air' if x0<x<x1 else st['ends'] if x in(x0,x1) else 'air')
        top=Y
        if b-a==1:
            for x in range(x0-1,x1+2): q.set(x,Y+1,a,f'{r}_slab'); q.set(x,Y+1,b,f'{r}_slab')
            top=Y+1; break
    for x in(x0,x1):
        if n>3: q.set(x,y+1,(z0+z1)//2,'glass')
    return top
def lamp(q,x,z,h=3): w=q.st['wd']; q.fill(x,1,z,x,h,z,f'{w}_fence'); q.set(x,h+1,z,'lantern')
def garden(q,z,skip): 
    for x in range(q.W):
        if x not in skip and q.get(x,1,z) in(None,'air') and q.get(x,0,z)==q.st['ground'] and R(x,z,5)<.6:
            f=q.st['fl'][int(R(x,z,9)*3.99)]
            if f=='cactus' : f='dead_bush'
            q.set(x,1,z,f)
def house(b,st,kind):
    q=B(st,12,18,13); ground(q); x0,x1,z0,z1=1,9,3,10; dx=5; wd=st['wd']; pl=st['pl']
    if kind: x1=8; z1=11; dx=4
    q.fill(x0,0,z0,x1,0,z1,st['base']); q.fill(x0+1,0,z0+1,x1-1,0,z1-1,pl); q.fill(dx,0,0,dx,0,z0-1,st['path'])
    walls(q,x0,z0,x1,z1,1,3,st['w1'],st['fr']); q.fill(x0,4,z0-1,x1,4,z1,pl); walls(q,x0,z0-1,x1,z1,5,7,st['w2'],st['fr'])
    q.fill(x0,3,z0-1,x1,3,z0-1,'air'); [q.set(x,3,z0-1,f'{wd}_stairs[facing=south,half=top]') for x in(x0,x1)]
    top=gable(q,x0,x1,8,z0-1,z1)
    q.door(dx,1,z0,'south',wd); q.set(dx,3,z0-1,'lantern[hanging=true]')
    # stairs along the back wall
    zz=z1-1; sx=x0+2
    for i in range(4): q.set(sx+i,1+i,zz,f'{wd}_stairs[facing=east]'); q.fill(sx+i,2+i,zz,sx+i,max(5,4+i),zz,'air'); (q.fill(sx+i,1,zz,sx+i,i,zz,pl) if i else None)
    for i in range(0,3): q.set(sx+i,4,zz,'air'); q.set(sx+i,5,zz-1,f'{wd}_fence')
    q.set(sx-1,5,zz-1,f'{wd}_fence') if False else None
    # downstairs: kitchen and table, upstairs: beds
    job=('smoker[facing=north]','loom[facing=north]','barrel[facing=up]','fletching_table','cartography_table','stonecutter[facing=north]')[(sum(map(ord,b))+kind)%6]
    q.set(x0+1,1,z0+1,'crafting_table'); q.set(x1-1,1,z0+1,'furnace[facing=west]'); q.set(x1-1,1,z0+2,job.replace('facing=north','facing=west')); q.set(x0+1,1,z0+3,f'{wd}_fence'); q.set(x0+1,2,z0+3,f'{wd}_pressure_plate'); q.set(x0+2,1,z0+3,f'{wd}_stairs[facing=east]')
    q.set(dx,3,z0+3,'lantern[hanging=true]'); q.set(dx,7,z0+2,'lantern[hanging=true]'); q.set(dx,8,z0+2,pl) if not soft(q.get(dx,8,z0+2) or 'air') else q.set(dx,8,z0+2,pl)
    for i,x in enumerate((x0+1,x1-1)): q.bed(x,5,z0+1,'north',st['bed'][i]) if False else (q.set(x,5,z0+1,st['bed'][i]+'_bed[facing=north,part=foot]'),q.set(x,5,z0,st['bed'][i]+'_bed[facing=north,part=head]'))
    q.set(x1-1,5,z0+3,'bookshelf'); q.set(x0+1,5,z0+3,'chest[facing=east]'); q.m.append((x0+1,5,z0+3,f'minecraft:chests/village/village_{b}_house'))
    q.fill(x1,1,z1-2,x1,top+1,z1-2,st['chim']); q.set(x1,top+2,z1-2,'campfire[lit=true]') if st['roof'] else None
    if kind==0:   # a little porch
        for x in(dx-1,dx+1): q.set(x,1,z0-1,f'{wd}_fence'); q.set(x,2,z0-1,f'{wd}_fence') if False else None
    q.folk(dx,0,z0+3,b); q.folk(dx,4,z0+2,b); q.entrance(dx); garden(q,2,(dx,)); garden(q,1,(dx,)); garden(q,q.D-1,()); lamp(q,dx+2,0) if kind else None
    return q
def hall(b,st):
    q=B(st,19,26,15); ground(q); wd=st['wd']; pl=st['pl']; x0,x1,z0,z1=6,17,3,12; dx=12
    q.fill(x0,0,z0,x1,0,z1,'polished_andesite' if b!='desert' else 'smooth_sandstone'); q.fill(dx-1,0,0,dx+1,0,z0-1,st['path'])
    walls(q,x0,z0,x1,z1,1,4,st['w1'],st['fr']); q.fill(x0,5,z0,x1,5,z1,pl); walls(q,x0,z0,x1,z1,6,8,st['w2'],st['fr']); gable(q,x0,x1,9,z0,z1)
    for x,h in((dx,'left'),(dx+1,'right')): q.door(x,1,z0,'south',wd,h)
    for x in(dx-1,dx+2): q.fill(x,1,z0-1,x,3,z0-1,f'{wd}_fence'); q.set(x,4,z0-1,'lantern')
    q.fill(x0+1,5,z0+2,x1-1,5,z0+5,'air')          # gallery looking down on the hall
    for x in range(x0+1,x1): q.set(x,6,z0+6,f'{wd}_fence'); 
    for i in range(5): q.set(x1-1,1+i,z1-1-i if False else z0+3+i,f'{wd}_stairs[facing=south]'); q.fill(x1-1,1,z0+3+i,x1-1,i,z0+3+i,pl) if i else None; q.fill(x1-1,2+i,z0+3+i,x1-1,5+i,z0+3+i,'air')
    q.set(x1-1,6,z0+6,'air'); q.fill(x1-1,5,z0+3,x1-1,5,z0+6,'air'); q.set(x1-1,5,z0+7,f'{wd}_stairs[facing=south]')
    q.fill(x0+2,1,z0+6,x1-3,1,z0+6,'dark_oak_slab[type=top]'); q.set(x0+2,2,z0+6,'candle[candles=3,lit=true]'); q.set(x0+5,1,z0+8,'lectern[facing=north]'); q.set(x0+1,1,z1-1,'cartography_table'); q.set(x0+2,1,z1-1,'bookshelf'); q.set(x0+3,1,z1-1,'bookshelf'); q.set(x0+2,2,z1-1,'bookshelf')
    for x in range(x0+2,x1-3,2): q.set(x,1,z0+3,f'{wd}_stairs[facing=north]')
    q.fill(dx,0,z0+1,dx+1,0,z0+5,st['c'][0]+'_wool'); q.set(x0+3,4,z0+7,'lantern[hanging=true]'); q.set(dx,4,z0+7,'lantern[hanging=true]')
    for x in(x0+2,x0+6): q.set(x,6,z1-1,'bookshelf'); q.set(x,7,z1-1,'bookshelf')
    q.set(x0+4,8,z0+4,'lantern[hanging=true]'); q.set(x0+4,9,z0+4,pl); q.chest(x0+1,6,z1-1,'x','north') if False else None
    # clock tower
    a,c=2,5; q.fill(a-1,0,c-1,a+4,0,c+4,st['base']); walls(q,a-1,c-1,a+3,c+3,1,17,lambda x,y,z:st['w1'](x,y,z) if y<9 else st['w2'](x,y,z),st['fr'],False)
    for y in(5,9): q.fill(a,y,c,a+2,y,c+2,pl)
    for y in range(1,15): q.set(a,y,c+2,'ladder[facing=north]')
    q.fill(a+3,1,c+1,a+4,2,c+1,'air'); q.fill(a+3,0,c+1,a+4,0,c+1,st['base'])
    q.set(a+4,1,c+1,'air'); q.set(x0,1,c+1,'air'); q.set(x0,2,c+1,'air')
    q.fill(a,14,c,a+2,14,c+2,pl); q.set(a,14,c+2,'ladder[facing=north]'); 
    for y in(15,16):
        for x in range(a,a+3): q.set(x,y,c-1,'air'); q.set(x,y,c+3,'air') if x>a else None
        for z in(c,c+1): q.set(a-1,y,z,'air')
        for z in range(c,c+3): q.set(a+3,y,z,'air')
    q.set(a+1,17,c+1,pl); q.set(a+1,16,c+1,'bell[attachment=ceiling,facing=north]')
    for x in range(a,a+3): q.set(x,15,c-1,f'{wd}_fence')
    q.set(a+3,15,c,f'{wd}_fence'); q.set(a+3,15,c+1,f'{wd}_fence'); q.set(a+3,15,c+2,f'{wd}_fence')
    q.fill(a,11,c-1,a+2,13,c-1,'white_concrete'); q.set(a+1,12,c-1,P+'amber_glow_panel'); [q.set(x,y,c-1,'black_concrete') for x,y in((a+1,13),(a+2,12))]
    r=st['roof'] or 'smooth_sandstone'
    for i in range(4):
        X0,X1,Z0,Z1=a-2+i,a+4-i,c-2+i,c+4-i
        for x in range(X0,X1+1):
            for z in range(Z0,Z1+1):
                e=x in(X0,X1) or z in(Z0,Z1)
                if not e: 
                    if i==0: q.set(x,18,z,pl)
                    continue
                f='south' if z==Z0 else 'north' if z==Z1 else 'east' if x==X0 else 'west'
                q.set(x,18+i,z,f'{r}_stairs[facing={f}]' if X0<X1 else 'gold_block')
    q.set(a+1,21,c+1,'gold_block'); q.set(a+1,22,c+1,'lightning_rod')
    q.folk(x0+4,0,z0+7,b); q.folk(dx,0,z1-1,b); q.entrance(dx); garden(q,2,(dx-1,dx,dx+1,dx+2)); garden(q,1,(dx-1,dx,dx+1)); 
    return q
def mill(b,st):
    q=B(st,19,24,17); ground(q); wd=st['wd']; cx,cz=9,10; q.fill(cx,0,0,cx,0,6,st['path'])
    for y in range(0,14):
        r=4.5-y*.13
        for x in range(-5,6):
            for z in range(-5,6):
                d=math.hypot(x,z)
                if d<=r: q.set(cx+x,y,cz+z,(st['w1'] if y<5 else st['w2'])(x+9,y,z+9) if d>r-1.05 else (st['pl'] if y in(0,6,12) else 'air'))
    for i in range(5):
        for x in range(-5,6):
            for z in range(-5,6):
                d=math.hypot(x,z)
                if d<=4.6-i*1.1: q.set(cx+x,14+i,cz+z,(st['roof'] or 'cut_sandstone')+('_planks' if st['roof'] else ''))
    q.fill(cx-1,1,cz-5,cx+1,3,cz-5,'air'); q.door(cx,1,cz-4,'south',wd); q.set(cx,3,cz-5,'lantern[hanging=true]') if False else None
    for y in range(1,13): q.set(cx+2,y,cz+2,'ladder[facing=west]'); q.set(cx+3,y,cz+2,st['fr'])
    for x,z in((-2,0),(2,0),(0,3)): 
        for y in(3,8): q.set(cx+x*1,y,cz+z,q.get(cx+x,y,cz+z))
    q.set(cx-2,1,cz+1,'composter'); q.set(cx-2,1,cz,'hay_block'); q.set(cx-2,2,cz,'hay_block'); q.set(cx-1,1,cz+2,'hay_block'); q.set(cx,5,cz,'lantern[hanging=true]'); q.set(cx,11,cz,'lantern[hanging=true]'); q.set(cx-1,7,cz+2,'barrel[facing=up]')
    # sails on a hub in front
    hz=cz-5; hy=12; q.set(cx,hy,hz,st['fr']); q.set(cx,hy,hz-1,'smooth_stone'); q.set(cx,hy,hz+1,st['fr'])
    for i in range(4):
        dx,dy=((1,0),(0,1),(-1,0),(0,-1))[i]
        for r in range(1,9): 
            q.set(cx+dx*r,hy+dy*r,hz-1,f'{wd}_fence')
            if r>2: q.set(cx+dx*r-dy*1,hy+dy*r+dx*1,hz-1,'white_wool' if r%3 else f'{wd}_fence')
    for x0 in(1,13):     # wheat on both sides of the path
        for x in range(x0,x0+5):
            for z in range(1,5): q.set(x,0,z,'water' if x==x0+2 else 'farmland[moisture=7]'); q.set(x,1,z,'air' if x==x0+2 else ('wheat[age=7]' if R(x,z,2)<.7 else 'wheat[age=4]'))
    q.folk(cx,0,cz+1,b); q.entrance(cx); lamp(q,cx+1,0); return q
def clinic(b,st):
    q=B(st,13,10,13); ground(q); x0,x1,z0,z1=1,11,3,11; dx=6; q.fill(x0,0,z0,x1,0,z1,'smooth_stone'); q.fill(dx,0,0,dx,0,2,st['path'])
    walls(q,x0,z0,x1,z1,1,4,'white_concrete','light_gray_concrete',False)
    for x in range(x0,x1+1):
        for z in(z0,z1): q.set(x,4,z,'cyan_concrete')
    for z in range(z0,z1+1):
        for x in(x0,x1): q.set(x,4,z,'cyan_concrete')
    q.fill(x0,5,z0,x1,5,z1,'light_gray_concrete')
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x in(x0,x1) or z in(z0,z1): q.set(x,6,z,'smooth_quartz_slab')
    for x in(3,4,8,9): q.fill(x,2,z0,x,3,z0,'light_blue_stained_glass_pane')
    for z in(5,6,8,9): 
        for x in(x0,x1): q.fill(x,2,z,x,3,z,'light_blue_stained_glass_pane')
    q.fill(dx-1,5,z0,dx+1,8,z0,'white_concrete'); q.fill(dx,6,z0-1,dx,8,z0-1,P+'green_glow_panel'); q.set(dx-1,7,z0-1,P+'green_glow_panel'); q.set(dx+1,7,z0-1,P+'green_glow_panel')
    q.set(dx-2,5,z0,'light_gray_concrete')
    q.door(dx,1,z0,'south',st['wd']); q.fill(dx,1,z0+1,dx,3,z1-1,'air')
    for z in(5,7,9): q.set(2,1,z,'white_bed[facing=west,part=foot]') if False else (q.set(3,1,z,'white_bed[facing=west,part=foot]'),q.set(2,1,z,'white_bed[facing=west,part=head]'))
    q.set(10,1,10,'brewing_stand'); q.set(9,1,10,'cauldron'); q.set(10,1,8,P+'monitor[facing=west]'); q.set(10,2,8,P+'monitor[facing=west]'); q.set(10,1,5,'barrel[facing=up]'); q.set(10,1,4,'potted_azalea_bush'); q.fill(8,1,6,8,1,7,'quartz_block'); q.set(8,2,6,'potted_cornflower')
    for x in(3,9): q.set(x,5,7,P+'white_glow_panel')
    q.set(6,5,8,P+'teal_glow_panel')
    q.ents.append((9,1,7,dict(id='mutations:haven_mutant',Role=7,Mutation=0,PersistenceRequired=True,CustomName=dict(text='Village Medic',color='green'))))
    q.folk(6,0,9,b); q.entrance(dx); garden(q,2,(dx,)); garden(q,1,(dx,)); lamp(q,dx+2,1); return q
def market(b,st):
    q=B(st,17,8,15); ground(q); wd=st['wd']; dx=8
    q.fill(1,0,1,15,0,13,lambda x,y,z:st['path'] if R(x,y,z)<.65 else ('gravel' if b!='desert' else 'sandstone') if R(x,z,3)<.5 else st['base']); q.set(dx,0,0,st['path'])
    J=('composter','smoker[facing=south]','loom[facing=south]','stonecutter[facing=south]')
    G=(('melon','hay_block','carved_pumpkin[facing=south]'),('barrel[facing=up]','smoker[facing=south]','barrel[facing=up]'),('red_wool','loom[facing=south]','blue_wool'),('stone_bricks','stonecutter[facing=south]','bricks'))
    for i,(x,z) in enumerate(((1,1),(11,1),(1,9),(11,9))):
        c=(st['c'][0],'yellow','blue','lime')[i]
        for a in(0,4):
            for e in(0,3): q.fill(x+a,1,z+e,x+a,3,z+e,f'{wd}_fence')
        for a in range(5):
            for e in range(4): q.set(x+a,4,z+e,(c if a%2==0 else 'white')+'_wool' if e in(1,2) else ('smooth_quartz_slab' if False else (c if a%2==0 else 'white')+'_carpet') ) if e in(1,2) else q.set(x+a,4,z+e,(c if a%2==0 else 'white')+'_wool')
        zz=z+3 if i<2 else z
        for a in(1,2,3): q.set(x+a,1,zz,G[i][a-1].replace('south','south' if i<2 else 'north'))
        q.set(x+2,3,z+1,'lantern[hanging=true]')
    # a tall lamp in the middle, and benches
    q.fill(dx-1,0,6,dx+1,0,8,st['base']); q.fill(dx,1,7,dx,4,7,f'{wd}_fence'); [q.set(dx+a,4,7+c,f'{wd}_fence') for a,c in((1,0),(-1,0),(0,1),(0,-1))]; [q.set(dx+a,3,7+c,'lantern[hanging=true]') for a,c in((1,0),(-1,0),(0,1),(0,-1))]; q.set(dx,5,7,'lantern')
    q.set(dx-3,1,7,f'{wd}_stairs[facing=west]'); q.set(dx+3,1,7,f'{wd}_stairs[facing=east]')
    q.folk(4,0,6,b); q.folk(12,0,7,b); q.folk(8,0,11,b); q.entrance(dx); return q
def tower(b,st):
    q=B(st,9,18,9); ground(q); wd=st['wd']; pl=st['pl']; q.fill(4,0,0,4,0,1,st['path'])
    q.fill(2,0,2,6,0,6,st['base']); walls(q,2,2,6,6,1,9,st['w1'],st['fr'],False); q.fill(3,0,3,5,0,5,pl)
    q.fill(1,10,1,7,10,7,pl); [q.set(x,9,z,f'{wd}_stairs[facing={f},half=top]') for x,z,f in[(k,1,'south') for k in range(2,7)]+[(k,7,'north') for k in range(2,7)]+[(1,k,'east') for k in range(2,7)]+[(7,k,'west') for k in range(2,7)]]
    for x in range(1,8):
        for z in range(1,8):
            if x in(1,7) or z in(1,7): q.set(x,11,z,f'{wd}_fence')
            else: q.fill(x,11,z,x,13,z,'air')
    for x in(1,7):
        for z in(1,7): q.fill(x,11,z,x,13,z,st['fr'])
    if st['roof']:
        for i in range(4):
            for x in range(i,9-i):
                for z in range(i,9-i):
                    e=x in(i,8-i) or z in(i,8-i); f='south' if z==i else 'north' if z==8-i else 'east' if x==i else 'west'
                    if e: q.set(x,14+i,z,f"{st['roof']}_stairs[facing={f}]")
                    elif i==0: q.set(x,14,z,'air')
        q.set(4,17,4,st['roof']+'_planks') ; q.set(4,16,4,st['fr']) ; q.set(4,15,4,'lantern[hanging=true]')
    else: gable(q,1,7,14,1,7); q.set(4,13,4,'lantern[hanging=true]')
    for y in range(1,11): q.set(5,y,5,'ladder[facing=west]') if False else q.set(4,y,5,'ladder[facing=north]')
    q.set(4,11,5,'air'); q.door(4,1,2,'south',wd); q.set(5,1,3,'barrel[facing=up]'); q.set(3,3,3,'air'); q.fill(4,5,2,4,6,2,'glass_pane'); q.set(4,7,3,'air'); q.set(4,3,1,f'{wd}_stairs[facing=south,half=top]'); q.set(3,5,3,'wall_torch[facing=south]'); q.set(3,1,3,'fletching_table'); 
    q.jig.append((6,0,0,'up_north','minecraft:village/common/iron_golem','ground')); q.entrance(4); return q
CW={'north':'east','east':'south','south':'west','west':'north'}
def turn_state(b,k):
    if '[' not in b: return b
    n,p=b[:-1].split('['); o=[]
    for t in p.split(','):
        a,v=t.split('=')
        for _ in range(k):
            if a=='facing' and v in CW: v=CW[v]
            elif a=='axis' and v in 'xz': v='z' if v=='x' else 'x'
        o.append(a+'='+v)
    return n+'['+','.join(o)+']'
def paste(t,q,x0,z0,k):
    """copy a building into a bigger plan, turned k quarter turns clockwise, with its corner at x0,z0"""
    W=max(p[0] for p in q.d)+1; D=max(p[2] for p in q.d)+1
    f=[lambda x,z:(x,z),lambda x,z:(D-1-z,x),lambda x,z:(W-1-x,D-1-z),lambda x,z:(z,W-1-x)][k]
    for (x,y,z),b in q.d.items(): a,c=f(x,z); t.set(x0+a,y,z0+c,turn_state(b,k))
    for x,y,z,o,p,e in q.jig:
        a,c=f(x,z)
        if e!='entrance': t.jig.append((x0+a,y,z0+c,o,p,e))
        else: t.fronts.append((x0+a,1,z0+c))
    for x,y,z,e in q.ents: a,c=f(x,z); t.ents.append((x0+a,y,z0+c,e))
    for x,y,z,m in q.m: a,c=f(x,z); t.m.append((x0+a,y,z0+c,m))
def center(b,st):
    """the heart of an upgraded village: every special building round a market square, with a street out of each side"""
    t=B(st,48,26,46); ground(t); t.fronts=[]
    P_=lambda x,y,z: st['path'] if R(x,y,z)<.85 else st['base']
    t.fill(0,0,17,47,0,19,P_); t.fill(23,0,0,25,0,45,P_); t.fill(13,0,17,34,0,33,P_)
    paste(t,hall(b,st),1,2,2); paste(t,mill(b,st),28,0,2); paste(t,clinic(b,st),0,20,1); paste(t,house(b,st,1),35,20,3)
    m=market(b,st); m.jig=[j for j in m.jig if j[5]!='entrance']; paste(t,m,16,19,0)
    paste(t,house(b,st,0),1,33,0); paste(t,tower(b,st),13,34,0); paste(t,house(b,st,1),27,33,0)
    t.set(24,1,23,'bell[attachment=floor,facing=north]')
    for x,z in((13,21),(34,21),(22,3),(26,15),(22,40),(26,40),(6,20),(41,20)): 
        if t.get(x,1,z) in(None,'air') and t.get(x,0,z): lamp(t,x,z)
    for a in range(33): pass
    for x in range(40,47):          # a kitchen garden in the free corner
        for z in range(35,43): t.set(x,0,z,'water' if x==43 else 'farmland[moisture=7]'); t.set(x,1,z,'air' if x==43 else ('carrots[age=7]','potatoes[age=7]','beetroots[age=3]')[z%3])
    for x in range(39,48):
        for z in range(34,44):
            if x in(39,47) or z in(34,43): t.set(x,0,z,st['ground']); t.set(x,1,z,st['wd']+'_fence' if (x,z)!=(41,34) else st['wd']+'_fence_gate[facing=north]')
    t.jig+=[(24,1,0,'north_up',f'minecraft:village/{b}/streets','street'),(24,1,45,'south_up',f'minecraft:village/{b}/streets','street'),(0,1,18,'west_up',f'minecraft:village/{b}/streets','street'),(47,1,18,'east_up',f'minecraft:village/{b}/streets','street')]
    for x,z in((22,18),(26,30)): t.jig.append((x,0,z,'up_north','minecraft:village/common/cats','ground'))
    for x,z in((14,18),(33,18)): t.folk(x,0,z,b)
    return t
def ids(s): 
    n=s.split('[')[0]; return n if ':' in n else 'minecraft:'+n
def out(b,name,q):
    st=q.st; q.fill(0,1,0,q.W-1,1,0,'air') if False else None
    xs=[p[0] for p in q.d]; assert min(xs)>=0 and max(xs)<q.W+4 and min(p[2] for p in q.d)>=0,(name,min(xs),max(xs))
    W=max(xs)+1; D=max(p[2] for p in q.d)+1; H=max(p[1] for p in q.d)+1
    for x in range(W):                          # clear the space above, so hills and trees don't poke in
        for z in range(D):
            q.d.setdefault((x,0,z),st['ground'])
            top=max([y for y in range(1,H) if q.d.get((x,y,z),'air')!='air'] or [0])
            for y in range(1,min(H,max(top+3,9))): q.d.setdefault((x,y,z),'air')
    doors=[p for p,v in q.d.items() if '_door[' in v and 'lower' in v]; ent=[j for j in q.jig if j[5] in('entrance','street')][0]
    seen=q.reach((ent[0],1,0)); need=[(j[0],j[1]+1,j[2]) for j in q.jig if j[5] not in('entrance','street')]+[(x,y,z) for x,y,z,_ in q.ents]
    bad=[p for p in need+getattr(q,'fronts',[])+[j[:3] for j in q.jig if j[5]=='street'] if p not in seen]
    beds=[p for p,v in q.d.items() if '_bed[' in v and 'foot' in v]; bad+=[p for p in beds if not any((p[0]+a,p[1],p[2]+c) in seen or (p[0]+a,p[1]+1,p[2]+c) in seen for a in(-1,0,1) for c in(-1,0,1))]
    q.connect(); pal=[]; ix={}; blocks=[]
    def state(s):
        if s not in ix:
            n=ids(s); e={'id':n}
            if '[' in s: e['properties']={k:v for k,v in(t.split('=') for t in s[:-1].split('[')[1].split(','))}
            assert n.startswith('mutations') or n[10:] in IDS|{'air','jigsaw'},s
            ix[s]=len(pal); pal.append(e)
        return ix[s]
    J={(j[0],j[1],j[2]):j for j in q.jig}; loot={(x,y,z):k for x,y,z,k in q.m}
    for (x,y,z),v in sorted(q.d.items(),key=lambda e:(e[0][1],e[0][2],e[0][0])):
        if (x,y,z) in J:
            _,_,_,o,pool,k=J[(x,y,z)]; en=k in('entrance','street'); fin='structure_void' if en else v.split('[')[0]; nm_='minecraft:street' if k=='street' else 'minecraft:building_entrance' if en else 'minecraft:bottom'
            blocks.append({'pos':[x,y,z],'state':state(f'jigsaw[orientation={o}]'),'nbt':{'id':'minecraft:jigsaw','joint':'aligned' if en else 'rollable','final_state':'minecraft:'+fin,'name':nm_,'pool':'minecraft:empty' if k=='entrance' else pool,'target':nm_}}); continue
        e={'pos':[x,y,z],'state':state(v)}
        if (x,y,z) in loot: e['nbt']={'id':'minecraft:chest','LootTable':loot[(x,y,z)]}
        blocks.append(e)
    ents=[{'pos':[x+.5,float(y),z+.5],'blockPos':[x,y,z],'nbt':n} for x,y,z,n in q.ents]
    p=M+f'mutations/structure/village/{b}/{name}.nbt'; os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'wb').write(nbt.write({'size':[W,H,D],'entities':ents,'blocks':blocks,'palette':pal,'DataVersion':5023}))
    print(b,name,(W,H,D),len(blocks),'UNREACHED' if bad else 'ok',bad); return W,H,D
KINDS=[('house_a',30,lambda b,s:house(b,s,0)),('house_b',30,lambda b,s:house(b,s,1)),('town_hall',5,hall),('windmill',5,mill),('clinic',5,clinic),('market_square',6,market),('watchtower',6,tower)]
def main():
    for b,st in S.items():
        o=json.loads(subprocess.run(['git','-C','/home/claude/mutations-mod','show',f'origin/mc-sources:data/minecraft/worldgen/template_pool/village/{b}/houses.json'],capture_output=True).stdout)
        for n,w,f in KINDS:
            out(b,n,f(b,st)); o['elements'].append({'element':{'element_type':'minecraft:single_pool_element','location':f'mutations:village/{b}/{n}','processors':{'processors':[]},'projection':'rigid'},'weight':w})
        out(b,'town_center',center(b,st))
        c=json.loads(subprocess.run(['git','-C','/home/claude/mutations-mod','show',f'origin/mc-sources:data/minecraft/worldgen/template_pool/village/{b}/town_centers.json'],capture_output=True).stdout)
        c['elements']=[e for e in c['elements'] if 'zombie' in e['element'].get('location','')]+[{'element':{'element_type':'minecraft:single_pool_element','location':f'mutations:village/{b}/town_center','processors':{'processors':[]},'projection':'rigid'},'weight':150}]
        print(b,'zombie weight',sum(e['weight'] for e in c['elements'])-150); json.dump(c,open(M+f'minecraft/worldgen/template_pool/village/{b}/town_centers.json','w'),indent=1) if os.makedirs(M+f'minecraft/worldgen/template_pool/village/{b}',exist_ok=True) is None else 0
        p=M+f'minecraft/worldgen/template_pool/village/{b}/houses.json'; os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w'),indent=1)
if __name__=='__main__': main()

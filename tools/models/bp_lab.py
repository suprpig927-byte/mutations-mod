from bp import *
from lab import Theme,b as B_
def theme():
    t=Theme('lime_concrete','gray_concrete','#7CFF4A',B_('verdant_froglight_side',glow=.8,light=15),B_('slime_block',tintc='#a0ff60'),B_('iron_block',shape=[(2,0,2,12,14,12)],tintc='#b8c040')); return t
def conv_lab(t):
    tok={id(t.a):'@accent',id(t.f):'@floor',id(t.l):'@light',id(t.core):'@fill',id(t.cl):'@clutter',id(t.fluid):'@glass',id(t.fluidf):'@glass'}
    def f(x,y,z,b):
        if id(b) in tok: return tok[id(b)]
        if b.shape is not L.FULL:
            s=b.side
            if s=='iron_bars': return 'iron_bars'
            if b is L.COB: return 'cobweb'
            if b is L.CHAIN: return 'iron_chain'
            if b is L.GRATE: return 'waxed_copper_grate'
            if s=='light_blue_stained_glass': return 'light_blue_stained_glass_pane'
            if s=='vine': return 'vine[south=true]'
            if s=='iron_block' and b.shape[0][0]==5: return 'iron_bars'
            return None
        if b.side=='white_concrete' and b.t: return '@glass' if b.alpha is not None and b.alpha!=125 else None if b.alpha==125 else '@glow'
        if b.side in('oak_log','oak_leaves'): return None
        return False
    return f
def build():
    t=theme(); f=conv_lab(t); bp=BP(); keys()
    # ---- surface compound (scene x -6..38, z -6..32)
    bp.add(L.surface(t),f=f); d=bp.d
    for (x,y,z),b in list(d.items()):
        if y<-1: del d[(x,y,z)]
    for x in range(-6,39):
        for z in range(-6,33):
            for y in range(1,23): d.setdefault((x,y,z),'air')
    bp.fill(12,1,3,15,3,3,'air')
    # furnish the ruin
    bp.fill(9,1,8,10,1,11,'quartz_block'); bp.set(9,2,9,P+'monitor[facing=west]'); bp.set(9,2,11,P+'amber_monitor[facing=west]')
    for z in(6,14,17): bp.set(5,1,z,'polished_blackstone_brick_stairs[facing=west]'); bp.set(5,1,z+1,'polished_blackstone_brick_stairs[facing=west]')
    bp.set(6,1,18,'barrel[facing=up]'); bp.set(7,1,18,'cobweb'); bp.set(20,1,5,'@clutter'); bp.set(19,1,18,'crafting_table'); bp.set(20,1,18,'crafting_table')
    for i in range(5):                                   # stairs to the upper floor
        for z in(17,18): bp.set(9+i,1+i,z,'stone_brick_stairs[facing=east]'); bp.fill(9+i,2+i,z,9+i,4+i,z,'air'); bp.fill(9+i,1,z,9+i,i,z,'stone_bricks') if i else None
    for x in range(14,17): bp.fill(x,5,16,x,5,18,'smooth_stone')
    for x in range(9,14): bp.set(x,5,16,'smooth_stone')
    bp.chest(20,6,18,'gene_lab','north'); bp.set(20,5,18,'smooth_stone'); bp.fill(15,5,17,20,5,18,'smooth_stone'); bp.set(18,6,18,'lectern[facing=north,has_book=true]'); bp.mark(18,6,18,'lectern|general'); bp.set(17,6,18,'bookshelf'); bp.set(16,6,18,'bookshelf'); bp.set(17,7,18,'bookshelf')
    bp.spawner(7,6,14); bp.set(7,5,14,'smooth_stone')
    # crates: the containers are hollow, one is open
    bp.fill(27,2,10,30,2,10,'air'); bp.fill(26,1,10,26,2,10,'air'); bp.fill(27,1,10,30,1,10,'air'); bp.chest(30,1,10,'gene_lab','west'); bp.set(29,1,10,'cobweb')
    # ---- basement 1
    X1,Y1,Z1=-1,-7,3; U=BP(); keys(); U.add(L.b1(t),f=f); u=U.d
    U.fill(16,1,1,19,5,9,'air'); U.fill(16,0,1,19,0,9,'smooth_stone')
    for x in range(33):
        for z in range(25):
            for y in range(1,6): u.setdefault((x,y,z),'air')
            U.set(x,6,z,('smooth_stone','polished_andesite','stone_bricks')[int(R(x,6,z)*2.99)])
            u.setdefault((x,-1,z),'stone_bricks')
    for i in range(3):                                   # dormitory
        for y in(1,3): U.set(1+2*i,y,2,'white_bed[facing=north,part=foot]'); U.set(1+2*i,y,1,'white_bed[facing=north,part=head]')
        U.set(1+2*i,2,1,'spruce_slab[type=top]'); U.set(1+2*i,2,2,'spruce_slab[type=top]')
    U.chest(1,1,8,'gene_lab','east'); U.spawner(4,1,6)
    for z in(4,7):                                       # canteen
        for x in(10,11,12): U.set(x,1,z,'spruce_fence'); U.set(x,2,z,'white_carpet'); U.set(x,1,z+1,'spruce_stairs[facing=south]')
    for x in range(9,15): U.set(x,1,1,('smoker[facing=south]','furnace[facing=south]','barrel[facing=up]')[x%3])
    U.set(12,5,5,'@light')
    for z in(2,5,8): U.set(23,4,z,'@glass'); U.set(22,4,z,'@glass'); U.set(24,4,z,'@glass'); U.set(23,5,z,'@glow')
    for z in range(2,9): U.set(27,2,z,P+('amber_' if z%3==0 else '')+'monitor[facing=east]'); U.set(27,3,z,P+('amber_' if z%4==0 else '')+'monitor[facing=east]')
    U.fill(27,1,2,27,1,8,'gray_concrete')
    for z in(4,7): U.set(29,1,z,'spruce_stairs[facing=east]')
    U.chest(31,1,8,'gene_lab','west')
    U.set(10,1,18,'lectern[facing=west,has_book=true]'); U.mark(10,1,18,'lectern|lab'); U.set(10,1,21,'lectern[facing=west,has_book=true]'); U.mark(10,1,21,'lectern|general'); U.chest(10,1,23,'gene_lab','west')
    for x in(14,18):
        for z in(18,19,20): U.set(x,1,z,'quartz_slab'); 
        U.set(x,5,19,P+'white_glow_panel')
    U.fill(12,1,23,21,1,23,'iron_block')
    for x in(15,17,19): U.chamber(x,2,23,'north',x==17)
    for x in(26,): 
        pass
    U.fill(28,1,16,31,5,23,'air')                        # east half of the generator room: the lift shaft comes down here
    for z in(17,21): U.fill(29,1,z,30,1,z+1,'iron_block'); U.fill(29,2,z,30,3,z+1,'@fill'); U.fill(29,4,z,30,4,z+1,'iron_block')
    U.fill(28,0,19,28,0,21,'iron_block')
    for y in range(1,6): U.set(28,y,20,'ladder[facing=west]'); U.set(29,y,20,'iron_block')
    # west door to the deep stair
    U.fill(0,1,11,0,3,13,'air')
    for (x,y,z),b in u.items(): bp.set(x+X1,y+Y1,z+Z1,b)
    for x,y,z,k in U.m: bp.m.append((x+X1,y+Y1,z+Z1,k))
    # main stair: surface floor down to basement 1
    for i in range(7):
        y=-6+i; z=Z1+9-i
        for x in(X1+16,X1+17):
            bp.set(x,y,z,'stone_brick_stairs[facing=north]'); bp.set(x,y-1,z,'stone_bricks') if y-1>Y1 else None
            for k in range(1,5):
                if y+k<=4: bp.set(x,y+k,z,'air')
    for z in range(6,13): bp.set(X1+18,1,z,'iron_bars'); bp.set(X1+15,1,z,'iron_bars')
    # lift shaft under the dome, with the maintenance ladder
    LX,LZ=X1+28,Z1+20
    for y in range(-1,1):
        for x in(-1,0,1):
            for z in(-1,0,1): bp.set(LX+x,y,LZ+z,'iron_block')
        bp.set(LX,y,LZ,'ladder[facing=west]')
    bp.set(LX,Y1+6,LZ,'ladder[facing=west]'); bp.fill(26,1,22,28,6,24,'air')
    for x,z in((26,22),(28,22),(26,24),(28,24)): bp.fill(x,1,z,x,6,z,'iron_bars')
    bp.fill(26,6,22,28,6,24,'iron_block'); bp.set(27,5,23,'@glow'); bp.fill(24,1,17,26,2,17,'air'); bp.fill(26,1,15,28,2,18,'air')
    bp.set(29,1,25,P+'monitor[facing=north]'); bp.set(25,1,26,'@clutter')
    # ---- the deep stair and basement 2
    X2,Y2,Z2=-13,-18,28; W_=L.wall(t); wf=lambda x,y,z:('polished_andesite','stone_bricks','cracked_stone_bricks')[int(R(x,y,z)*2.99)]
    bp.fill(X1-5,Y1,Z1+10,X1-1,Y1+5,Z1+14,wf); bp.fill(X1-4,Y1+1,Z1+11,X1-1,Y1+4,Z1+13,'air'); bp.fill(X1-4,Y1,Z1+11,X1,Y1,Z1+13,'smooth_stone'); bp.set(X1-3,Y1+5,Z1+12,'@glow')
    V=BP(); keys(); V.add(L.b2(t),f=f); u=V.d
    for x in range(35):
        for z in range(27):
            for y in range(1,10): u.setdefault((x,y,z),'air')
            V.set(x,10,z,wf(x,10,z)); u.setdefault((x,-1,z),'stone_bricks')
    for i,z in enumerate((5,11,17,23)):                  # giant tanks: something inside
        for x,br in((5,i==2),(15,i==1)):
            if br: continue
            V.fill(x,2,z,x,5,z,'air'); V.set(x,3,z,P+'tank_specimen[facing=%s]'%('east' if x==5 else 'west')); V.set(x,5,z,'@glow')
    for z in range(2,26,2): V.chamber(1,1,z,'east',R(1,1,z)<.3)
    for z in(17,25): V.chamber(33,1,z,'west')
    for z in(4,10,16,22): V.set(10,9,z,'@light'); V.set(10,8,z,'air'); V.set(10,7,z,'air')
    for z in range(1,26): V.set(9,7,z,'iron_bars' if z not in(2,) else 'air'); V.set(11,7,z,'iron_bars')
    for y in range(1,7): V.set(8,y,2,'ladder[facing=north]'); V.set(8,y,3,'iron_block')
    V.set(8,7,2,'air')
    V.chest(10,7,25,'gene_lab','north'); V.spawner(12,1,8); V.spawner(8,1,20)
    # reactor
    for (x,y,z),b in list(u.items()):
        if x>20 and z<15 and b=='@glass' and 2<=y<=8 and R(x,y,z,6)<.04: V.set(x,y,z,'air')
        if x>20 and z<15 and b=='@light' and y==5: V.set(x,y,z,'@glow')
    for z in(17,25): pass
    V.set(24,1,13,P+'monitor[facing=north]') ; V.set(25,1,13,P+'amber_monitor[facing=north]'); V.chest(33,1,13,'gene_lab','west'); V.spawner(32,1,2)
    # vault: iron doors, the Catalyst on its pedestal
    V.fill(20,1,19,20,4,22,'iron_block'); V.door(20,1,20,'west','iron'); V.door(20,1,21,'west','iron','right')
    V.set(19,2,22,'stone_button[face=wall,facing=west]'); V.set(21,2,22,'stone_button[face=wall,facing=east]'); V.set(18,1,20,'air')
    V.chest(33,1,20,'gene_lab','west'); V.set(33,1,21,'barrel[facing=up]')
    V.set(27,3,21,'chest[facing=west]'); V.mark(27,3,21,'vault'); V.set(27,4,21,'air'); V.set(27,2,21,'@glow')
    V.set(27,1,19,'@accent'); V.set(27,9,21,'@light')
    for x,z in((24,19),(30,19),(24,23),(30,23)): V.set(x,7,z,'@glow')
    V.fill(9,1,0,11,3,0,'air')                           # the way in
    for (x,y,z),b in u.items(): bp.set(x+X2,y+Y2,z+Z2,b)
    for x,y,z,k in V.m: bp.m.append((x+X2,y+Y2,z+Z2,k))
    for i in range(12):                                  # flight along +z, down 11
        z=Z1+15+i-1; y=Y1-i
        if z>=Z2: break
        bp.fill(X1-5,y-1,z,X1-1,y+5,z,wf); bp.fill(X1-4,y+1,z,X1-2,y+4,z,'air')
        for x in range(X1-4,X1-1): bp.set(x,y,z,'stone_brick_stairs[facing=north]' if y>Y2 else 'smooth_stone')
        if i%4==2: bp.set(X1-3,y+5,z,'@glow')
    return bp,(X1,Y1,Z1),(X2,Y2,Z2)
if __name__=='__main__':
    bp,a,b_=build(); d=bp.d; iron=[p for p,b in d.items() if nm(b)=='iron_door']
    seen=checkmarks(bp,(14,1,-5),[('b1',(a[0]+5,a[1]+1,a[2]+12)),('b2',(b_[0]+10,b_[1]+1,b_[2]+5)),('dome',(26,1,20)),('lift',(a[0]+27,a[1]+1,a[2]+20)),('reactor',(b_[0]+21,b_[1]+1,b_[2]+7)),('catwalk',(b_[0]+10,b_[1]+7,b_[2]+12)),('ladder',(27,1,23))]+[('room%d'%x,(a[0]+x,a[1]+1,a[2]+z)) for x,z in((4,8),(13,8),(23,6),(29,8),(5,16),(16,16),(25,15))])
    # the grid origin is the middle of the compound
    bp.write('gene_lab',(16,0,13))

from bp import *
DBR=lambda x,y,z:('deepslate_bricks','deepslate_bricks','cracked_deepslate_bricks','deepslate_tiles','polished_deepslate','deepslate_bricks')[int(R(x,y,z)*5.99)]
def build():
    v=scene('prison1',ret='v'); bp=BP(); keys()
    def f(x,y,z,b):
        kk=KEY.get(id(b),('',''))
        if b.side in('spruce_leaves','oak_log','spruce_log'): return None      # nature grows its own trees
        if kk[1] in('ban','bane'): return None
        if b.side=='dirt' and max(abs(x)-22,abs(z)-20)>4: return '@soil'
        return False
    bp.add(v,f=f); d=bp.d
    for x in range(-30,31):
        for z in range(-27,29):
            for y in range(1,41):
                if (x,0,z) in d: d.setdefault((x,y,z),'air')
    for x in(-8,8):
        for y in(13,10): bp.set(x,y,-7,'black_wall_banner[facing=north]'); bp.set(x,y-1,-7,'air')
    # gate passage and portcullis (raised)
    bp.fill(-4,1,-23,4,9,-18,'air'); 
    for x in range(-4,5): bp.fill(x,6+(abs(x)%2),-21,x,9,-21,'iron_bars')
    bp.fill(-4,0,-20,4,0,-17,'polished_blackstone')
    # ---- the keep: ground hall, barracks upstairs, control room in the upper tower
    bp.fill(-1,1,-7,1,4,-6,'air'); bp.fill(-2,0,-7,2,0,-6,'polished_blackstone')
    bp.fill(-10,0,-5,10,0,12,lambda x,y,z:'polished_deepslate' if (x+z)%2 else 'deepslate_tiles')
    bp.fill(-10,7,-5,10,7,12,lambda x,y,z:'deepslate_tiles' if (x+z)%2 else 'polished_deepslate')
    bp.fill(-10,8,-5,10,14,12,'air'); bp.fill(-10,1,-5,10,6,12,'air')
    for x in(-6,6):
        for z in(-2,3): bp.fill(x,1,z,x,6,z,'polished_blackstone'); bp.set(x,4,z,P+'teal_glow_panel'); bp.fill(x,8,z,x,14,z,'polished_blackstone'); bp.set(x,11,z,P+'teal_glow_panel')
    bp.fill(-10,1,-2,-7,6,-2,DBR); bp.fill(-9,1,-2,-8,3,-2,'air'); bp.fill(7,1,-2,10,6,-2,DBR); bp.fill(8,1,-2,9,3,-2,'air')   # side rooms
    for z in range(0,9,2): bp.bed(-10,1,z,'west','gray') if False else None
    for z in(0,2,4,6): bp.set(-9,1,z,'gray_bed[facing=west,part=foot]'); bp.set(-10,1,z,'gray_bed[facing=west,part=head]')
    bp.fill(-3,1,-1,3,1,-1,'polished_blackstone_brick_stairs[facing=south]'); bp.set(-3,2,-1,P+'monitor[facing=north]'); bp.set(3,2,-1,P+'monitor[facing=north]')
    for z in range(0,8,2): bp.set(10,1,z,'barrel[facing=up]'); bp.set(10,2,z,'barrel[facing=west]')
    bp.chest(10,1,9,'prison_cell','west'); bp.set(10,1,11,'anvil[facing=west]'); bp.set(8,1,12,'smithing_table')
    bp.set(-10,1,-4,'crafting_table'); bp.chest(-10,1,10,'prison_cell','east')
    bp.spawner(6,1,7)
    # stairs up along the east wall, then ladders to the control room
    for i in range(7):
        for z in(11,12):
            bp.set(-1+i,1+i,z,'deepslate_brick_stairs[facing=east]'); bp.fill(-1+i,2+i,z,-1+i,min(14,5+i),z,'air')
            if i: bp.fill(-1+i,1,z,-1+i,i,z,'deepslate_bricks')
    bp.fill(-9,8,0,-9,8,8,lambda x,y,z:'polished_blackstone' if z%3 else 'barrel[facing=up]'); 
    for z in range(-4,9,3): bp.set(9,8,z,'polished_blackstone_brick_stairs[facing=east]')
    bp.spawner(-5,8,8); bp.chest(-10,8,12,'prison_cell','east')
    bp.fill(0,8,-4,0,15,-4,'air')
    bp.fill(-5,15,0,5,15,8,'deepslate_tiles'); bp.fill(-5,16,0,5,24,8,'air')
    for y in range(8,16): bp.set(-4,y,2,'ladder[facing=east]'); bp.set(-5,y,2,DBR(-5,y,2))
    for x in(-4,-2,0,2,4): bp.set(x,16,8,P+'monitor[facing=north]'); bp.set(x,17,8,P+('amber_' if x%4 else '')+'monitor[facing=north]')
    bp.fill(-1,16,5,1,16,5,'polished_blackstone_brick_stairs[facing=south]'); bp.chest(5,16,8,'prison_office','west'); bp.set(5,16,6,'lectern[facing=west,has_book=true]'); bp.mark(5,16,6,'lectern|general')
    for x in(-4,4): bp.set(x,24,4,P+'white_glow_panel')
    for x,z in((-8,-4),(0,1),(8,-4),(-8,5),(8,5),(0,9)):
        for y in(6,14): bp.set(x,y+1 if y==14 else 7,z,P+'white_glow_panel')
    # corner towers: a door into the yard and a ladder to the searchlight
    for cx in(-22,22):
        for cz in(-20,20):
            sx=-1 if cx>0 else 1; bp.fill(cx-2,1,cz-2,cx+2,14,cz+2,'air')
            for k in(3,4): bp.fill(cx+sx*k,1,cz+(1 if cz<0 else -1)*1,cx+sx*k,2,cz+(1 if cz<0 else -1)*1,'air') 
            sz=1 if cz<0 else -1
            for k in range(2,6):
                bp.fill(cx+sx*2,1,cz+sz*k,cx+sx*2,2,cz+sz*k,'air'); 
            bp.set(cx+sx*2,0,cz+sz*3,'polished_deepslate')
            for y in range(1,17): bp.set(cx,y,cz-3*sz+0,DBR(cx,y,cz)); bp.set(cx,y,cz-2*sz,f'ladder[facing={"south" if sz>0 else "north"}]')
            bp.set(cx,16,cz-2*sz,'air'); bp.fill(cx-1,16,cz-1,cx+1,18,cz+1,'air'); bp.set(cx,16,cz,'polished_deepslate_wall'); bp.set(cx,17,cz,P+'white_glow_panel'); bp.set(cx,18,cz,P+'white_glow_panel')
            bp.set(cx-1,1,cz+sz,'barrel[facing=up]')
    # exercise cage gate, roof
    bp.fill(-16,1,-9,-15,2,-9,'air')
    # ---- the way down: a stair in the back of the keep to the panopticon
    F=-28; PZ=-16+0; ZS=6; XS=0
    # prison2 scene, whole
    q=scene('prison2',("near=(x*.62-z*.78)>4\n            if r>R0","near=False\n            if r>R0"),("near=(x*.62-z*.78)>4\n        for f in range(1 if near else 3)","near=False\n        for f in range(3)"),("near=(x*.62-z*.78)>2","near=False"),(",cut=True); \n",",cut=False); \n"),ret='v')
    U=BP(); keys(); cx,cz=-30,-6
    def g(x,y,z,b):
        kk=KEY.get(id(b),('',''))
        if kk[1]=='lnk': return 'iron_chain[axis=y]'
        if kk[1]=='bed': return None
        if (x,z)==(cx,cz) and y in(2,3,4): return None
        if b.side=='white_concrete' and b.t=='#ffd9a0': return None
        return False
    U.add(q,f=g); u=U.d; R0=19
    for x in range(-22,23):
        for z in range(-22,23):
            r=math.hypot(x,z)
            if r>R0+1.6: continue
            u.setdefault((x,-1,z),'deepslate_bricks')
            if r<=R0+.5:
                for y in range(1,21): u.setdefault((x,y,z),'air')
            for y in(21,22): U.set(x,y,z,DBR(x,y,z))
            for y in(18,19,20): 
                if r>R0+.5: U.set(x,y,z,DBR(x,y,z))
            if r>14.1:                                      # solid roof over the top ring of cells
                for y in(15,16): U.set(x,y,z,'deepslate_tiles' if y==15 else DBR(x,y,z))
            for y in(5,10):                                  # wider walkways with a rail
                if 10.6<r<=13.2: U.set(x,y,z,'waxed_copper_grate'); 
                if r>10.6 and min(math.hypot(x+a,z+c) for a in(-1,0,1) for c in(-1,0,1))<=10.6 and u.get((x,y+1,z))=='air': U.set(x,y+1,z,'iron_bars')
    for i in range(16):                                     # lamps between the cells, on every ring
        t=i*math.pi/8; x,z=round(math.cos(t)*13.6),round(math.sin(t)*13.6)
        for y in(4,9,14):
            if (x,y,z) in u and not soft(u[(x,y,z)]): U.set(x,y,z,P+'white_glow_panel')
    for i in range(8): t=i*math.pi/4+.39; U.set(round(math.cos(t)*9),21,round(math.sin(t)*9),P+'white_glow_panel')
    for i in range(16):                                     # cells: furniture, some broken open
        t=(i+.5)*math.pi/8; c_,s_=math.cos(t),math.sin(t); x,z=round(c_*17),round(s_*17)
        for f_ in range(3):
            y=1+f_*5; k=(i*3+f_*5)%8
            fx,fz=round(c_*13.6),round(s_*13.6)
            if k in(0,2,3,5,6):
                for a in range(-1,2):
                    for c in range(-1,2):
                        if u.get((fx+a,y,fz+c),'')=='iron_bars' and (a==0 or c==0) : U.set(fx+a,y,fz+c,'air'); U.set(fx+a,y+1,fz+c,'air')
            face='north' if abs(s_)>abs(c_) and s_>0 else 'south' if abs(s_)>abs(c_) else 'west' if c_>0 else 'east'
            U.set(x,y,z,'air')
            if k==0: U.chest(x,y,z,'prison_cell',face)
            elif k==3 and i%2==0 and f_<2: U.spawner(x,y,z)
            elif k in(1,4): U.set(x,y,z,'bone_block')
            elif k==6: U.set(x,y,z,'soul_lantern')
            elif k==7: U.set(x,y,z,'cobweb')
    for i,t in enumerate((math.pi/8*1,math.pi/8*7,math.pi/8*9,math.pi/8*15)):   # ladders between the rings
        x,z=round(math.cos(t)*12.4),round(math.sin(t)*12.4)
        face='west' if math.cos(t)>0 else 'east'; bx=x+(1 if math.cos(t)>0 else -1)
        for y in range(1,11): U.set(x,y,z,f'ladder[facing={face}]'); U.set(bx,y,z,DBR(bx,y,z))
        for y in(6,11,12): 
            if y!=6: U.set(x,y,z,'air')
    # guard tower: door, ladder, control room
    U.fill(-1,1,-1,1,14,1,'air')
    for y in range(1,15): U.set(0,y,1,'ladder[facing=north]'); U.set(0,y,2,'polished_blackstone_bricks')
    U.fill(0,1,-4,0,2,-1,'air'); U.set(0,15,1,'air'); U.set(0,14,-1,'deepslate_tiles'); U.fill(-1,14,-1,1,14,0,'deepslate_tiles')
    U.fill(-4,15,-4,4,17,4,lambda x,y,z:'air' if math.hypot(x,z)<=4.2 else u.get((x,y,z)))
    U.fill(-4,18,-4,4,18,4,lambda x,y,z:'polished_blackstone_bricks' if math.hypot(x,z)<=4.2 else u.get((x,y,z)))
    U.set(0,18,0,P+'white_glow_panel'); U.set(0,20,0,P+'inhibitor_field')
    U.chest(2,15,2,'prison_office','west'); U.set(-2,15,2,'lectern[facing=east,has_book=true]'); U.mark(-2,15,2,'lectern|general')
    for a in(-1,0,1): U.set(a,15,-3,P+'monitor[facing=south]')
    # the office: solid ceiling, lit walls, furniture, the boss
    ox=27; U.fill(ox,10,-9,ox+18,11,9,'polished_blackstone_bricks'); U.fill(ox,0,-9,ox+18,0,-9,'polished_blackstone_bricks')
    for x in range(ox+1,ox+18):
        for z in range(-8,9):
            for y in range(1,10): u.setdefault((x,y,z),'air')
    for (x,y,z),b in list(u.items()):
        if x>ox+1 and nm(b) in('teal_glow_panel','amber_glow_panel') and z==8: U.set(x,y,z,P+('amber_monitor' if 'amber' in b else 'monitor')+'[facing=north]') if y in(3,4) else U.set(x,y,z,'air' if y<7 else 'polished_blackstone')
    for x in range(ox+3,ox+17,4):
        for z in(-5,0,5): U.set(x,10,z,P+'white_glow_panel')
    U.fill(ox+13,1,-3,ox+13,1,3,'dark_oak_planks'); U.set(ox+13,2,2,P+'monitor[facing=east]'); U.set(ox+15,1,0,'polished_blackstone_brick_stairs[facing=east]'); U.fill(ox+15,1,-1,ox+15,3,-1,'air'); U.fill(ox+15,1,1,ox+15,3,1,'air'); U.fill(ox+15,2,0,ox+15,3,0,'air')
    for z in(-5,5): U.fill(ox+17,1,z-1,ox+17,3,z+1,'bookshelf')
    U.chest(ox+17,1,-2,'prison_office','west'); U.chest(ox+17,1,2,'prison_office','west'); U.set(ox+17,1,0,'lectern[facing=west,has_book=true]'); U.mark(ox+17,1,0,'lectern|general')
    U.mark(ox+8,1,0,'boss|warden')
    U.fill(20,0,-2,ox,6,2,lambda x,y,z:'polished_deepslate' if y==0 else 'air' if abs(z)<2 and y<=4 else DBR(x,y,z)); U.set(23,5,0,P+'white_glow_panel')
    U.fill(13,1,-1,20,4,1,'air'); U.fill(14,0,-1,20,0,1,'red_wool')
    for y in range(1,5):
        for z in(-2,2): U.fill(14,y,z,20,y,z,DBR) 
    U.fill(14,5,-2,20,5,2,'deepslate_tiles')
    # the deep cell
    for x in range(-13,14):
        for z in range(-13,14):
            r=math.hypot(x,z)
            if r>12.4 or cx+x>-20: continue
            U.set(cx+x,-1,cz+z,'obsidian')
            for y in range(1,13): u.setdefault((cx+x,y,cz+z),'air')
            for y in(13,14): U.set(cx+x,y,cz+z,'crying_obsidian' if r<4 and y==13 else DBR(x,y,z))
    for i in range(8):
        t=i*math.pi/4; U.set(cx+round(math.cos(t)*7),13,cz+round(math.sin(t)*7),P+'red_glow_panel')
    U.fill(-21,0,-8,-12,0,-4,'polished_deepslate'); U.fill(-21,1,-8,-12,5,-4,lambda x,y,z:'air' if -7<=z<=-5 and y<=3 else 'iron_block'); 
    U.fill(-20,1,-7,-19,3,-5,P+'containment_gate'); U.fill(-13,1,-7,-12,3,-5,'air')
    U.fill(-22,1,-7,-21,3,-5,'air')
    U.set(-14,4,-6,P+'green_glow_panel'); U.set(-17,4,-6,P+'red_glow_panel')
    for x in range(-13,-10):
        for z in(-8,-4):
            if (x,1,z) in u and math.hypot(x,z)<13.2: U.fill(x,1,z,x,5,z,'air')
    U.chest(cx-10,1,cz-1,'prison_vault','east'); U.chest(cx-10,1,cz+1,'prison_vault','east'); U.mark(cx,2,cz,'boss|zero'); U.set(cx,2,cz,'air')
    # join: panopticon centre sits south... entrance corridor on its +z side
    oz=ZS-(R0+1.6)-6; oz=int(oz); oy=F
    for (x,y,z),b in u.items(): bp.set(x,y+oy,z+oz,b)
    for x,y,z,k in U.m: bp.m.append((x,y+oy,z+oz,k))
    ent=bp.spiral(XS,ZS,0,F+1,DBR,'deepslate_brick','polished_deepslate',2)
    bp.fill(XS-2,1,ZS-2,XS+2,3,ZS+2,lambda x,y,z:'air')
    for x in(-2,2):
        for z in(-2,2): bp.fill(XS+x,1,ZS+z,XS+x,1,ZS+z,'polished_deepslate_wall'); bp.set(XS+x,2,ZS+z,'soul_lantern')
    z1=ZS-2; z0=oz+13
    bp.fill(-2,F,z0+1,2,F+6,z1,lambda x,y,z:'polished_deepslate' if y==F else 'air' if abs(x)<2 and y<=F+4 else DBR(x,y,z))
    bp.fill(-1,F+1,z0-1,1,F+4,z0+1,'air')
    for z in range(z0+3,z1,5): bp.set(0,F+5,z,P+'white_glow_panel')
    return bp,ent,oz,F
if __name__=='__main__':
    bp,ent,oz,F=build(); d=bp.d
    start=(0,1,-25); gate=[p for p,b in d.items() if nm(b)=='containment_gate']; 
    for p in gate: d[p]='air'
    seen=checkmarks(bp,start,[('yard',(10,1,0+15)),('officedoor',(30,F+1,oz)),('hall2',(0,8,2)),('control',(0,16,3)),('tower',(-22,16,-19)),('ring3',(0,F+11,oz-12)),('ring2',(0,F+6,oz-12)),('guard',(1,F+15,oz))])
    for p in gate: d[p]=P+'containment_gate'
    bp.write('prison',(0,0,0))

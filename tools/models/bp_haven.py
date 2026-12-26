from bp import *
def build():
    q=scene('haven'); v,terr,n,H,RX,RZ=[q[k] for k in('v','terr','n','H','RX','RZ')]
    keys(); bp=BP(); caps=0
    def f(x,y,z,b):
        nonlocal caps
        kk=KEY.get(id(b),('',''))
        if kk[1]=='ms': caps+=1; return P+('glowcap_pink','glowcap_teal','glowcap_gold')[caps%3]
        if b is W.LAVA: return 'lava_cauldron'
        if b.side=='white_concrete' and b.t=='#7fc4ff': return None
        return False
    bp.add(v,f=f); d=bp.d
    ST=lambda x,y,z:('stone','stone','stone','andesite','mossy_cobblestone','tuff')[int(R(x,y,z,8)*5.99)]
    top=lambda x,z:int(20+14*math.sqrt(max(0,1-n(x,z)))+R(x//3,7,z//3)*2)
    ceil=[]
    for x in range(-RX-6,RX+7):
        for z in range(-RZ-6,RZ+7):
            k=n(x,z)
            if k<=1.0:
                t=top(x,z)
                for y in range(terr(x,z)+1,t+1): d.setdefault((x,y,z),'air')
                for y in range(t+1,t+4): bp.set(x,y,z,ST(x,y,z))
                ceil.append((x,t,z))
                for y in range(-3,0): d.setdefault((x,y,z),ST(x,y,z))
            elif k<=1.27:
                for y in range(-3,24): 
                    if (x,y,z) not in d: bp.set(x,y,z,P+'heart_crystal' if y>5 and k<1.08 and R(x//2,y//2,z//2,5)<.055 else ST(x,y,z))
    for x,t,z in ceil:           # crystals, stalactites and glowing vines overhead
        r=R(x,5,z,3)
        if r<.04:
            for a,c in((0,0),(1,0),(0,1)):
                if (x+a,t+1,z+c) in d: bp.set(x+a,t+1,z+c,P+'heart_crystal')
        elif r<.055:
            for i in range(2+int(R(x,1,z)*4)):
                if d.get((x,t-i,z))=='air': bp.set(x,t-i,z,ST(x,t-i,z))
        elif r<.075:
            for i in range(2+int(R(x,2,z)*5)):
                if d.get((x,t-i,z))=='air': bp.set(x,t-i,z,P+'heart_vine')
    # heart vines under the canopy must hang from something
    # waterfall: a pool on the ledge, one straight sheet of water, fed at the top
    for z in range(8,14):
        for x in range(-32,-26):
            h=terr(x,z)
            if n(x,z)<=1: bp.set(x,h,z,'water' if -31<=x<=-28 and 9<=z<=12 else ('mossy_cobblestone' if x>-32 else d[(x,h,z)])); bp.set(x,h-1,z,'clay')
    for z in range(9,13):
        x0=min(x for x in range(-36,-20) if n(x,z)<=1.0); h=terr(x0,z)
        for x in range(x0,-27):
            hh=terr(x,z); m=max(terr(a,z) for a in range(x0,-27))
            for y in range(hh,m+1): bp.set(x,y,z,'water' if y==m else 'clay')
            for y in range(m+1,m+5): bp.set(x,y,z,'air')
        for y in range(m+1,20): bp.set(x0,y,z,'water[level=8]')
        bp.set(x0,20,z,'water'); bp.set(x0,21,z,'stone'); bp.set(x0+1,20,z,'mossy_stone_brick_slab'); 
        for y in range(m+1,22): bp.set(x0-1,y,z,ST(x0-1,y,z))
    for z in(8,13):
        for x in range(-34,-26):
            if (x,m,z) in d and n(x,z)<=1.02 and soft(d[(x,m,z)]): bp.fill(x,terr(x,z),z,x,m,z,'mossy_cobblestone')
    for x in(-27,):
        for z in range(8,14):
            if soft(d.get((x,m,z),'air')): bp.fill(x,terr(x,z),z,x,m,z,'mossy_cobblestone')
    # ---- houses: doors, floors, furniture, steps
    HS=[]
    for (x,y,z,w,dd,h,a,b_) in H: HS.append((x,max(y,terr(x+w//2,z)),z,w,dd,h))
    for (x,y,z,w,dd,h) in HS:
        dx=x+w//2; X,Z=x+w-1,z+dd-1; i_=HS.index((x,y,z,w,dd,h))
        if i_ in(7,8,11):
            bp.fill(dx,y+1,z,dx,y+2,z,'stripped_spruce_log'); bp.set(dx,y+3,z-1,'air')
            if i_ in(7,8): bp.door(X,y+1,z+1,'west'); bp.fill(X+1,y,z,X+2,y,Z,'spruce_planks'); bp.fill(X+1,y+1,z,X+2,y+3,Z,'air')
            else: bp.door(dx,y+1,Z,'north'); bp.fill(dx,y+1,Z+1,dx,y+3,Z+2,'air')
        else:
            bp.door(dx,y+1,z,'south')
            for yy in range(y+4,y+h+1): bp.set(dx,yy,z-1,'iron_chain')
            bp.set(dx,y+3,z-1,'lantern[hanging=true]')
        bp.fill(x+1,y,z+1,X-1,y,Z-1,'spruce_planks'); bp.fill(x+1,y+h+1,z+1,X-1,y+h+1,Z-1,'spruce_planks')
        cx,cz=x+w//2,z+dd//2; bp.set(cx,y+h,cz,'lantern[hanging=true]')
        if h>=8:
            bp.fill(x+1,y+4,z+1,X-1,y+4,Z-1,'spruce_planks'); bp.set(cx,y+3,cz,'lantern[hanging=true]')
            for yy in range(y+1,y+5): bp.set(x+1,yy,Z-1,'ladder[facing=north]')
    def steps(x,y,z,dirs=(0,-1),mat='spruce',w=1,cap=14):
        """a flight of steps from the deck at (x,y,z) down to whatever ground it meets"""
        dx,dz=dirs; face={(0,-1):'south',(0,1):'north',(1,0):'west',(-1,0):'east'}[dirs]; side=(dz!=0,dx!=0)
        for i in range(cap):
            a,c,yy=x+dx*i,z+dz*i,y-i
            if n(a,c)>.99: return False
            g=terr(a,c)
            if yy<=g: return True
            for (X0,Y0,Z0,W0,D0,H0) in HS:
                if X0<=a<X0+W0 and Z0<=c<Z0+D0: print('STEPS CUT HOUSE',(x,y,z),(X0,Z0))
            for s_ in range(w):
                A,C=a+side[0]*s_,c+side[1]*s_
                bp.set(A,yy,C,f'{mat}_stairs[facing={face}]')
                for k in range(1,4): bp.set(A,yy+k,C,'air')
                if yy-1>terr(A,C): bp.set(A,yy-1,C,'spruce_planks' if mat=='spruce' else 'stone_bricks')
                for q_ in range(terr(A,C)+1,yy-1): bp.set(A,q_,C,'spruce_fence') if i%2==0 else None
        return False
    for (x,y,z,w,dd,h) in HS:
        dx=x+w//2
        if y>0 and (x,z) not in((-18,20),(5,23)): steps(dx,y,z-2)
    x,y,z,w,dd,h=HS[7]; print('step7',steps(x+w+1,y,z,(0,-1)))
    x,y,z,w,dd,h=HS[8]; print('step8',steps(x+w+1,y,z,(0,-1)))
    # stone stairs between the terraces
    for (x,z) in((-14,10),(0,13),(20,12),(-24,12),(-6,20),(14,20),(-30,2)):
        for zz in range(z,z+12):       # find the next step up along +z and cut stairs into it
            t0,t1=terr(x,zz),terr(x,zz+1)
            if t1>t0 and n(x,zz+1)<.97:
                for i in range(t1-t0):
                    for s_ in(0,1):
                        X_,Z_,Y_=x+s_,zz-(t1-t0-1)+i,t0+1+i
                        if terr(X_,Z_)<=t0 or True:
                            bp.set(X_,Y_,Z_,'stone_brick_stairs[facing=south]'); 
                            for k in range(1,4): bp.set(X_,Y_+k,Z_,'air')
                            for q_ in range(terr(X_,Z_)+1,Y_): bp.set(X_,q_,Z_,'stone_bricks')
                break
    # bridge rails
    ip=lambda i:(HS[i][0],HS[i][1]+1,HS[i][2],HS[i][3],HS[i][4],HS[i][5])
    def back(i): x,y,z,w,dd,h=ip(i); return x,y,z,x+w-1,z+dd-1
    def res(i,role,off=0): x,y,z,X,Z=back(i); bp.npc((x+X)//2+off,y,(z+Z)//2,'npc|'+role)
    x,y,z,X,Z=back(0)                                   # quartermaster's store
    for a in range(x+1,X,2): bp.set(a,y,Z-1,'barrel[facing=up]'); bp.set(a,y+1,Z-1,'barrel[facing=north]')
    bp.chest(x+2,y,Z-1,'haven','north'); bp.set(X-1,y,z+1,'crafting_table'); bp.chest(X-1,y,z+3,'haven','west'); res(0,'QUARTERMASTER')
    x,y,z,X,Z=back(1)                                   # the archive, two floors of books
    for a in range(x+2,X): bp.fill(a,y,Z-1,a,y+1,Z-1,'bookshelf'); bp.fill(a,y+4,Z-1,a,y+5,Z-1,'bookshelf')
    for c in range(z+1,Z-1): bp.fill(X-1,y,c,X-1,y+1,c,'bookshelf')
    bp.set(x+1,y,z+1,'lectern[facing=east,has_book=true]'); bp.mark(x+1,y,z+1,'lectern|general'); bp.set(x+1,y+4,z+1,'lectern[facing=east,has_book=true]'); bp.mark(x+1,y+4,z+1,'lectern|general'); bp.chest(X-1,y+4,z+2,'haven','west'); res(1,'ARCHIVIST',-1)
    x,y,z,X,Z=back(2)                                   # healer's house
    bp.bed(x+1,y,z+3,'south','white'); bp.bed(x+3,y,z+3,'south','white'); bp.set(X-1,y,Z-1,'brewing_stand'); bp.set(X-1,y,Z-2,'water_cauldron[level=3]'); bp.set(X-1,y,z+1,'potted_azure_bluet'); bp.set(x+1,y,z+1,'flowering_azalea'); res(2,'HEALER',1)
    x,y,z,X,Z=back(3)                                   # the Elder's hall
    bp.fill(x+2,y,z+1,X-2,y,Z-1,'purple_carpet'); bp.set((x+X)//2,y,Z-1,'dark_oak_stairs[facing=south]'); bp.set(X-1,y,Z-1,P+'heart_crystal'); bp.set(X-1,y+1,Z-1,'soul_lantern'); bp.set(X-1,y,z+1,'bookshelf'); bp.set(X-1,y,z+2,'lectern[facing=west,has_book=true]'); bp.mark(X-1,y,z+2,'lectern|elder')
    bp.bed(X-1,y+4,z+2,'south','purple'); bp.chest(X-2,y+4,Z-1,'haven','north'); res(3,'ELDER')
    x,y,z,X,Z=back(4)
    bp.set(x+1,y,Z-1,'cartography_table'); bp.set(x+2,y,Z-1,'cartography_table'); bp.set(X-1,y,Z-1,'lodestone'); bp.fill(X-1,y,z+1,X-1,y+1,z+2,'bookshelf'); bp.chest(x+3,y,Z-1,'haven','north'); res(4,'CARTOGRAPHER')
    x,y,z,X,Z=back(5)
    for a in(x+1,x+3,X-1): bp.chamber(a,y,Z-1,'north')
    bp.set(x+1,y,z+2,P+'gene_splicer'); res(5,'KEEPER')
    x,y,z,X,Z=back(6)
    bp.set(x+1,y,Z-1,'hay_block'); bp.set(x+1,y+1,Z-1,'hay_block'); bp.set(x+2,y,Z-1,'hay_block'); bp.set(X-1,y,Z-1,'barrel[facing=up]'); bp.bed(X-1,y,z+1,'south','brown'); res(6,'BEAST_HANDLER')
    for i in(7,8):
        x,y,z,X,Z=back(i); bp.bed(x+1,y,Z-2,'south',('pink','lime')[i-7]); (bp.bed(X-1,y,Z-2,'south','light_blue') if i==7 else None); bp.set(x+1,y,z+1,'crafting_table'); bp.set((x+X)//2,y,Z-1,'furnace[facing=north]')
        if i==8: bp.chest((x+X)//2+1,y,Z-1,'haven','north')
    bp.npc((back(7)[0]+back(7)[3])//2,back(7)[1],back(7)[2]+2,'npc|MUTANT_KIDS')
    x,y,z,X,Z=back(9)                                   # the guest house
    for c in(z+1,z+4): bp.bed(X-2,y,c,'east','cyan')
    bp.set(x+1,y,Z-1,'jukebox'); bp.set(x+1,y,z+1,'crafting_table'); bp.chest(x+1,y,z+3,'haven','east'); bp.set(X-1,y,z+3,'lantern')
    x,y,z,X,Z=back(10)
    bp.set(x+1,y,Z-1,'smithing_table'); bp.set(x+2,y,Z-1,'blast_furnace[facing=north]'); bp.set(X-1,y,Z-1,'grindstone[face=floor,facing=north]'); bp.chest(X-1,y,z+1,'haven','west'); res(10,'GENE_SMITH')
    x,y,z,X,Z=back(11)
    bp.set(x+1,y,z+1,'smoker[facing=south]'); bp.set(x+2,y,z+1,'smoker[facing=south]'); bp.set(X-1,y,z+1,'barrel[facing=up]'); bp.set(X-2,y,z+1,'water_cauldron[level=3]'); bp.set(X-1,y,Z-1,'cake'); bp.chest(x+1,y,Z-1,'haven','east'); res(11,'COOK')
    # beast pen, animals, splicer in the plaza
    bp.fill(-20,0,-10,-14,0,-6,'coarse_dirt')
    for a in range(-20,-13):
        for c in range(-10,-5):
            for k in range(1,4): bp.set(a,k,c,'air')
            if a in(-20,-14) or c in(-10,-6): bp.set(a,1,c,'oak_fence')
    bp.set(-17,1,-6,'oak_fence_gate[facing=north]'); bp.set(-19,1,-9,'hay_block')
    for a,c,e in((-18,-8,'wolf'),(-16,-8,'wolf'),(-15,-7,'wolf'),(6,-8,'cat'),(-10,2,'cat')): bp.set(a,1,c,'air'); bp.mark(a,1,c,'mob|minecraft:'+e)
    for a in(-20,-6,8,24):
        zz=round(-15+math.sin(a*.16)*3)
        if d.get((a,0,zz))=='water': bp.mark(a,0,zz,'mob|minecraft:'+('tropical_fish','axolotl')[a%3==0])
    bp.set(0,1,-8,P+'gene_splicer'); bp.npc(-3,1,-24,'npc|TRAINER') 
    for x,z in((-3,-23),(3,-23)): bp.set(x,3,z,'carved_pumpkin[facing=north]')
    bp.set(0,1,-20,'dark_oak_fence_gate[facing=north]') if (0,1,-20) in d else None
    for a,c in((7,-7),(8,3),(-8,4)): bp.npc(a,1,c,'npc|MUTANT_KIDS')
    for a,c in((-7,-19),(7,-19),(-7,-27),(7,-26),(-16,-20),(24,-13),(14,-19),(30,10),(22,12),(0,14),(-10,16),(31,-12),(-22,-3)):
        y=terr(a,c)
        if n(a,c)<.97 and all(d.get((a,y+k,c),'air')=='air' or soft(d.get((a,y+k,c),'air')) for k in(1,2,3,4)) and d.get((a,y,c))!='water':
            for k in(1,2,3): bp.set(a,y+k,c,'spruce_fence')
            bp.set(a,y+4,c,'lantern')
        else: print('no room for lamp',a,c)
    # the way in: tunnel, gate, winding stair up to the surface
    DEP=48; SB=lambda x,y,z:'mossy_stone_bricks' if R(x,y,z,2)<.3 else 'stone_bricks'
    for x in range(31,44):
        for z in range(-9,-2):
            for y in range(0,6):
                e=abs(z+6)
                if n(x,z)<=1 and x<34: continue
                if e<=1 and 1<=y<=3: bp.set(x,y,z,'air')
                elif e<=2 and y<=4: bp.set(x,y,z,SB(x,y,z))
                elif (x,y,z) not in d: bp.set(x,y,z,ST(x,y,z))
    for x in(36,41): bp.set(x,3,-6,'lantern[hanging=true]')
    bp.fill(43,0,-9,44,4,-3,SB); bp.fill(43,1,-7,43,3,-5,'air'); ent=bp.spiral(46,-6,DEP,1,SB,'stone_brick','mossy_stone_bricks',5); bp.fill(44,1,-7,44,3,-5,'air')
    for x in range(20,36):                                # cobbled path to the plaza
        for z in(-11,-12):
            if d.get((x,0,z)) and d[(x,0,z)]!='water': bp.set(x,0,z,SB(x,0,z)); bp.set(x,1,z,'air') if soft(d.get((x,1,z),'air')) else None
    for z in range(-11,-5):
        for x in(32,33): bp.set(x,0,z,SB(x,0,z)); [bp.set(x,k,z,'air') for k in(1,2,3) if n(x,z)<=1]
    bp.npc(33,1,-9,'npc|HAVEN_GUARD'); bp.npc(-6,1,-9,'npc|HAVEN_GUARD')
    # the outcrop on the surface
    cx,cz=46,-6
    for x in range(-5,6):
        for z in range(-5,6):
            m_=math.hypot(x,z); hh=int(5.6-max(0,m_-2.6)*1.25+R(x,1,z)*1.4)
            if m_>5.4: continue
            for y in range(1,hh+1):
                ins=abs(x)<=1 and abs(z)<=1 and y<=3
                bp.set(cx+x,DEP+y,cz+z,'air' if ins else ('moss_block' if (x*7+z*3+y)%3==0 else 'mossy_cobblestone' if (x+z)%2==0 else 'stone'))
            for y in range(hh+1,8): d.setdefault((cx+x,DEP+y,cz+z),'air')
            if max(abs(x),abs(z))>1: bp.set(cx+x,DEP,cz+z,'mossy_cobblestone')
    bp.set(cx,DEP,cz,'mossy_stone_bricks')
    for x in(0,1):
        for z in(2,3,4,5): bp.fill(cx+x,DEP+1,cz+z,cx+x,DEP+2,cz+z,'air')
        bp.set(cx+x,DEP,cz+2,'mossy_stone_bricks')
    for x,y,z in((-2,3,3),(2,4,1),(-3,2,-2),(1,5,-1)): bp.set(cx+x,DEP+y,cz+z,P+'heart_crystal')
    bp.set(cx-1,DEP+1,cz+5,'azalea'); bp.set(cx+2,DEP+1,cz+4,'flowering_azalea')
    # hanging things that ended up with nothing above them
    for p,b in list(d.items()):
        if nm(b)=='heart_vine' and soft(d.get((p[0],p[1]+1,p[2]),'air')) and nm(d.get((p[0],p[1]+1,p[2]),''))!='heart_vine': bp.set(*p,'air')
    return bp,HS,DEP,ent
if __name__=='__main__':
    bp,HS,DEP,ent=build(); seen=checkmarks(bp,ent,[('house%d'%i,(x+w//2,y+1,z+1)) for i,(x,y,z,w,dd,h) in enumerate(HS)]+[('up%d'%i,(x+w//2,y+5,z+dd//2)) for i,(x,y,z,w,dd,h) in enumerate(HS) if h>=8])
    bp.write('haven',(46,DEP,-6))

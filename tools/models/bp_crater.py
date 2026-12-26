from bp import *
def build():
    q=scene('crater'); v,h=q['v'],q['h']; keys(); bp=BP(); RAD=34
    def f(x,y,z,b):
        g=h(x,z); r=math.hypot(x,z)
        if y<g-1 and b.side in('stone','deepslate','dirt'): return None
        if y==g-1 and y>=0 and b.side in('stone','dirt'): return 'stone' if r<26 else '@soil'
        if r>=29 and y==g and b.side!='grass_block_side' and g==0 and b.side not in('coarse_dirt','stone','tuff','blackstone','gravel','cobblestone'): return False
        if y<=g and y<-13: return None
        if b.side in('oak_leaves',): return None
        if b.side=='oak_log' and math.hypot(x+15,z-26)>5: return None
        if b.side=='white_concrete' and b.t=='#48e070': return P+'irradiated_meteorite'
        if b.side=='diamond_block': return 'iron_block'
        return False
    bp.add(v,f=f); d=bp.d
    for p in [p for p,b in d.items() if math.hypot(p[0],p[2])>=33 and p[1]<=0 and b in('@ground','@soil','stone')]: del d[p]
    for x in range(-RAD,RAD+1):                 # tidy: a solid skin under the bowl, clear air above it
        for z in range(-32,33):
            r=math.hypot(x,z); g=h(x,z)
            if r>33 and (x,0,z) not in d and (x,1,z) not in d: continue
            for k in(1,2): 
                if (x,g-k,z) not in d and r<27: bp.set(x,g-k,z,'tuff' if R(x,g-k,z)<.4 else 'stone')
            for y in range(1,17):
                if y>g: d.setdefault((x,y,z),'air')
            if g<0:
                for y in range(g+1,1): d.setdefault((x,y,z),'air')
    # nullite clusters growing on the meteorite, and a few in the split
    n=0
    for (x,y,z),b in sorted(d.items(),key=lambda e:R(*e[0],77)):
        if nm(b) in('meteorite','irradiated_meteorite') and n<22 and d.get((x,y+1,z))=='air' and math.hypot(x,z)<9: bp.set(x,y+1,z,P+'nullite_cluster[facing=up]'); n+=1
    # real crystal to mine in the big spires, the rest is for show
    k=0
    for (x,y,z),b in list(d.items()):
        if nm(b)=='heart_crystal': bp.set(x,y,z,P+'mutagen_crystal_block')
    # the field cabin
    bp.fill(-31,0,8,-25,0,13,'smooth_stone'); bp.fill(-30,1,9,-26,3,12,'air'); bp.fill(-25,1,10,-25,2,10,'air'); bp.door(-25,1,10,'west','iron'); bp.set(-24,2,9,'stone_button[face=wall,facing=east]'); bp.set(-26,2,11,'stone_button[face=wall,facing=west]'); bp.set(-25,3,10,'white_concrete'); bp.set(-25,3,11,'light_blue_stained_glass'); bp.set(-25,2,11,'light_blue_stained_glass')
    bp.fill(-24,1,10,-23,2,10,'air')
    bp.set(-30,1,12,P+'monitor[facing=north]'); bp.set(-29,1,12,P+'amber_monitor[facing=north]'); bp.set(-30,2,12,P+'monitor[facing=north]'); bp.chest(-28,1,12,'crater_camp','north'); bp.set(-30,1,9,'lectern[facing=south,has_book=true]'); bp.mark(-30,1,9,'lectern|general'); bp.set(-26,1,12,'barrel[facing=up]'); bp.set(-28,4,10,P+'white_glow_panel')
    # tents: bedrolls and gear
    for i,(x,z) in enumerate(((-31,-12),(-31,-4),(23,-29))):
        y=h(x,z)+1
        for j in range(6):
            for a in(2,3): 
                for k_ in range(0,2): bp.set(x+a,y+k_,z+j,'air')
            bp.set(x+1,y,z+j,('orange','white','orange')[i]+'_wool')
        bp.set(x+2,y,z+4,'brown_bed[facing=south,part=foot]'); bp.set(x+2,y,z+5,'brown_bed[facing=south,part=head]')
        for a in(2,3): 
            for j in range(6): bp.set(x+a,y-1,z+j,'coarse_dirt') if (x+a,y-1,z+j) in d and False else None
        bp.chest(x+3,y,z+4,'crater_camp','north') if i!=1 else bp.set(x+3,y,z+4,'crafting_table')
    bp.set(-24,1,-6,'campfire'); [bp.set(-24+a,1,-6+c,'spruce_log[axis=%s]'%('z' if a else 'x')) for a,c in((-2,0),(0,-2),(0,2))]
    # a ladder up to the rig
    for y in range(h(0,-5),13): bp.set(0,y,-5,'yellow_concrete' if y%4<2 else 'black_concrete')
    for y in range(h(0,-6)+1,14): bp.set(0,y,-6,'ladder[facing=north]')
    for y in(14,15): bp.set(0,y,-6,'air')
    bp.fill(0,13,-5,0,15,-3,'air')
    for (x,y,z),b in list(d.items()):            # loose plants outside the cleared ground
        if math.hypot(x,z)>33 and soft(b) and b!='air' and (x,0,z) not in d: del d[(x,y,z)]
    for (x,y,z),b in list(d.items()):
        if y==1 and (x,0,z) not in d and b!='air': bp.set(x,0,z,'@ground')
    bp.set(4,13,0,'barrel[facing=up]'); bp.chest(3,13,-3,'crater_camp','north')
    for p in((-6,-10),(9,8)): bp.spawner(p[0],h(*p)+1,p[1]) if d.get((p[0],h(*p)+1,p[1]))=='air' else None
    return bp,h
if __name__=='__main__':
    bp,h=build(); start=next((x,1,-31) for x in range(-5,6) if bp.get(x,1,-31)=='air' and bp.get(x,0,-31))
    checkmarks(bp,start,[('bowl',(0,h(0,-13)+1,-13)),('cabin',(-28,1,10))]); bp.write('crater',(0,0,0))

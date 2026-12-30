"""紫碧山房南溪横墙及临岸贴屋。只在既有坡岸完工层收口。"""
def plan():
    d={}
    def put(x,y,z,s):d[x,y,z]=s
    def up(x,z,lo,hi,s):
        for y in range(lo,hi+1):put(x,y,z,s)
    edge='polished_andesite'
    stone='stone_bricks'
    tiles='deepslate_tile_slab'
    ash='andesite_slab'
    # 1704、1203、书00005462。直线到书院北院西北角，下折与旧角墙相接。
    # 既有绕行线只续脚石，不按实有门座处理。东山肩起一层，至书院收低。
    for x in range(611,685):
        if x<=614:
            put(x,68,392,edge if x in (611,614) else 'andesite')
            continue
        h=69 if x<621 or x>=679 else 70
        up(x,392,68,h+1,'andesite' if x%3 else 'tuff')
        put(x,h+1,392,edge if x in (615,684) else stone)
        up(x,392,h+2,h+4,'white_terracotta')
        put(x,h+5,392,stone);put(x,h+6,392,tiles)
    # 书院山墙北面有一格檐出。到挑檐底即止，不压书院旧瓦或檐木。
    for z in range(393,399):
        up(684,z,68,70,edge if z==393 else 'andesite')
        up(684,z,71,74 if z==398 else 73,'white_terracotta')
        if z<398:
            put(684,74,z,stone);put(684,75,z,tiles)
    # 檐板下的小挑板在墙身处用同材双板收严。
    put(684,72,398,'deepslate_tile_slab[type=double]')
    # 岗脚两面各取原高差一格处压半踏，不拆土岗，原绕行处四格齐平。
    for x,z in ((620,391),(680,391),(620,393),(678,393)):
        put(x,68,z,'tuff')
        put(x,69,z,ash)
    # 仅收原 _zibi_bank130 的单列指定高地。两旁旧地脚高69，不动南边野坡。
    for x,z in [(x,395)for x in range(451,611)]+[(451,z)for z in range(396,402)]+[(x,401)for x in range(427,451)]:
        put(x,68,z,'coarse_dirt' if (x*31+z*53+x*x*3)%29<21 else ('gravel' if x%2 else 'grass_block'))
        put(x,69,z,'air')
        if z==401 and x<=442:put(x,70,z,'air')
    # 由墙东脚绕入，行至屋东再落到石条。折处与阶口有铺，长段仍从土。
    for x,z in [(612,j)for j in (391,393,394,395)]+[(x,395)for x in (610,611,452,451)]+[(451,j)for j in (396,400,401)]+[(450,401),(427,401)]:
        put(x,68,z,edge if (x+z)%3 else 'andesite')
    for x in range(419,427):
        put(x,68,401,'tuff')
        put(x,69,401,'andesite' if x<=425 else ash)
        put(x,70,401,edge if x<423 else ash if x==423 else 'air')
    for x in (421,422,423,424):
        put(x,69,400,'tuff' if x<424 else ash)
    # 东坡石脚止于 Z401，Z402 的沿岸窄道留旧高，前阶仍在原位。
    # 图中一座贴墙小框，中线分开两格。沿现成南檐挑出的一格落柱，西槛东门。
    for x in range(409,420):
        if x!=409:put(x,76,392,stone)
        put(x,77,392,'spruce_log[axis=x]')
        put(x,77,400,'dark_oak_log[axis=x]')
        if not 415<=x<=417:put(x,72,400,edge)
        if x in (409,414,419):
            put(x,72,400,'smooth_stone')
            up(x,400,73,76,'stripped_spruce_log')
        if 410<=x<=413:
            put(x,73,399,edge)
            put(x,75,399,'spruce_fence[east=true,west=true]')
    for x in (408,420):
        for z in range(393,401):
            up(x,z,69,70,'tuff' if z%2 else 'andesite')
            put(x,71,z,stone if z in (393,400) else edge)
    for x in range(409,420):
        for y in (69,70):put(x,y,400,stone if y==70 else 'andesite')
    for x in range(409,419):
        put(x,69,401,'tuff' if x%3 else 'andesite')
        put(x,70,401,edge if 414<=x<=418 else 'andesite')
    for x in (415,416):
        put(x,69,402,'andesite');put(x,68,403,'tuff')
        put(x,68,404,edge)
    # 前阶下仅在原陆面接到低滩，Z409 为首列真水。半踏顺坡，不设船埠。
    for x in (415,416):
        put(x,68,405,'andesite' if x==415 else 'tuff')
        put(x,67,406,'tuff');put(x,68,406,ash)
        put(x,67,407,'andesite' if x==416 else 'tuff')
    put(415,66,408,'andesite');put(415,67,408,ash)
    put(416,66,408,'tuff')
    # 木扇在门内两侧分收，阶口保留原宽。
    for x,face in ((413,'north'),(418,'north')):
        for y in (73,74,75):put(x,y,398,'spruce_trapdoor[open=true,facing='+face+']')
    # 南溪旧短跨净宽和水面不变。北落岸三列束边，南落岸随原斜水线错一格压石。
    for x in range(308,313):
        put(x,68,319,'andesite' if x in (308,312) else edge)
        z=341 if x<310 else 342
        put(x,65,z,'tuff' if x%2 else 'andesite')
        put(x,66,z,edge)
        put(x,66,z+1,'andesite' if x%2 else 'stone')
    return d


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    changes=[]
    for (x,y,z),s in plan().items():
        j=int(A[z-oz,y-low,x-ox])
        i=int(sid(s))
        if j==i:continue
        old=NAME[j]
        if s=='air':
            allowed=old in ('grass_block','moss_block','coarse_dirt','dirt') or (x,y,z)==(442,70,401) and old=='stone_slab'
        elif x>=615:
            allowed=old in ('air','dirt','grass_block','moss_block','coarse_dirt','white_tulip','grass') or (x,y,z)==(684,72,398) and old=='deepslate_tile_slab'
        else:
            allowed=old in ('air','dirt','grass_block','moss_block','coarse_dirt','stone','andesite','polished_andesite','stone_bricks','tuff','spruce_slab','deepslate_tile_slab','white_stained_glass_pane')
        if not allowed:raise ValueError(('南溪横墙需复核',x,y,z,old,s))
        changes.append([x,y,z,j,i])
    for x,y,z,j,i in changes:A[z-oz,y-low,x-ox]=i
    if book is not None:book.extend(changes)
    return len(changes)

"""北远山村南岸。样040-1两贴墙框与续墙，开口、用材和小檐为推拟。"""


def plan():
    edits = {}
    cap = 'deepslate_tile_slab'
    tile = 'deepslate_tiles'
    post = 'stripped_spruce_log'

    def put(x,y,z,material,was='air'):
        if (x,y,z) in edits:
            raise ValueError(('重叠',x,y,z))
        edits[x,y,z] = was,material

    def rear(x):
        return 2086 <= x <= 2091 or 2134 <= x <= 2139

    # 从既有西院背墙东端续到东院南排房的东山角。共墙部位只起一次。
    for x,z in ([(a,426) for a in range(2129,2181)] +
                [(2180,c) for c in range(419,426)]):
        put(x,69,z,'mud_bricks')
        for y in (70,71,72):
            put(x,y,z,'white_terracotta')
        put(x,73,z,tile if z==426 and rear(x) else cap)

    for x0,front in ((2086,421),(2134,422)):
        # 西框借旧西、南墙，东框只借南墙。各向巷留二格，明框不作出院门。
        for x in range(x0,x0+6):
            i=x-x0
            if x0==2086:
                put(x,73,426,tile,cap)
            for z in range(front,426):
                shared = x==2086
                if not shared:
                    put(x,68,z,'andesite' if z==front or i in (0,5)
                        else 'packed_mud','grass_block')
                    if z==front:
                        if i in (0,5):
                            put(x,69,z,'smooth_stone')
                            for y in (70,71):
                                put(x,y,z,post)
                        elif i in (1,4):
                            put(x,69,z,'mud_bricks')
                            put(x,70,z,'spruce_planks')
                            put(x,71,z,'spruce_fence[east=true,west=true]')
                        put(x,72,z,'dark_oak_log[axis=x]')
                    elif i in (0,5):
                        put(x,69,z,'mud_bricks')
                        put(x,70,z,'white_terracotta')
                        put(x,71,z,'white_terracotta')
                        put(x,72,z,'dark_oak_log[axis=z]')
                if z<425:
                    put(x,73,z,tile,cap if shared else 'air')
                elif not shared:
                    put(x,73,z,'dark_oak_log[axis=x]')
                else:
                    put(x,73,z,tile,cap)
            # 向北收水。只罩小框，既不并入对座，也不沿整条墙连檐。
            put(x,73,front-1,'deepslate_tile_stairs[facing=south]',cap if x==2086 else 'air')
            put(x,74,423,cap)
            put(x,74,424,'deepslate_tile_stairs[facing=south]')
            put(x,74,425,tile)
            put(x,74,426,'polished_deepslate')
            put(x,75,426,cap)

    # 两处旧安山石路头分别回折。只铺到门前，东房后段留素土。
    for a,b,z in ((2088,2110,420),(2136,2142,421)):
        for x in range(a,b+1):
            put(x,68,z,'andesite' if x%5==1 else 'coarse_dirt','grass_block')
    for x,z in ((2089,420),(2137,421)):
        put(x,68,z-1,'andesite','grass_block')
    return edits


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    rows = []
    for (x,y,z),(expected,material) in plan().items():
        before = int(A[z-oz,y-low,x-ox])
        after = int(sid(material))
        if before==after:
            continue
        if NAME[before]!=expected:
            raise ValueError(('南岸后巷旧格待核',x,y,z,NAME[before],expected))
        rows.append([x,y,z,before,after])
    for x,y,z,_,v in rows:
        A[z-oz,y-low,x-ox]=v
    if book is not None:
        book.extend(rows)
    return len(rows)

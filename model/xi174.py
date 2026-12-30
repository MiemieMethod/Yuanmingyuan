"""G1578 西爽村南横墙。只动北汊缓角、原券石脚和横河西端的河床。
沿用冻结版两孔，不加墩、不通人。券脸厚度和浅槽均为推拟。
"""

def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import AIR, WATER, NAME, sid, string
    if not (ox<=2210 and ox+A.shape[2]>2349 and oz<=2608 and oz+A.shape[0]>2691
            and low<=63 and low+A.shape[1]>71):
        raise ValueError('xi174: crop')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    for x,y,z,n in ((2320,63,2660,'polished_andesite'),(2320,65,2660,'stone_bricks'),
                    (2325,70,2660,'polished_andesite'),(2336,67,2650,'andesite'),
                    (2210,64,2685,'water'),(2348,65,2608,'water')):
        if NAME[get(x,y,z)]!=n:
            raise ValueError(('xi174: anchor',x,y,z,string(get(x,y,z))))
    edits={}
    def put(x,y,z,k,old):
        before=get(x,y,z)
        if before==k:
            return
        if (x,y,z) in edits or NAME[before] not in old:
            raise ValueError(('xi174: conflict',x,y,z,string(before)))
        edits[x,y,z]=k

    bed=('stone','gravel','clay','sand','dirt')
    def lower(x,z):
        # 只降一层，把原有砂石一并移下。旧水不减，遇见砌石则拒写。
        if get(x,65,z)!=WATER:
            raise ValueError(('xi174: dry',x,z))
        k=get(x,64,z)
        if k!=WATER:
            if NAME[k] not in bed:
                raise ValueError(('xi174: bed',x,z))
            put(x,63,z,k,('dirt',))
            put(x,64,z,WATER,bed)

    # 横水深槽在旧夹墙口的局部造水边缘断了四列，顺南偏西的水头相接。
    for x,(zn,zs) in enumerate(((2683,2689),(2683,2687),(2682,2686),
                                 (2681,2685),(2681,2684),(2681,2683)),2211):
        for z in range(zn,zs+1):
            lower(x,z)

    # 两边原来贴中墩各只剩两格下层水，顺两券腹分槽，再并归原深线。
    for z,(xw,xe) in enumerate(((2319,2324),(2318,2324),(2317,2324),
                               (2316,2324),(2316,2325),(2315,2325),(2315,2325),
                               (2315,2325),(2315,2325),(2315,2324),(2316,2324),
                               (2316,2323),(2316,2323),(2316,2322),(2316,2321)),2653):
        for x in range(xw,xe+1):
            if (x,z)!=(2320,2660):
                lower(x,z)

    # 岛西池收向南沟处，抹去原岸一排十格的方折。只向低滩放水。
    for z,xr in enumerate((2346,2344,2343,2342,2341,2340,2340,2339,2339),2609):
        for x in range(2338 if z>=2614 else 2339,xr+1):
            put(x,65,z,WATER,('dirt',))
            put(x,66,z,AIR,('grass_block','moss_block','andesite','tuff','gravel','dirt'))
            put(x,67,z,AIR,('grass_block','moss_block'))
            put(x,64,z,sid(bed[(x+3*z+x*z%3)%5]),('dirt',))
    # 低滩边保留一格露脚。
    for z,x in ((2612,2343),(2612,2344),(2613,2342),(2613,2343),
                (2614,2341),(2615,2341)):
        put(x,66,z,sid(('grass_block','tuff','moss_block','andesite')[(x+z)%4]),('dirt',))
        put(x,67,z,AIR,('grass_block','moss_block'))

    # 用低露石消化山脚高差，按岸形留草坡，均非有名码头或古道。
    for x,y,z in ((2303,68,2661),(2307,67,2662),(2331,68,2678),(2326,67,2678),
                  (2346,68,2616),(2342,67,2614),(2341,67,2616),(2341,68,2623)):
        if (x,y,z) in ((2342,67,2614),(2341,67,2616)):
            put(x,66,z,sid('andesite'),('dirt',))
            put(x,67,z,sid('andesite_slab[type=bottom]'),('grass_block',))
            continue
        ground=edits.get((x,y-1,z),get(x,y-1,z))
        if NAME[ground] not in ('grass_block','moss_block','andesite','tuff'):
            raise ValueError(('xi174: foot',x,y,z))
        put(x,y,z,sid('andesite_slab[type=bottom]'),('air',))

    # 土肩内收石脚，券脸上下游各出一皮。原中墩、墙体及水面保留。
    for x in (2309,2331):
        for z in (2659,2660,2661):
            put(x,64,z,sid('stone'),('dirt',))
            put(x,65,z,sid('andesite'),('dirt',))
            if z!=2660:
                put(x,66,z,sid('stone_bricks'),('grass_block','moss_block'))
                put(x,67,z,sid('polished_andesite'),('air',))
                put(x,68,z,sid('stone_brick_slab[type=bottom]'),('air',))
    for z,side in ((2659,'south'),(2661,'north')):
        for x in range(2310,2331):
            if x==2320:
                put(x,67,z,sid('polished_andesite_stairs[facing='+side+',half=top]'),('air',))
                for y in (68,69):
                    put(x,y,z,sid('stone_bricks'),('air',))
                continue
            d=min(x-2309,2331-x,abs(x-2320))
            y=66+min(d,4)
            if y<=69:
                face='west' if x in (2310,2311,2312,2321,2322,2323) else 'east'
                put(x,y,z,sid('polished_andesite_stairs[facing='+face+',half=top]'),('air',))
                put(x,y+1,z,sid('polished_andesite'),('air',))
            else:
                put(x,y,z,sid('stone_bricks' if d==5 else 'polished_andesite'),('air',))
    for (x,y,z),k in edits.items():
        A[z-oz,y-low,x-ox]=k
        if book is not None:
            book.append([x,y,z,k])
    return len(edits)

"""福海北口，吊桥小券的浅沿、桥头系岸与翼栏。冻结稿为合拢状态。"""


def plan():
    out = {}
    def put(x, y, z, mat):
        out[x, y, z] = mat

    # 只退开小券正前的低滩，不入券内，不扫过驳岸上方的树。
    # 行号、首水格、旧首水格。北侧水流略偏东，南侧向湖面渐放。
    edge = [(711,2587,2589),(712,2585,2589),(713,2582,2589),(714,2579,2589),
            (726,2578,2590),(727,2580,2590),(728,2582,2590),(729,2584,2590),
            (730,2586,2590),(731,2587,2590),(732,2588,2590),(733,2589,2590)]
    def shallows(x, z, deep):
        y = 63 if deep else 64
        bed = ('gravel','clay','gravel','andesite','sand','tuff','gravel')
        put(x,y,z,bed[(x*7+z*5+x//2)%len(bed)])
        for h in range(y+1,66):
            put(x,h,z,'water')
        put(x,66,z,'air')
    for z, first, was in edge:
        for x in range(first,was):
            shallows(x,z,x>=first+2 and 712<=z<=730)
    for x,z in ((2641,726),(2642,726),(2641,727)):
        shallows(x,z,False)

    # 两翼外脸转向原生岸。参绢本岸石与水粉的桥首块石，东高西低。
    # 不向水中伸垛，不更换桥下砌体。向北一面整合西坡原碎石。
    for x,z,h in ((2575,716,68),(2576,716,69),(2576,715,67),
                  (2575,724,68),(2576,724,69),(2576,725,67),
                  (2644,716,69),(2645,716,68),(2645,715,68),(2646,715,67),
                  (2644,724,69),(2645,724,70),(2646,724,68),(2644,725,68),
                  (2645,725,69),(2646,725,68),(2645,726,67),(2643,726,67),
                  (2578,714,67),(2580,713,66),(2581,713,67),(2583,712,67),
                  (2584,712,66),(2586,711,67),(2587,710,67),(2588,710,66)):
        for y in range(65,h+1):
            put(x,y,z,('stone','andesite','tuff','mossy_cobblestone','stone')[(x+2*y+3*z)%5])
    for x,y,z in ((2575,69,716),(2576,68,715),(2575,69,724),
                  (2644,70,716),(2646,69,724),(2644,69,725),(2645,70,725),
                  (2581,68,713),(2583,68,712)):
        put(x,y,z,'andesite_slab')

    # 近栏每坡四档，内嵌浅色长心。只接齐短心，柱、帽、扶手及中板不动。
    for side in (-1,1):
        for r in (13,20,31):
            for z in (717,723):
                put(2610+side*r,78-(r-9)//3,z,'cut_sandstone')

    # 西南原泥路的低段随岸内折，保留西侧下踏，东段借两处半踏还上草岸。
    for x,z,mat in ((2577,726,'gravel'),(2579,727,'andesite'),
                    (2578,728,'packed_mud'),(2579,728,'gravel'),
                    (2578,729,'gravel'),(2579,729,'coarse_dirt'),(2580,729,'packed_mud'),
                    (2581,729,'gravel'),(2582,729,'andesite'),(2583,729,'tuff')):
        put(x,66,z,mat)
    put(2582,67,730,'andesite_slab')
    for z in (731,732,733,734):
        put(2582,67,z,'coarse_dirt' if z in (731,733) else 'gravel')
    put(2581,68,734,'andesite_slab')
    put(2580,68,734,'gravel')
    return out


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    native={'air','dirt','grass_block','stone','gravel','moss_block','tuff','andesite',
            'dirt_path','coarse_dirt','packed_mud','mossy_cobblestone','cobblestone','sand','clay'}
    changes=[]
    for (x,y,z),name in plan().items():
        old=int(A[z-oz,y-low,x-ox])
        after=int(sid(name))
        if old==after:
            continue
        allowed={'dark_prismarine'} if name=='cut_sandstone' else native
        if NAME[old] not in allowed:
            raise ValueError(('吊桥岸脚待核',x,y,z,NAME[old],name))
        changes.append([x,y,z,old,after])
    for x,y,z,old,after in changes:
        A[z-oz,y-low,x-ox]=after
    if book is not None:
        book.extend(changes)
    return len(changes)

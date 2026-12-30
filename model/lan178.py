"""R178 · 兰亭东汊。保留原水面、叠石压顶和亭中流觞槽，连石下水与东岸原步道，另示岸侧方址。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid, string

    def pos(x, y, z):
        key = z-oz, y-low, x-ox
        if any(k < 0 or k >= n for k, n in zip(key, A.shape)):
            raise ValueError(('lan178 bounds', x, y, z))
        return key

    for x, y, z, name in (
        (1735, 69, 1279, 'water'), (1736, 65, 1280, 'water'),
        (1736, 66, 1279, 'tuff'), (1732, 69, 1311, 'water'),
        (1732, 68, 1312, 'tuff'), (1732, 67, 1313, 'water'),
        (1734, 67, 1314, 'water'), (1734, 66, 1315, 'andesite'),
        (1734, 65, 1316, 'water'), (1747, 69, 1286, 'stone_bricks'),
        (1747, 68, 1288, 'coarse_dirt'), (1748, 70, 1286, 'smooth_stone')
    ):
        if int(A[pos(x,y,z)]) != sid(name):
            raise ValueError(('lan178 neighbor', x,y,z))

    pending = []
    def put(x,y,z,old,new):
        key = pos(x,y,z)
        had, want = int(A[key]), sid(new)
        if had == want:
            return
        if had != sid(old):
            raise ValueError(('lan178 conflict', x,y,z,string(had),old))
        pending.append((key,[x,y,z,want]))

    # 样1081的两股水。高差用石中小罅示意，旧水格、山脚和临空面均不挖。
    for x,z,base,layers in (
        (1735,1279,65,('dirt','dirt','mossy_cobblestone','mossy_cobblestone')),
        (1736,1279,65,('dirt',)),
        (1732,1311,67,('tuff','tuff')),
        (1732,1312,67,('tuff',)),
        (1734,1314,65,('tuff','tuff')),
        (1734,1315,65,('andesite',)),
    ):
        for y, old in enumerate(layers, base):
            put(x,y,z,old,'water')

    # 原东岸土径与廊南侧差一级。踏步在两柱间，位置与宽度为步行推拟。
    for x in (1746,1747):
        put(x,68,1287,'grass_block','andesite')
        put(x,69,1287,'air','stone_brick_stairs[facing=north]')

    for key, entry in pending:
        A[key] = entry[3]
        if book is not None:
            book.append(entry)
    return len(pending)


def court(A, low, ox=0, oz=0, book=None):
    """样1081及贴样均有岸上小框。仅在原地面标占地，不立柱、不定名。"""
    from blockstates import sid, string
    if not (0 <= 1286-oz and 1290-oz < A.shape[0] and
            0 <= 67-low and 70-low < A.shape[1] and
            0 <= 1750-ox and 1754-ox < A.shape[2]):
        raise ValueError('lan178 court bounds')
    pending = []
    for z in range(1286, 1291):
        for x in range(1750, 1755):
            key = z-oz, 68-low, x-ox
            if (A[z-oz,67-low,x-ox] != sid('dirt') or
                    any(A[z-oz,y-low,x-ox] != sid('air') for y in (69,70))):
                raise ValueError(('lan178 court height', x,z))
            edge = x in (1750,1754) or z in (1286,1290)
            target = sid('polished_andesite' if edge else 'smooth_stone')
            old = int(A[key])
            if old == target:
                continue
            if old != sid('grass_block'):
                raise ValueError(('lan178 court conflict', x,z,string(old)))
            pending.append((key,[x,68,z,target]))
    for key, entry in pending:
        A[key] = entry[3]
        if book is not None:
            book.append(entry)
    return len(pending)

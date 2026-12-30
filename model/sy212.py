"""思永斋水庭。北楼两山的单线按准底分别收至西短廊和东院墙。
不改楼身、匾额、水面、东西既有门窗。白壁、灰瓦、柱式与高差收步按现场模型推拟。
"""
WEST = '山色湖光共一楼西墙与两间短廊'
EAST = '山色湖光共一楼东折墙'
# 同一东墙在 lay62 的两个不重叠窗口登记，交界 X3800/3801。
CASES = [('changchun', WEST, 3728, 1586),
         ('changchun', EAST, 3785, 1586),
         ('changchun', EAST, 3816, 1595)]
PALETTE = {'air': 0, 'stone_bricks': 6538, 'white_terracotta': 9216,
           'deepslate_tiles': 23274, 'deepslate_tile_slab[type=bottom,waterlogged=false]': 23358,
           'smooth_stone': 11165, 'stripped_mangrove_log[axis=y]': 184,
           'dark_prismarine': 10324, 'dark_oak_log[axis=z]': 150}
for n, f in enumerate(('north','south','west','east')):
    PALETTE[f'stone_brick_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]'] = 7120 + 20*n
    PALETTE[f'dark_oak_stairs[facing={f},half=top,shape=straight,waterlogged=false]'] = 9905 + 20*n


def returns212():
    # 贴两楼角柱收一格。西墙仅南折到短廊端柱，东墙折南接入既有横墙的西北角。
    w = [(3738,1585)] + [(x,1586) for x in range(3738,3719,-1)] + [(3720,z) for z in range(1587,1590)]
    e = [(3774,1585)] + [(x,1586) for x in range(3774,3817)] + [(3816,z) for z in range(1587,1600)]
    return w, e


def edits212():
    changes = {}
    def add(x,y,z,b,old=0):
        if old == b:
            return
        if (x,y,z) in changes:
            raise ValueError(('sy212 duplicated cell',x,y,z))
        changes[x,y,z] = old,b

    # 与院内旧墙同剖面，东端原出檐的一个半片改坐实瓦。原楼台明和西短廊不挖。
    for row in returns212():
        for x,z in row:
            end = x in (3738,3774)
            if not end:
                add(x,69,z,6538)
                add(x,70,z,9216)
            for y in (71,72):
                add(x,y,z,9216)
            add(x,73,z,23274,23358 if (x,z)==(3816,1599) else 0)
            add(x,74,z,23358)

    # 出瓦只到原柱前，不切旧托木。折角共用的内沿收成一片。
    rim = set()
    for l,r in ((3720,3737),(3775,3816)):
        for x in range(l,r+1):
            rim.add((x,1585))
            if x not in (3720,3732,3780,3816):
                rim.add((x,1587))
    for z in range(1586,1590):
        rim.update(((3719,z),(3721,z)))
    for z in range(1586,1600):
        rim.update(((3815,z),(3817,z)))
    for x,z in sorted(rim - {(3721,1586),(3815,1586),(3817,1599)}):
        add(x,73,z,23358)

    # 西屋端现成小顶的两格分线。原外柱不动，中间增柱、横枋和两托。
    for z in (1590,1594):
        for y,v in enumerate((11165,184,184,10324),70):
            add(3717,y,z,v)
    for z in (1591,1592,1593):
        add(3717,74,z,150)
    add(3717,73,1591,9905)
    add(3717,73,1593,9925)

    # 一格台差收低半级，止于廊台的侧缘。东院尽头仍走旧三间外檐旁的踏口。
    for z in range(1591,1594):
        add(3721,69,z,7160)
    for x in (3729,3730,3731,3781,3782,3783):
        add(x,69,1589,7140)
    names={v:k for k,v in PALETTE.items()}
    for (x,y,z),(a,b) in sorted(changes.items()):
        yield x,y,z,names[a],names[b]


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x,y,z,old,new in edits212():
        k=z-oz,y-low,x-ox
        if not all(0 <= i < n for i,n in zip(k,grid.shape)):
            raise IndexError(('sy212',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('sy212',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

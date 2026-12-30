"""玉玲珑馆北面。图25–27东横五间、角一格、转南五间。随安室院向三间露前檐。
不重做双卷，不动殿内和旧池庭。挑深、柱排、灯、台阶及西南避山处收檐为折格推拟。
"""
CASES = [('changchun', '狎鸥亭东折廊角', 4697, 1493),
         ('changchun', '随安室西向三间前廊', 4692, 1525)]
EAST = (4678, 4682, 4686, 4690, 4694, 4698)
SOUTH = (1494, 1498, 1502, 1506, 1511, 1515)
FRONT = (1515, 1521, 1527, 1533)
# studyQ 局部复验及导出采用此映射。合入按全状态名解析。
PALETTE = {'air':0, 'grass_block[snowy=false]':9, 'andesite':6,
           'stone_bricks':6538, 'smooth_stone':11165,
           'stripped_mangrove_log[axis=y]':184, 'dark_prismarine':10324,
           'dark_oak_log[axis=x]':148, 'dark_oak_log[axis=z]':150,
           'lantern[hanging=true,waterlogged=false]':18363,
           'deepslate_tiles':23274, 'deepslate_tile_slab[type=bottom,waterlogged=false]':23358,
           'stone_brick_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]':7180}
for _i, _d in enumerate(('north','south','west','east')):
    PALETTE[f'dark_oak_stairs[facing={_d},half=top,shape=straight,waterlogged=false]'] = 9905 + _i*20


def edits211():
    changes = {}
    def at(x, y, z, old, new):
        if old != new:
            assert (x,y,z) not in changes
            changes[x,y,z] = (old,new)

    # 同一组柱脚、额垫、横枋与挂灯。重排两个方向的中柱，保留亭身与两廊正中通线。
    pier = (11165, 184, 184, 10324)
    def post(x, z, was, now):
        for y, value in enumerate(pier, 70):
            at(x,y,z,value if was else 0,value if now else 0)
    for x in (4682,4684,4686,4689,4690):
        old = x in (4684,4689)
        for z in (1490,1494):
            post(x,z,old,not old)
        for z,part in enumerate((9905,18363,9925),1491):
            at(x,73,z,part if old else 0,0 if old else part)
            at(x,74,z,150 if old else 0,0 if old else 150)
    for z in (1502,1504,1506,1510,1511):
        old = z in (1504,1510)
        for x in (4698,4702):
            post(x,z,old,not old)
        for x,part in enumerate((9945,18363,9965),4699):
            at(x,73,z,part if old else 0,0 if old else part)
            at(x,74,z,148 if old else 0,0 if old else 148)

    # 两根端柱原止在十字线的半跨。补齐四格缺台，把承檐柱送至转角，整缝留出净三格。
    for x in (4701,4702):
        for z in (1490,1491):
            at(x,69,z,0,6538)
            at(x,75,z,0,23274)
        at(x,75,1489,0,23358)
    for z in (1489,1490,1491):
        at(4703,75,z,0,23358)
    for x,z in ((4700,1490),(4702,1492)):
        post(x,z,True,False)
    for x in (4698,4702):
        for z in (1490,1494):
            post(x,z,False,True)
    for x in (4701,4702):
        at(x,74,1490,0,148)
    at(4702,74,1491,0,150)
    at(4701,74,1494,0,148)
    at(4698,74,1491,0,150)
    for z in (1492,1493):
        at(4697,75,z,23358,23274)
    at(4701,76,1491,0,23358)
    for x in (4698,4702):
        at(x,73,1491,0,9905)
        at(x,73,1493,0,9925)
    at(4700,73,1491,9905,0)
    at(4700,73,1493,9925,0)
    at(4701,73,1492,9965,0)
    for z in (1490,1494):
        at(4699,73,z,0,9945)
        at(4701,73,z,0,9965)

    # 原廊内排 X4698、原室三间分缝不动。伸向院中的三格用单坡低檐，西面开敞。
    for z in range(1515,1534):
        mid = 1523 <= z <= 1525
        for x in range(4692,4698):
            if not mid:
                at(x,68,z,9,6)
            at(x,69,z,7180 if mid and x==4697 else 0,6538)
            at(x,75,z,23358 if x==4697 else 0,23274)
        if mid:
            at(4691,69,z,0,7180)
        if z < 1533:  # 最南西角为山石，檐端在柱上止住
            at(4691,75,z,0,23358)
        for x in (4692,4695):
            at(x,74,z,0,150)
        for x in (4696,4697,4698):
            at(x,76,z,0,23358)
        if z in FRONT:
            post(4692,z,False,True)
            for x in (4693,4694,4696,4697):
                at(x,74,z,0,148)
            at(4693,73,z,0,9945)
            at(4697,73,z,0,9965)
    for z in (1514,1534):
        for x in range(4692,4697):
            at(x,75,z,0,23358)
    names = {v:k for k,v in PALETTE.items()}
    for (x,y,z),(a,b) in sorted(changes.items()):
        yield x,y,z,names[a],names[b]


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x, y, z, old, new in edits211():
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k,grid.shape)):
            raise IndexError(('yu211', x,y,z))
        v = int(grid[k])
        if v == sid(new):
            continue
        if v != sid(old):
            raise ValueError(('yu211', x,y,z,v,old))
        delta[k] = sid(new)
    for k,v in delta.items():
        grid[k] = v
    return len(delta)

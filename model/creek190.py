"""若帆之阁溪北三间。按合成后的已有屋、折墙与浅洼定位，勿交分区扩岸。"""


def plan():
    p = {}

    def put(x, y, z, old, new):
        assert (x, y, z) not in p and old != new
        p[x, y, z] = old, new

    # 三间面阔 6、8、6。山花下缘接回两道原挑头，再以短柱承明间两缝。
    for x in (2418, 2436):
        for z in range(222, 229):
            put(x, 77, z, 'air', 'dark_oak_log[axis=z]')
    for x in (2423, 2431):
        for z in (223, 227):
            put(x, 77, z, 'air', 'stripped_mangrove_log')

    # 四隅斜出角梁下原留一格洞，垫实至檐带，外挑和瓦面轮廓不改。
    for x in (2416, 2438):
        for z in (219, 231):
            put(x, 77, z, 'air', 'dark_oak_log[axis=x]')

    # 样1203东折单线止于山廊。仅合原折角南面与东面两道滴水，不另开门。
    put(2444, 76, 221, 'air', 'deepslate_tile_stairs[facing=north]')
    put(2445, 76, 221, 'air', 'deepslate_tile_stairs[facing=north,shape=outer_left]')
    for x, z in ((2444, 221), (2445, 220)):
        put(x, 75, z, 'air', 'stone_brick_slab[type=top]')

    # 东南土岸十格低一整级。留洼底，四处半踏。土、碎砾和踏面只作走法推拟。
    for x, z in ((2442, 233), (2445, 233), (2443, 231), (2442, 234)):
        put(x, 67, z, 'grass_block', 'gravel')
        put(x, 68, z, 'air', 'andesite_slab' if z == 233 else 'stone_slab')
    for x, z in ((2443, 233), (2444, 233), (2443, 232)):
        put(x, 67, z, 'grass_block', 'coarse_dirt')
    # 南阶东帮向东绕，北支收在东山窗前，不伸进山墙和溪里。
    for x, z in ([(i, 234) for i in range(2432, 2439)] +
                 [(i, 233) for i in (2438, 2439, 2440, 2441, 2446, 2447)] +
                 [(2447, 234), (2448, 234), (2448, 235),
                  (2443, 230), (2443, 229), (2442, 229), (2442, 228),
                  (2442, 227), (2442, 226), (2442, 225), (2442, 224)]):
        put(x, 68, z, 'grass_block', 'gravel' if (x+z) % 5 == 1 else 'coarse_dirt')
    return p


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string
    changed = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(sid(material))
        if old == new:
            continue
        if old != sid(expected):
            raise ValueError(('若帆溪北三间底图改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

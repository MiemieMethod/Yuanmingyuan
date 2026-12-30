"""藻园横墙南。两棚沿用旧拟，不据院外三屋命名。合成后调 apply(A, LOW)。"""
from blockstates import sid


# 既有两座五间棚。每项为侧栏两端内皮、原槽心、新槽贴栏轴、踏步起点。
BAYS = tuple((a+d,b+d,c+d,u+d,v+d)
             for d in (0,35) for a,b,c,u,v in
             ((50,54,52,50,52),(56,59,58,56,57),
              (69,72,70,72,70),(74,78,76,78,75)))


def apply(A, low, ox=0, oz=0):
    """只处理北段低土肩与旧栏，不动墙门及水口。先核原块，再一次写入。"""
    ops = {}
    totals = dict(foot=0, feed=0, rail=0, paving=0, step=0)

    def put(x, y, z, old, new=None, kind=None):
        q = z-oz, y-low, x-ox
        if not all(0 <= j < k for j, k in zip(q, A.shape)):
            raise ValueError(('ma149 bounds', x,y,z))
        now = int(A[q])
        if new and now == sid(new):
            return
        if now != sid(old) or q in ops:
            raise ValueError(('ma149 mismatch', x,y,z,now,old))
        if new:
            ops[q] = sid(new)
            totals[kind] += 1

    # 样1203及书00005462在第二门纵界与北凸短屋之间同见土色带。
    # 止于两条原脚路以北，保留南北两端回转和原机位以西一格。
    toe = ((84,85),(83,86),(82,86),(82,86),(82,87),(83,87),
           (83,87),(84,87),(84,87),(85,87),(85,87),(86,87),(86,86))
    for z, (a,b) in enumerate(toe, 2535):
        for x in range(a, b+1):
            put(x, 68, z, 'grass_block', 'dirt', 'foot')
            # 不另砌路。以三块低石消解方格整级边缘，系游戏内的取平。
            top='mossy_cobblestone_slab' if z in (2535,2547) else 'grass_block'
            put(x, 69, z, 'air', top, 'foot')
    for x,z in ((83,2537),(86,2539),(84,2541),(86,2544)):
        put(x,70,z,'air','grass','foot')

    ns = 'dark_oak_fence[north=true,south=true]'
    # 贴栏纵放原来的三槽、一桶、一束。桶水仍为炼药锅方块状态。
    for a,b,c,x,t in BAYS:
        side = 'west' if x == a else 'east'
        fence = a-1 if x == a else b+1
        for j in range(c-1,c+2):
            put(j,69,2552,'spruce_stairs[facing=south]','air','feed')
        put(c,69,2553,'water_cauldron[level=3]','air','feed')
        put(c+1,69,2553,'hay_block','air','feed')
        for z in (2552,2553,2554):
            put(x,69,z,'air',f'spruce_stairs[facing={side}]','feed')
        put(x,69,2555,'air','water_cauldron[level=3]','feed')
        put(x,69,2556,'air','hay_block','feed')
        # 草束是实心块，保留纵向栏的自动接榫方向。
        contact = 'east' if side == 'west' else 'west'
        put(fence,69,2556,ns,f'dark_oak_fence[north=true,south=true,{contact}=true]','rail')
        if c+1 == b:
            put(b+1,69,2553,'dark_oak_fence[north=true,south=true,west=true]',ns,'rail')
        # 旧栏尽头的木栅穿过整块铺石。下格归台沿，上格保留接柱。
        put(fence,69,2560,'dark_oak_fence[north=true,south=true,east=true,west=true]',
            'andesite','paving')
        put(fence,70,2560,ns)
        for u in (t,t+1):
            put(u,69,2560,'andesite')
            put(u,68,2559,'grass_block')
            put(u,69,2559,'air','andesite_slab','step')

    for key, value in ops.items():
        A[key] = value
    return totals

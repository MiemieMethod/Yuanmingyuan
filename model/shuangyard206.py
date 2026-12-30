"""R206 井院南隔收坡，双佳斋南贴间夹格及平台栏。只动最终实格。"""
COURT = [('lake','双佳斋西北值房院',893,1932),('lake','双佳斋',919,1919)]
RETURN = [('lake','双佳斋南贴间东夹格与阶沿',922,1931)]


def layout():
    cells = {}
    stone, edge = 'stone_bricks', 'smooth_stone'
    wall, tile = 'white_terracotta', 'deepslate_tiles'
    cap = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    grass = 'grass_block[snowy=false]'
    timber = 'stripped_spruce_log[axis=y]'

    def put(x,y,z,block,old='air',phase=0):
        if (x,y,z) in cells:
            raise ValueError(('R206 重复',x,y,z))
        cells[x,y,z] = phase,old,block

    # 024-2 横线到坡脚，坡顶和房后小路不动。
    for x in (890,891,892):
        for y,b in enumerate((stone,wall,wall,wall,tile,cap),69):
            put(x,y,1932,b)
        for z in (1931,1933):
            put(x,73,z,cap)

    # 晚图平台库房。栏沿形式取绢本，延续及北侧推拟，原平台外缘留一格。
    across='mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
    along='mangrove_fence[east=false,north=true,south=true,waterlogged=false,west=false]'
    lip='polished_granite_slab[type=bottom,waterlogged=false]'
    for z in (1910,1928):
        for x in range(913,926):
            put(x,78,z,'smooth_quartz' if x in (913,919,925) else across,lip)
    for x in (913,925):
        for z in range(1911,1928):
            put(x,78,z,'smooth_quartz' if z in (1915,1919,1923) else along,lip)

    # 南端横线以低石沿落地，退旧步道一格。保留两股原阶和中路。
    for x in (915,919,920,921):
        for z in range(1934,1937):
            put(x,68,z,stone if x in (915,921) else edge,grass,1)
    for x in (915,921):
        for z in range(1934,1937):
            put(x,69,z,'stone_brick_slab[type=bottom,waterlogged=false]',phase=1)

    # 南贴间、红线改墙夹着两格。借西房山墙和东侧旧墙压瓦，向南收一格。
    # 补短面可入，不动井门，原小间与主屋间不开穿堂。
    for z in (1929,1930,1931,1932):
        for x in (922,923):
            if z>1929:
                tread = 'stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
                block = tread if z==1932 and x==922 else edge
                put(x,69,z,block,phase=1)
        if z in (1929,1932):
            for y in (70,71,72):
                put(923,y,z,timber,phase=1)
        put(922,73,z,'dark_oak_log[axis=z]',phase=1)
        put(922,74,z,tile,phase=1)
    put(922,73,1933,cap,phase=1)
    return cells


def apply(A,low,ox=0,oz=0,sid=None,phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x,y,z),(group,old,new) in layout().items():
        if phase is not None and phase!=group:
            continue
        q=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(q,A.shape)):
            raise ValueError(('R206 超窗',x,y,z))
        v=int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R206 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)

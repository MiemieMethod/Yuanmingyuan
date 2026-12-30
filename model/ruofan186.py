"""若帆之阁东段。最后六处山脚石依成品地形收边，不经分区扩岸。"""
from blockstates import sid, string


def apply(A, low, ox=0, oz=0):
    """在原有屋廊、轩西开口和岸上落脚。先核全部原格，再写入。"""
    edits = {}

    def put(x, y, z, before, after):
        key = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R186 window', x, y, z))
        v = int(A[key])
        if key in edits or v != sid(before) or v == sid(after):
            raise ValueError(('R186 anchor', x, y, z, string(v), before, after))
        edits[key] = sid(after)

    # 样1203、书00005462。堂东短厅嵌在两段廊之间。沿用旧柱线和三格净路，
    # 廊枋上收至厅檐，保留两侧原开口。上枋、短托与压瓦按本处现有做法推拟。
    for x in (2465, 2481):
        for z in range(191, 196):
            cap = z in (191, 195)
            put(x, 81, z, 'deepslate_tile_slab' if cap else 'air', 'dark_oak_log[axis=z]')
            if x == 2481 and cap:
                put(x, 82, z, 'air', 'deepslate_tiles')
        for z, face in ((192, 'north'), (194, 'south')):
            put(x, 79, z, 'air', 'spruce_stairs[half=top,facing='+face+']')
    for x in (2466, 2480):
        for z in (189, 190, 196, 197):
            put(x, 80, z, 'air', 'stripped_spruce_log[axis=z]')
    for z in (189, 197):
        put(2473, 82, z, 'deepslate_tile_slab[type=top]', 'deepslate_tiles')

    # 平廊段。原侧坡下半瓦与上瓦斜邻，补实外瓦并在空列接檩。东折只收北坡。
    for start, stop, h in ((2441, 2445, 88), (2452, 2455, 82), (2462, 2464, 76),
                           (2482, 2489, 76), (2495, 2497, 71)):
        for x in range(start, stop+1):
            for e, z in ((191, 192), (195, 194)):
                put(x, h+5, e, 'deepslate_tile_slab', 'deepslate_tiles')
                put(x, h+5, z, 'air', 'dark_oak_log[axis=x]')
    for x in range(2498, 2502):
        put(x, 76, 191, 'deepslate_tile_slab', 'deepslate_tiles')
        put(x, 76, 192, 'air', 'dark_oak_log[axis=x]')
    for z in (194, 195):
        put(2498, 76, z, 'deepslate_tile_slab', 'deepslate_tiles')

    # 湛虚翠轩西山原留三格门，台面比门外高两格。按对侧石阶做窄踏，
    # 收在现成台明的两端之间，不增洞，不把廊下坐凳和前溪水阶改作西门。
    for z in range(218, 223):
        edge = z in (218, 222)
        for x in (2503, 2504):
            put(x, 68, z, 'grass_block', 'stone_bricks')
            if x == 2504:
                put(x, 69, z, 'air', 'stone_bricks')
            put(x, 69+(x-2503), z, 'air',
                'polished_andesite' if edge else 'stone_brick_stairs[facing=east]')

    # 实岸原石间短落差。旧岩削半级三处，补两块半石和一块整石。
    # 原水、岸线、山顶均不动。这是沿天然岸脚的游人落脚，不当作图示石路。
    put(2459, 69, 236, 'andesite', 'andesite_slab')
    put(2464, 69, 236, 'air', 'stone_slab')
    put(2466, 70, 236, 'cobblestone', 'cobblestone_slab')
    put(2467, 69, 236, 'air', 'cobblestone')
    put(2467, 69, 235, 'air', 'andesite_slab')
    put(2467, 69, 233, 'stone', 'stone_slab')
    for key, value in edits.items():
        A[key] = value
    return len(edits)

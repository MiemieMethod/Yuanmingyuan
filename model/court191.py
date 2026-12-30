"""武圣祠东院。样1203、书00005462的东侧并线与南墙短框。仅操作合成实格。"""


def plan():
    p = {}
    tile = 'deepslate_tiles'
    half = 'deepslate_tile_slab'
    top = 'deepslate_tile_slab[type=top]'
    beam = 'dark_oak_log[axis=x]'
    cross = 'dark_oak_log[axis=z]'
    stone = 'polished_andesite'
    brick = 'stone_bricks'
    clay = 'white_terracotta'
    leaf = 'spruce_leaves[distance=7,persistent=true,waterlogged=false]'

    def put(x, y, z, new, old='air'):
        if old != new:
            assert (x, y, z) not in p
            p[x, y, z] = old, new

    # 东跨院东墙 X2876 与小院西缘 X2880 之间保留三格行走面。
    # 北端收在祠院本身的墙脚 Z144，不动更北的园垣。南端抵别院北房西北角柱。
    course = {(2880, z) for z in range(144, 178)} | {(x, 144) for x in range(2877, 2880)}
    for x, z in sorted(course):
        put(x, 68, z, brick, 'grass_block')
        put(x, 69, z, brick)
        for y in range(70, 73):
            put(x, y, z, clay)
        put(x, 73, z, tile, half if (x, z) in ((2877, 144), (2880, 177)) else 'air')
        if z != 177:
            put(x, 74, z, half)
    put(2880, 75, 177, cross)
    edges = {(x, z) for x in range(2877, 2881) for z in (143, 145)}
    edges.update((x, z) for x in (2879, 2881) for z in range(144, 178))
    for x, z in sorted(edges - course - {(2877, 145)}):
        put(x, 73, z, half)

    # 南墙短框：原通口、门枕、收扇不移，北出一间，东留一窄肩。短框不另安牌。
    # 西侧旧门顶移去的地方，接回原墙瓦面。只收与新檐相交的枝梢。
    for x in range(2856, 2865):
        put(x, 74, 191, 'air', top)
        put(x, 74, 187, 'spruce_planks' if x in (2858, 2861, 2864) else 'air', top)
    put(2857, 73, 189, tile, beam)
    put(2857, 74, 189, half, tile)
    for z in (188, 190):
        put(2857, 74, z, 'air', tile)
    for x in range(2857, 2864):
        put(x, 75, 189, tile if x >= 2858 else 'air', 'polished_deepslate_slab')
    for x in range(2858, 2865):
        for z in range(185, 190):
            if x not in (2859, 2860, 2861):
                prev = brick if x in (2858, 2862) and z >= 187 else 'coarse_dirt'
                put(x, 68, z, brick if x in (2858, 2864) or z == 189 else stone, prev)
        put(x, 73, 185, beam)
        put(x, 73, 189, beam, beam if x < 2864 else tile)
        put(x, 74, 185, beam, leaf if x >= 2864 else 'air')
        put(x, 74, 189, beam, tile if x < 2864 else half)
        put(x, 75, 185, tile, leaf if x >= 2863 else 'air')
        if x == 2864:
            put(x, 75, 189, tile)
        support = x in (2858, 2861, 2864)
        if support:
            put(x, 73, 187, cross)
        for z in (186, 188):
            prior = ('dark_oak_stairs[facing=south,half=top]' if x in (2858, 2862) else half) if z == 188 else 'air'
            put(x, 73, z, cross if support else 'air', prior)
            put(x, 74, z, 'spruce_planks' if x in (2858, 2864) else 'air',
                tile if z == 188 and x < 2864 else 'air')
            put(x, 75, z, tile)
            put(x, 76, z, half)
        put(x, 75, 187, beam)
        put(x, 76, 187, tile)
        put(x, 77, 187, 'polished_deepslate_slab')
        put(x, 74, 184, tile, {2863: leaf, 2864: 'spruce_wood'}.get(x, 'air'))
        put(x, 74, 190, tile, tile if x < 2864 else 'air')
        if support:
            put(x, 73, 184, 'dark_oak_stairs[facing=south,half=top]', 'spruce_wood' if x == 2864 else 'air')
        put(x, 73, 190, 'dark_oak_stairs[facing=north,half=top]' if support or x == 2862 else 'air',
            'dark_oak_stairs[facing=north,half=top]' if x in (2858, 2862) else half)
    for x, z in ((2858, 185), (2864, 185), (2864, 189)):
        put(x, 69, z, stone, brick if z == 189 else 'air')
        for y in (70, 71, 72):
            put(x, y, z, 'stripped_dark_oak_log', clay if z == 189 else 'air')
    for x, z in ((2858, 186), (2864, 186), (2864, 187), (2864, 188)):
        put(x, 69, z, brick)
        put(x, 70, z, brick)
        put(x, 71, z, clay)
        put(x, 72, z, clay)

    # 两段北屋各在自身面宽内接前后檐。后墙压顶由半砖补全，山缝不搭廊。
    for west, east in ((2798, 2810), (2817, 2831)):
        for x in range(west, east + 1):
            put(x, 74, 144, tile, half)
            put(x, 75, 144, beam)
            put(x, 75, 152, beam)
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
            raise ValueError(('武圣祠东院底图改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

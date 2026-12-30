"""廓然大公山外连院。西院浅披与东院折墙，北房西侧的浅框不另署名。"""


def plan():
    cells = {}

    def put(x, y, z, old, new):
        if (x, y, z) in cells:
            raise ValueError(('重复落点', x, y, z))
        cells[x, y, z] = old, new

    # 样1203与书00005462在西北角均有浅于北房的短记。
    # 借原北墙与山墙。按两小跨南敞低披表达，分跨、柱梁高度与材料推拟。
    posts = (2100, 2104, 2109)
    for x in range(2100, 2110):
        for z in (990, 995):
            if x in posts:
                if x != 2109:
                    put(x, 74, z, 'air', 'andesite')
                for y in (75, 76):
                    put(x, y, z, 'air', 'stripped_spruce_log')
            put(x, 77, z, 'air', 'dark_oak_log[axis=x]')
            if z == 990:
                put(x, 78, z, 'air', 'spruce_log[axis=x]')
        if x in posts:
            for z in range(991, 995):
                put(x, 77, z, 'air', 'spruce_log[axis=z]')
        if x != 2109:
            put(x, 73, 995, 'coarse_dirt', 'polished_andesite')
    # 西梢低槛，上留采光，檐前不设门槛。北墙瓦帽不拆。
    for z in range(991, 995):
        put(2100, 74, z, 'air', 'stone_bricks')
        put(2100, 75, z, 'air', 'spruce_planks')
        if z in (991, 994):
            put(2100, 76, z, 'air', 'spruce_stairs[facing=%s,half=top]' %
                ('north' if z == 991 else 'south'))
    for x in range(2099, 2110):
        for z in range(990, 997):
            if z in (990, 991):
                put(x, 79, z, 'air', 'deepslate_tile_slab' if z == 991 else 'polished_deepslate')
                if z == 991:
                    put(x, 78, z, 'air', 'spruce_planks')
            elif z == 992:
                put(x, 78, z, 'air', 'deepslate_tile_stairs[facing=north]')
            elif z in (993, 994):
                put(x, 78, z, 'air', 'deepslate_tiles')
            else:
                put(x, 78, z, 'air', 'deepslate_tile_slab')
    # 三排内向，保留三座明间中三格和灯下视线。门边立框，内侧以贴墙木板示收扇。
    for x, z, dx, dz in ((2119, 996, 0, 1), (2103, 1006, 1, 0), (2118, 1015, 0, -1)):
        for i in range(-2, 3):
            a, b = x + dz * i, z - dx * i
            if abs(i) == 1:
                facing = ('east' if dz*i > 0 else 'west') if dz else ('north' if i > 0 else 'south')
                put(a, 78, b, 'air', 'dark_oak_stairs[half=top,facing=' + facing + ']')
            elif abs(i) == 2:
                put(a, 78, b, 'air', 'stripped_dark_oak_log')
                for y in (75, 76, 77):
                    put(a, y, b, 'air', 'stripped_dark_oak_log')
                    put(a - dx, y, b - dz, 'air', 'spruce_planks' if y == 76 else 'dark_oak_planks')

    # 东院北墙东折处比东台基北出一格。墙下原空五格，照西端旧台明接实。
    # 紧贴旧东台的盲缝没有出路。保留北侧山脚和旧径，墙身、门扇及墙帽不移。
    for x in range(2163, 2170):
        put(x, 68, 1011, 'grass_block', 'dirt')
        for y in range(69, 74):
            material = 'dirt' if y <= 70 else 'andesite' if y <= 72 else 'smooth_stone'
            put(x, y, 1011, 'air', material)
    return cells


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string
    changed = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(sid(material))
        if old == new:
            continue
        if old != sid(expected):
            raise ValueError(('南山坳房檐或门下已有异物', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

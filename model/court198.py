"""R198，含韵斋东夹院北房东端的小框和前一横。仅在 lay62 末段调用。"""

PANES = [('north', '东夹院北房东小间', 1867, 574)]


def plan():
    # 故宫书00004286与样039-1。借北房东山和现夹墙，绝不打通外侧夹道。
    # 南面、矮卷顶和半步高差按原有檐下空间推拟。
    up = 'stripped_spruce_log[axis=y]'
    tie = 'dark_oak_log[axis=x]'
    rail = 'dark_oak_log[axis=z]'
    tile = 'deepslate_tiles'
    cap = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    foot = 'smooth_stone'
    wall = 'white_terracotta'
    cells = {}

    def place(x,y,z,material,old='air'):
        assert (x,y,z) not in cells and old != material
        cells[x,y,z] = old, material

    # X1866原有石边，X1869原有粉墙。小间仅补两列落地面，北端平齐旧檐柱。
    for z in range(570,575):
        for x in (1867,1868):
            place(x,69,z,foot if z in (570,574) else 'spruce_planks')
        if z in (570,574):
            for x in (1866,1868):
                place(x,70,z,foot)
                for y in range(71,74):
                    place(x,y,z,up)
            if z==570:
                for y in range(70,74):
                    place(1867,y,z,wall if y>70 else 'stone_bricks')
            else:
                place(1867,73,z,tie)
            for x in (1866,1867,1868):
                place(x,74,z,tie)
        else:
            for x in (1866,1867,1868):
                place(x,74,z,rail)
        # 原墙起山，保留外侧墙体与夹巷顶。西端先贴主屋既有瓦口。
        place(1869,74,z,wall,cap)
        for x in range(1866,1870):
            if x!=1866 or z!=570:
                place(x,75,z,tile)
            if z in (571,572,573) and (x!=1866 or z==573):
                place(x,76,z,'polished_deepslate' if z==572 else tile if x==1866 else cap)
    for z in (569,575):
        for x in range(1866,1869):
            if x==1866 and z==569:
                continue
            place(x,75,z,cap)

    # 短墙取北房前柱分缝，开口朝院。门上枋两端在短壁上，槛与旧草面齐平。
    # 仅在门和附间之间落石，不沿墙增造有顶长廊。
    for z in range(575,581):
        place(1867,68,z,foot if z in (575,579) else 'andesite',
              'grass_block[snowy=false]')
    place(1867,69,575,'andesite_slab[type=bottom,waterlogged=false]')
    place(1868,69,579,'stone_bricks')
    for x in (1866,1868):
        place(x,70,579,foot)
        for y in (71,72):
            place(x,y,579,wall)
    for x in (1866,1867,1868):
        place(x,73,579,tie)
        place(x,74,579,cap)
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(resolve(material))
        if old == new:
            continue
        if old != resolve(expected):
            raise ValueError(('东夹院北房小间原态不符', x, y, z, old, expected))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)

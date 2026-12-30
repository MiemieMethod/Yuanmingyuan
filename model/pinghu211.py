"""平湖秋月嘉庆改建后三卷交界及正殿东北院。样1704、1203取轮廓。
卷间铺板、托枋、瓦肩填实为按现有屋架收口的推拟，不改匾与屋顶外轮廓。
"""
PANES = [('north', '平湖秋月正殿', 2413, 740),
         ('north', '平湖秋月正殿', 2444, 740),
         ('north', '平湖秋月正殿', 2413, 771),
         ('north', '平湖秋月正殿', 2444, 771),
         ('north', '正殿东北院', 2524, 680),
         ('north', '正殿东北院', 2540, 703)]

NAMES = {
    0: 'air',
    16: 'spruce_planks',
    150: 'dark_oak_log[axis=z]',
    7140: 'stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]',
    23274: 'deepslate_tiles',
    23356: 'deepslate_tile_slab[type=top,waterlogged=false]',
    23358: 'deepslate_tile_slab[type=bottom,waterlogged=false]',
}


def plan():
    out = {}
    for z in (742, 756):
        # 内缝两边同高，收去叠入殿心的北阶，原外门踏跺不动。
        for x in range(2425, 2432):
            out[x,69,z] = NAMES[7140], NAMES[16]
        for x in range(2412, 2445):
            out[x,76,z] = NAMES[23358], NAMES[23274]
        for x in (2412, 2444):
            for k in (z-2, z-1):
                out[x,74,k] = NAMES[0], NAMES[150]

    # 三个卷顶两端瓦肩，同一踏步状山线，填上半瓦下明缝，原通廊不动。
    for center in (736, 750, 764):
        for x in (2412, 2444):
            for dz in (-5, -3, -1, 1, 3, 5):
                out[x,78-abs(dz)//2,center+dz] = NAMES[23356], NAMES[23274]

    # 西墙只收瓦头到北房西南柱，底下仍通。两屋各自合山，不接成长廊。
    out[2509,72,685] = NAMES[23358], NAMES[23274]
    out[2509,73,685] = NAMES[0], NAMES[23358]
    for x in (2510, 2538):
        for dz, y in ((-4,76), (-2,77), (0,78), (2,77), (4,76)):
            out[x,y,680+dz] = NAMES[23356], NAMES[23274]
    for x in (2535, 2543):
        for z in (699, 700, 702, 703):
            out[x,75,z] = NAMES[23356], NAMES[23274]
    return out


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        if not (0 <= z-oz < A.shape[0] and 0 <= y-low < A.shape[1] and 0 <= x-ox < A.shape[2]):
            raise IndexError((x,y,z))
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('平湖秋月原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

"""西峰秀色西踏跺。落在最后的合成岸上，保留西河、洲桥和正身。"""


def plan():
    p = {}
    def put(x, y, z, old, new):
        if old != new:
            assert (x, y, z) not in p
            p[x, y, z] = (old, new)

    # 书00004286，短排在明间轴上，两侧有夹边。水下深度与面材为表现。
    step = 'polished_andesite_stairs[facing=east]'
    wet = 'polished_andesite_stairs[facing=east,waterlogged=true]'
    face = 'polished_andesite'
    for z in range(590, 594):
        # 原来南四列向河里突出一格，回收到北半原岸，不向外加石。
        put(1744, 66, z, face, 'air')
        put(1744, 65, z, 'dirt', 'water')
        put(1744, 64, z, 'dirt', 'gravel' if z in (590, 593) else 'clay')
    for z in range(587, 594):
        side = z in (587, 593)
        # 末级在原岸内含水，以上两格宽平踏可转身，顶平台接敞轩旧阶。
        put(1745, 64, z, 'dirt', 'stone')
        put(1745, 65, z, 'dirt', 'andesite' if side else wet)
        put(1745, 66, z, 'dirt' if z == 587 else face, face if side else 'air')
        if z == 587:
            put(1745, 67, z, 'grass_block', 'air')
        for x in (1746, 1747):
            put(x, 65, z, 'dirt', 'andesite')
            put(x, 66, z, 'dirt' if z == 587 else 'andesite',
                face if x == 1747 or side else step)
            was = 'dirt' if z == 587 else step if x == 1746 and 589 <= z <= 592 else face
            put(x, 67, z, was, 'andesite_slab' if side else 'air')
            if z == 587:
                put(x, 68, z, 'grass_block', 'air')
        for x in (1748, 1749, 1750):
            if z == 587:
                put(x, 66, z, 'dirt', 'andesite')
            put(x, 67, z, 'dirt' if z == 587 else 'andesite',
                (face if side else step) if x == 1748 else 'andesite')
            was = 'grass_block' if z == 587 else step if x == 1748 and 589 <= z <= 592 else face
            put(x, 68, z, was, ('andesite_slab' if side else 'air') if x == 1748
                else step if x == 1749 and not side else face)
        # 正身出阶原压草，改两排坐脚，保留 Y69 以上构件。
        for x in (1751, 1752):
            put(x, 68, z, 'grass_block', 'stone')

    # 双肩原两列几乎齐长的杂石顶。近踏口缓退，其余沿自然岸脚。
    for z, x0, mats in (
        (585, 1747, ('cobblestone', 'tuff', 'stone')),
        (586, 1745, ('stone', 'coarse_dirt', 'mossy_cobblestone', 'tuff', 'stone')),
        (595, 1744, ('andesite', 'andesite', 'stone', 'stone', 'tuff')),
        (596, 1745, ('andesite', 'tuff', 'tuff', 'stone')),
    ):
        for x, mat in enumerate(mats, x0):
            put(x, 67, z, mat, 'grass_block' if x >= 1747 else 'gravel')
    for x in (1745, 1746, 1747):
        put(x, 68, 594, 'andesite' if x == 1746 else 'grass_block', 'air')
        put(x, 67, 594, 'dirt', 'gravel' if x == 1745 else 'grass_block')

    # 以桥南旧路、轩西踏口和南冈脚现成岔口为界。脚高不动，不挖坡。
    trail = set()
    for start, stop, x in ((567, 575, 1752), (575, 586, 1751),
                           (586, 586, 1750), (594, 598, 1750), (598, 605, 1751),
                           (605, 616, 1752), (616, 621, 1753), (621, 624, 1754),
                           (624, 631, 1755), (631, 635, 1756)):
        trail.update((x,z) for z in range(start, stop+1))
    for z, lo, hi in ((567,1752,1753), (566,1753,1753), (565,1753,1754),
                      (564,1754,1755), (563,1755,1756), (562,1756,1758),
                      (561,1758,1760), (560,1760,1762)):
        trail.update((x,z) for x in range(lo,hi+1))
    # 登记机位原草地保留，与台西口错开。
    trail.difference_update((1751,z) for z in range(578,581))
    trail.update((1752,z) for z in range(577,582))
    for x,z in sorted(trail):
        put(x, 68, z, 'grass_block', 'packed_mud' if (x*3+z)%7 in (1,5) else 'coarse_dirt')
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
            raise ValueError(('西峰秀色西阶底图改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

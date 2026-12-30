"""一堂和气东院。将误接东厢的墙尾退回自得轩东南角，墙脚取原土岗各段实高。"""

PANES = [('north', '西峰秀色东院弧墙', x, z)
         for x, z in ((1933, 560), (1964, 560), (1953, 591), (1953, 622))]


def _trace(*nodes):
    for (x, z), (a, b) in zip(nodes, nodes[1:]):
        n = abs(x-a) + abs(z-b)
        assert (a == x) ^ (b == z)
        for i in range(1, n+1):
            yield x + (a-x)*i//n, z + (b-z)*i//n


def plan():
    air = 'air'
    base, lime, cap = 'stone_bricks', 'white_terracotta', 'polished_deepslate'
    timber = 'stripped_spruce_log[axis=y]'
    step = 'andesite_slab[type=bottom,waterlogged=false]'
    wall = (base, lime, lime, lime, cap)
    cells = {}

    def put(x, y, z, mat, old=air):
        assert (x, y, z) not in cells
        cells[x, y, z] = old, mat

    # 故宫书00004286、样039-1。东厢以东是断续石脚。旧收头误沿石纹向西。
    for x, z in _trace((1955,578),(1951,578),(1951,583),(1947,583),(1947,588),(1939,588)):
        for y, mat in enumerate(wall, 69):
            put(x, y, z, air, mat)

    # 北房至东弧中段沿用。南半绕北小室和东台，接轩东南角原墙，不削东冈。
    # 按原脚逐段抬压顶。两级落差处分两段收坡，不用角碰角的悬瓦。
    for x, z in _trace((1955,578),(1959,578),(1959,580),(1962,580),(1962,582),
                       (1964,582),(1964,585),(1965,585),(1965,597),(1966,597),
                       (1966,599),(1967,599),(1967,608),(1965,608),(1965,610),
                       (1964,610),(1964,612),(1962,612)):
        ground = (70 if x == 1967 and z >= 600 or (x, z) == (1966, 608)
                  else 69 if x >= 1966 or x == 1959 or (x, z) == (1960, 580)
                  else 68)
        height = 6 if (x == 1965 and z in (608,609,610)) or z >= 610 else 5
        for i in range(1, height+1):
            put(x, ground+i, z, base if i == 1 else cap if i == height else lime)

    # 原门按山脚穿行的小路存中六格。旧长枋下两端各补倚柱与短垛，门宽推拟。
    for z in (545, 546, 553, 554):
        for y, mat in enumerate(wall, 69):
            put(1950, y, z, timber if z in (546, 553) else mat)

    # 门中现为九格草缝，旧斜路两端均落在 Y68。承两边铺色，不改山高或门外干路。
    for x in range(1946, 1955):
        for z in (549, 550):
            mat = ('smooth_stone' if x == 1950 else 'polished_andesite' if x in (1949,1951)
                   else 'andesite' if (x+z)%3 else 'stone')
            put(x, 68, z, mat, 'grass_block[snowy=false]')
    for x, z in ((1946,551),(1947,551),(1953,548),(1954,548)):
        put(x, 68, z, 'andesite', 'grass_block[snowy=false]')

    # 东厢北山外短石分两折，中留石隙走向北檐。不把内石纹再连成一堵夹墙。
    for x, z, h in ((1939,578,1),(1939,579,2),(1940,579,3),(1940,580,1),
                    (1950,579,1),(1950,580,2),(1951,580,3),
                    (1951,581,2),(1952,581,1),(1952,582,2),(1953,582,1),
                    (1953,583,1),(1962,586,1),(1963,586,2),(1963,587,1),
                    (1964,587,3),(1964,588,2)):
        for j in range(1,h+1):
            # 在撤除的旧墙趾上归并为一次实差。
            key = x, 68+j, z
            mat = ('andesite','tuff','stone')[(x+z+j//2)%3]
            if key in cells:
                before, after = cells[key]
                assert after == air
                cells[key] = before, mat
            else:
                put(*key, mat)
        if h == 2 and x != 1951:
            put(x, 69+h, z, step)

    # 北房东檐、东廊口及自得轩北阶，原整级外各出一半踏，不替换原踏步。
    for x, z in ((1918,551),(1918,552),(1918,553),(1927,564),(1927,565),
                 (1955,587),(1956,587),(1957,587)):
        put(x, 69, z, step)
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
            raise ValueError(('西峰东院弧墙原格不合', x, y, z, old, expected))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)

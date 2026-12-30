"""北远山村，课农轩东夹院。仅改样040-1两组院石、临溪小口干岸一侧。"""

PANES = [('north', '课农轩东弯墙下散石', 2150, 313),
         ('north', '课农轩东村舍', 2181, 321),
         ('north', '北岸三间临溪屋', 2181, 352)]


def plan():
    cells = {}
    step = 'andesite_slab[type=bottom,waterlogged=false]'
    grass = 'grass_block[snowy=false]'

    def put(x, y, z, after, before='air'):
        assert (x, y, z) not in cells and before != after
        cells[x, y, z] = before, after

    def group(rows):
        # h 是露出地表的半格数。基块埋一皮，整格相咬，上半踏不托空。
        for x, z, h in rows:
            types = ('andesite', 'tuff', 'stone')
            put(x, 68, z, types[(x+z) % 3], grass)
            for i in range(h//2):
                put(x, 69+i, z, types[(x+z+i//2+1) % 3])
            if h % 2:
                put(x, 69+h//2, z, step)

    # 西端红笔分落圆记的北、东、南，圆记自身留土。Z313保留旧路。
    group([(2151,307,1),(2152,307,3),(2153,307,2),(2153,308,1),
           (2154,309,3),(2154,310,2),(2155,310,1),
           (2150,310,1),(2151,311,2),(2152,311,1),(2153,311,3),
           (2153,312,1),(2156,311,2),(2157,312,1),
           (2161,314,1),(2162,314,3),(2162,315,2)])

    # 西配房北山外两小簇。墨笔大石以现存南脚为下沿，分股向北。
    # 西股与房门间留走道，Z331东西口与X2184南北路不动。
    group([(2170,327,1),(2171,327,3),(2171,328,1),(2172,328,2),
           (2174,328,1),(2175,328,2),(2175,329,3),(2176,329,1)])
    group([(2182,326,1),(2180,327,2),(2181,327,5),
           (2182,327,4),(2183,327,1),(2181,328,3),(2182,328,6),
           (2183,328,3),(2181,329,1),(2182,329,4),(2182,330,2),
           (2183,330,1),(2181,332,2),(2182,332,3),(2183,332,1),
           (2181,333,5),(2182,333,2),(2181,334,4),
           (2182,334,1),(2181,335,1),(2180,335,2)])

    # 踏口向溪，内收在旧石基上。Z353为最后的干岸格，水面及水下绝不外扩。
    # 中三列脚高从69经五次半级到66.5。级数和材质据实格高差推拟。
    for x in (2181, 2182, 2183):
        put(x, 68, 349, step, 'andesite')
        put(x, 68, 350, 'air', 'polished_andesite')
        put(x, 67, 350, 'gravel', 'dirt')
        put(x, 68, 351, 'air', 'gravel')
        put(x, 67, 351, step, 'stone_bricks')
        put(x, 68, 352, 'air', 'gravel')
        put(x, 67, 352, 'air', 'stone_bricks')
        put(x, 66, 352, 'andesite', 'stone_bricks')
        put(x, 68, 353, 'air', 'gravel')
        put(x, 67, 353, 'air', 'stone_bricks')
        put(x, 66, 353, step, 'mossy_stone_bricks')
    for x in (2180, 2184):
        put(x, 68, 350, 'tuff' if x==2180 else 'andesite', 'polished_andesite')
        put(x, 68, 351, step if x==2180 else 'tuff', 'mossy_cobblestone')
        put(x, 68, 352, 'air', 'mossy_cobblestone')
        put(x, 67, 352, 'tuff' if x==2180 else 'andesite', 'stone_bricks')
        put(x, 68, 353, 'air', 'mossy_cobblestone')
        put(x, 67, 353, step if x==2184 else 'andesite', 'mossy_stone_bricks')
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
            raise ValueError(('课农轩东院或临溪小口原格不合', x, y, z, old, expected))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)

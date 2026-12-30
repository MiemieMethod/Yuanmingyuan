"""三处旧额按方位及间数暂系旧屋。仅写可整体撤回的陈设，不动屋架、旧额和道路。"""
PANES = [('enclosure', '爽籁居', 2427, 225),
         ('enclosure', '君子轩', 2879, 698),
         ('enclosure', '山水乐', 2726, 741)]

NAMES = {
    0: 'air', 16: 'spruce_planks', 163: 'stripped_spruce_log[axis=y]',
    11058: 'dark_oak_slab[type=top,waterlogged=false]',
    11060: 'dark_oak_slab[type=bottom,waterlogged=false]',
    11070: 'bamboo_slab[type=top,waterlogged=false]',
    11072: 'bamboo_slab[type=bottom,waterlogged=false]',
    11651: 'bamboo_fence[east=true,north=false,south=false,waterlogged=false,west=true]',
    12810: 'bamboo[age=1,leaves=none,stage=0]',
    12812: 'bamboo[age=1,leaves=small,stage=0]',
    12814: 'bamboo[age=1,leaves=large,stage=0]',
    12815: 'bamboo[age=1,leaves=large,stage=1]',
    12816: 'potted_bamboo',
    18365: 'lantern[hanging=false,waterlogged=false]',
}


def plan():
    cells = {}
    def put(x, y, z, k):
        if (x, y, z) in cells:
            raise ValueError((x, y, z))
        cells[x,y,z] = (NAMES[0], NAMES[k])

    # 堂南三间。西次间临窗小案、东次间休息榻，门前旧凳上方加卷帘下缘。
    for x in range(2419, 2422):
        put(x, 71, 227, 11058 if x == 2420 else 16)
    put(2419, 72, 227, 18365)
    put(2422, 71, 226, 11060)
    for x in range(2432, 2436):
        put(x, 71, 227, 11060 if x < 2435 else 16)
    put(2435, 72, 227, 12816)
    for a in (2418, 2432):
        for x in range(a, a+5):
            put(x, 74, 230, 11070)

    # 南轩两翼外，留出阶前十一格原铺地与侧向空隙。竹篱及篱内种竹据诗。
    for s in (-1, 1):
        end, front = (12, 707) if s < 0 else (10, 706)
        for i in range(6, end+1):
            x = 2879 + s*i
            put(x, 69, front, 163 if i in (6,end) else 11651)
            put(x, 70, front, 11072)
        clump = (((6,706,5),(7,705,7),(9,706,6),(10,705,8),(12,706,5))
                 if s < 0 else ((6,705,5),(7,705,7),(9,705,6),(10,705,5)))
        for i,z,h in clump:
            x = 2879 + s*i
            for j in range(h):
                put(x, 69+j, z, (12815 if j == h-1 else 12814 if j == h-2
                                  else 12812 if j == h-3 else 12810))
    put(2873, 71, 696, 12816)
    for x in (2875,2883):
        for z in (701,702):
            put(x, 73, z, 11070)

    # 临湖短屋。北壁条案左灯右竹，南山面内侧西段设低坐，避东端过脚。两口对穿仍畅。
    for x in range(2724, 2729):
        put(x, 70, 738, 16 if x in (2724,2728) else 11058)
    put(2724, 71, 738, 18365)
    put(2728, 71, 738, 12816)
    for x in (2724,2725):
        put(x, 70, 744, 11060)
    return cells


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
            raise ValueError(('三处题名陈设原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

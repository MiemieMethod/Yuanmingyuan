"""西峰秀色临河敞轩。外山下枋据图，屋架断面和台身砌色依既有尺度概括。"""
NAME = '西峰秀色'
PANES = [('north', NAME, 1764, 574), ('north', NAME, 1764, 605)]
NAMES = {
    0: 'air',
    148: 'dark_oak_log[axis=x]',
    149: 'dark_oak_log[axis=y]',
    150: 'dark_oak_log[axis=z]',
    537: 'cut_sandstone',
    6538: 'stone_bricks',
}


def plan():
    cells = {}

    def put(x,y,z,new,old=0):
        if (x,y,z) in cells or new==old:
            raise ValueError((x,y,z))
        cells[x,y,z] = NAMES[old], NAMES[new]

    # 两道山花底下原有一层贯穿空隙，沿内柱顶续到廊枋，横承白山面。
    for g in (576,604):
        for x in (1758,1770):
            for z in range(g-1,g+2):
                put(x,78,z,150)
        for x in range(1756,1773):
            put(x,79,g,148)

    # 四缝从现有柱上大梁收向脊下，纵木顺原屋坡。八罩、檐下开口和脊瓦不动。
    for h,r in ((80,6),(82,3),(84,0)):
        for x in sorted({1764-r,1764+r}):
            for z in range(577,604):
                put(x,h,z,150)
            for z in (578,586,594,602):
                put(x,h-1,z,149)
        for z in (578,586,594,602):
            for x in range(1765-r,1764+r):
                put(x,h,z,148)

    # 绢本可见的南面台身和东阶两旁。保留原转角、阶口、压顶与河侧踏跺。
    for x in range(1755,1774):
        put(x,69,607,537,6538)
    for z in (*range(575,586),*range(595,606)):
        put(1775,69,z,537,6538)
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
            raise ValueError(('西峰秀色原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

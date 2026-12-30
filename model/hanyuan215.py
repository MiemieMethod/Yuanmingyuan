"""涵远斋前院的东西编篱。样036-1两侧对位小框，西口的弧顶参早画。
只在原柱和原篱上添构件。东口形状和顶缘压条为推拟，不占地面通道。
"""
NAME = '涵远斋'
PANES = [('north', NAME, 684, 477), ('north', NAME, 718, 477)]
NAMES = {
    0: 'air',
    163: 'stripped_spruce_log[axis=y]',
    11070: 'bamboo_slab[type=top,waterlogged=false]',
    11072: 'bamboo_slab[type=bottom,waterlogged=false]',
}


def plan():
    edits = {}
    # 冻结底 Z465、472、490 有三处竹板，补足到原柱，不加高旧篱。
    for x in (684, 718):
        for start, end in ((461, 468), (468, 476), (482, 487), (487, 493)):
            for z in range(start + 1, end):
                if z not in (465, 472, 490):
                    edits[x, 72, z] = ('air', NAMES[11072])
    # 两侧的门口本在同一横线上。比照西篱门肩与拱顶，五格穿行仍保留。
    for z in (476, 482):
        edits[718, 73, z] = ('air', NAMES[163])
    for z in (477, 481):
        edits[718, 73, z] = ('air', NAMES[11070])
    for z in range(477, 482):
        edits[718, 74, z] = ('air', NAMES[11072])
    return edits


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
            raise ValueError(('涵远斋前东篱门及两侧篱顶原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

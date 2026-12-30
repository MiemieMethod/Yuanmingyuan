"""鱼跃鸢飞北桥。绢本第二十五景的朱边下有连续浅沿，接墩处顺坡折回。
只补原板面两缘下的缺面，保持冻底三孔、纵梁、桥台和踏级。
"""
NAME = '北桥'
PANES = [('north', NAME, 1892, 288)]
NAMES = {0: 'air', 5: 'polished_diorite',
         11142: 'quartz_slab[type=top,waterlogged=false]'}
SPANS = ((274,278,68), (281,295,69), (298,302,68))


def plan():
    cells = {}
    for x in (1890,1894):
        for start,end,y in SPANS:
            for z in range(start,end+1):
                # 两头做整格回头接台、墩，中间半高收在朱边下。用色不定石种。
                cells[x,y,z] = (NAMES[0], NAMES[5 if z in (start,end) else 11142])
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
            raise ValueError(('鱼跃鸢飞北桥原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

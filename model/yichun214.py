"""宜春殿南月台外缘。沿水座原挑头接回低栏，不复作早期抱厦及其上层木栏。
内月台的石栏、御路两阶、两翼廊及桥坊均沿用原件。外缘分档和栏高为推拟。
"""
NAME = '宜春殿'
PANES = [('north', NAME, 3176, 574)]
NAMES = {
    0: 'air',
    9098: 'quartz_pillar[axis=y]',
    11142: 'quartz_slab[type=top,waterlogged=false]',
    11144: 'quartz_slab[type=bottom,waterlogged=false]',
    11167: 'smooth_quartz',
    17964: 'diorite_wall[east=none,north=low,south=low,up=false,waterlogged=false,west=none]',
    18025: 'diorite_wall[east=low,north=none,south=none,up=false,waterlogged=false,west=low]',
}


def plan():
    edits = {}
    for sign in (-1, 1):
        # 每侧从旧侧柱向南，经转角，再朝内接到桥肩。两端皆借原石，不重置。
        run = [(14, z) for z in range(572, 578)]
        run.extend((i, 577) for i in range(13, 6, -1))
        for i, z in run:
            x = 3176 + sign * i
            turn = i == 14 and z == 577
            head = i == 14 and z in (573, 576) or z == 577 and i in (8, 11, 13)
            post = turn or i == 14 and z in (573, 575) or z == 577 and i in (8, 11)
            if not head:
                edits[x, 70, z] = ('air', NAMES[11167 if turn else 11142])
            if post:
                edits[x, 71, z] = ('air', NAMES[9098])
                edits[x, 72, z] = ('air', NAMES[11144])
            else:
                edits[x, 71, z] = ('air', NAMES[17964 if i == 14 else 18025])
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
            raise ValueError(('宜春殿外台回栏原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

"""西坞南跨水小桥。绢本有跨脚横木，复用现有两排脚。只补空位。"""
NAME = '西坞南跨水小桥'
CASES = [('north', NAME, 2508, 611)]
TIE = 'spruce_slab[type=bottom,waterlogged=false]'
CAP = 'stripped_dark_oak_log[axis=x]'


def layout():
    edits = {}
    for z in (606, 615):
        # 木脚间缩作一条低枨，和上横木隔半格。止于脚内，不占三道横向过水断面。
        for x in (2507, 2508, 2509):
            edits[x,67,z] = 'air', TIE
        # 原托木上面悬空。短承木落到原托木、向外接边梁、内侧面贴原排架横木。
        for dz in (-1, 1):
            for x in (2505, 2506, 2510, 2511):
                edits[x,68,z+dz] = 'air', CAP
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('西坞南跨水小桥旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

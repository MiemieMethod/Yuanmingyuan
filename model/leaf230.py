"""九洲清晏 · 北平台房及扮戏房。门扇数与内折方向是可撤的尺度表达。"""
CASES = (('lake','同道堂北平台房',1264,2019), ('lake','同道堂扮戏房',1264,2077))


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    def leaf(wood, facing):
        return wood+'_trapdoor[facing='+facing+',half=bottom,open=true,powered=false,waterlogged=false]'

    # 同道堂北三间南口。沿内侧旧柱向里收，完整保留每口三格与门前夹道。
    for mid in (1256, 1264, 1272):
        for x, facing in ((mid-2,'west'), (mid+2,'east')):
            put(x,71,2021,'warped_planks')
            put(x,72,2021,'bamboo_block[axis=z]')
            for y in (73,74):
                put(x,y,2021,leaf('warped',facing))

    # 扮戏房东山内折，游廊、内室各自保持贯通。旧门口之上用半板压口。
    upper = 'dark_oak_slab[type=top,waterlogged=false]'
    for z in (2074,2080):
        for w,facing in ((z-1,'north'),(z+2,'south')):
            for y in range(71,75):
                put(1272,y,w,leaf('dark_oak',facing))
        for w in (z,z+1):
            put(1273,74,w,upper)

    # 南卷次间外槛已在，只向内补两侧下槛，不在前一柱列重复早案的隔扇。
    for mid in (1257,1270):
        for x in range(mid-2,mid+3):
            put(x,72,2091,upper)
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R230 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R230 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

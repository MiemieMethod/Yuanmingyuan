"""R229 九洲西套殿。两层窗框兼飞罩上裙。沿用拆盖前旧样类推，绝不堵北面现有过口。"""
CASES = (('lake','九洲清晏西套殿',1280,2031),)


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    top = 'dark_oak_slab[type=top,waterlogged=false]'
    bottom = 'dark_oak_slab[type=bottom,waterlogged=false]'
    # Z2032 原纸窗后、床头内侧，三扇组借用两原柱，贴槛内缘秀出一层。
    for x in range(1277,1284):
        put(x,73,2031,bottom)
        put(x,75,2031,top)
    for x in (1279,1281):
        put(x,74,2031,'dark_oak_planks')
    # 北端两旁残窗内槛，两侧各收两格，让通北廊中路，未照旧图合门。
    for x in (1277,1278,1282,1283):
        put(x,72,2024,top)
    # 北罩、床罩上沿，两侧旧牙间续三格，双肩稍垂，正中挑空半格。
    for z in (2027,2029):
        for x in (1279,1280,1281):
            put(x,74,z,top if x==1280 else 'dark_oak_planks')
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R229 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R229 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

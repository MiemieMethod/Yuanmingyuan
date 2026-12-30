"""R227 镂月开云后院与素心堂。器类见御制诗，室内方位和后期留用为可撤换推拟。"""

CASES = (('lake','养素书屋',1584,2071), ('lake','御兰芬',1610,2043), ('lake','素心堂',1006,1952))


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    top = 'dark_oak_slab[type=top,waterlogged=false]'
    low = 'dark_oak_slab[type=bottom,waterlogged=false]'

    # 903/389 插架有惇史。架折向北，避西厢当心通道。
    for x,z in [(1575,z) for z in range(2061,2067)]+[(x,2061) for x in range(1576,1580)]:
        for y in (70,71,72):
            put(x,y,z,'bookshelf')
        put(x,73,z,low)

    def table(l,r,z):
        for x in range(l,r+1):
            put(x,70,z,'dark_oak_planks' if x in (l,r) else top)

    # 903/386 墨壶、琴荐。文琴置几，青席两头外露。用低块表现琴身，不加声源。
    table(1578,1581,2065)
    for x,v in enumerate(('flower_pot','black_carpet','white_carpet','white_carpet'),1578):
        put(x,71,2065,v)
    put(1580,70,2067,low)
    for x in range(1578,1584):
        put(x,70,2076,'warped_planks')
        if 1578 < x < 1583:
            put(x,71,2076,low)
    put(1581,70,2074,low)

    # 903/388、390、392 几、瓯，纸窗嵌片。西次间借位，不改额。
    table(1609,1612,2041)
    for x,v in enumerate(('white_carpet','white_carpet','flower_pot'),1609):
        put(x,71,2041,v)
    put(1610,70,2039,low)
    tail = '_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'
    for x in (1610,1611):
        for y in (72,73):
            put(x,y,2043,'light_blue'+tail,'white'+tail)

    # 903/385、932 §2.2 兰蕙畹。两小丛留中隙，保留原有草土。
    for z,row in enumerate(('f*ff  ff',' ff   *f','f f  ff ','        ',' ff   f*',' f*  ff '),2046):
        for x,v in enumerate(row,1606):
            if v != ' ':
                put(x,69,z,'fern' if v == 'f' else 'blue_orchid')
    # 902/49 缥缃插架。借东山实墙，避南北窗与中央足踏，不设应时梅供。
    for z in range(1949,1954):
        for y in range(70,73):
            put(1008,y,z,'bookshelf')
        put(1008,73,z,low)
    table(1004,1006,1954)
    for x in (1004,1005):
        put(x,71,1954,'white_carpet')
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R227 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R227 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

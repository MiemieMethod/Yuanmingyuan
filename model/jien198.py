"""R198 纪恩堂。绢本第四景、石印本与水粉本共见南栏和东阶。
柱位随现有开间落在窗墙两端。北廊依周廊记载，保留各道横枋。
仅用于第66版 studyP 的状态表。先验锚格再写回。
"""
AIR, WOOD, FRAME = 0, 16, 21
BRICK, STONE, NAN, GREEN = 6538, 11165, 169, 18526
WEST_UP = 7160
EW, NS, N, S = 11599, 11604, 11608, 11612


def edits198():
    # R198 只动伸出窗墙的隔断，室内圆口不动。Y77 沿柱的横木仍在。
    for x in (1622, 1634):
        for z in (2121, 2134, 2135):
            for y in range(72, 77):
                old = 9251 if z == 2134 and y > 72 else FRAME
                yield x, y, z, old, AIR
        for z in (2122, 2133):
            for y in range(73, 77):
                # 三向格心到檐下改为贴柱抱框，内侧窗棂仍有实体相接。
                old = (9250 if x == 1622 else 9235) if y == 74 else 9234
                yield x, y, z, old, NAN
            u = x + (1 if x == 1622 else -1)
            yield u, 74, z, (11600 if x == 1622 else 11615), EW

    # 南向两次间青绿槛板，沿现有槛线。廊外两段矮栏，明间留阶口。
    for x in (*range(1614, 1622), *range(1635, 1643)):
        yield x, 73, 2133, WOOD, GREEN
    for x in (*range(1612, 1622), *range(1635, 1645)):
        if x not in (1613, 1643):
            yield x, 72, 2136, AIR, EW

    # 西山仅见由西南角向北回折的一段，止于旧中柱，北段不追补。
    for z in range(2129, 2136):
        yield 1611, 72, z, AIR, NS

    # 绢本东山可见浅亮格心，下有连续青绿槛板。按旧分柱收格，
    # 保留原中竖梃和内侧两条窗心，不据东面再凿西窗。
    for z in (2123, 2124, 2126, 2127, 2129, 2130, 2132):
        center_pane = z in (2127, 2129)
        yield 1643, 73, z, 9251 if center_pane else 9216, GREEN
        if not center_pane:
            for y in range(74, 78):
                yield 1643, y, z, 9216, 9251

    # 两山台明原底层各缺两列。落在既有陆格，不改地形。
    for x in (1610, 1611, 1645, 1646):
        for z in range(2120, 2137):
            yield x, 69, z, AIR, BRICK
    for x in (1611, 1645):
        for z in (2120, 2136):
            yield x, 72, z, NAN, STONE

    # 东面按画中双柱分踏道，保留原压顶木。西面不推对称踏道。
    for y in range(72, 79):
        yield 1645, y, 2128, NAN, AIR
        for z in (2122, 2133):
            yield 1645, y, z, AIR, STONE if y == 72 else NAN
    for z in (2121, 2123, 2124, 2125, 2126, 2130, 2131, 2132, 2134, 2135):
        yield 1645, 72, z, AIR, N if z == 2126 else S if z == 2130 else NS

    # 三级格高，六半步。内实外收，踏面朝西升到环廊，两边留实帮。
    for x in (1647, 1648, 1649):
        top = 71 - (x - 1647)
        for z in range(2126, 2131):
            for y in range(69, top):
                yield x, y, z, AIR, BRICK
            yield x, top, z, AIR, STONE if z in (2126, 2130) else WEST_UP


def apply(A, low, ox=0, oz=0):
    pending = {}
    for x, y, z, old, new in edits198():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R198 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R198 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)

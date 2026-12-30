"""藻园书屋后院。仅用于 studyQ 的三个可单独撤回的局部。"""
CASES = [
    ("enclosure", "履吉斋", 131, 2334),
    ("enclosure", "溜琴亭", 130, 2350),
    ("enclosure", "贮清书屋后方池", 137, 2351),
]


def reading():
    # 利用既有屋架，明间南北仍贯通。
    for z in (2329, 2339):
        for x in (127, 128, 129, 133, 134, 135):
            for y, b in enumerate((21, 9247, 9247, 148), 70):
                yield x, y, z, 0, 184 if x in (129, 133) else b
    for x in (126, 136):
        for z in range(2330, 2339):
            for y, b in enumerate((9251, 9251, 150), 71):
                yield x, y, z, 0, 184 if z in (2332, 2336) else b
    for x in (127, 128):
        for y in (70, 71):
            yield x, y, 2330, 0, 2096
    for x in (127, 129):
        yield x, 70, 2336, 0, 184
    for x in (127, 128, 129):
        yield x, 71, 2336, 0, 11030
    yield 128, 70, 2337, 0, 16
    yield 128, 71, 2337, 0, 10595


def pavilion():
    # 西廊短构向东挑出，东南、东北两柱下落。保留南北两阶与廊心。
    for z in range(2348, 2352):
        yield 130, 70, z, 11636, 0
    for z in range(2346, 2354):
        end = z in (2346, 2353)
        for x in (131, 132, 133):
            yield x, 69, z, 0, 11165 if end else 7 if x == 133 else 6538
            if end or z == 2350:
                yield x, 74, z, 9945 if end and x == 131 else 0, 148
            elif x == 133:
                yield x, 74, z, 0, 150
        if end:
            for y in (67, 68):
                yield 133, y, z, 10 if y == 67 else 9, 7
            for y, b in enumerate((7, 184, 184, 10324), 70):
                yield 133, y, z, 0, b
            for x in (131, 132):
                yield x, 70, z, 0, 21
        else:
            yield 133, 70, z, 0, 11636
            yield 133, 73, z, 0, 150
    # 旧纵脊按方亭重收四坡。柱外一格滴水，中心四格封顶。
    for z in range(2345, 2355):
        for x in range(125, 135):
            d = min(z-2345, 2354-z, x-125, 134-x)
            old = ((23358,23274,21,21,21,23274,23358,0,0,0)[x-125],
                   (0,0,23358,23274,23358,0,0,0,0,0)[x-125],
                   22947 if x == 128 else 0, 0)
            new = (23358 if d == 0 else 23274 if d == 1 else 21,
                   23274 if d >= 2 else 0, 23274 if d >= 3 else 0,
                   22947 if d == 4 else 0)
            for y, (before, after) in enumerate(zip(old, new), 75):
                if before != after:
                    yield x, y, z, before, after


def pool():
    # 岸脚与竹根、旧路交错。池底封闭，与园外高水不串水。
    rock = {(134, 2357): 1, (135, 2357): 2, (135, 2356): 1,
            (136, 2356): 2, (136, 2355): 1, (136, 2357): 1}
    for x in range(131, 143):
        for z in range(2346, 2358):
            if x == 133 and z in (2346, 2353):
                continue
            if (x <= 132 and z >= 2355) or (x == 133 and z == 2357) or (137 <= x <= 139 and z >= 2353):
                continue
            h = rock.get((x,z), 0)
            yield x, 67, z, 10, 6 if h else 80
            yield x, 68, z, 9, 1 if h else 80
            if h:
                yield x, 69, z, 0, 6 if h == 2 else 20940
                if h == 2:
                    yield x, 70, z, 0, 1
    for x, stop in ((130,2355), (143,2358)):
        for z in range(2346, stop):
            yield x, 67, z, 10, 6
            yield x, 68, z, 9, 7


def blocks(part=None):
    for i, fn in enumerate((reading, pavilion, pool)):
        if part is None or part == i:
            yield from fn()


def register(lay62, A, low):
    # 三组记录窗相交，逐组采集以免同格重复入册。
    return sum(lay62([case], lambda i=i: apply(A, low, part=i))
               for i, case in enumerate(CASES))


def apply(A, low, ox=0, oz=0, reverse=False, part=None):
    pending = []
    for x, y, z, old, new in blocks(part):
        if reverse:
            old, new = new, old
        k = z-oz, y-low, x-ox
        val = int(A[k])
        if val == new:
            continue
        if val != old:
            raise ValueError(('zao228', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

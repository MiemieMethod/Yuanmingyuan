"""仙楼西面外廊桌床、玻璃窗及引见楼下四缝槅扇。仅用于 studyQ。"""
CASES = [
    ("lake", "北连宇仙楼", 781, 1543),
    ("lake", "山高水长", 621, 1840),
]
DARK, WOOD, LEG, STILE, RAIL = 21, 16, 184, 163, 164
TABLE, END, PAD = 11030, 11060, 10595
PAPER_NS, GLASS_NS = 9251, 6799


def blocks():
    # 活计档转述所见为一组。保留 X780 的南北旧脚，隔一格前后相对。
    for z in range(1542, 1546):
        yield 781, 70, z, 0, WOOD
        yield 781, 71, z, 0, END if z in (1542, 1545) else PAD
    for z in (1543, 1545):
        yield 779, 70, z, 0, LEG
    for z in range(1543, 1546):
        yield 779, 71, z, 0, TABLE
    # 西窗两柱间，下层换通透窗心，保留腰枋、上层和北缝梯。
    for z in range(1542, 1545):
        for y in (71, 72):
            yield 782, y, z, PAPER_NS, GLASS_NS

    # 样018-4-1。四缝旧框两侧已有固定小扇，中部原为通空。
    # 门扇向第二次间内收。外梃、下裙、透心整组接原框，中央三格不变。
    for seam, direction in ((1824, 1), (1830, -1), (1850, 1), (1856, -1)):
        for x in (619, 623):
            for height, fill in enumerate((DARK, RAIL, PAPER_NS, PAPER_NS, RAIL), 71):
                yield x, height, seam + direction, 0, fill
                yield x, height, seam + 2*direction, 0, STILE


def apply(A, low, ox=0, oz=0, reverse=False):
    pending = []
    for x, y, z, old, new in blocks():
        if reverse:
            old, new = new, old
        k = z-oz, y-low, x-ox
        val = int(A[k])
        if val == new:
            continue
        if val != old:
            raise ValueError(('listen227', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

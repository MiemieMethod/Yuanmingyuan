"""桃花坞西山。以 studyQ 的成品地面为准，只在末段落块。"""
AREA = 'west'
NAME = '桃花坞西山方亭'
# 记录窗口中心，分别覆盖东西坡步与两处檐阶。亭心见 CENTER。
CASES = [(AREA, NAME, 767, 1117), (AREA, '桃花坞', 796, 1127)]
CENTER = 762, 1117


def pavilion():
    # 台面嵌西侧一至三列草坡，东与南两侧只垫一层。
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            x, z = CENTER[0]+dx, CENTER[1]+dz
            edge = max(abs(dx), abs(dz)) == 3
            yield x, 72, z, 9 if x <= (761 if z < 1117 else 760) else 0, 6538 if edge else 7
            if abs(dx) == abs(dz) == 2:
                yield x, 73, z, 0, 7
                for y in range(74, 78):
                    yield x, y, z, 0, 163
            if max(abs(dx), abs(dz)) == 2:
                yield x, 78, z, 0, 148 if abs(dz) == 2 else 150
    # 四面出檐。檐角以实瓦承半瓦，逐层内收，四坡合于顶心。
    for level in range(4):
        d = 4-level
        for i in range(-d, d+1):
            for j in range(-d, d+1):
                x, z = CENTER[0]+i, CENTER[1]+j
                edge = max(abs(i), abs(j)) == d
                ridge = abs(i) == abs(j) == d
                yield x, 79+level, z, 0, 23358 if edge and not ridge else 23274
                if ridge:
                    yield x, 80+level, z, 0, 23358
    yield 762, 83, 1117, 0, 7
    yield 762, 84, 1117, 0, 23358

    # 西北山石错落，东面与南向收口，均靠原坡，不落水面。
    for x, z, base, stones in (
            (758, 1116, 73, (6, 1, 13998)), (757, 1116, 73, (1, 6)),
            (758, 1117, 73, (1, 13998)), (758, 1118, 73, (6,)),
            (758, 1119, 73, (13998,)), (758, 1113, 73, (6,)),
            (759, 1113, 73, (1, 6, 13998)), (759, 1112, 73, (1,)),
            (760, 1113, 73, (6, 13998)), (762, 1113, 72, (1, 6)),
            (763, 1113, 72, (6, 13998)), (764, 1113, 72, (1,)),
            (759, 1121, 73, (1, 6)), (760, 1121, 73, (13998,)),
            (764, 1121, 72, (6, 1)), (765, 1121, 72, (1, 13998))):
        for j, state in enumerate(stones):
            yield x, base+j, z, 0, state
    for x, y, z in ((766,72,1118), (768,71,1119), (773,70,1119), (779,69,1119),
                    (762,72,1121), (767,71,1122), (773,70,1122), (777,69,1122)):
        yield x, y, z, 0, 13998


def blocks(part=None):
    if part in (None, 0):
        yield from pavilion()
    if part in (None, 1):
        for x, z in ((802,1121), (789,1134)):
            yield x, 69, z, 0, 13998


def apply(A, LOW, x0=0, z0=0, part=None):
    pending = []
    for x, y, z, old, new in blocks(part):
        key = z-z0, y-LOW, x-x0
        found = int(A[key])
        if found == new:
            continue
        if found != old:
            raise ValueError((NAME, x, y, z, old, found, new))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)

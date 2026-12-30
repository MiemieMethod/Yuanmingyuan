"""日天琳宇两前楼上层内檐。两组均可独立撤换。"""
CASES = [("west", "西前楼", 596, 964), ("west", "中前楼", 644, 964)]


def panels(c):
    # 原座两后角立短脚，承一额两联。后过道留空，最高 Y87。
    for dx in range(-2, 3):
        yield c+dx, 87, 961, 0, 2091 if abs(dx) == 2 else 9231
    for s in (-2, 2):
        yield c+s, 82, 961, 0, 16
        for y in range(83, 87):
            yield c+s, y, 961, 0, 9220 if y == 83 else 9230


def jade():
    # 冠板、素笏取象，服色和具体式样未有原件尺寸。
    # 下层内额日天琳宇，横枋接原纵梁，高悬于座前。上下两额各归其层。
    for x in range(593,600):
        yield x, 79, 963, 0, 183
    for x in range(594,599):
        yield x, 78, 963, 0, 2091 if x in (594,598) else 9231
    yield from panels(596)
    for s in (-1, 1):
        yield 596+s, 86, 962, 0, 20228
        yield 596+s, 83, 963, 0, 2091
    yield 596, 83, 963, 9220, 9216
    yield 596, 84, 963, 0, 9216


def guan():
    # 沿用园内关帝造像配色，保留原座、案灯及左右陪位。
    yield from panels(644)
    for x in range(643, 646):
        for y in (83, 84):
            yield x, y, 962, 2091, 9229
    yield 644, 85, 962, 24105, 9230
    yield 644, 86, 962, 20228, 10580
    yield 644, 83, 963, 9220, 2062
    yield 644, 84, 963, 0, 2062
    for x in (643, 645):
        yield x, 83, 963, 0, 11060


def blocks(part=None):
    for i, fn in enumerate((jade, guan)):
        if part is None or part == i:
            yield from fn()


def register(lay62, A, low):
    # 两组采用各自的记录窗，逐组采集以免同格重复入册。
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
            raise ValueError(('fo230', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

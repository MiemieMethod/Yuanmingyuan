"""含经堂宫门前北两区的花砖边基。保留既有场界、外缘砖、花心和地表标高。"""

CASES = [('changchun', '含经堂宫门花砖广场', x, 1616)
         for x in (4173, 4204, 4260, 4292)]


def edits218():
    # 图2-2B-54北两区。方场四角原有四格见方的灰砖面，只补其下缺的灰土。
    for cx in (4173, 4292):
        for i in (-11, 7):
            for j in (-11, 7):
                for x in range(cx + i, cx + i + 4):
                    for z in range(1616 + j, 1616 + j + 4):
                        yield x, 67, z, 10, 6542

    # 圆场外环八处短框。正向三格见方，斜向阶形，按图取整。
    # 分为灰土垫层和灰砖面两层示意。原文未量基深，不抬高，亦不常设毡帐。
    for cx in (4204, 4260):
        for i in range(-11, 12):
            for j in range(-11, 12):
                a, b = sorted((abs(i), abs(j)))
                if (a <= 1 and 9 <= b <= 11) or (13 <= a + b <= 15 and b - a <= 2):
                    x, z = cx + i, 1616 + j
                    old = 11165 if a == 0 or b - a <= 1 else 7
                    yield x, 67, z, 10, 6542
                    yield x, 68, z, old, 6538


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits218():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R218 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R218 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

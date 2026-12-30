"""水木明瑟南面。只收两次间窗墙，不动明间门、罩、座屏及东次间扇架。"""

CASES = [('west', '水木明瑟', 1504, 968)]


def edits217():
    # 绢本第二十二景辨灰槛墙、分窗与上带。中央竖梃和透光色只作近似。
    for centre in (1498, 1510):
        for x in range(centre - 2, centre + 3):
            # 西南隅北面紧接原八字屏梢。其余窗心只左右相接。
            pane = 9366 if x == 1496 else 9374
            lights = (163, 163, 163) if x == centre else (pane, pane, 11439)
            for y, mat in enumerate((6538, 6538, *lights, 148), 70):
                yield x, y, 968, 0, mat


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits217():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R217 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R217 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

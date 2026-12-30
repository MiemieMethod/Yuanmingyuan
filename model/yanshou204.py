"""延寿寺东偏院。独立末段，仅采集两处改动。方案不改院路、原有墙身和地坪。"""

CASES = [
    ('qichun', '延寿寺东偏院北排西端短跨', 2739, 2534),
    ('qichun', '延寿寺东偏院南排东小屋', 2765, 2620),
]


def edits204():
    # 展品3北排西头短格，封闭与否不明，故只搭低跨、下通。
    # 借西分墙的三块出檐承木和北排西山墙收梁，不在夹道里设地栿、柱或门。
    for z in (2531, 2534, 2537):
        yield 2737, 73, z, 23358, 148
        yield 2742, 73, z, 0, 9965
        for x in range(2738, 2742):
            yield x, 74, z, 0, 148
    for x in (2737, 2742):
        for z in range(2531, 2538):
            yield x, 74, z, 0, 150
        yield x, 75, 2534, 0, 163
    # 北排三间的山面深八，西端只取六。顺原屋脊方向减等，地面不动。
    for x in range(2737, 2743):
        for sign in (-1, 1):
            yield x, 75, 2534 + 4 * sign, 0, 23358
            yield x, 75, 2534 + 3 * sign, 0, 23274
            yield x, 75, 2534 + 2 * sign, 0, 23274
            yield x, 76, 2534 + 2 * sign, 0, 23358
            yield x, 75, 2534 + sign, 0, 148
            yield x, 76, 2534 + sign, 0, 23274
            yield x, 77, 2534 + sign, 0, 23358
        yield x, 76, 2534, 0, 148
        yield x, 77, 2534, 0, 23274
        yield x, 78, 2534, 0, 23358

    # 南排小屋朝北退檐，两处出挑从柱顶接到瓦下。原门两侧槛板及透格不撤。
    for x in (2762, 2768):
        yield x, 74, 2616, 0, 9925
    for x in range(2763, 2768):
        # 两坡贴檐内的承木衔接原有两侧纵枋，中央补在旧灯梁和瓦底之间。
        for z in (2618, 2622):
            yield x, 74, z, 0, 148
        yield x, 75, 2620, 0, 148


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits204():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R204 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R204 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

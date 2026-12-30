"""R209 大宫门内两座近旁桥。只碰栏列与北岸石路的四个干肩。"""
NAME = '宫门内两旁桥朱栏与北岸石子路'
LABEL = '宫门内三平桥'
CASES = [('palace', LABEL, x, 2552) for x in (1266, 1326)]


def blocks():
    # 569/25 图12。斜向可辨三段，端柱不动。四、三、三分在十格内。
    # 首段稍长，避开 G17 横看河面的射线。栏式与柱帽取相邻端柱。
    for axis in (1266, 1326):
        for x in (axis-3, axis+3):
            yield x, 69, 2552, 184, 11636
            yield x, 70, 2552, 20228, 0
            for z in (2551, 2554):
                yield x, 69, z, 11636, 184
                yield x, 70, z, 0, 20228

    # 原北岸路口石带北皮各退两格，止于两边既有路肩。留原草地从 Z2540 北起。
    # 碎石沿用宫区 pebble 的选材与局地坐标。禁改中路、桥面、南岸和水层。
    for first, last in ((1262,1263), (1269,1272), (1320,1323), (1329,1330)):
        for x in range(first,last+1):
            for z in (2541,2542):
                u, v = x-1296, z-2504
                j = (u*37+v*73+u*v*3) % 17
                yield x, 68, z, 9, 14 if j<4 else 1 if j<8 else 6


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('pingqiao209 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('pingqiao209 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

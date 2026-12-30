"""日天琳宇。穿堂楼柱网取样020-2，廊梁标高与短托推拟，幡顶据乾隆绢本概括。"""
CASES = [('west', '后佛楼与穿堂', 644, 950),
         ('west', '瑞应宫门内双幡', 711, 987),
         ('west', '瑞应宫门内双幡', 769, 987)]


def edits214():
    for floor in (71, 81):
        for outside, inside in ((637, 640), (651, 648)):
            # 两明缝将三间分开，外檐与内柱间各架一根短梁。
            left = min(outside, inside)
            for z in (948, 953):
                for x, knee in ((left + 1, 9945), (left + 2, 9965)):
                    yield x, floor + 7, z, 0, 148
                    yield x, floor + 6, z, 0, knee
            # 中间一跨两侧敞通。内檐沿柱头下加枋，不添扇。
            for z in range(949, 953):
                yield inside, floor + 6, z, 0, 150
            yield inside, floor + 5, 949, 0, 9905
            yield inside, floor + 5, 952, 0, 9925
    for x in (711, 769):
        # 杆顶小圆头取一格金色，肩托仅占上半。盖前后各补半板收边。
        yield x, 99, 987, 11616, 2091
        for i, j in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            yield x + i, 98, 987 + j, 0, 10578
        for z in (986, 988):
            yield x - 2, 90, z, 0, 11102


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits214():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R214 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R214 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)


def record(A, low, lay62, fresh62, ox=0, oz=0):
    # studyQ 的常规窗止于 Y87。两杆全在窗上，按同名两处独立记账。
    start = len(fresh62)
    n = lay62(CASES[:1], lambda: apply(A, low, ox, oz))
    if len(fresh62) != start + 1 or fresh62[start][:2] != list(CASES[0][:2]):
        raise ValueError('R214 capture')
    for area, label, x, z in CASES[1:]:
        fresh62.append([area, label, []])
    for t in edits214():
        x, y, z, before, after = t
        if int(A[z - oz, y - low, x - ox]) != after:
            raise ValueError(('R214 final', t))
        if y >= 88:
            idx, = [k for k, (_, _, a, b) in enumerate(CASES)
                    if abs(x - a) <= 15 and abs(z - b) <= 15]
            row = fresh62[start + idx][2]
            if list(t) not in row:
                row.append(list(t))
    if sorted(tuple(t) for _, _, row in fresh62[start:] for t in row) != sorted(edits214()):
        raise ValueError('R214 incomplete delta')
    return n

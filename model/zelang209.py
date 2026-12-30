"""泽兰堂西游廊北折。样076-3仅定连续关系，承枋、托木与台身接缝从两侧现制。"""

CASES = [('changchun', '泽兰堂东西游廊', 4188, 760)]


def edits209():
    # 前院侧见一格透空，向里在栏、板下还有两列空缺。台石只顺现断面收齐。
    for z in (750, 751):
        for y in range(69, 73):
            yield 4191, y, z, 0, 6538
    yield 4191, 72, 752, 0, 6538

    # 西耳房南檐 Z748 与西廊北折 Z751。北枋按旧柱接头，越过门心，不落新柱。
    for x in range(4186, 4194):
        yield x, 79, 749, 0, 164 if x in (4186, 4193) else 162
    yield 4193, 79, 750, 0, 164

    # 支承在原柱旁。贴北檐两端向北吃柱，靠栏一面向南。
    for x in (4186, 4193):
        yield x, 78, 749, 0, 7667
    for x in (4186, 4189, 4193):
        yield x, 78, 750, 0, 7687
    # 北折四格栏跨两肩，跨中仍透空。
    yield 4190, 78, 751, 0, 7707
    yield 4192, 78, 751, 0, 7727


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits209():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R209 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R209 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

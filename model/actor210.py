"""含经堂东路扮戏房。图10改贴定两进五间，梁上短木与门眉收口随现柱网推拟。"""
CASES = [('changchun', '扮戏房', 4296, 1416)]
OAK_X, OAK_Y = 148, 149


def edits210():
    # 两卷两侧。次梢间柱心距中轴十格，旧上架外移一格。下承口在底梁一侧。
    for direction in (-1, 1):
        x = 4296 + direction * 10
        for z in (1406, 1410, 1413, 1419, 1422, 1426):
            yield x + direction, 78, z, 0, OAK_X
        # 旧架中心细件不动。由原梁位上承脊下长木，不靠偏出的短头单独吃重。
        for z in (1410, 1422):
            for y in (79, 80):
                yield x, y, z, 0, OAK_Y

    # 两进次间原有四门，南面明间一门。只续门枋两端，中间留透，旁边不添门。
    for z in (1407, 1416):
        for x in (4288, 4290, 4302, 4304):
            yield x, 76, z, 0, OAK_Y
    for x in (4294, 4298):
        yield x, 76, 1425, 0, OAK_Y


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits210():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R210 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R210 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

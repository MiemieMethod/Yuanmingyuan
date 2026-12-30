"""法慧寺多宝琉璃塔。样069-3-2定檐间与座下有栱，分攒、截面及釉色推拟。"""
CASES = [('changchun', '多宝琉璃塔', 3796, 769)]


def edits212():
    # 以南面为首，依次向西、北、东。倒阶整背朝塔心，整顶接檐底。
    for i, (dx, dz) in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))):
        teal = (10486, 10546, 10506, 10526)[i]
        sand = (7432, 7492, 7452, 7472)[i]

        def at(u, v, y, old, new):
            return 3796 + v * dx + u * dz, y, 769 + v * dz - u * dx, old, new

        # 方层只补外梢，各转角从原角枋两向挑出。中三处沿旧。
        for k in (-4, 4):
            yield at(k, 5, 84, 0, teal)
        # 八方层四正面各一挑，四斜面各分两臂，留出攒间空隙。
        yield at(0, 4, 96, 0, teal)
        for k in (-2, 2):
            yield at(k, 3, 96, 0, teal)
        # 上层座下，四正四斜留实心。两侧下口各退半格，台面不减。
        for k in (-1, 1):
            yield at(k, 3, 99, 537, sand)


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits212():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R212 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R212 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)


def record(A, low, lay62, fresh62, ox=0, oz=0):
    # studyQ 原捕获窗只到 Y87。将窗外的两层实差并入同一地物，兼容加高的窗。
    start = len(fresh62)
    n = lay62(CASES, lambda: apply(A, low, ox, oz))
    if len(fresh62) != start + 1 or fresh62[start][:2] != list(CASES[0][:2]):
        raise ValueError('R212 capture')
    row = fresh62[start][2]
    captured = {tuple(t) for t in row}
    for t in edits212():
        x, y, z, before, after = t
        if int(A[z - oz, y - low, x - ox]) != after:
            raise ValueError(('R212 final', t))
        if t not in captured and y >= 88:
            row.append(list(t))
    if len(row) != n or {tuple(t) for t in row} != set(edits212()):
        raise ValueError('R212 incomplete delta')
    return n

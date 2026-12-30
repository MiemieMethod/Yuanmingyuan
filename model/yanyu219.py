"""泽兰堂南段。只补内檐门窗上口至梁架之间的接木。断面、色和窗上板为推拟。"""

CASES = [('changchun', '翠交轩两侧小屋', 4180, 876), ('changchun', '翠交轩两侧小屋', 4244, 876), ('changchun', '爱山楼', 4212, 781), ('changchun', '翠交轩', 4212, 859)]


def edits219():
    # 浮玉、素怀朝涧三间。跨内顺南北，以横架为界，避开原柱和门扇。
    for x in (4182, 4242):
        for centre in (870, 876, 882):
            for z in range(centre - 2, centre + 3):
                yield x, 77, z, 0, 150
                yield x, 78, z, 0, 22

    # 爱山楼上层五间、翠交轩三间。正背面沿东西方向分跨接入旧梁。
    for faces, y, axes in (((776, 786), 89, (4196, 4202, 4208, 4216, 4222, 4228)),
                           ((854, 864), 95, (4202, 4208, 4216, 4222))):
        for z in faces:
            for a, b in zip(axes, axes[1:]):
                for x in range(a + 1, b):
                    yield x, y, z, 0, 148
                    if y == 95:
                        yield x, y + 1, z, 0, 22


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits219():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R219 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R219 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)


def record(A, low, lay62, fresh62, ox=0, oz=0):
    # studyQ 的常规窗止于 Y87。两厢常规收格，楼轩高处按实差另记。
    start = len(fresh62)
    n = lay62(CASES[:2], lambda: apply(A, low, ox, oz))
    if len(fresh62) != start + 2 or [v[:2] for v in fresh62[start:]] != [list(c[:2]) for c in CASES[:2]]:
        raise ValueError('R219 capture')
    for area, label, x, z in CASES[2:]:
        fresh62.append([area, label, []])
    for t in edits219():
        x, y, z, before, after = t
        if int(A[z - oz, y - low, x - ox]) != after:
            raise ValueError(('R219 final', t))
        if y >= 88:
            idx, = [k for k, (_, _, a, b) in enumerate(CASES)
                    if abs(x - a) <= 15 and abs(z - b) <= 15]
            row = fresh62[start + idx][2]
            if list(t) not in row:
                row.append(list(t))
    if sorted(tuple(t) for _, _, row in fresh62[start:] for t in row) != sorted(edits219()):
        raise ValueError('R219 incomplete delta')
    return n

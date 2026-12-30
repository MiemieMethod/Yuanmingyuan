"""曲院北院西夹房。只收短排内部横隔顶，不跨夹路补檐。"""


def plan():
    # 两侧上半板原在连续瓦层下，改成与本屋山头相同的板料。
    return ((1853, 74, 1485, 23356, 16),
            (1854, 74, 1485, 0, 16),
            (1855, 74, 1485, 23356, 16))


def apply(A, LOW, *, ox=0, oz=0):
    def read(x, y, z):
        pos = z - oz, y - LOW, x - ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R187 bounds', x, y, z))
        return int(A[pos])

    for x in range(1851, 1858):
        if read(x, 73, 1485) != 148 or read(x, 72, 1485) != (163 if x in (1851, 1857) else 9216):
            raise ValueError(('R187 beam', x))
        if 1853 <= x <= 1855:
            if read(x, 75, 1485) != 23274:
                raise ValueError(('R187 roof', x))
            if any(read(x, 74, z) != (0 if x == 1854 else 23356) for z in (1484, 1486)):
                raise ValueError(('R187 bay', x))
        elif read(x, 74, 1485) != 23274:
            raise ValueError(('R187 eaves', x))
    for x in (1851, 1857):
        if any(read(x, y, 1476) != 0 for y in range(69, 73)):
            raise ValueError(('R187 opening', x))

    changes = []
    for x, y, z, before, after in plan():
        val = read(x, y, z)
        if val not in (before, after):
            raise ValueError(('R187 conflict', x, y, z, val))
        if val != after:
            changes.append((z - oz, y - LOW, x - ox, after))
    for j, h, i, v in changes:
        A[j, h, i] = v
    return len(changes)

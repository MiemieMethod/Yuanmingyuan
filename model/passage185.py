"""正觉寺东南横石路桥东南侧。只补土坡内侧一对干踏，不改水际。"""


def plan():
    # X、Y、Z、原态、目标态，按 studyN。
    return ((3479, 68, 3465, 0, 13998), (3480, 68, 3465, 0, 13998))


def apply(A, LOW, *, ox=0, oz=0):
    """核对上下缘、垫土和净空后一并接入。"""
    def read(x, y, z):
        pos = z - oz, y - LOW, x - ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R185 bounds', x, y, z))
        return int(A[pos])

    changes = []
    for x, y, z, before, after in plan():
        val = read(x, y, z)
        if ((read(x, y - 1, z), read(x, y - 1, z - 1), read(x, y, z + 1)) != (9, 9, 9)
                or val not in (before, after)
                or read(x, y, z - 1)
                or any(read(x, h, k) for h in (y + 1, y + 2) for k in (z - 1, z, z + 1))):
            raise ValueError(('R185 bank', x, y, z, val))
        if val != after:
            changes.append((z - oz, y - LOW, x - ox, after))
    for j, h, i, v in changes:
        A[j, h, i] = v
    return len(changes)

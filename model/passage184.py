"""如园东三间前滩。仅在既有两对半阶中间补同高下半砖。"""


def plan():
    # X、Y、Z、原态、目标态，以 studyN 定码。
    return ((4832, 68, 2241, 2006, 11126), (4832, 67, 2245, 0, 11126))


def apply(A, LOW, *, ox=0, oz=0):
    """在旧岸踏步和最终校脚完成后调用。检查两排阶下垫、侧石、上沿和下沿。"""
    def read(x, y, z):
        pos = z - oz, y - LOW, x - ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R184 bounds', x, y, z))
        return int(A[pos])

    changes = []
    for x, y, z, before, after in plan():
        val = read(x, y, z)
        expected = (9, 9, 9) if z == 2241 else (14, 1, 9)
        if ((read(x, y - 1, z), read(x, y, z - 1), read(x, y - 1, z + 1)) != expected
                or any(read(i, y, z) != after for i in (4830, 4831, 4833, 4834))
                or val not in (before, after)
                or any(read(x, h, z) for h in (y + 1, y + 2))):
            raise ValueError(('R184 bank', x, y, z, val))
        if val != after:
            changes.append((z - oz, y - LOW, x - ox, after))
    for j, h, i, v in changes:
        A[j, h, i] = v
    return len(changes)

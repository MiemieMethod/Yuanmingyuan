"""西夹道北角门接墙。限 studyN 的 G1775，保留门下和 G1776 全部原格。"""


def plan():
    # 门翼上多出两截墙帽。墙端补回复墙本来的面层，与相邻两排平齐。
    return ((3414, 75, 214, 23274, 9224),
            (3414, 76, 214, 23358, 9224),
            *((x, 76, 214, 23358, 0) for x in (3415, 3416, 3417, 3421, 3422, 3423)),
            (3424, 76, 214, 23358, 5))


def apply(A, LOW, *, ox=0, oz=0):
    def read(x, y, z):
        pos = z - oz, y - LOW, x - ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R186 bounds', x, y, z))
        return int(A[pos])

    for x in range(3415, 3424):
        if tuple(read(x, y, 214) for y in (73, 74, 75)) != (148, 23685, 22947):
            raise ValueError(('R186 ridge', x))
        if 3418 <= x <= 3420 and any(read(x, y, 214) for y in (69, 70, 71, 72, 76)):
            raise ValueError(('R186 opening', x))
    for z in (213, 215):
        if ((read(3414, 75, z), read(3414, 76, z), read(3424, 76, z)) != (9224, 9224, 5)
                or (read(3414, 77, z), read(3424, 77, z)) != (6538, 11090)):
            raise ValueError(('R186 wing', z))
    if (read(3414, 77, 214), read(3424, 77, 214)) != (6538, 11090):
        raise ValueError('R186 cap')

    changes = []
    for x, y, z, before, after in plan():
        val = read(x, y, z)
        if val not in (before, after):
            raise ValueError(('R186 conflict', x, y, z, val))
        if val != after:
            changes.append((z - oz, y - LOW, x - ox, after))
    for j, h, i, v in changes:
        A[j, h, i] = v
    return len(changes)

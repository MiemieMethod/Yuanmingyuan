"""小有天园东折墙及南廊接头。只还原墙檐半板压掉的七处柱头。"""


def plan():
    return tuple((x, 73, z, 23358, 10324) for x, z in (
        (3799, 1710), (3804, 1710), (3810, 1710), (3816, 1710),
        (3821, 1710), (3827, 1710), (3829, 1708)))


def apply(A, LOW, *, ox=0, oz=0):
    def read(x, y, z):
        pos = z - oz, y - LOW, x - ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R188 bounds', x, y, z))
        return int(A[pos])

    # 柱脚、梁向及对廊样本均须吻合。只借对廊的柱头，不改墙心或洞门。
    for x, z in ((3793, 1710), (3799, 1706), (3804, 1706),
                 (3810, 1706), (3816, 1706), (3821, 1706)):
        if tuple(read(x, y, z) for y in range(69, 76)) != (
                6538, 11165, 184, 184, 10324, 148, 23274):
            raise ValueError(('R188 reference', x, z))
    for x, _, z, _, _ in plan():
        if tuple(read(x, y, z) for y in (69, 70, 71, 72, 74, 75)) != (
                6538, 11165, 184, 184, 150 if z == 1708 else 148, 23274):
            raise ValueError(('R188 column', x, z))
    if (read(3806, 69, 1711), read(3806, 74, 1711), read(3806, 75, 1711)) != (7120, 0, 22863):
        raise ValueError('R188 arch')

    changes = []
    for x, y, z, before, after in plan():
        val = read(x, y, z)
        if val not in (before, after):
            raise ValueError(('R188 conflict', x, y, z, val))
        if val != after:
            changes.append((z - oz, y - LOW, x - ox, after))
    for j, h, i, v in changes:
        A[j, h, i] = v
    return len(changes)

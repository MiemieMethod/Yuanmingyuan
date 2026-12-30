"""第65版候选。运料门外平阶与西北斜岔接石。仅在整地、退石和旧线校脚之后调用。"""


def plan(*, porch=True, junction=True):
    """studyN 绝对格，X Y Z 旧状态 新状态。"""
    if porch:
        for z in range(3106, 3111):
            yield 2029, 68, z, 13832, 7
        for z in range(3099, 3102):
            yield 2033, 68, z, 7180, 9
            yield 2034, 68, z, 6, 9
    if junction:
        # 沿用 _fuyuan_outer133 两肩及路心配石，保留原横路 Z2905。
        for z, row in ((2903, (6, 1, 1, 1, 6)), (2904, (6, 1, 1, 11165, 6))):
            for x, value in enumerate(row, 1889):
                yield x, 68, z, 9, value


def apply(A, LOW, *, ox=0, oz=0, porch=True, junction=True):
    """A 排列为 Z Y X。整组预检，重入不复写。"""
    def at(x, y, z):
        pos = (z - oz, y - LOW, x - ox)
        if not all(0 <= i < n for i, n in zip(pos, A.shape)):
            raise ValueError(('R183 bounds', x, y, z))
        return int(A[pos])

    if porch:
        for z in range(3106, 3111):
            if (at(2028, 68, z), at(2030, 68, z)) != (11165, 9):
                raise ValueError(('R183 porch', z))
        for z in range(3099, 3102):
            if (at(2032, 68, z), at(2035, 68, z)) != (9, 9):
                raise ValueError(('R183 landing', z))
    if junction:
        for z, row in ((2902, (6, 1, 11165, 1, 6)), (2905, (7, 1, 1, 6, 1))):
            if tuple(at(x, 68, z) for x in range(1889, 1894)) != row:
                raise ValueError(('R183 junction', z))

    changes = []
    for x, y, z, before, after in plan(porch=porch, junction=junction):
        actual = at(x, y, z)
        if (actual not in (before, after) or at(x, y - 1, z) not in (10, 6538)
                or at(x, y + 1, z) or at(x, y + 2, z)):
            raise ValueError(('R183 conflict', x, y, z, actual))
        if actual != after:
            changes.append((z - oz, y - LOW, x - ox, after))
    for j, h, i, value in changes:
        A[j, h, i] = value
    return len(changes)

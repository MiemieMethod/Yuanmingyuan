"""基福堂明间后隔。样010-3斜笔作活动扇解，扇向、木料、收扇深度推拟。"""
NAME = LABEL = '基福堂'
CASES = [('lake', LABEL, 1172, 2068)]


def blocks():
    # 原横界两端和顶部不动。隔心落在柱界内，两边槛窗相间处分出两格。
    glass = (9262, 11616, 9263, 11616, 9263, 11616, 9247)
    for i, mid in enumerate(glass):
        x = 1169 + i
        old = (21, 22, mid, mid, mid)
        if x == 1170:
            # 西边立一薄扇。只用横隔本身进深，后面 Z2062 整列仍可横行。
            new = (6469, 6469, 6085, 6469, 148)
        elif x == 1171:
            new = (0, 0, 0, 0, 148)
        elif x in (1169, 1172, 1174):
            new = (149, 149, 149, 149, 148)
        else:
            new = (21, 22, 9246, 9246, 148)
        for y, (a, b) in enumerate(zip(old, new), 70):
            if a != b:
                yield x, y, 2063, a, b


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('jifuge213 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('jifuge213 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

"""大北门两边洞口内肩和东值房耳房南檐。studyQ 末段，另保留 R211 桥肩。"""
TITLE222 = '大北门（北楼门）'
EAST222 = '大北门内东侧房'
CASES222 = (('enclosure', TITLE222, 1976, 112),
            ('enclosure', EAST222, 2053, 135))


def edits222():
    # 图71、73、样045-1只见门台与横带。三洞沿旧，补转步的宽度和用石均为推拟。
    # 仅在边洞内侧原口宽和中路之间收口。两狮南只取一行，值房一侧两行。
    for sign in (-1, 1):
        for dx in (8, 9):
            for z in (102, 122, 123):
                yield 1976+sign*dx, 68, z, 9, 7
    # 东耳房改按样1203分架后，檐前第二道地石仍止于旧东端，齐至现东山。
    for x in (2062, 2063):
        yield x, 68, 140, 9, 7


DELTA222 = tuple(edits222())


def apply(A, LOW, X=0, Z=0):
    def key(x, y, z):
        q = z-Z, y-LOW, x-X
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(('R222越界', x, y, z))
        return q

    def require(x, y, z, v):
        if int(A[key(x, y, z)]) != v:
            raise ValueError(('R222邻接已变', x, y, z))

    for s in (-1, 1):
        for z in (102, 122, 123):
            require(1976+7*s, 68, z, 6538)
        for dx in (8, 9):
            x = 1976+s*dx
            require(x, 68, 103, 11165)
            require(x, 68, 121, 11165)
            require(x, 68, 104, 7)
    require(2061, 68, 140, 7)
    for x in (2062, 2063):
        require(x, 68, 139, 7)
        require(x, 69, 137, 6538)
    todo = []
    for x, y, z, b, v in DELTA222:
        i = key(x, y, z)
        a = int(A[i])
        if a == b:
            todo.append((i, v))
        elif a != v:
            raise ValueError(('R222前态改变', x, y, z, a, b))
        for y0 in (69, 70, 71):
            require(x, y0, z, 0)
        require(x, 67, z, 10)
    if todo and len(todo) != len(DELTA222):
        raise ValueError('R222不接受混合前态')
    for i, v in todo:
        A[i] = v
    return len(todo)

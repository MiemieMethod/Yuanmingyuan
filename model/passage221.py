"""第47景，北岸长房内四处阶前落地、短墙门内转角及墙下座。只在 studyQ 末层运行。"""
TITLE221 = '北岸长房'
CASES221 = tuple(('north', TITLE221, x, 462) for x in (2627, 2672, 2705, 2745))


def edits221():
    # 样1704和1203只支持分排、短墙与院隙。转步宽度及表层用料均推拟。
    # 沿既有三格门阶宽度到院道边。墙门里侧各收两格，不铺满院地。
    for a, b in ((2625, 2626), (2631, 2633), (2673, 2675),
                 (2702, 2704), (2739, 2741), (2746, 2747)):
        for x in range(a, b+1):
            for z in (460, 461):
                yield x, 68, z, 9, 6542
    # 与后房 Z458 和长房 Z468 同一底石。门柱脚下原穿插路面，墙下原为草皮。
    for x in (2623, 2749):
        for z in range(464, 468):
            yield x, 68, z, (6542 if z == 464 else 9), 6


DELTA221 = tuple(edits221())


def apply(A, LOW, X=0, Z=0):
    def key(x, y, z):
        q = z-Z, y-LOW, x-X
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(('R221越界', x, y, z))
        return q

    def require(x, y, z, v):
        if int(A[key(x, y, z)]) != v:
            raise ValueError(('R221邻接已变', x, y, z))

    for x in (2623, 2749):
        require(x, 69, 464, 11165)
        require(x, 68, 468, 6)
        for z in range(465, 469):
            require(x, 69, z, 6543)
        for z in range(459, 464):
            require(x, 68, z, 7)
            require(x, 69, z, 0)
            require(x, 73, z, 150)
    for c in (2632, 2674, 2703, 2740):
        for x in range(c-1, c+2):
            require(x, 69, 458, 7120)
            require(x, 68, 459, 7)
            require(x, 68, 462, 6542)
    todo = []
    for x, y, z, b, v in DELTA221:
        i = key(x, y, z)
        a = int(A[i])
        if a == b:
            todo.append((i, v))
        elif a != v:
            raise ValueError(('R221前态改变', x, y, z, a, b))
    if todo and len(todo) != len(DELTA221):
        raise ValueError('R221不接受混合前态')
    for i, v in todo:
        A[i] = v
    return len(todo)


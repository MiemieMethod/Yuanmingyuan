"""第58景第一进两侧通值院的小角门。仅用于 cape77/studyQ 末层。"""
TITLE220 = '长春园大宫门第一进东西侧角门'
WATCH220 = '长春园宫门内东西值房'
CASES220 = (('changchun', TITLE220, 4368, 2134),
            ('changchun', TITLE220, 4514, 2134),
            ('changchun', WATCH220, 4359, 2157),
            ('changchun', WATCH220, 4523, 2157))


def edits220():
    # 图19两签、图91纵墙两小框。只开单墙框口，保留墙脊和挑顶，不取外板门制。
    for x in (4368, 4514):
        for z in range(2132, 2137):
            jamb = abs(z-2134) == 2
            for y in range(69, 74):
                b = 6538 if y == 69 else 9230
                v = 150 if y == 73 else ((6538 if y == 69 else 184) if jamb else 0)
                if b != v:
                    yield x, y, z, b, v
            if not jamb:
                # 齐地门槛。两口内侧各止于原院石边，外挑一格，不另画大路。
                for i in range(x-1, 4372 if x == 4368 else 4516):
                    yield i, 68, z, 9, (7 if i == x else 6538)
    # 样074-1-1 两侧墙落于宫墙。沿旧白墙补收尾一列，房后留窄地。
    # 原砖脚随外垣台脚保留，向低处各用一对半踏。屋后墙、正垣、北院口均保留。
    for c, d, step in ((4359, -1, 4363), (4523, 1, 4521)):
        for x in range(c-7, c+8):
            if (x-step)*d <= 0:
                yield x, 69, 2157, 6538, (13998 if x == step else 0)
            for y in range(70, 74):
                yield x, y, 2157, (23358 if y == 73 else 6538), 0
        for y in range(69, 74):
            yield c-8*d, y, 2157, 6538, 0
        yield step, 69, 2158, 0, 13998
        yield step, 68, 2158, 9, 6
        for y in range(70, 75):
            yield c+8*d, y, 2158, 0, (23358 if y == 74 else 9216)


DELTA220 = tuple(edits220())


def apply(A, LOW, X=0, Z=0):
    def key(x, y, z):
        q = z-Z, y-LOW, x-X
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(('R220越界', x, y, z))
        return q

    def require(x, y, z, v):
        if int(A[key(x, y, z)]) != v:
            raise ValueError(('R220邻接已变', x, y, z))

    for x in (4368, 4514):
        for z in range(2131, 2138):
            require(x, 74, z, 9230)
            require(x, 75, z, 23274)
            require(x, 76, z, 23358)
        for z in (2131, 2137):
            require(x, 71, z, 9230)
    for x in (4351, 4531):
        require(x, 71, 2157, 9216)
        require(x, 69, 2158, 6538)
        require(x, 71, 2159, 9230)
    todo = []
    for x, y, z, b, v in DELTA220:
        i = key(x, y, z)
        a = int(A[i])
        if a == b:
            todo.append((i, v))
        elif a != v:
            raise ValueError(('R220前态改变', x, y, z, a, b))
    if todo and len(todo) != len(DELTA220):
        raise ValueError('R220不接受混合前态')
    for i, v in todo:
        A[i] = v
    return len(todo)

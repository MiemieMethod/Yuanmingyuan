"""三潭印月东南涌金桥，原券与阶身均不动。studyQ 的 lay62 后接。"""
TITLE223 = '涌金桥'
CASES223 = (('north', TITLE223, 3070, 594),)


def edits223():
    # 绢本44近水处白线，远侧通贯券底。照旧两岸石座齐成一皮，不入水孔。
    for z in (586, 602):
        for x in range(3067, 3074):
            yield x, 66, z, 6538, 11165
    # 以西南角既有栏脚下的石托，补齐余三处落草的矮石。
    for x, z in ((3066, 582), (3074, 582), (3074, 606)):
        yield x, 68, z, 9, 7
    # 仅接南端末阶与现路的两列短缝，延用现路材质，尺寸推拟。
    for x in (3071, 3072):
        yield x, 68, 607, 9, 6


DELTA223 = tuple(edits223())


def apply(A, LOW, X=0, Z=0):
    def key(x, y, z):
        q = z-Z, y-LOW, x-X
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(('R223越界', x, y, z))
        return q

    def require(x, y, z, v):
        if int(A[key(x, y, z)]) != v:
            raise ValueError(('R223邻接已变', x, y, z))

    require(3066, 68, 606, 7)
    for x in (3071, 3072):
        require(x, 68, 606, 11167)
        require(x, 68, 608, 6)
    todo = []
    for x, y, z, b, v in DELTA223:
        i = key(x, y, z)
        a = int(A[i])
        if a == b:
            todo.append((i, v))
        elif a != v:
            raise ValueError(('R223前态改变', x, y, z, a, b))
        if y == 66:
            require(x, 65, z, 6538)
            require(x, 67, z, 6538)
            inner = z + (1 if z == 586 else -1)
            require(x, 65, inner, 80)
            require(x, 66, inner, 0)
        else:
            require(x, 67, z, 10)
            if v == 7:
                require(x, 69, z, 13986)
            else:
                for y0 in (69, 70, 71):
                    require(x, y0, z, 0)
    if todo and len(todo) != len(DELTA223):
        raise ValueError('R223不接受混合前态')
    for i, v in todo:
        A[i] = v
    return len(todo)

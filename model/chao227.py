"""第68至69版 Y 批。朝房内檐与门内东折房西南覆沟。可整包撤换。"""
NAME = '二宫门前朝房檐枋与东折南段石沟'
CASES = [
    ('palace', '二宫门前东西朝房', 1241, 2595),
    ('palace', '二宫门前东西朝房', 1351, 2595),
    ('palace', '内转角朝房', 1381, 2635),
]


def panels():
    # 西列据绢本及园方904/40，东列比照。保留柱上原挑木及明间正中瞄点。
    for x in (1241, 1351):
        for z in (2582, 2588, 2595, 2602, 2608):
            d = 3 if z == 2595 else 2
            for i in range(-d, d + 1):
                if z == 2595 and not i:
                    continue
                color = 9227 if abs(i) == d else (18526 if abs(i) == d-1 else 9220)
                yield x, 74, z+i, 9225, color


def bed():
    # 图2-18。只取南北直段与北端向西的弯头，不补下落不明的两端。
    return ([(1381, z) for z in range(2644, 2631, -1)] +
            [(1380, 2632), (1380, 2631), (1379, 2631),
             (1379, 2630), (1378, 2630), (1377, 2630)])


def gutter():
    core = set(bed())
    outer = {(x+i,z+j) for x,z in core for i in (-1,0,1) for j in (-1,0,1)}
    for x, z in sorted(outer):
        # 夯底、板立边。干沟小净空，上覆板仍同标高，不改两旁整石路。
        yield x, 66, z, 10, 1
        yield x, 67, z, 10, (0 if (x,z) in core else 6)
        if (x,z) in core:
            yield x, 68, z, 6, 7


def blocks():
    yield from panels()
    yield from gutter()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('chao227 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('chao227 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)


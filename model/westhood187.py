"""西夹道两院以北，内转角朝房西列及西三间。只接现存木瓦，不动地貌。
1/27 样001-2、592/0 给出折廊关系，西三间取前图。望板与角梁做法推拟。
"""


def blocks():
    # 西三间院。西边界转过来，原横墙披瓦把一段通脊压成半瓦。
    yield 1105, 74, 2553, 23358, 23274
    # 北廊和后檐原有四挑、六托。三段各补三格上半板，保留梁头。
    for z in (2551, 2561):
        for x in (1117, 1123, 1129):
            for i in (-1, 0, 1):
                yield x+i, 74, z, 0, 11028
    # 内转角朝房西列。横五与角间朝北，角间与纵十二朝东。
    # 接原转角木和前檐挑头。后披仍由 westreturn176 处理。
    for x in range(1172, 1210):
        if x not in (1176, 1182, 1188, 1194, 1200, 1207):
            yield x, 74, 2554, 0, 11028
    for z in range(2556, 2625):
        if z != 2558 and not (z >= 2565 and z % 5 == 0):
            yield 1211, 74, z, 0, 11028
    # 角柱向外两梁头间托住角尖。廊内角梁底层两段斜交用整木侧接。
    yield 1211, 74, 2554, 0, 162
    yield 1209, 74, 2557, 0, 164
    yield 1208, 74, 2558, 0, 162


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('westhood187 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('westhood187 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

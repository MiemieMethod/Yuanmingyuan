"""西夹道东院，内转角朝房西列后檐与台边，R176。
样001-2、样1203仅定转角房和南接墙。半踏与木作收头为拟配。
"""


def blocks():
    # 横排后墙的瓦披原有下半片夹在瓦下，与上坡空半格。
    # 留五处原挑头，沿柱间收为上半木板，垂直贴住实瓦底。
    for x in range(1172, 1199):
        if x not in (1176, 1182, 1188, 1194):
            yield x, 74, 2566, 23358, 11028
    # 纵排后檐沿用同一板。十二个柱口的挑头均不动。
    for z in range(2567, 2625):
        if z % 5:
            yield 1199, 74, z, 0, 11028
    # 内凹角两根沿墙木到转角柱，伸出一格承交口，留上部原瓦沟。
    yield 1199, 74, 2565, 7727, 162
    yield 1200, 74, 2566, 7667, 164
    yield 1199, 74, 2566, 23358, 162
    # 南山廊口接檐柱。顺既有十二道横梁方向，廊下不设扇。
    yield 1207, 74, 2625, 21, 148
    for x in (1208, 1209):
        yield x, 74, 2625, 0, 148

    # 仅踩原散水与支道尽头。后墙不设门，台边不穿到前廊。
    for x, z in ((1170, 2567), (1171, 2567), (1200, 2627), (1201, 2627)):
        yield x, 69, z, 0, 13998
    for z in (2609, 2610, 2611):
        yield 1198, 69, z, 0, 14010


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('westreturn176 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('westreturn176 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

"""东池西弧外的夹地，R182。书00005462北上图、样1203页底与图89。
按三边单墙接旧折院，弧上内凸的两处小框按窄墙门转译。没有水门、额或排屋。
"""
WEST, EAST, SOUTH = 1521, 1553, 2952
PORTS = ((1574, 2907), (1591, 2936))
CURVE = ((EAST, 2848), (1553, 2872), (1562, 2889),
         (1574, 2903), (1574, 2911), (1586, 2925),
         (1591, 2932), (1591, 2940), (1606, 2944), (1614, 2950), (1614, SOUTH))


def center():
    # 北端利用既有南墙。每次只进一轴，弧段内外转角必有共面。
    a = {(WEST, z) for z in range(2848, SOUTH+1)}
    a.update((x, SOUTH) for x in range(WEST, CURVE[-1][0]+1))
    for (x, z), (u, v) in zip(CURVE, CURVE[1:]):
        n = max(u-x, v-z)
        last = x
        for i in range(n+1):
            r, t = x+round(i*(u-x)/n), z+round(i*(v-z)/n)
            a.update(((last, t), (r, t)))
            last = r
    return a


def target():
    # 旧墙瓦脊高一层，入新墙三步后收阶。土带内不削地、不抬高外路。
    a = center()
    b = {}
    for x, z in sorted(a):
        top = 74 if z <= 2850 else 73
        b[x, 68, z] = 6538
        for y in range(69, top):
            b[x, y, z] = 14 if y <= 70 else 9216
        b[x, top, z] = 23274
        for u, v in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if (u, v) not in a and v >= 2848:
                b[u, top, v] = 23358
    for x in (WEST, EAST):
        # 阶肩先搭下层整瓦，再落上层半瓦，避免悬角。
        for u in (x-1, x+1):
            b[u, 73, 2850] = 23274
            b[u, 74, 2851] = 23358
            b[u, 73, 2851] = 23274
        b[x, 74, 2851] = 23358
    b[WEST-1, 73, SOUTH+1] = 23358
    b[CURVE[-1][0]+1, 73, SOUTH+1] = 23358

    # 两处墙门木枋入砖墩。门内压一层小披，瓦面落在木枋上，门下三格。
    for x, z in PORTS:
        for k in range(-3, 4):
            for u in (x-1, x, x+1):
                if abs(k) < 2:
                    b[u, 68, z+k] = 11165
                    for y in (69, 70, 71):
                        b[u, y, z+k] = 0
                elif abs(k) == 2:
                    for y in range(68, 72):
                        b[u, y, z+k] = 6538 if y < 70 or u == x+1 else 149
                if abs(k) <= 2:
                    b[u, 72, z+k] = 150
                b[u, 73, z+k] = 23274 if u == x else 23358
            if abs(k) <= 2:
                b[x-2, 73, z+k] = 23358
        for k in (-2, 2):
            b[x-2, 72, z+k] = 148
            b[x-2, 68, z+k] = 6
            b[x-2, 69, z+k] = 7
        for k in (-1, 0, 1):
            b[x-2, 72, z+k] = 150
    return b


def blocks(A, low, ox=0, oz=0):
    for (x, y, z), dst in sorted(target().items()):
        index = z-oz, y-low, x-ox
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('westarc182 outside', x, y, z))
        src = int(A[index])
        if src == dst:
            continue
        if y == 68:
            ok = src in (9, 11, 22388)
        elif y == 74 and z == 2848 and x in (WEST, EAST):
            ok = src == 23358
        else:
            ok = src in (0, 238, 2005, 2006, 2075, 2077, 2083)
        if not ok:
            raise ValueError(('westarc182 conflict', x, y, z, src, dst))
        yield x, y, z, src, dst


def apply(A, low, ox=0, oz=0):
    """仅取局部。所有格核过再改，不碰旧路、树干和水。"""
    changes = list(blocks(A, low, ox, oz))
    for x, y, z, _, dst in changes:
        A[z-oz, y-low, x-ox] = dst
    return len(changes)

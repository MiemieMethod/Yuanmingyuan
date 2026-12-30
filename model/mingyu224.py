"""鸣玉溪桥亭与洞天深处北汊。只在 studyQ 末段记录，均可独立撤换。"""
NAME = '长春仙馆鸣玉溪桥亭、洞天深处北汊板桥'
NORTH = '洞天深处北汊板桥'
# lay62 每个视窗宽31。同一长桥分三窗登记，地物清单只记一座。
CASES = [('lake', '长春仙馆北堤西口桥', 919, 2180)] + [
    ('palace', NORTH, x, 2170) for x in (1940, 1971, 2002)]
POSTS = (910, 915, 923, 928)
PIERS = ((1939,65,65), (1950,64,65), (1961,63,63), (1972,62,62),
         (1985,62,62), (1994,63,63), (2007,65,65))
WOOD, DARK, X, Z, POST = 16, 21, 148, 150, 149
AIR, WATER, TILE, HALF, CAP = 0, 80, 23274, 23358, 11030


def pavilion():
    # 旧桥全留。样016-1 中宽旁窄，借内侧两排既有承托线，柱下不凿面。
    for x in POSTS:
        for z in (2178, 2182):
            yield x,69,z,AIR,7
            for y in range(70,75):
                yield x,y,z,AIR,POST
            for side in (-1,1):
                yield x+side,74,z,AIR,11028
        for z in range(2177,2184):
            if abs(z-2180)!=2:
                yield x,75,z,AIR,Z
            yield x,76,z,AIR,Z
    for x in range(909,930):
        for z in (2178,2182):
            yield x,75,z,AIR,9227 if x not in POSTS else X
            if x not in POSTS:
                yield x,76,z,AIR,X
        if x not in POSTS:
            yield x,76,2180,AIR,16
    # 灰顶、白山花，卷棚两面合顶，不架正脊。端翘下托，山面稍退。
    for x in range(908,931):
        u=abs(x-919)
        for z in range(2175,2186):
            w=abs(z-2180)
            edge=max(0,u-8)
            profile=(8,7,5,3,2,1)[w]
            if u>8:
                profile=min(profile,(4,3,2)[u-9])
            if w>=4 and u>=9:
                profile+=edge-1
            if w==5 and u==11:
                profile+=1
            y=77+(profile-1)//2
            if w>=4 or u>=9 or w==2 or x in POSTS or u==8 or w==0:
                for h in range(77,y):
                    k=(9216 if u==8 and w<=1 and h==77 else
                       TILE if h==y-1 or w>=2 or u>=8 else DARK)
                    yield x,h,z,AIR,k
            elif y>77:
                yield x,y-1,z,AIR,TILE
            yield x,y,z,AIR,HALF if profile%2 else TILE


def inlet():
    # 旧图在船坞口北另有一跨。冻结水面加宽，按现岸距分架，不推定原孔数。
    for x,zn,zs in PIERS:
        for z,foot in ((2168,zn),(2172,zs)):
            for y in range(foot,69):
                yield x,y,z,WATER if y<=65 else AIR,134
    # 岸台沿既有岸高逐格接地，不开挖，不改坞身。两侧各留边档。
    for x,first,high in (
        (1925,(68,68,68,69,69),68), (1926,(68,68,68,68,69),68),
        (1927,(68,68,68,68,69),68), (1928,(67,68,68,68,68),69),
        (1929,(67,67,67,68,68),69), (2016,(68,68,69,69,69),69),
        (2017,(69,69,69,70,70),69)):
        for z,y0 in enumerate(first,2168):
            for y in range(y0,high+1):
                yield x,y,z,AIR,7 if y==high else 6
    for x,y in ((1927,69),(1929,70),(2017,70)):
        for z in range(2168,2173):
            yield x,y,z,AIR,CAP
    frames={x for x,_,_ in PIERS}
    for x in range(1930,2017):
        for z in range(2168,2173):
            if x in frames:
                yield x,69,z,AIR,Z
            elif x<2016 and z in (2168,2170,2172):
                yield x,69,z,AIR,X
            yield x,70,z,AIR,WOOD if 2168<z<2172 else DARK
        for z in (2168,2172):
            if x in frames or x in (1930,2016):
                yield x,71,z,AIR,163
                yield x,72,z,AIR,CAP
            else:
                yield x,71,z,AIR,11599


def blocks():
    yield from pavilion()
    yield from inlet()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('mingyu224 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('mingyu224 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

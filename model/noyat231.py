"""R231 正大光明殿东壁及桌柜。只加可撤的挂幅、空缸、瓶与纸叠，不改通道和柜身。"""
NAME = '正大光明殿东壁书幅与两案陈设'
CASES = [('palace','正大光明殿',1325,2419)]


def scroll():
    # 乾隆东壁《无逸》。借北端和南端原框之间的一块素衬，避柱，不填假字。
    # 贴 X1327 西面，独幅四周收深色窄边，借白桦薄板表心。
    for z in range(2414,2425):
        for y in range(74,79):
            rim = (y in (74,78) or z in (2414,2424))
            yield 1326,y,z,0,6389 if rim else 6133


def vessel():
    # 咸丰十年桌柜见闻，冰纹缸只示敞口，无水。案、柜各择一处空面。
    yield 1325,73,2412,0,7398
    yield 1321,73,2426,0,9225
    yield 1321,74,2426,0,8567


def papers():
    # 另记有旧颁上谕，借已有卷匣旁作无字纸叠，保留柜后净地。
    yield 1323,73,2426,0,10587


def blocks():
    yield from scroll()
    yield from vessel()
    yield from papers()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('noyat231 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('noyat231 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)


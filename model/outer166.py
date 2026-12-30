"""R166 东夹道外北院。studyL 合成实格完成后、adjust 之前使用。
样1203的南口向院内收。槛石、托枋及横沟南坡两级踏步属推配。
"""
GRASS, SMOOTH, ANDESITE, STONE = 9, 11165, 6, 7
TREAD_S = 13652  # andesite_stairs, facing=south, half=bottom
WEST, EAST = 7707, 7727  # spruce_stairs, half=top, 与原内口托木同向


def blocks():
    # 西墙外顺原地形向北接横沟南岸。取干坡两肩，各两格，错一格入巷。
    # 不占 Y66 原岸石，也不提高 Z2557 既有步行面。
    for x, y, z in ((1514, 67, 2558), (1513, 67, 2558),
                    (1513, 68, 2562), (1512, 68, 2562)):
        yield x, y, z, GRASS, TREAD_S

    # 南门两内收扇止于 Y71。把最里一对短托续到墙心，边梃贴柱，中央三列通高。
    for sign, head in ((-1, WEST), (1, EAST)):
        for z in (2654, 2655):
            yield 1569 + sign*2, 72, z, 0, head
        # 披下贴墙砖肩的底石延至内檩脚下，朝院石脚与柱脚交错，收在旧铺地边。
        yield 1569 + sign*4, 68, 2653, GRASS, SMOOTH
        yield 1569 + sign*3, 68, 2652, GRASS, ANDESITE
        yield 1569 + sign*3, 68, 2657, GRASS, ANDESITE
    # 过门石与边垛底石同料、同标高，不在原站之间抬槛。
    for x in range(1567, 1572):
        yield x, 68, 2655, SMOOTH, STONE


def apply(A, low, ox=0, oz=0):
    """只在基准值匹配时落格。遇异值整批退出，重复调用不重写。"""
    work = []
    for x, y, z, old, new in blocks():
        k, j, i = z-oz, y-low, x-ox
        if not (0 <= k < A.shape[0] and 0 <= j < A.shape[1] and 0 <= i < A.shape[2]):
            raise ValueError(('北院局部范围不足', x, y, z))
        st = int(A[k, j, i])
        if st == new:
            continue
        if st != old:
            raise ValueError(('北院原格变化', x, y, z, old, st))
        work.append((k, j, i, new))
    for k, j, i, new in work:
        A[k, j, i] = new
    return len(work)

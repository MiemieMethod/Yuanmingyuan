"""R194 涌金桥南临水敞厅，沿既有南口向干岬收坡。"""
AIR, STONE, ANDESITE, GRASS, DIRT = 0, 1, 6, 9, 10
TUFF, SLAB = 20940, 13998


def edits():
    # 旧南阶止在 70.5。补齐宽三格的落脚，向草坡分两肩，不续成岸外栈道。
    for x, top, base in ((3075, TUFF, STONE), (3076, STONE, ANDESITE), (3077, ANDESITE, TUFF)):
        yield x, 68, 643, GRASS, DIRT
        yield x, 69, 643, AIR, top
        yield x, 68, 644, AIR, base
        yield x, 69, 644, AIR, SLAB
    # 保留原坡石、苔和植株，西折回上滩，东折接原低岸。
    yield 3074, 68, 643, GRASS, TUFF
    yield 3074, 69, 643, AIR, SLAB
    yield 3074, 67, 644, GRASS, DIRT
    yield 3074, 68, 644, AIR, GRASS
    yield 3073, 68, 644, AIR, SLAB
    yield 3078, 68, 643, AIR, TUFF
    yield 3078, 67, 644, GRASS, STONE
    yield 3078, 68, 644, AIR, SLAB
    yield 3076, 68, 645, AIR, ANDESITE
    yield 3077, 68, 645, AIR, STONE
    yield 3077, 67, 646, AIR, TUFF
    yield 3077, 68, 646, AIR, SLAB
    yield 3078, 67, 646, AIR, SLAB
    yield 3078, 67, 647, AIR, SLAB


def apply(A, low, ox=0, oz=0):
    """局部与全图共用。先查南阶、台柱、临水沿与原坡，不接受部分落格。"""
    def test(x, y, z, *ok):
        k = (z-oz, y-low, x-ox)
        if not all(0 <= p < n for p, n in zip(k, A.shape)):
            raise IndexError(('敞厅越出裁框', x, y, z))
        v = int(A[k])
        if v not in ok:
            raise ValueError(('敞厅南口异动', x, y, z, v, ok))
        return v

    for x in (3075, 3076, 3077):
        test(x, 70, 642, 11126)
        test(x, 67, 644, STONE, ANDESITE)
    for z in (626, 630, 634, 638):
        test(3079, 66, z, 5)
        test(3080, 65, z, 80)
    test(3077, 67, 647, 22388)
    test(3079, 66, 647, GRASS)
    plan = list(edits())
    count = 0
    for x, y, z, old, new in plan:
        count += test(x, y, z, old, new) == new
        test(x, 66, z, DIRT, 14, ANDESITE)
        for h in (70, 71, 72):
            test(x, h, z, AIR)
    if count == len(plan):
        return 0
    if count:
        raise ValueError('R194 南口已有部分写入，请复核')
    for x, y, z, _, new in plan:
        A[z-oz, y-low, x-ox] = new
    return len(plan)

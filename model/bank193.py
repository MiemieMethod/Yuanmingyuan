"""R193 含德园宫门西南水门。仅收北面两处干翼及坡石，不给旧额定址。"""

AIR, STONE, ANDESITE, GRASS, DIRT = 0, 1, 6, 9, 10
COARSE, GRAVEL, TUFF, SLAB = 11, 118, 20940, 13998


def edits():
    # 水边止于原干格。内坡落脚以半格转折，保留原券身、河床、桥桩和水草。
    for x, z, surface, toe, face in (
        (3049, 2538, GRASS, TUFF, STONE),
        (3050, 2538, GRASS, ANDESITE, TUFF),
        (3050, 2539, GRASS, STONE, ANDESITE),
        (3050, 2540, GRASS, TUFF, STONE),
        (3091, 2540, GRAVEL, TUFF, ANDESITE),
        (3093, 2541, GRASS, ANDESITE, TUFF),
    ):
        yield x, 65, z, DIRT, toe
        yield x, 66, z, surface, face
    # 托住原干岸石与东券外脚，不压入任一水列。
    for x, z, toe in ((3050, 2541, ANDESITE), (3092, 2540, STONE), (3092, 2541, ANDESITE)):
        yield x, 65, z, DIRT, toe
    for x, y, z, old, rock in (
        (3046, 67, 2537, GRASS, TUFF), (3043, 68, 2540, GRASS, STONE),
        (3044, 68, 2541, COARSE, ANDESITE), (3049, 67, 2540, GRASS, TUFF),
        (3092, 67, 2537, GRASS, ANDESITE), (3094, 68, 2537, COARSE, TUFF),
        (3097, 68, 2540, GRASS, STONE), (3095, 67, 2541, GRASS, ANDESITE),
    ):
        yield x, y-1, z, old, rock
        yield x, y, z, AIR, SLAB


def apply(A, low, ox=0, oz=0):
    """在 lay62 中整批核对后写入。ox、oz 是局部复验的原点。"""
    def test(x, y, z, *ok):
        k = (z-oz, y-low, x-ox)
        if not all(0 <= p < n for p, n in zip(k, A.shape)):
            raise IndexError(('岸脚区域越出局部裁框', x, y, z))
        v = int(A[k])
        if v not in ok:
            raise ValueError(('西南水门干翼异动', x, y, z, v, ok))
        return v

    for x in range(3051, 3093):
        test(x, 65, 2542, 6 if x in (3051, 3092) else 6538 if x in (3065, 3078) else 80)
    for x in (3064, 3078, 3092):
        for z in (2545, 2551):
            test(x, 65, z, 163)
    for x in (3051, 3090):
        test(x, 65, 2540, 80)
    test(3092, 65, 2536, DIRT)
    test(3092, 66, 2541, 6538)
    test(3092, 66, 2540, ANDESITE)
    test(3050, 66, 2541, TUFF)
    plan = list(edits())
    count = 0
    for x, y, z, old, new in plan:
        count += test(x, y, z, old, new) == new
        test(x, 64, z, DIRT, 1, 6, 118)
        if new == SLAB:
            for h in (1, 2):
                test(x, y+h, z, AIR)
    if count == len(plan):
        return 0
    if count:
        raise ValueError('R193 干翼已有部分写入，请合并前复核')
    for x, y, z, _, new in plan:
        A[z-oz, y-low, x-ox] = new
    return len(plan)

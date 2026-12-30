"""弓河东端与南垣外横沟之间的低水孔。成品地形就绪后、adjust 之前调用 apply(A, LOW)。
书00004140、样043-2 / 1196支持水头隔界相向。断面、底石与两次转折为复原推拟。
"""
from blockstates import sid


def throat():
    """包括两端原有明水，各格只与前后两格共边。纵墙 X1496 下正穿。"""
    return ([(x, 2540) for x in range(1483, 1502)] +
            [(1501, z) for z in range(2541, 2553)] +
            [(x, 2552) for x in range(1502, 1511)])


def apply(A, low, ox=0, oz=0):
    """只挖一格净孔，不动原水源及岸顶高程。核对全部预期旧值后统一落块。"""
    if not (ox <= 1483 and ox + A.shape[2] > 1510 and oz <= 2539
            and oz + A.shape[0] > 2553 and low <= 64 and low + A.shape[1] > 71):
        raise ValueError('弓河东口切片不足')
    cells = {}
    counts = dict.fromkeys(('水', '底石', '侧砌', '盖石', '墙脚承石'), 0)

    def before(x, y, z, old, new=None, group=None):
        k = (z-oz, y-low, x-ox)
        cur = int(A[k])
        if new and cur == sid(new):
            return
        if cur != sid(old) or k in cells:
            raise ValueError(('弓河东口旧块有变', (x, y, z), old, cur))
        if new:
            cells[k] = sid(new)
            counts[group] += 1

    path = throat()
    for x, z in (path[0], path[-1]):
        before(x, 65, z, 'water')
        before(x, 66, z, 'air')
    before(1496, 68, 2540, 'stone_bricks')
    before(1496, 71, 2540, 'white_terracotta')

    # 西头借原砌岸，保留两肩、底石和过顶砖。东头仅两块齐地盖石露出，路面不抬降。
    for x, z in path[1:-1]:
        bed = 'stone_bricks' if x == 1484 else 'dirt'
        before(x, 64, z, bed, 'stone_bricks' if x == 1484 else 'stone', '底石')
        before(x, 65, z, bed, 'water', '水')
        cover = {1508: 'gravel', 1509: 'grass_block'}.get(x, bed)
        top = 'stone_bricks' if x == 1484 else 'andesite' if x >= 1508 else 'polished_andesite'
        before(x, 66, z, cover, top, '盖石')

    # 内外转角两侧共用的角石只放一次。两端相接的旧水格不砌断。
    sides = {(x+dx, z+dz) for x, z in path[1:-1]
             for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(path)
    for x, z in sorted(sides):
        before(x, 65, z, 'stone_bricks' if x == 1484 else 'dirt', 'stone_bricks', '侧砌')

    # 横跨孔顶的三格承石接回旧墙脚。保留 Y68 以上原有砖脚、墙身和瓦脊。
    for z in (2539, 2541):
        before(1496, 66, z, 'dirt', 'polished_andesite', '墙脚承石')
    for z in range(2539, 2542):
        before(1496, 67, z, 'dirt', 'stone_bricks', '墙脚承石')
    for k, value in cells.items():
        A[k] = value
    return counts

"""宫门内东罩门前平桥。石承、木面见569/25。栏脚下梁厚取同河西桥示意。
在 studyP 终格阶段调用。只限桥的外两列，保留两端台肩、中间木行道及原栏。"""

# studyP 方块号。配对样取宫门内西罩门桥 X1197、1201，Z2532–2540。
PALE, BRICK = 5, 6538                 # polished_diorite, stone_bricks
TOP, COURSE = 13960, 11165            # polished_diorite_slab[type=top,waterlogged=false], smooth_stone


def edits():
    for x in (1391, 1395):
        for z in range(2532, 2541):
            yield x, 68, z, PALE, TOP
            yield x, 69, z, BRICK, COURSE


def apply(A, low, ox=0, oz=0):
    """核足五列原跨，整体匹配后才写入。第二次调用不再改格。"""
    if not (ox <= 1391 and oz <= 2531 and low <= 65
            and ox + A.shape[2] > 1395 and oz + A.shape[0] > 2541
            and low + A.shape[1] > 70):
        raise ValueError("hood191: insufficient bridge crop")

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def check(x, y, z, state):
        if at(x, y, z) != state:
            raise ValueError(("东罩门桥接口有变", x, y, z, state, at(x, y, z)))

    for x in range(1391, 1396):
        edge = x in (1391, 1395)
        for z, stair in ((2531, 7140), (2541, 7120)):
            for y, state in enumerate((BRICK, 7, COURSE, PALE, 7 if edge else stair), 65):
                check(x, y, z, state)
        for z in range(2532, 2541):
            check(x, 65, z, 80)      # 水面以上两层不动
            check(x, 66, z, 0)
            check(x, 67, z, 0)
            if edge:
                check(x, 70, z, 184 if z == 2536 else 11636)
            else:
                check(x, 68, z, 11088)   # 内三列原石梁上半块
                check(x, 69, z, 16)      # 木板

    cells = list(edits())
    if all(at(x, y, z) == new for x, y, z, old, new in cells):
        return 0
    for x, y, z, old, new in cells:
        check(x, y, z, old)
    for x, y, z, old, new in cells:
        A[z-oz, y-low, x-ox] = new
    return len(cells)

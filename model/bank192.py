"""弓河西口外双肩。晚图能辨路、水和墙的次序，踏石与石材为就现地补配。
只在 studyP 完工实格调用，位于 edge62-objects 写出前。坐标为 X、Y、Z。
"""

# studyP 的原状态号。下半石不含水，不改任何湿格及原盖石。
AIR, ROCK, TURF, COARSE, HALF = 0, 6, 9, 11, 13998


def edits():
    for z, sign, bank in ((2532, -1, 2528), (2539, 1, 2542)):
        # G1916 路堤的外坡。上岸、低滩、路肩各有原高，半级错开。
        yield 1072, 68, bank, TURF, HALF
        yield 1073, 67, bank - sign, TURF, HALF
        yield 1075, 67, z, AIR, HALF
        yield 1076, 67, z + sign, TURF, ROCK
        yield 1076, 68, z + sign, AIR, HALF
        # G1772 墙外。贴原涵帮并排两步宽，不挤 X1101 低道或 X1103 高道。
        yield 1102, 68, z, TURF, HALF
        yield 1102, 68, z - sign, COARSE, HALF


def apply(A, low, ox=0, oz=0):
    """先验两口与干岸。混合状态拒写，整组重入返回零。"""
    if not (ox <= 1071 and oz <= 2528 and low <= 64
            and ox + A.shape[2] > 1108 and oz + A.shape[0] > 2542
            and low + A.shape[1] > 74):
        raise ValueError('bank192: crop too small')

    def check(x, y, z, expected):
        got = int(A[z-oz, y-low, x-ox])
        if got != expected:
            raise ValueError(('弓河西口岸肩或水位有变', x, y, z, got, expected))

    for z in range(2534, 2538):
        for lo, hi in ((1075, 1084), (1100, 1108)):
            for x in range(lo, hi+1):
                check(x, 64, z, ROCK)
                check(x, 65, z, 80)
                check(x, 66, z, AIR)
                if not int(A[z-oz, 67-low, x-ox]):
                    raise ValueError(('失盖', x, z))
        for y, state in enumerate((14, 14, 14, 9216, 9216, 9216, 23274), 68):
            check(1105, y, z, state)
    for z in (2533, 2538):
        for x in (1075, 1076, 1101, 1102):
            check(x, 66, z, 6538)
        check(1102, 67, z, 6538)
    for z in (2532, 2539):
        check(1075, 66, z, ROCK if z == 2532 else COARSE)
        check(1076, 67, z, TURF)
        check(1102, 67, z, 10)
    for z in (2528, 2542):
        check(1072, 67, z, 10)
    for z in (2529, 2541):
        check(1073, 66, z, 10)
    for z in (2531, 2540):
        check(1076, 66, z, 10)
    plan = list(edits())
    done = 0
    for x, y, z, old, new in plan:
        if int(A[z-oz, y-low, x-ox]) == new:
            done += 1
        else:
            check(x, y, z, old)
        if new == HALF:
            check(x, y+1, z, AIR)
            check(x, y+2, z, AIR)
    if done == len(plan):
        return 0
    if done:
        raise ValueError('bank192: partial application')
    for x, y, z, old, new in plan:
        A[z-oz, y-low, x-ox] = new
    return len(plan)

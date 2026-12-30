"""远瀛观后北渠。沿旧盖座与干肩补四处埋脚，不碰坡面或水格。"""


def cases(ox=0, oz=0):
    return [('enclosure', '远瀛观后北渠暗段', 4204-ox, 491-oz)]


def apply(A, low, ox=0, oz=0):
    """在 qu153、qu168、qu182、qu186 之后，使用 studyP 原位材料。"""
    if not (ox <= 4200 and ox+A.shape[2] > 4208 and oz <= 485
            and oz+A.shape[0] > 497 and low <= 62 and low+A.shape[1] > 68):
        raise ValueError('缺北渠两口的完整断面')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    # 用盖座原砖与肩上安山岩。旧土、草皮、水按冻结版状态核验。
    brick, stone = at(4201, 63, 485), at(4200, 67, 485)
    if (brick, stone) != (6538, 6):
        raise ValueError('北渠原座与压肩石状态改变')
    plan = []
    for x, seat in ((4200, 4201), (4208, 4207)):
        for z, lip in ((485, 486), (497, 496)):
            if not (all(at(seat, y, z) == brick for y in range(63, 67))
                    and all(at(seat, y, lip) == 80 for y in (64, 65))
                    and at(seat, 66, lip) == 0
                    and at(x, 67, z) == stone
                    and at(x, 62, z) == at(x, 62, lip) == 10
                    and all(at(x, y, lip) in (1, 6, 20940) for y in range(64, 67))):
                raise ValueError(('原盖座或岸脚改变', x, z))
            # 盖座折一格与翼脚共面。南岸上层原有石，北岸两格埋草替为石。
            plan.extend((x, y, z, 10, brick) for y in range(63, 66))
            if z == 485:
                plan.append((x, 66, z, 9, stone))
            elif at(x, 66, z) not in (1, 20940):
                raise ValueError(('南岸压脚变化', x, z))
            plan.append((x, 63, lip, 10, stone))

    if all(at(x, y, z) == new for x, y, z, _, new in plan):
        return 0
    for x, y, z, old, _ in plan:
        if at(x, y, z) != old:
            raise ValueError(('北渠埋脚局部已改', x, y, z))
    for x, y, z, _, new in plan:
        A[z-oz, y-low, x-ox] = new
    return len(plan)

"""第六幅。西洋库房西翼三窗上的浅檐带连续转到南窗，拐角外沿随瓦口收起。"""

def cases(ox=0, oz=0):
    return [('europe', '西洋库房', 3548-ox, 622-oz)]


def edits():
    # 南窗两侧竖带的宽深以同翼现存深裙为准。止于南院门墙以前。
    for x in (3543, 3551):
        for y in range(72, 79):
            yield x, y, 622, 0, 7
    # 接 Z621 西檐下端。窄边上用整石，窗额上退半格，保留笼前暗窗及额钮。
    for x in range(3543, 3553):
        yield x, 79, 622, 0, (5 if x in (3543, 3551) else 13960)
    # 南坡两端，低瓦到高出半格的角头之间各缺两处过渡。
    # 只接住既有上翘处，不再向外或向上扩瓦。
    for x, z in ((3542, 621), (3544, 623), (3552, 623), (3554, 621)):
        yield x, 81, z, (14004 if x == 3542 else 0), 12404


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3542 and ox + A.shape[2] > 3554 and oz <= 620
            and oz + A.shape[0] > 623 and low <= 71 and low + A.shape[1] > 82):
        raise ValueError('R214 requires the south end of the western wing')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    anchors = [(3543, 79, 621, 5), (3548, 78, 622, 9096),
               (3548, 78, 623, 8670), (3552, 75, 622, 537)]
    anchors += [(x, 71, 622, 7) for x in (3543, 3551)]
    for x, y, z, k in anchors:
        if get(x, y, z) != k:
            raise ValueError(('R214 edge', x, y, z, get(x, y, z)))

    todo = []
    for x, y, z, old, new in edits():
        if y == 81 and get(x, 82, z) != 14004:
            raise ValueError(('R214 lip', x, z))
        got = get(x, y, z)
        if got == new:
            continue
        if got != old:
            raise ValueError(('R214 occupied', x, y, z, got))
        todo.append((x, y, z, new))
    for x, y, z, new in todo:
        A[z-oz, y-low, x-ox] = new
    return len(todo)

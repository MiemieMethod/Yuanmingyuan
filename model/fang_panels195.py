"""方河院南北壁柱与海棠纹。只更换平墙画框、补内面，避开南门、水关和东段。"""

NAME = '方河及线法画围墙'


def frames195():
    # 不改祖本各段的取整方式。南墙分段沿用水关开口两边的原堂界。
    yield 589, [4602 + round(i * 482 / 42) for i in range(33)], True
    yield 715, ([4796 - round(i * 194 / 18) for i in range(18, 2, -1)]
                + [4805 - round(i * 41 / 3) for i in (2, 1, 0)]), False
    yield 715, ([4867 - 14 * i for i in (3, 2, 1)]
                + [5084 - round(i * 248 / 24) for i in range(21, 10, -1)]), True


def cases(ox=0, oz=0):
    # lay62 每窗 31 格，按墙分开记同一地物，窗缘无交叠。
    return [('europe', NAME, x-ox, z-oz) for z in (589, 715)
            for x in range(4617, 4971, 31)]


def apply(A, low, ox=0, oz=0):
    # 直接用同朝向已建第一堂的格样。采样在柱内，不取西端旧共柱。
    if low > 68 or low+A.shape[1] < 78 or not (ox <= 4602 and ox+A.shape[2] > 4981
                                               and oz <= 588 and oz+A.shape[0] > 716):
        raise ValueError('方河院局部范围不全')
    edits = []
    for z, knots, join in frames195():
        face = A[z-oz, 69-low:78-low]
        wall = A[z-oz+(-1 if z == 589 else 1), 69-low:78-low]
        a, b = (4969 if z == 589 else 4970) - ox, 4981 - ox
        pillar = face[:, a+1]
        plain = wall[:, a+2]
        eave = face[:, a+2]
        if (not pillar.all() or not plain.all() or not eave[7:].all()
                or eave[:7].any() or not (pillar == face[:, b-1]).all()):
            raise ValueError(('东段格样不符', z))
        # 旧堂界和水关肩柱不混用。保留起点和断头实垛。
        for left, right in zip(knots, knots[1:]):
            for x in range(left+1, right+1):
                joint = x == right
                if joint and right == knots[-1] and not join:
                    continue
                k = x-ox
                old = face[:, k]
                if joint:
                    if not old.all() or old[0] != pillar[0] or old[2] != pillar[2]:
                        raise ValueError(('旧分界柱已变', x, z))
                elif old.any():
                    raise ValueError(('堂内有物', x, z))
                # 取原格样的双柱、反向折角、横带和挑檐，宽堂内收一格。
                inset = 4 if right-left >= 14 else 3
                l, r = x-left, right-x
                if min(l, r) == 1:
                    source = pillar
                    if not A[z-oz, 68-low, k]:
                        raise ValueError(('柱基无着', x, z))
                elif min(l, r) < inset:
                    source = eave
                elif l-inset < 2:
                    source = face[:, a+3+l-inset]
                elif r-inset < 2:
                    source = face[:, b-3-r+inset]
                else:
                    source = face[:, a+5]
                # 原背皮色框改作同东段素壁，顶、脚、外墙位置不动。
                back = wall[:, k]
                if not back.all() or back[0] != plain[0] or (back[6:] != plain[6:]).any():
                    raise ValueError(('旧墙面不符', x, z))
                # 西北首堂背面是 G1783 侧槽口的原视面，留整堂色石。
                rear = back if z == 589 and left == 4602 else plain
                edits.append((old, source.copy(), back, rear.copy()))
    count = 0
    for old, source, back, plain in edits:
        count += int((old != source).sum() + (back != plain).sum())
        old[:] = source
        back[:] = plain
    return count

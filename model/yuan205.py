"""远瀛观东西口。图73两门沿旧线，图48西塔口仅补低隔、收边。"""
NAME = '西喷水塔外中口短隔与收边'


def cases(ox=0, oz=0):
    return [('europe', NAME, 4112-ox, 648-oz),
            ('europe', '远瀛观东西夹道短墙', 4291-ox, 590-oz)]


def edits():
    # 西塔中口。留南北旁路，西直边不接两端隔墙。四周各半级，横越仍可行。
    for z in range(646, 651):
        yield 4111, 69, z, 0, 11102
        yield 4112, 69, z, 0, 11102 if z in (646, 650) else 11166
        yield 4113, 69, z, 0, 11102
    # 俯图西宽东窄，折角共边。中部三墨迹未定物类，保留旧坪。
    for side in (-1, 1):
        for x, d in ((4114, 2), (4115, 2), (4116, 2), (4116, 1), (4117, 1), (4118, 1)):
            yield x, 69, 648 + d*side, 0, 11102
    yield 4118, 69, 648, 0, 11102
    # 东夹道北边线。只在旧梁下及入口转角补齐同高踏石。
    for x in range(4292, 4298):
        yield x, 68, 585, 9, 6 if x == 4295 else 5


def apply(A, low, ox=0, oz=0):
    if not (ox <= 4111 and oz <= 584 and ox+A.shape[2] > 4297
            and oz+A.shape[0] > 650 and low <= 67 and low+A.shape[1] > 74):
        raise ValueError('R205 需覆盖西塔口和东夹道两处断面')
    changes = []
    for x,y,z,old,new in edits():
        i,j,k = z-oz, y-low, x-ox
        state = int(A[i,j,k])
        if state not in (old,new):
            raise ValueError(('R205 旧格冲突', x,y,z,state))
        if z == 585:
            if int(A[i+1,j,k]) != new or int(A[i,j-1,k]) != 10:
                raise ValueError(('R205 夹道底脚变更', x,z))
        elif int(A[i,j-1,k]) not in (5,6) or A[i,j+1:j+4,k].any():
            raise ValueError(('R205 中口净空或旧铺有变', x,z))
        if state == old:
            changes.append(((i,j,k),new))
    for pos,state in changes:
        A[pos] = state
    return len(changes)

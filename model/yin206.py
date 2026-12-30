"""海晏堂西面弧梯。长盂下挑沿与内帮压线，南北两侧同在第十幅。"""
NAME = '海晏堂弧梯内槽下承石与束线'
# 由上向下，距中轴的格数、向池挑出的边线X与盂底Y。
# 已由原折角石占住的行不再加层。中央垂饰下沿只接墙上的细线。
BAYS = ((8,3894,79),(10,3893,78),(12,3891,77),(16,3888,75),
        (17,3887,75),(18,3887,74),(19,3887,74),(20,3887,74),
        (21,3887,74),(22,3887,74),(23,3887,74),(24,3887,74),
        (28,3884,72))


def cases(ox=0, oz=0):
    return [('europe', NAME, 3887-ox, 648+side*23-oz) for side in (-1,1)]


def edits():
    for side in (-1,1):
        for t, x, y in BAYS:
            z = 648 + side*t
            if t != 22:
                yield x, y-1, z, 0, 13984  # smooth_quartz_slab 上半
            if t in (8,12,18):
                # 逐跑收进，补挑沿上方断开的转角，紧靠旧压边。
                yield x, y, z, 0, 11167
            yield x+1, y-2, z, 11166, 11167  # 帮面贴线，等体积


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3884 and oz <= 620 and ox+A.shape[2] > 3895
            and oz+A.shape[0] > 676 and low <= 68 and low+A.shape[1] > 79):
        raise ValueError('R206 需覆盖海晏堂两梯内帮')
    pending = []
    for x,y,z,old,new in edits():
        p,q,r = z-oz, y-low, x-ox
        k = int(A[p,q,r])
        if k not in (old,new):
            raise ValueError(('R206 旧格冲突',x,y,z,k))
        if not old and new == 11167 and A[p,q,r+1] != 5:
            raise ValueError(('R206 盂下收角失去依托',x,y,z))
        if new == 13984 and (A[p,q,r+1] != 11166 or A[p,q-1,r] != 0):
            raise ValueError(('R206 挑沿需靠实墙，下方留空',x,y,z))
        if k == old:
            pending.append(((p,q,r),new))
    for pos,new in pending:
        A[pos] = new
    return len(pending)

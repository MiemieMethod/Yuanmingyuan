"""G1229. Detail on the visible face only. Use on studyP before edge62-objects."""
TITLE = '方外观西弯小桥'


def apply(A, low, ox=0, oz=0):
    """Use the existing post ornament and the two pier capitals as palette references."""
    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    pending = {}

    def put(x, y, z, old, new):
        if at(x, y, z) != old or (x, y, z) in pending or old == new:
            raise ValueError(('G1229 南面原格不合', x, y, z))
        pending[x, y, z] = new

    rose = at(3682, 72, 654)       # 同向小结，沿用原瓶座饰的浅色
    carved = at(3684, 67, 653)     # 墩头叶饰
    base = at(3680, 68, 653)
    if (rose, carved, base) != (8670, 536, 9096):
        raise ValueError('G1229 瓶座或墩头已改')

    # 第八幅近面，三处券花旁各有小结。取券上带实面为托，不切倒阶。
    for key in (3682, 3686, 3690):
        # 花心上卷与旧下瓣合为一组。下瓣及券腹保留。
        if at(key, 68, 654) != 5759:
            raise ValueError('G1229 券花下瓣已变')
        put(key, 69, 653, 13382, carved)
        put(key, 69, 654, 0, 5759)
        for x in (key-1, key+1):
            put(x, 69, 653, 13462, base)
            put(x, 69, 654, 0, rose)

    for side in (-1, 1):
        # 两岸外券叶脚。只换露面，水下和券内缘保持原状。
        put(3686+side*6, 67, 653, 6, carved)
        # 垂弧末端低回，向内收卷。卷芯贴在整石上。
        x = 3686+side*7
        put(x, 69, 653, 0, carved)
        put(x, 70, 653, 0, 13986)
        put(x, 69, 654, 0, rose)
        put(x+side, 69, 653, 0, 13986)

    for (x, y, z), state in pending.items():
        A[z-oz, y-low, x-ox] = state
    return len(pending)

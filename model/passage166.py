"""茜园门东夹院西侧短框，studyL 局部。只校木隔，不通墙。"""


def _plan():
    dst = {}

    def col(x, z, y, before, after):
        assert len(before) == len(after)
        for h, (a, b) in enumerate(zip(before, after), y):
            assert (x, h, z) not in dst
            dst[x, h, z] = (a, b)

    # 撤偏到沟北挑石上的旧木隔。保留 Y69 沟口半石及 X3915 贯通瓦口。
    for k in range(-3, 4):
        z = 2060 + k
        col(3914, z, 74, [23358], [0])
        tr = [178] * 3 if abs(k) == 3 else [164, 6069, 11428]
        col(3915, z, 68, [6538, 14010 if k == 3 else 7, *tr, 179],
            [6538, 14010, 0, 0, 0, 0] if k == 3 else [9, 0, 0, 0, 0, 0])

    # 纵框依准底朝小院侧凸出。木隔方向参同院西口 X3889。
    for k in range(-3, 4):
        z = 2055 + k
        tr = [178] * 3 if abs(k) == 3 else [164, 6085, 11443]
        timber = [6538, 7, *tr, 179]
        wall = [6538, 6538, 9216, 9216, 9216, 9216]
        col(3916, z, 68, wall, wall)
        col(3917, z, 68, [9, 0, 0, 0, 0, 0], timber)
        col(3918, z, 74, [0], [23358])
    return dst


def apply(A, low, ox=0, oz=0):
    """A[z-oz,y-low,x-ox]。已校时返回 0，首次返回 96。"""
    if not (ox <= 3914 and ox + A.shape[2] > 3918
            and oz <= 2052 and oz + A.shape[0] > 2063
            and low <= 67 and low + A.shape[1] > 75):
        raise ValueError("R166 东侧短框检查范围不足")

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for z in range(2052, 2064):
        eaves = [23356, 23274, 23358 if z == 2061 else 23356]
        if [at(x, 74, z) for x in (3915, 3916, 3917)] != eaves or at(3916, 75, z) != 23358:
            raise ValueError(("R166 瓦口有异", z))
        if any(at(x, 67, z) in (0, 80) for x in (3915, 3916, 3917)):
            raise ValueError(("R166 土石基有异", z))
    goal = _plan()
    present = {p: at(*p) for p in goal}
    wanted = {p: v[1] for p, v in goal.items()}
    if present == wanted:
        return 0
    base = {p: v[0] for p, v in goal.items()}
    if present != base:
        raise ValueError("R166 版本不符或混合面，未写入")
    edits = [(p, v) for p, v in wanted.items() if present[p] != v]
    for (x, y, z), v in edits:
        A[z-oz, y-low, x-ox] = v
    return len(edits)

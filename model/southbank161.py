"""绮春园宫门外纵沟第二跨的西岸。studyL，south152 落岸后调用。

图 71 与故宫书00005462 的两折界头都向西退。只用原地表的土色勾出近端。
盖口西面三级台差各嵌半级，示意缓坡，不代表曾有砌石大路、闸墙或踏跺。
"""
# 拐点 X Z、沿沟延伸方向、沿沟长度、西折长度。长度不计拐点。
CORNERS = ((3655, 3860, -1, 17, 19), (3651, 3890, 1, 18, 17))
# 坡肩 X 和原草顶上方空格 Y。中间各级原土不换。
RISES = ((3656, 64), (3660, 65), (3663, 66))


def plan():
    for x, z, sign, reach, width in CORNERS:
        yield x, 63, z, 6542
        for length, dx, dz in ((reach, 0, sign), (width, -1, 0)):
            for j in range(1, length + 1):
                # 只表现近沟地界。末端分散回草地，不画成封闭院墙。
                if j == length - 1:
                    continue
                soil = 22447 if j in (4, 9, 12, length) else 11
                yield x + j*dx, 63, z + j*dz, soil
    for x, y in RISES:
        for z in range(3872, 3875):
            yield x, y, z, 13998


def apply(A, low, ox=0, oz=0, book=None):
    """Z、Y-low、X。仅在原地界和西脚仍为预期状态时接入，重复执行不叠高。"""
    if not (ox <= 3634 and oz <= 3843 and low <= 62 and
            ox+A.shape[2] >= 3674 and oz+A.shape[0] >= 3909 and low+A.shape[1] >= 70):
        raise ValueError('纵沟西脚窗口需含两折地界及 G1871 跨心')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def guard(x, y, z, *allow):
        if at(x, y, z) not in allow:
            raise ValueError(('纵沟西脚底图不合', x, y, z, at(x, y, z), allow))

    for y, k in ((65, 80), (66, 0), (67, 1)):
        guard(3672, y, 3873, k)
    pending = []
    for x, y, z, target in plan():
        old = 9 if y == 63 else 0
        guard(x, y, z, old, target)
        guard(x, y-1, z, 10 if y == 63 else 9)
        if y != 63:
            guard(x+1, y, z, 9)
            guard(x-1, y-1, z, 9)
        for h in range(y+1, y+4):
            guard(x, h, z, 0)
        if at(x, y, z) == old:
            pending.append([x, y, z, target])
    for x, y, z, k in pending:
        A[z-oz, y-low, x-ox] = k
    if book is not None:
        book.extend(pending)
    return len(pending)

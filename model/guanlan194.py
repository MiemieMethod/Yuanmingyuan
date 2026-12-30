"""观澜堂后卷。咸丰五年查准底样 042-11-2 表四、图73，旧位收框。
仅适配 studyP 的全局方块状态号。两次间分中，明间在床后。
"""
# 此处位于连接态整理之后。保留原白窗心，显式写回两端及床背一侧的连接。
# 深木、梃位和床足收法是表现手段，不据此定扇数、器名。
WEST_BAY = (11615, 9247, 9262, 11616, 9247, 9262, 11600)
EAST_BAY = (11615, 9247, 9262, 11616, 9247, 9262, 11588)
SEAT_BAY = (11611, 9243, 9258, 11612, 9243, 9258, 11596)
GRAIN_X, UPRIGHT, GRAIN_Z = 177, 178, 179  # 去皮深色橡木
PANE_EW, PANE_EWS = 9246, 9242
CAP_TOP, CAP_BOTTOM = 11058, 11060


def edits194():
    for mid, z, before in ((3212, 1633, WEST_BAY), (3228, 1633, EAST_BAY),
                           (3220, 1641, SEAT_BAY)):
        light = PANE_EWS if z == 1641 else PANE_EW
        for i, old in enumerate(before):
            x = mid + i - 3
            # 墙身留下一层。上框抵枋，立梃落在下槛，原四列窗心不减。
            yield x, 73, z, 22, GRAIN_X
            for y in range(74, 77):
                yield x, y, z, old, UPRIGHT if i in (0, 3, 6) else light
            yield x, 77, z, 6417, GRAIN_X

    # 后明间东西栏杆罩。只降四段扶手半格，两个二格净口原位不动。
    for x in (3216, 3224):
        for z in (1627, 1632):
            yield x, 74, z, CAP_TOP, CAP_BOTTOM

    # 明间宝座床背原有两柱，顺两端收边至前足，床面与毡、嵌板均留。
    for x in (3217, 3223):
        yield x, 72, 1643, CAP_TOP, GRAIN_Z
        yield x, 72, 1644, CAP_TOP, UPRIGHT


def apply(A, low, ox=0, oz=0):
    """先验全部锚格，错版即退。局部复验可传窗口原点。"""
    pending = {}
    for x, y, z, old, new in edits194():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R194 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R194 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)

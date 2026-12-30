"""R165。studyL 的 zao155 后、adjust 前调用。东池南湾两段房架，旧额名不移。
样1704、样1203及书00005462校相对位置。格心、短挂、木槛为推拟。
"""
AIR, BRICK, STRIP = 0, 6538, 7
PINE, RED, FIR_JAMB, FIR_RAIL = 16, 22, 163, 164
RED_JAMB, RED_RAIL = 184, 185
FIR_CAP, DARK_CAP = 11028, 11058
BOTH, NORTH_END, RED_BOTH = 11444, 11448, 11636


def blocks():
    # G1442。旧柱 X207/215/225/233。南檐向里各收两格作矮裙、透棂与边梃，
    # 北面只挂短枋，让开原侧出。保留两盏悬灯及中部与西连屋相接的穿行口。
    for x in (215, 225):
        for z in range(2413, 2420):
            yield x, 69, z, BRICK, RED_RAIL
            if z != 2417:
                yield x, 74, z, AIR, RED_RAIL
        # 南廊中缝落回 Z2421 原干脚，纵枕与三排横枕同高。下方不补柱。
        yield x, 69, 2421, BRICK, RED_RAIL
        for z in (2413, 2414):
            yield x, 73, z, AIR, DARK_CAP
        for y in range(70, 74):
            yield x, y, 2418, AIR, RED_JAMB
        yield x, 70, 2419, AIR, RED
        for y in (71, 72):
            yield x, y, 2419, AIR, RED_BOTH
        yield x, 73, 2419, AIR, RED_RAIL

    # G1423。原七间柱缝六道，面院两道缺短分。照邻段续作，不穿南背墙。
    # 靠背墙只进一格，Z2462..2465 四格通道不缩窄。保持原有灯与山口。
    for x in (248, 254, 260, 268, 274, 280):
        if x in (254, 274):
            for z, bar in ((2460, BOTH), (2461, NORTH_END)):
                yield x, 70, z, AIR, PINE
                for y in (71, 72):
                    yield x, y, z, AIR, bar
        yield x, 73, 2460, AIR, FIR_CAP
        for y in (70, 71, 72):
            yield x, y, 2466, AIR, FIR_JAMB
        # 接入背墙上方原枋。旧墙内披的下半瓦在这里与枋底相隔半格。
        yield x, 73, 2466, 23358, FIR_RAIL
        for z in (2462, 2463, 2464, 2465):
            yield x, 69, z, STRIP if z == 2465 else BRICK, FIR_RAIL


def apply(A, low, ox=0, oz=0):
    """在已合成的 A[z-oz, y-low, x-ox] 落格。先核再写，可重复调用。"""
    pending = []
    for x, y, z, old, new in blocks():
        k, j, i = z - oz, y - low, x - ox
        if not (0 <= k < A.shape[0] and 0 <= j < A.shape[1] and 0 <= i < A.shape[2]):
            raise ValueError(('东池南湾局部范围不足', x, y, z))
        state = int(A[k, j, i])
        if state == new:
            continue
        if state != old:
            raise ValueError(('南湾房架原格有异', x, y, z, old, state))
        pending.append((k, j, i, new))
    for k, j, i, new in pending:
        A[k, j, i] = new
    return len(pending)

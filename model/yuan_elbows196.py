"""远瀛观外垣两处南折。取同一段墙已合成的北端断面，反向收南端。"""

# 名称、南端原墙轴交点、朝沟一侧、同边北端旧角
ELBOWS = (
    ('远瀛观外垣西折南端', 4044, 532, 1, 4048, 472),
    ('远瀛观外垣东折南端', 4348, 544, -1, 4344, 476),
)


def cases(ox=0, oz=0):
    return [('europe', name, x+side-ox, z+1-oz)
            for name, x, z, side, _, _ in ELBOWS]


def apply(A, low, ox=0, oz=0):
    """在 turn175、ruofan186 后调用。只补折点外露的 2×2 缺角。"""
    if not (ox <= 4044 and oz <= 470 and ox+A.shape[2] > 4348 and
            oz+A.shape[0] > 546 and low <= 67 and low+A.shape[1] > 79):
        raise ValueError('需要完整的外垣四角断面')
    edits = []
    for name, x, z, dx, u, v in ELBOWS:
        def column(a, b):
            return A[b-oz, 67-low:80-low, a-ox]
        # 直墙端接三格墙身、五格脚和两挑檐。墙脊在转心，不能横向长出。
        edge, end = column(x+dx,z), column(x,z+1)
        if not (edge[1:12].all() and end[1:12].all() and
                edge[1]==end[1]==edge[2]==end[2] and edge[11]==end[11]):
            raise ValueError((name, '直段未就位'))
        for i, j in ((1,1), (2,1), (1,2), (2,2)):
            src = column(u-i*dx, v-j)
            dst = column(x+i*dx, z+j)
            # 墙皮和基层沿用北转角一次。檐口侧列仅脚和上半瓦。
            if not (dst[0] and dst[1]==column(x+3*dx,z+1)[1] and
                    not dst[2:].any() and src[1]==src[2]==end[1] and
                    src[10] and not src[12]):
                raise ValueError((name, i, j, '未满足干地和空位条件'))
            if i==j==1:
                if not (src[1:12].all() and src[11]==end[11] and src[3]==edge[3]):
                    raise ValueError((name, '原墙面不合'))
            elif src[3:10].any() or src[11] or not (
                    src[10]==column(x+2*dx,z)[10]==column(x,z+2)[10]):
                raise ValueError((name, '檐头不合'))
            edits.append((dst[1:12], src[1:12].copy()))
    count = sum(int((a != b).sum()) for a, b in edits)
    if count != 40:
        raise ValueError(('两折角预期40格', count))
    for dst, src in edits:
        dst[:] = src
    return count

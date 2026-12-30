"""海晏堂两水车房明窗。接两列横带，补西房四窗的卷肩与下端。"""

WEST = '西水车房南门与格窗'
EAST = '东水车房与双梯'


def cases(ox=0, oz=0):
    return [('europe', title, center-ox, z-oz)
            for center, title in ((3976, WEST), (4048, EAST))
            for z in (629, 667)]


def apply(A, low, ox=0, oz=0):
    # 双翼同一刻本的相应窗肩。读取已完成的东房同向构件，保留原状态。
    # 仅在第66版 studyP 对应格局调用，四个登记窗各 31×31，彼此分开。
    if not (ox <= 3966 and ox+A.shape[2] > 4058 and
            oz <= 628 and oz+A.shape[0] > 668 and
            low <= 70 and low+A.shape[1] > 81):
        raise ValueError('缺两翼下层窗格')
    edits = {}

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def put(x, y, z, orig, block):
        if (x, y, z) in edits or orig != get(x, y, z) or not block or orig == block:
            raise ValueError(('水车房窗格已变', x, y, z))
        edits[x, y, z] = block

    for k in (-1, 1):
        face, drip = 648+19*k, 648+20*k
        for j in (-1, 1):
            w, e = 3976+7*j, 4048+7*j
            # 两道横线均到柱边。上带分列在圆饰两侧，不通穿中央券门。
            band = get(e+2*j, 80, face)
            if not (band == get(e-2*j, 80, face) and
                    get(w, 80, face) == get(e, 80, face) and
                    get(w, 78, drip) == get(e, 78, drip)):
                raise ValueError('两翼窗额或上带不合')
            for u in (-2, 2, -3*j):
                put(w+u, 80, face, 0, band)
            put(e-3*j, 80, face, 0, band)
            # 版十一、十三。肩头先出，向下兜住两端。只用侧边，不盖窗心。
            for u in (-2, 2):
                put(w+u, 70, face, get(w, 70, face), get(e+u, 70, face))
                put(w+u, 77, drip, 0, get(e+u, 77, drip))
                put(w+u, 78, drip, 0, get(e+u, 78, drip))
            for u in (-1, 1):
                for y in (78, 80, 81):
                    put(w+u, y, drip, 0, get(e+u, y, drip))
            for y in (79, 81):
                put(w, y, drip, 0, get(e, y, drip))
    if len(edits) != 72:
        raise ValueError('窗肩及线脚数量不合')
    for (x, y, z), state in edits.items():
        A[z-oz, y-low, x-ox] = state
    return len(edits)

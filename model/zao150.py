"""藻园外西沟东岸。样1203与书00005462可辨北短、南长的两段土岗。
仅在既有草地加土，缺口及南端斜路留开。截面和起伏按本地地坪推拟。
"""
from math import sin


# Z、脊线X、西肩、东肩、山脊顶格Y。北头避马圈，南头止于斜路前。
_NORTH = (
    (2583,  88,  6,  7, 67), (2590,  90, 10, 11, 70),
    (2598,  93, 11, 13, 71), (2607, 100, 14, 12, 70),
    (2616,  99, 12, 15, 69), (2624, 104, 14, 11, 70),
    (2632, 105, 10, 13, 68), (2638, 111, 10,  8, 66),
    (2641, 111,  6,  6, 63),
)
_SOUTH = (
    (2650,  93,  7,  6, 63), (2658,  96, 13, 11, 68),
    (2668, 102, 18, 16, 69), (2683,  99, 15, 20, 68),
    (2701, 101, 19, 17, 67), (2715,  97, 16, 15, 66),
    (2736, 101, 20, 16, 68), (2753,  97, 15, 19, 67),
    (2765,  98, 21, 18, 68), (2789,  96, 19, 17, 69),
    (2801,  93, 15, 14, 67), (2811,  95, 13, 15, 66),
    (2826,  93, 21, 17, 68), (2850,  94, 18, 24, 69),
    (2869,  97, 18, 23, 68), (2882,  94, 16, 15, 66),
    (2896,  89, 18, 21, 67), (2920,  86, 21, 25, 69),
    (2933,  86, 19, 19, 68), (2952,  94, 22, 17, 67),
    (2967, 100, 17, 14, 66), (2983,  99, 14, 18, 68),
    (2998, 102, 18, 21, 69), (3015, 104, 15, 17, 68),
    (3033, 101, 11, 14, 66), (3050, 108, 14, 14, 67),
    (3064, 111, 12, 10, 66), (3078, 112,  6,  7, 62),
)
# 长岗近北端向东分叉，和短岗之间不铺土。
_SPUR = (
    (2651, 120,  6,  7, 63), (2657, 119, 10, 10, 67),
    (2664, 114, 13, 11, 68), (2673, 104, 14, 12, 67),
    (2683, 101, 10,  9, 62),
)


def _heights():
    import numpy as np
    result = np.full((510, 100), 62, dtype=int)
    for line in (_NORTH, _SOUTH, _SPUR):
        for a, b in zip(line, line[1:]):
            for z in range(a[0], b[0]):
                t = (z-a[0])/(b[0]-a[0])
                cx, w, e, top = [u+(v-u)*t for u,v in zip(a[1:], b[1:])]
                for x in range(int(cx-w), int(cx+e)+1):
                    q = abs(x-cx)/(w if x < cx else e)
                    h = top - (top-62)*q**1.65 + .23*sin(.27*x+.23*z) + .18*sin(.54*x-.14*z)
                    idx = z-2580, x-50
                    result[idx] = max(result[idx], round(h))
    # 只削拟加的土，邻格最多差一级。保留原坡脚。
    for view in (result, result[::-1], result.T, result.T[::-1]):
        for i in range(1, len(view)):
            np.minimum(view[i], view[i-1]+1, out=view[i])
    return result


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """成品网格，移原树随坡上抬。遇新增建筑先报出，整段复核后一次提交。"""
    import numpy as np
    from blockstates import NAME, sid as default_sid
    if sid is None:
        sid = default_sid
    if not (ox <= 50 and oz <= 2580 and low <= 63 and ox+A.shape[2] >= 150
            and oz+A.shape[0] >= 3090 and low+A.shape[1] >= 96):
        raise ValueError('西沟东岗核验窗不全')
    src = A[2580-oz:3090-oz, 63-low:96-low, 50-ox:150-ox]
    grass, dirt, air = (sid(k) for k in ('grass_block', 'dirt', 'air'))
    ground = src == grass
    h = ground.argmax(axis=1) + 63
    target = _heights()
    if np.any((target >= 63) & (ground.sum(axis=1) != 1)):
        raise ValueError('东岗范围地表已更换')
    delta = np.maximum(0, target-h)
    if not delta.any():
        return 0

    woody = [i for i in np.unique(src) if NAME[i].endswith(('_log','_wood','_leaves'))]
    tree = np.isin(src, woody)
    canopy = tree.any(axis=1)
    herbs = {sid(k) for k in ('grass','fern','dandelion','poppy','blue_orchid',
                              'white_tulip','oxeye_daisy','lily_of_the_valley')}
    out = src.copy()
    # 一片相接的树冠连同枝干平移。多株并冠时以抬升最多的根为准，
    # 只在较低的根部接回同种树干。绝不将树冠逐列拉伸。
    seen = set()
    for start in zip(*np.where(canopy & (delta > 0))):
        if start in seen:
            continue
        todo = [start]
        seen.add(start)
        roots, points = [], []
        for j, i in todo:
            if j in (0,509) or i in (0,99):
                raise ValueError('东岗树冠超窗')
            for y in np.flatnonzero(tree[j,:,i]):
                points.append((j,y,i))
                if y+63 == h[j,i]+1 and NAME[src[j,y,i]].endswith(('_log','_wood')):
                    roots.append((j,y,i))
            for z in range(j-1,j+2):
                for x in range(i-1,i+2):
                    if canopy[z,x] and (z,x) not in seen:
                        seen.add((z,x))
                        todo.append((z,x))
        if not roots:
            raise ValueError('东岗树木缺根')
        rise = max([delta[j,i] for j,y,i in roots] +
                   [delta[j,i]+h[j,i]+1-(y+63) for j,y,i in points
                    if delta[j,i] and (j,y,i) not in roots])
        for j,y,i in points:
            out[j,y,i] = air
        for j,y,i in points:
            if y+rise >= out.shape[1] or out[j,y+rise,i] != air:
                raise ValueError('东岗树冠上方有占用')
            out[j,y+rise,i] = src[j,y,i]
        for j,y,i in roots:
            out[j,y+delta[j,i]:y+rise,i] = src[j,y,i]

    for j,i in zip(*np.where(delta > 0)):
        y, t = h[j,i]-63, target[j,i]-63
        old = int(out[j,y+1,i])
        plant = old in herbs
        if np.any(out[j,y+1+int(plant):t+1,i] != air) or (plant and out[j,t+1,i] != air):
            raise ValueError(('东岗坡面已占用', int(i+50), int(j+2580)))
        out[j,y:t,i] = dirt
        out[j,t,i] = grass
        if plant:
            out[j,t+1,i] = old
    j,y,i = np.where(out != src)
    if book is not None:
        book.extend(np.column_stack((i+50,y+63,j+2580,out[j,y,i])).tolist())
    src[:] = out
    return len(i)

"""第67版 C 稿，藻园东池两岸。仅托原台、原阶和桥肩，保留所有水格及上部结构。
用于 studyP 最后一次对象采样。状态号在 verify.py 中从冻结底及历史实差交叉还原。
"""


def cases():
    return [('enclosure', '夕佳书屋', 250, 2403),
            ('enclosure', '藻园东池东岸廊屋', 290, 2400)]


def blocks():
    # 由 Y65 向上。每列均在既有旱地内，底从水面高度收脚。
    earth, turf, grit, gravel, moss = 10, 9, 11, 118, 22388
    stone, grey, ash, tuff, brick, half = 1, 6, 7, 20940, 6538, 13998

    def face(x, z, old_top, layers, step=False):
        for n, v in enumerate(layers):
            old = old_top if n == len(layers) - 1 else earth
            if old != v:
                yield x, 65 + n, z, old, v
        if step:
            yield x, 65 + len(layers), z, 0, half

    # 池间横屋南台西沿 X246 的原砌帮在 Z2413 截断。分两行向东抵桥台。
    for x in (246, 247, 248):
        for z in (2414, 2415):
            yield from face(x, z, turf, (brick, brick, brick, ash) if x == 246 or z == 2415
                            else (earth, earth, grey, grey))
    # 原旱肩向西南收成低矶。Z2417 原露石不移，半踏顺现状错列。
    yield from face(248, 2416, turf, (stone, grey, tuff, ash), True)
    yield from face(248, 2417, turf, (stone, tuff, grey, tuff))
    yield from face(248, 2418, turf, (grey, stone, grey))
    yield from face(247, 2418, gravel, (tuff, stone, gravel))
    yield from face(247, 2417, grit, (stone, grey, grey), True)
    yield from face(247, 2416, gravel, (stone, grey, grey, gravel))
    yield from face(246, 2417, stone, (grey, tuff, stone))
    yield from face(246, 2416, turf, (stone, grey, grey))
    yield from face(245, 2416, grit, (tuff, stone, grey), True)
    yield from face(245, 2415, turf, (grey, stone, tuff, grey))
    yield from face(245, 2414, turf, (earth, stone, grey, grey), True)

    # 桥西头北侧三处台面下夹苔与草，收至原斜岸。保留 X255 的牛腿。
    yield from face(255, 2414, earth, (brick, brick, grey))
    yield from face(255, 2415, moss, (stone, grey, brick, ash))
    yield from face(256, 2414, turf, (grey, stone, grey, grey))
    yield from face(257, 2414, turf, (stone, grey, tuff, grey))
    yield from face(257, 2413, moss, (stone, grey, moss))
    yield from face(258, 2413, gravel, (tuff, stone, gravel))
    yield from face(259, 2412, turf, (stone, grey, tuff))
    yield from face(260, 2411, turf, (grey, tuff, grey))

    # 东列中框前西阶两肩。夹岸留出一段土坡，未据图上细线向池中接廊。
    for z, top, base, mid, cap in (
            (2392, moss, grey, tuff, moss), (2393, turf, stone, grey, tuff),
            (2394, turf, grey, stone, grey), (2395, turf, stone, grey, ash),
            (2403, turf, grey, tuff, grey), (2404, turf, stone, grey, tuff),
            (2405, turf, tuff, stone, turf)):
        yield from face(280, z, top, (base, mid, cap))
    # 东桥台西北原岸 Z2412 有一整级，石面转向南接阶口，止在原栏外。
    yield from face(280, 2410, turf, (tuff, stone, turf))
    yield from face(280, 2411, gravel, (stone, grey, grey))
    yield from face(280, 2412, turf, (grey, tuff, grey), True)
    yield from face(279, 2412, grey, (stone, tuff, grey))
    yield from face(278, 2413, turf, (grey, stone, tuff))
    yield from face(279, 2413, turf, (tuff, grey, grey))
    yield from face(280, 2413, turf, (grey, stone, grey, ash))
    yield from face(281, 2413, turf, (earth, earth, grey, grey))


def apply(A, low, ox=0, oz=0):
    if ox > 245 or oz > 2392 or low > 65 or ox+A.shape[2] <= 281 or oz+A.shape[0] <= 2418 or low+A.shape[1] <= 69:
        raise ValueError('zaochi195 bounds')
    patch = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        current = int(A[key])
        if current == new:
            continue
        if current != old or key in patch:
            raise ValueError(('zaochi195 conflict', x, y, z, current, old))
        patch[key] = new
    for k, v in patch.items():
        A[k] = v
    return len(patch)


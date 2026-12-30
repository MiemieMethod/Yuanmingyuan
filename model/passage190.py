"""绿油门北冈下单框及西北横墙搭接。无额，未与铁门对应。"""
from hashlib import sha256
from struct import pack

CENTER = (3411, 1818)
WINDOWS = ((3375, 1815, 73, 3377, 1817, 77),
           (3406, 1813, 68, 3416, 1826, 80))
BEFORE = ('a614c2a04846ffb368088c5cbcfbebb1c70df208e1e84377adae406053c239d4', 'f7674b7520c6cd229847d743e72731548cb854cc97b6f4ebe58f361d9df4789f')
AFTER = ('149cacd264547967c50478730699c1c500669f183a10f6e648213606595932b3', 'ea1f50dfce0bb3f86aee87af5e1fe11ac23ccac4bc5b83cfc81404dce8e3b4fe')
BRICK, STONE, DRESSED, BASE = 6538, 6, 7, 11165
POST, BEAM, TIE = 178, 148, 150
TILE, EAVE, RIDGE, STEP = 23274, 23358, 23769, 11126


def plan():
    # 横墙坡下最后一列。满瓦从原压顶托至西垣伸出的半片檐。
    join = {(3376, 75, 1816): TILE}
    out = {}
    cx, cz = CENTER

    def put(i, y, j, v):
        p = (cx+i, y, cz+j)
        if p in out:
            raise ValueError(('R190 repeat', p))
        out[p] = v

    # 方框不与长垣相接。随西南低脚垫齐，保留冈头和原土外轮廓。
    for j in range(-3, 4):
        for i in range(-3, 4):
            rim = max(abs(i), abs(j)) == 3
            put(i, 69, j, BRICK if rim else STONE)
            put(i, 70, j, DRESSED if rim else BASE)
            if abs(i) == abs(j) == 3:
                put(i, 71, j, BASE)
                for y in range(72, 75):
                    put(i, y, j, POST)
            elif abs(i) == 3 or j == -3:
                put(i, 71, j, BRICK)
            if abs(j) == 3:
                put(i, 75, j, BEAM)
            elif abs(i) == 3:
                put(i, 75, j, TIE)
            if abs(j) in (2, 3):
                put(i, 76, j, TILE)
            elif abs(i) == 3:
                put(i, 76, j, TIE)
    # 两坡各半级，顺进深以木枋托中檩。中檩不隔空挂在屋面下。
    for i in range(-2, 3):
        put(i, 76, 0, BEAM)
    for i in range(-4, 5):
        for j in (-4, 4):
            put(i, 76, j, EAVE)
        for j in (-3, -2, 2, 3):
            if abs(i) == 4:
                put(i, 76, j, TILE)
            if abs(j) == 2:
                put(i, 77, j, EAVE)
        for j in (-1, 0, 1):
            put(i, 77, j, TILE)
        put(i, 78, 0, RIDGE)
    # 踏脚南向。外一排接原草坪，不铺长支路。
    for i in range(-1, 2):
        put(i, 69, 4, DRESSED)
        put(i, 70, 4, STEP)
        put(i, 69, 5, DRESSED)
        put(i, 69, 6, STEP)
    return join, out


def signature(read, limits):
    l, t, a, u, b, h = limits
    return sha256(b''.join(pack('<H', read(x, y, z))
                          for z in range(t, b+1)
                          for y in range(a, h+1)
                          for x in range(l, u+1))).hexdigest()


def apply(A, LOW, *, ox=0, oz=0, book=None):
    def read(x, y, z):
        pos = z-oz, y-LOW, x-ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R190 bounds', x, y, z))
        return int(A[pos])

    queue = {}
    for rect, before, after, changes in zip(WINDOWS, BEFORE, AFTER, plan()):
        sig = signature(read, rect)
        if sig == after:
            continue
        if sig != before:
            raise ValueError(('R190 conflict', rect, sig))
        if signature(lambda *p: changes.get(p, read(*p)), rect) != after:
            raise ValueError(('R190 output', rect))
        queue.update({p:v for p,v in changes.items() if read(*p)!=v})
    for (x, y, z), v in queue.items():
        A[z-oz, y-LOW, x-ox] = v
        if book is not None:
            book.append([x, y, z, v])
    return len(queue)

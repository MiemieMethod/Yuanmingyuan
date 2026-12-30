"""北夹岸横屋两端折列短构候选。与南面 G1771 各自独立，无额。"""
from hashlib import sha256
from struct import pack

CENTERS = ((3094, 2079), (3089, 2089), (3062, 2091))
WINDOWS = ((3088, 2075, 68, 3097, 2083, 79),
           (3085, 2085, 68, 3092, 2093, 78),
           (3059, 2087, 68, 3066, 2095, 78))
BEFORE = ('8d94ac0caa139a2df4387359dcee049f359934783953a01d298ac88a69c90f0e',
          'aa6ae5db3bd0f003f56990b6919fae51e4155385209861b1f41bedef277a007c',
          'baf67d9f6c13399b72e3cf3c0140bdeae1fffdf4bcdab0bd05b86608b8fce33c')
AFTER = ('b972beab8b38674f84f696f16ab42e0dc8565501b0ab49d4fcda8ea1518aeb09',
         '927f9cb968e972cc1b157122a434ba80dcaf7c3295282b6347d4ec62ec3c02f6',
         '04926131a37a3991ae45383e09ad4ce0c815dc783cacd15e69a2c37c3e819173')
BRICK, STONE, DRESSED, BASE = 6538, 6, 7, 11165
POST, BEAM, TIE = 178, 148, 150
TILE, EAVE, RIDGE, STEP = 23274, 23358, 23769, 11126


def short(index):
    cx, cz = CENTERS[index]
    foot = 71 if index == 0 else 70
    door = -2 if index == 0 else 2
    out = {}

    def put(i, y, j, v):
        p = (cx-i if index == 2 else cx+i, foot+y, cz+j)
        if p in out:
            raise ValueError(('R191 repeat', p))
        out[p] = v

    # 两间山面各五格，落在原坡上。只清足内草、蕨和高角表土。
    for j in range(-4, 5):
        for i in range(-2, 3):
            end = abs(j) == 4
            front = i == -2
            column = abs(i) == 2 and j % 4 == 0
            rim = end or abs(i) == 2
            if index == 0:
                put(i, -2, j, BRICK if rim else STONE)
            put(i, -1, j, DRESSED if rim else BASE)
            for y in range(4):
                if column:
                    v = POST if y else BASE
                elif end or i == 2:
                    v = BRICK
                elif front and abs(j-door) > 1:
                    v = (BRICK, TIE, 0, TIE)[y]
                else:
                    v = 0
                put(i, y, j, v)
            # 三榀梁、两道檐枋，中檩搁梁。两端收山，无跨屋搭檐。
            if j % 4 == 0:
                put(i, 4, j, BEAM)
            elif abs(i) == 2:
                put(i, 4, j, TIE)
            if abs(i) == 2:
                put(i, 5, j, TILE)
            elif i == 0:
                put(i, 5, j, TIE)
            elif j % 4 == 0:
                put(i, 5, j, BEAM)
            if abs(i) <= 1:
                put(i, 6, j, TILE)
        for i in (-3, 3):
            put(i, 5, j, EAVE)
        for i in (-2, 2):
            put(i, 6, j, EAVE)
        put(0, 7, j, RIDGE)
    # 东折两座西向，西折一座东向。各开一间，落脚宽三。东北两级，其他一级。不做院墙与引路。
    for j in range(door-1, door+2):
        if index == 0:
            for i in (-3, -4, -5):
                put(i, -2, j, DRESSED)
            put(-5, -1, j, 0)
            put(-6, -2, j, STEP)
        put(-3, -1, j, DRESSED)
        put(-4, -1, j, STEP)
    return out


def plan():
    return short(0), short(1), short(2)


def signature(read, limits):
    l, t, a, u, b, h = limits
    return sha256(b''.join(pack('<H', read(x, y, z))
                          for z in range(t, b+1)
                          for y in range(a, h+1)
                          for x in range(l, u+1))).hexdigest()


def apply(A, LOW, *, ox=0, oz=0, book=None, index=None):
    def read(x, y, z):
        pos = z-oz, y-LOW, x-ox
        if any(i < 0 or i >= n for i, n in zip(pos, A.shape)):
            raise ValueError(('R191 bounds', x, y, z))
        return int(A[pos])

    queue = {}
    if index not in (None, 0, 1, 2):
        raise ValueError(index)
    for i in ((0, 1, 2) if index is None else (index,)):
        rect, before, after = WINDOWS[i], BEFORE[i], AFTER[i]
        changes = short(i)
        sig = signature(read, rect)
        if sig == after:
            continue
        if sig != before:
            raise ValueError(('R191 conflict', rect, sig))
        if signature(lambda *p: changes.get(p, read(*p)), rect) != after:
            raise ValueError(('R191 output', rect))
        queue.update({p:v for p,v in changes.items() if read(*p)!=v})
    for (x, y, z), v in queue.items():
        A[z-oz, y-LOW, x-ox] = v
        if book is not None:
            book.append([x, y, z, v])
    return len(queue)

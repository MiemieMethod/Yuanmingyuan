"""绮春园宫门外东横河。自西向东两端低跨，中为三孔候选。不动北侧纵水。
studyL 已铺岸面后独立调用。仅处理列出的相对断面，分处验原值后统一写入。
"""
from hashlib import sha256
from struct import pack

SITES = ((4065, 3538), (4205, 3535), (4335, 3536))
BEFORE = (
    '6eabc0dc2833f89d196b0b1ea831e034fa428d2f63f21989657b869d7f8be694',
    'af7f4473a7e4c721b6da8845485923223903f4e8f1803133d83bf2147c20628e',
    '7cbe45705aa3c059b320b5afb5938432f3cb15351e3f8e390a41d37b7fc5130b',
)
BRICK, CUT, STONE, HALF = 6538, 7, 6, 11126


def profile(index):
    cx, cz = SITES[index]
    gate = index == 1
    width = 3 if gate else 2
    edits = {}

    def put(i, h, j, v):
        edits[cx+i, h, cz+j] = v

    def shaft(i, j, a, b):
        for h in range(a, b+1):
            put(i, h, j, BRICK if (h < 67 or abs(i) == width) else STONE)

    # 两组分水墩。水下入床一层，水头两边做相同收尖，不断言启闭方向。
    if gate:
        for side in (-1, 1):
            for j in (3*side, 4*side):
                for i in range(-5, 6):
                    if abs(i) == 5 and abs(j) == 3:
                        continue
                    h = 67 if abs(i) <= 3 else 66 if abs(i) == 4 else 65
                    shaft(i, j, 63, h)
                    if abs(i) > 3:
                        put(i, h+1, j, HALF)

    for j in range(-20, 21):
        d = abs(j)
        w = width if d < 12 else 3 if d <= 13 else 2 if d <= 17 else 1
        for i in range(-w, w+1):
            e = abs(i)
            # 东跨两堍三处水边错一格。按原锯齿收台，石脚不吞水。
            extra = index == 2 and ((j == -10 and i in (-2, -1)) or (j == 10 and i == 2))
            if d >= 10 and not extra:
                if d <= 13:
                    shaft(i, j, 64 if d <= 11 else 66, 67)
                    put(i, 68, j, BRICK if e == w else CUT)
                else:
                    shaft(i, j, 66, 67)
                    put(i, 68, j, (STONE, 1, CUT, STONE, CUT)[(3*i+d) % 5])
                put(i, 69, j, 0)
            elif gate:
                # 净孔 5 + 5 + 5，孔顶统一至 Y68，不重复铺底。
                if d not in (3, 4):
                    put(i, 66, j, 0)
                    put(i, 67, j, 0)
                put(i, 68, j, BRICK if e == width or d in (3, 4) else CUT)
                put(i, 69, j, 0)
            else:
                # 单跨低起拱，半级踏面。两堍向水心逐层收短，净水无中墩。
                soffit = 66 if d >= 8 else 67 if d >= 5 else 68 if d >= 3 else 69
                top = 69 if d <= 4 else 68
                for y in range(66, soffit):
                    put(i, y, j, 0)
                shaft(i, j, soffit, top-1)
                put(i, top, j, BRICK if e == width else CUT)
                if d >= 5:
                    put(i, 69, j, HALF if d <= 6 else 0)
            # 低缘石、端石。肩外渐散，不沿河添加石路。
            if e == width and d <= 11:
                if gate:
                    post = d in (3, 4, 10)
                    put(i, 69, j, BRICK if post else HALF)
                    if post:
                        put(i, 70, j, HALF)
                elif d <= 4:
                    put(i, 70, j, HALF)
                elif d in (5, 6, 10):
                    put(i, 69, j, BRICK)
                    if d == 10:
                        put(i, 70, j, HALF)
                else:
                    put(i, 69, j, HALF)
    return edits


def fingerprint(rows):
    sha = sha256()
    for x, y, z, v in rows:
        sha.update(pack('<HHHH', x, y, z, int(v)))
    return sha.hexdigest()


def apply(A, low, ox=0, oz=0, *, book=None):
    """A[z-oz, y-low, x-ox]。可接回记表。任一处原格不符则整批零写。"""
    if not (ox <= 4062 and ox+A.shape[2] > 4338 and oz <= 3515
            and oz+A.shape[0] > 3558 and low <= 62 and low+A.shape[1] > 72):
        raise ValueError("R167 需完整三跨及两岸")
    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    todo = []
    for n, (cx, cz) in enumerate(SITES):
        dst = profile(n)
        keys = sorted(dst)
        origin = [(*k, get(*k)) for k in keys]
        if not all(v == dst[x, y, z] for x, y, z, v in origin):
            if fingerprint(origin) != BEFORE[n]:
                raise ValueError(("R167 断面版本不同", cx, cz))
        for x, z in {(x, z) for x, y, z in keys}:
            if get(x, 62, z) in (0, 80):
                raise ValueError(("R167 床基有异", x, z))
            if abs(x-cx) <= 1 and any(get(x, y, z) for y in (70, 71, 72)):
                raise ValueError(("R167 梁面净空有异", x, z))
        todo.extend((x, y, z, dst[x, y, z]) for x, y, z, v in origin if v != dst[x, y, z])
    for x, y, z, v in todo:
        A[z-oz, y-low, x-ox] = v
        if book is not None:
            book.append([x, y, z, v])
    return len(todo)

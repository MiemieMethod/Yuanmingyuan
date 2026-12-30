"""太平村窄水北段。只取展品三对村内横线的一跨，保留两处既有排梁。
在 studyL 岸坡完成后、登记前调用。坐标为方块所在格，Y65 水面不动。
"""
from hashlib import sha256
from struct import pack

BRICK, ROUGH, CUT, HALF = 6538, 6, 7, 11126
BEFORE = '884395a533bcbba2036df6f50e924e692396ab34bff0d3969f5144b4d3fe8af3'


def pattern():
    # 水宽十六格。两端正对旧坡，不延长西路。两侧桥头各多收一列。
    plan = {}
    for x in range(2755, 2790):
        bank = x < 2764 or x > 2779
        flare = 2758 <= x <= 2761 or 2783 <= x <= 2786
        crown = 2768 <= x <= 2775
        d = min(x-2764, 2779-x)
        for z in range(2187-int(flare), 2191+int(flare)):
            outer = z not in (2188, 2189)
            if bank:
                # 干岸肩坐土，水边两道台基下扎，端头齐原草地。
                bottom = 64 if d >= -2 else 66 if d >= -5 else 67
                for y in range(bottom, 68):
                    plan[x, y, z] = BRICK if d >= -2 else ROUGH if outer else 1
                if d < -6:
                    material = (1, ROUGH, CUT, ROUGH)[(x+z) % 4]
                else:
                    material = ROUGH if outer else CUT
                plan[x, 68, z] = material
                plan[x, 69, z] = 0
            else:
                # 两岸向内各作四列挑肩，不在水中加墩。
                sill = 66 if d < 2 else 67 if d < 4 else 68
                for y in range(66, 68):
                    plan[x, y, z] = 0 if y < sill else BRICK if outer else ROUGH
                plan[x, 68, z] = BRICK if outer else CUT
                plan[x, 69, z] = HALF if crown else 0
            if z in (2187, 2190) and -2 <= d:
                # 石缘随跨面起半级。立端只到桥口，不挡侧岸。
                plan[x, 69, z] = BRICK if crown or d == -1 else HALF
                if d == -1:
                    plan[x, 70, z] = HALF
    return plan


def fingerprint(rows):
    h = sha256()
    for x, y, z, v in rows:
        h.update(pack('<HHHH', x, y, z, int(v)))
    return h.hexdigest()


def apply(A, low, ox=0, oz=0, *, book=None):
    """先核版本、原水与接岸，再动局部。首次回改格数，已完整叠加回零。"""
    if not (ox <= 2754 and ox+A.shape[2] > 2790 and oz <= 2186
            and oz+A.shape[0] > 2191 and low <= 62 and low+A.shape[1] > 72):
        raise ValueError('R168 需含两堍与床底的完整局部')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    plan = pattern()
    orig = [(*k, get(*k)) for k in sorted(plan)]
    todo = [(x, y, z, plan[x, y, z]) for x, y, z, v in orig if plan[x, y, z] != v]
    if todo and fingerprint(orig) != BEFORE:
        raise ValueError('R168 岸肩或梁位已有异动')
    for z in range(2187, 2191):
        for x in range(2755, 2790):
            if (get(x, 65, z) == 80) != (2764 <= x <= 2779) or get(x, 62, z) in (0, 80):
                raise ValueError(('R168 原水或床基不同', x, z))
            if z in (2188, 2189) and any(get(x, y, z) for y in (70, 71, 72)):
                raise ValueError(('R168 梁上有物', x, z))
    for z in (2188, 2189):
        for x in (2754, 2790):
            if get(x, 68, z) != 9 or get(x, 69, z) not in (0, 2005, 2006) or get(x, 70, z):
                raise ValueError(('R168 外侧草肩已变', x, z))
    for x, y, z, v in todo:
        A[z-oz, y-low, x-ox] = v
        if book is not None:
            book.append([x, y, z, v])
    return len(todo)

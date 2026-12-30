"""镂月开云松院。两厢南墙前有立石和横石。依画定相对位置，外形与高度概括。"""
NAME = '松院墙外立石与墙脚'
LABEL = '镂月开云'
CASES = [('lake', '养素书屋南墙外立石', 1593, 2091),
         ('lake', '栖云楼南墙外立石', 1659, 2091)]

# 行自北而南，数字是半格高度。主峰偏在薄石脊一侧，收脚沿地展出。
PROFILES = (
    (1586, 2089, (
        (0, 0, 2, 3, 2, 0, 0, 0, 0, 0),
        (0, 2, 4,10, 7, 2, 0, 1, 0, 0),
        (1, 3, 5,12, 9, 3, 2, 4, 3, 1),
        (0, 2, 3, 5, 4, 2, 1, 2, 1, 0),
        (0, 0, 1, 2, 1, 0, 0, 0, 0, 0))),
    (1644, 2092, (
        (0, 0, 2, 5, 7, 3, 0, 0),
        (1, 3, 4, 8,10, 4, 2, 1),
        (0, 1, 2, 3, 3, 2, 0, 0))),
    (1665, 2089, (
        (0, 0, 0, 0, 0, 2, 4, 0, 0, 0),
        (0, 3, 0, 0, 1, 3,10, 8, 2, 0),
        (1, 7, 2, 2, 4, 6,13,11, 4, 1),
        (0, 2, 4, 5, 5, 3, 7, 4, 3, 0),
        (0, 1, 2, 3, 1, 2, 3, 2, 1, 0),
        (0, 0, 0, 1, 0, 0, 1, 0, 0, 0))),
)


def blocks():
    # 西翼只取绢本和水粉本在西厢山面下画出的浅色石脚，沿用已建墙体。
    for x in range(1583, 1605):
        yield x, 69, 2087, 6538, 537 if x % 5 in (1, 4) else 535

    rock = (6, 1, 20940, 6, 14, 1, 6)
    for left, north, patch in PROFILES:
        for j, row in enumerate(patch):
            for i, half in enumerate(row):
                x, z = left+i, north+j
                for k in range(half//2):
                    material = rock[(2*i + 3*j + k//2) % len(rock)]
                    if k > 1 and material == 14:
                        material = 6
                    yield x, 69+k, z, 0, material
                if half % 2:
                    yield x, 69+half//2, z, 0, 13998


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('songyuan215 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('songyuan215 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

"""水木明瑟溪东二峰。以样030-1南溪石脚为据，收住两岸露土和盖住旧石的覆层。
只在合成末段落格。高低和用材属推拟，原溪面、桥、两峰、三间榭和水扇均保留。
"""


def cases():
    return [('west', '水木明瑟溪东二峰', 1516, 977)]


def blocks():
    air, stone, andesite, grass, dirt = 0, 1, 6, 9, 10
    gravel, moss_rock, half, tuff, moss = 118, 2353, 13998, 20940, 22388
    # 样上南口至桥头两条断续咬合的石线。修复见水面起整列为土的八处，
    # 另两处在板南收尾。与旧驳石上下交错，不伸进溪心，也不穿入溪床。
    for x, z, old_top, foot, body, top, lip in (
        (1508, 976, gravel, tuff, andesite, stone, half),
        (1508, 977, gravel, andesite, tuff, moss_rock, air),
        (1508, 979, grass, tuff, stone, andesite, stone),
        (1508, 981, grass, andesite, tuff, stone, air),
        (1508, 982, moss, tuff, andesite, moss_rock, half),
        (1514, 977, grass, andesite, tuff, stone, half),
        (1514, 980, grass, tuff, andesite, tuff, half),
        (1514, 982, grass, tuff, stone, moss_rock, air),
        (1508, 990, grass, andesite, tuff, moss_rock, air),
        (1514, 990, grass, tuff, andesite, stone, air),
    ):
        yield x, 65, z, dirt, foot
        yield x, 66, z, dirt, body
        yield x, 67, z, old_top, top
        if lip:
            yield x, 68, z, air, lip
    # 原作半石上又盖了一整格草、苔或砾。补齐原下半格，半石提至表层。
    for x, z, cover in (
        (1507, 976, gravel), (1508, 978, grass), (1508, 980, grass),
        (1508, 984, grass), (1508, 989, grass), (1514, 989, moss),
    ):
        yield x, 67, z, half, andesite
        yield x, 68, z, cover, half
    # 峰隙前与桥东接岸各退半级。Z983只续至现有地面。
    for x, z, top in ((1514, 978, tuff), (1514, 983, andesite), (1515, 985, stone)):
        yield x, 67, z, grass, top
        if z != 983:
            yield x, 68, z, air, half
    # 样1081桥东向南折的旧踏面。退开原线887，沿原三格踏步的横宽复位。
    for x, cover in ((1524, gravel), (1525, grass), (1526, tuff)):
        yield x, 67, 991, 11084, stone
        yield x, 68, 991, cover, 11084


def apply(A, LOW, x0=0, z0=0):
    changes = []
    for x, y, z, old, new in blocks():
        i = z-z0, y-LOW, x-x0
        value = int(A[i])
        if value == new:
            continue
        if value != old:
            raise ValueError(('feng208', x, y, z, old, value))
        changes.append((i, new))
    for i, value in changes:
        A[i] = value
    return len(changes)

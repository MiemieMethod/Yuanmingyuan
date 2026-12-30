"""方湖方1。以北横渠原跨为心，只做两岸放脚，保留旧轴与明水。"""
NAME = '方河北岸横渠东段'


def cases(ox=0, oz=0):
    return [('enclosure', NAME, 4722-ox, 568-oz)]


def edits():
    # 910 文件235下排两图，参图71、72。口宽与砌层可撤换。
    # 向岸依次放一、二格，左右收半踏。旧中央三格踏面和沿石不移。
    for z, x, ground, top, plant in (
        (561, 4717, 10, 11, 0), (561, 4718, 10, 118, 0),
        (561, 4726, 10, 11, 0), (561, 4727, 10, 11, 0),
        (562, 4718, 10, 9, 0), (562, 4726, 1, 9, 0),
        (574, 4718, 118, 0, 0), (574, 4726, 9, 0, 2005),
        (575, 4717, 9, 0, 0), (575, 4718, 11, 0, 0),
        (575, 4726, 9, 0, 0), (575, 4727, 9, 0, 0),
    ):
        yield x, 65, z, 10, 6538
        yield x, 66, z, ground, 6538
        yield x, 67, z, top or plant, 7
        yield x, 68, z, 0, 14010 if abs(x-4722) == 5 else 11165
    # 北踏西缺一格。补石承踏，不挪原来三道半踏。
    yield 4720, 67, 561, 11, 7
    yield 4720, 68, 561, 0, 14010
    # 新翼与旧边条石相咬，原桥中央三列驻足面与基底全留。
    for z in (561, 575):
        for x in (4719, 4720, 4724, 4725):
            yield x, 66, z, 10, 6538
            if (x, z) != (4720, 561):
                yield x, 67, z, 10, 7


def apply(A, low, ox=0, oz=0):
    if not (ox <= 4717 and ox + A.shape[2] > 4727 and oz <= 561
            and oz + A.shape[0] > 575 and low <= 64 and low + A.shape[1] > 68):
        raise ValueError('R225 window')

    def read(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for x in range(4719, 4726):
        for z in range(563, 574):
            if [read(x, y, z) for y in (64, 65, 66)] != [80, 80, 0]:
                raise ValueError(('R225 underpass', x, z))
    todo = []
    for x, y, z, old, new in edits():
        now = read(x, y, z)
        if now == old:
            todo.append((x, y, z, new))
        elif now != new:
            raise ValueError(('R225 occupied', x, y, z, now))
    for x, y, z, new in todo:
        A[z-oz, y-low, x-ox] = new
    return len(todo)

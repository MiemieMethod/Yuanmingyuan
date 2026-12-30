"""园116西2、西4。补岸壁，不触板面、支脚或水格。"""
WEST = '花园门西侧小板桥'
EAST = '万花阵东沟桥与墙门'


def cases(ox=0, oz=0):
    return [('europe', WEST, 3449-ox, 556-oz),
            ('europe', EAST, 3564-ox, 405-oz)]


def edits():
    # 第四幅远岸，板下可见分层平砌。第五幅近岸只接回原砌面下的趾。
    for x in range(3447, 3452):
        yield x, 65, 551, 10, 6
        yield x, 65, 560, 10, 6
        yield x, 66, 560, 10, 6538
    for x, old in ((3447, 9), (3449, 10), (3451, 118)):
        yield x, 67, 560, old, 5
    # 第五幅东沟桥。靠阵两肩随露石收住，桥下中央未见通砌。
    for z, lower, upper in ((401, 6, 1), (402, 1, 6), (408, 6, 1), (409, 1, 6)):
        yield 3564, 66, z, 10, lower
        yield 3564, 67, z, 10, upper


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3447 and ox + A.shape[2] > 3565 and oz <= 401
            and oz + A.shape[0] > 561 and low <= 64 and low + A.shape[1] > 69):
        raise ValueError('R223 window')

    def read(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for x in range(3447, 3452):
        if any(read(x, 65, z) != 80 for z in range(552, 560)):
            raise ValueError(('R223 channel', x))
        if read(x, 66, 551) != 6538 or read(x, 67, 561) != 5:
            raise ValueError(('R223 existing abutment', x))
    for x in (3448, 3450):
        if any(read(x, 67, z) != 164 or read(x, 68, z) != 16 for z in range(551, 561)):
            raise ValueError(('R223 decking', x))
    for z in (401, 402, 408, 409):
        if read(3565, 65, z) != 80 or read(3564, 65, z) != 10:
            raise ValueError(('R223 east edge', z))

    todo = []
    for x, y, z, old, new in edits():
        now = read(x, y, z)
        if now == old:
            todo.append((x, y, z, new))
        elif now != new:
            raise ValueError(('R223 occupied', x, y, z, now))
    for x, y, z, new in todo:
        A[z-oz, y-low, x-ox] = new
    return len(todo)

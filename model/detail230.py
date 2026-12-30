# 谐奇趣南面图一，西内栏自正楼到角楼。编号与照片取样方向相反。
NAME='西弧廊与西角楼'
HIGH=(2,5,8,9,12,13,16,19)
ROW=(
    (3470, 725, 9096, 537, 17262),
    (3467, 725, 9096, 537, 17262),
    (3464, 726, 9096, 537, 17262),
    (3461, 727, 9096, 537, 17262),
    (3458, 728, 9096, 537, 17262),
    (3455, 729, 11468, 11102, 0),
    (3453, 731, 11467, 11102, 0),
    (3450, 734, 9096, 537, 17262),
    (3448, 736, 9096, 537, 17262),
    (3446, 737, 11468, 11102, 0),
    (3445, 739, 11460, 11102, 0),
    (3444, 740, 9096, 537, 0),
    (3442, 743, 9096, 537, 0),
    (3442, 745, 11479, 11102, 0),
    (3441, 747, 11475, 11102, 0),
    (3440, 750, 9096, 537, 17262),
    (3439, 751, 11460, 11102, 0),
    (3439, 753, 9096, 537, 17262),
    (3439, 756, 9096, 537, 17262),
)
def cases(ox=0,oz=0):
    return [('europe', NAME, x-ox,z-oz) for x,z in ((3460,721),(3444,752))]

def edits():
    for i, (x, z, _, ledge, body) in enumerate(ROW, 1):
        # 低瓶下原有下半石。只在瓶下用整格衬实，不填栏孔。
        if ledge == 11102:
            yield x, 80, z, ledge, 537
        if not body:
            yield x, 81, z, 0, 17262
        if i in HIGH:
            # 与外弧原有的素瓶同材。高低次序据南面版，细形和间距按现栏概括。
            yield x, 82, z, 0, 11102


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3438 and ox+A.shape[2] > 3471 and oz <= 724 and
            oz+A.shape[0] > 757 and low <= 78 and low+A.shape[1] > 83):
        raise ValueError('R230 west gallery bounds')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for i, (x, z, base, ledge, body) in enumerate(ROW, 1):
        if (get(x, 78, z) != 11167 or get(x, 79, z) != base or
                get(x, 80, z) not in (ledge, 537) or
                get(x, 81, z) not in (body, 17262) or
                get(x, 82, z) not in ((0, 11102) if i in HIGH else (0,)) or
                get(x, 83, z) != 0):
            raise ValueError(('R230 seat', i, x, z))
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            if get(x+dx, 81, z+dz):
                raise ValueError(('R230 adjacent', i, x, z))
    todo = []
    for x, y, z, old, new in edits():
        if get(x, y, z) == old:
            todo.append((x, y, z, new))
        elif get(x, y, z) != new:
            raise ValueError(('R230 occupied', x, y, z))
    for x, y, z, k in todo:
        A[z-oz, y-low, x-ox] = k
    return len(todo)

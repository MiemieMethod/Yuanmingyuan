"""谐奇趣东弧廊。南面第一幅内栏的可见段，自正楼一端向角楼计。"""

# (X, Z, Y79 栏身, Y80 原压顶, Y81 原小柱)
# G765 现有的十个小柱全部留在原位。补足两个高瓶、七个低瓶。
ROW = (
    (3530, 725, 9096, 537, 17262),
    (3533, 725, 9096, 537, 17262),
    (3536, 726, 9096, 537, 17262),
    (3539, 727, 9096, 537, 17262),
    (3542, 728, 9096, 537, 17262),
    (3545, 729, 11483, 11102, 0),
    (3547, 731, 11467, 11102, 0),
    (3550, 734, 9096, 537, 17262),
    (3552, 736, 9096, 537, 17262),
    (3554, 737, 11483, 11102, 0),
    (3555, 739, 11475, 11102, 0),
    (3556, 740, 9096, 537, 0),
    (3558, 743, 9096, 537, 0),
    (3558, 745, 11464, 11102, 0),
    (3559, 747, 11460, 11102, 0),
    (3560, 750, 9096, 537, 17262),
    (3561, 751, 11475, 11102, 0),
    (3561, 753, 9096, 537, 17262),
    (3561, 756, 9096, 537, 17262),
)
HIGH = (2, 5, 8, 9, 12, 13, 16, 19)


def cases(ox=0, oz=0):
    # lay62 每窗 31 × 31，Z736 与 Z737 分段，避免末瓶在窗口之外。
    return [('europe', '东弧廊与东角楼', x-ox, z-oz)
            for x, z in ((3541, 721), (3556, 752))]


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
    if not (ox <= 3529 and ox+A.shape[2] > 3562 and oz <= 724 and
            oz+A.shape[0] > 757 and low <= 78 and low+A.shape[1] > 83):
        raise ValueError('R215 east gallery bounds')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for i, (x, z, base, ledge, body) in enumerate(ROW, 1):
        if (get(x, 78, z) != 11167 or get(x, 79, z) != base or
                get(x, 80, z) not in (ledge, 537) or
                get(x, 81, z) not in (body, 17262) or
                get(x, 82, z) not in ((0, 11102) if i in HIGH else (0,)) or
                get(x, 83, z) != 0):
            raise ValueError(('R215 seat', i, x, z))
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            if get(x+dx, 81, z+dz):
                raise ValueError(('R215 adjacent', i, x, z))
    todo = []
    for x, y, z, old, new in edits():
        if get(x, y, z) == old:
            todo.append((x, y, z, new))
        elif get(x, y, z) != new:
            raise ValueError(('R215 occupied', x, y, z))
    for x, y, z, k in todo:
        A[z-oz, y-low, x-ox] = k
    return len(todo)

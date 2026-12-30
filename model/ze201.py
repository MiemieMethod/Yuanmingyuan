"""R201 泽兰堂。样076-3定分界，架位、细木形制及高度为表达。"""


def edits201():
    # 西耳房的两大间以东另有一条窄格。只补上架，保留两处南口。
    for z in range(735, 748):
        yield 4189, 80, z, 0, 164
    for x in (4181, 4182, 4184, 4185, 4187, 4188, 4190, 4191):
        yield x, 80, 736, 0, 162
    # 北端短双框作案后高格，不把图上的短线读作穿山门。
    for y in range(76, 80):
        yield 4189, y, 736, 0, 163
    for x in (4190, 4191):
        yield x, 79, 736, 0, 162
        yield x, 78, 736, 0, 11439
    for z in range(738, 741):
        yield 4192, 79, z, 0, 164

    # 落地罩和西碧纱橱之上承接原顺梁，罩下保留旧阔。
    for x in (4201, 4208):
        for z in range(737, 748):
            yield x, 80, z, 0, 164
    # 原示意茶橱两层上半板接边柱。朝外整面，内侧上半肩托住层板。
    for y in (74, 76):
        yield 4202, y, 746, 11615, 9945
        yield 4206, y, 746, 11616, 9965


def apply(A, low, ox=0, oz=0):
    pending = {}
    for x, y, z, old, new in edits201():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R201 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R201 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)

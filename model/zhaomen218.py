"""出入贤良门两翼。南檐枋与博风下收边，西罩门两侧浅石沿。"""
NAME = '两罩门檐侧收边与西门石脚'
CASES = [('palace', '西罩门', 1199, 2501), ('palace', '东罩门', 1393, 2501)]


def blocks():
    # 样001-2及书00003892核门轴，四十景绢本核西罩门。东边只露左檐角。
    # Y75 挑头之间补压沿，上接瓦檐。旧梁肩与三处挑头留在原位。
    for x, front in ((1199, 2505), (1393, 2506)):
        for dx, face in ((-2, 10324), (-1, 9227), (0, 18526), (1, 9227), (2, 10324)):
            yield x+dx, 74, front, 183, face
            if dx:
                yield x+dx, 75, front+1, 0, 10578

        # 西门进深短一格。博风内白板接原山枋，下面薄木回折至柱顶。
        for edge in (x-4, x+4):
            for z in range(2501, front+1):
                yield edge, 75, z, 0, 10578
            for z in range(2502, front):
                yield edge, 76, z, 0, 9216

    # 绢本西门露白台边折至侧墙外。与现存两块柱前石齐半格。
    # 不抬门道，不动槛石。东门画面被树遮挡，未加同样的台边。
    for edge in (1195, 1203):
        for z in range(2502, 2507):
            yield edge, 69, z, 0, 11090


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('zhaomen218 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('zhaomen218 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

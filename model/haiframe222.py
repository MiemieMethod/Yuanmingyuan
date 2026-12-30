"""第78景。第十幅西池左右两座，仅在原压顶投影内补靠前两面与成对翼饰。"""
NAME = '海晏堂西池高座折面花框与翼饰'
CENTRES = (621, 675)


def cases(ox=0, oz=0):
    return [('europe', NAME, 3852-ox, z-oz) for z in CENTRES]


def edits():
    for c in CENTRES:
        side = 1 if c == 621 else -1
        # 下层西向一面，留出中央原刻面，檐下一枚花结。
        yield 3850, 71, c, 0, 13986
        yield 3850, 73, c, 0, 9096
        for j in (-1, 1):
            # 上下两道收向原墩，转向中路一面保留原壁条。
            for x, z, inward in ((3850, c+j, 13452),
                                 (3852+j, c+2*side, 13392 if side == 1 else 13412)):
                yield x, 71, z, 0, inward
                yield x, 72, z, 0, 11167
                yield x, 73, z, 0, inward-10
            # 上部两枚相向，颈接旧身，翼折高一格。材料和厚度为缩格。
            yield 3851, 76, c+j, 0, 9096
            yield 3850, 76, c+j, 0, 13472 if j > 0 else 13492
            yield 3851, 77, c+j, 0, 13492 if j > 0 else 13472
            yield 3851, 77, c+2*j, 0, 13986


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3850 and ox + A.shape[2] > 3854 and oz <= 619
            and oz + A.shape[0] > 677 and low <= 68 and low + A.shape[1] > 80):
        raise ValueError('R222 window')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    todo = []
    for c in CENTRES:
        for j in (-1, 1):
            if ([at(3852, y, c+j) for y in range(71, 78)]
                    != [11166, 9096, 11166, 11167, 537, 537, 13986]
                    or at(3851, 75, c+j) != 13986):
                raise ValueError(('R222 ornament', c, j))
        for x, y, z, old, new in edits():
            if abs(z-c) > 2:
                continue
            if [at(x, i, z) for i in (68, 69, 70, 74)] != [5, 537, 11167, 11167]:
                raise ValueError(('R222 pedestal', x, z))
            s = at(x, y, z)
            if s == old:
                todo.append((x, y, z, new))
            elif s != new:
                raise ValueError(('R222 occupied', x, y, z, s))
    for x, y, z, new in todo:
        A[z-oz, y-low, x-ox] = new
    return len(todo)

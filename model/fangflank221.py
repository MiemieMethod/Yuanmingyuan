"""湖东线法画两券。仅取原兽座下的墩身侧面。"""
NAME = '画街前双牌坊'
CENTRES = (614, 682)


def cases(ox=0, oz=0):
    return [('europe', NAME, 4982-ox, c-oz) for c in CENTRES]


def edits():
    # Side returns: smooth vertical strip, recessed line, lower moulding
    # and inverted upper moulding. Keep the rear core and aisle intact.
    for c in CENTRES:
        for s in (-1, 1):
            z = c + s*8
            # A tread's raised half faces the solid backing.
            foot = 13392 if s == 1 else 13412
            for y in range(71, 79):
                yield 4981, y, z, 537, 11167
                yield 4982, y, z, 537, {71: foot, 78: foot-10}.get(y, 0)


def apply(A, low, ox=0, oz=0):
    if not (ox <= 4979 and ox + A.shape[2] > 4986 and oz <= 605
            and oz + A.shape[0] > 691 and low <= 68 and low + A.shape[1] > 80):
        raise ValueError('R221 window')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    todo = []
    for c in CENTRES:
        for s in (-1, 1):
            z = c + s*8
            for x in (4981, 4982):
                if ([at(x, y, z) for y in (68, 69, 70, 79, 80)]
                        != [5, 5, 11166, 11166, 11167]
                        or any(at(x, y, z-s) != 537 for y in range(71, 79))
                        or any(at(x, y, z+s) for y in range(69, 79))):
                    raise ValueError(('R221 pier', x, z))
    for x, y, z, old, new in edits():
        val = at(x, y, z)
        if val == old:
            todo.append((x, y, z, new))
        elif val != new:
            raise ValueError(('R221 occupied', x, y, z, val))
    for x, y, z, new in todo:
        A[z-oz, y-low, x-ox] = new
    return len(todo)

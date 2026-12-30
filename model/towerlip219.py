"""R219 · G797/798. Relief cornice on the two visible faces of each fountain plinth."""
TOWERS = ((4143, 1, '西喷水塔'), (4265, -1, '东喷水塔'))


def cases(ox=0, oz=0):
    return [('europe', label, x-ox, 644-oz) for x, _, label in TOWERS]


def edits():
    # Local distance u runs east along the front, south along the return.
    # Do not extrapolate identical ornament to either hidden elevation.
    for x, inside, _ in TOWERS:
        for side in (False, True):
            for u in range(-3, 4):
                a, b = (x+4*inside, 644+u) if side else (x+u, 648)
                yield a, 73, b, 0, 13984  # top slab meets the solid band at y=73
                if abs(u) == 3:           # keep the two ends of the old lip
                    continue
                if abs(u) == 2:
                    state = (13472 if u > 0 else 13492) if side else (13512 if u > 0 else 13532)
                else:
                    state = 11102 if u else 9096
                yield a, 74, b, 0, state
                if not u:
                    yield a, 75, b, 0, 13986
        # Three visible heads, one at the common corner. Glass below is untouched.
        for dx, dz in ((-4, 4), (4, 4), (4*inside, -4)):
            yield x+dx, 74, 644+dz, 13986, 9096


def apply(A, low, ox=0, oz=0):
    if not (ox <= 4139 and ox+A.shape[2] > 4269 and oz <= 640
            and oz+A.shape[0] > 648 and low <= 68 and low+A.shape[1] > 75):
        raise ValueError('R219 bounds')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    # Guard both towers before changing either one. No freestanding trim on an
    # absent native tower, no extension through a previously occupied cell.
    pending = []
    for x, y, z, was, now in edits():
        found = get(x, y, z)
        if found == was:
            pending.append((x, y, z, now))
        elif found != now:
            raise ValueError(('R219 occupied', x, y, z, found))
    for x, inside, _ in TOWERS:
        if get(x+inside, 71, 648) != 5759:
            raise ValueError(('R219 fish', x))
        for u in range(-3, 4):
            for a, b in ((x+u, 647), (x+3*inside, 644+u)):
                if get(a, 73, b) != (9096 if abs(u) == 3 else 11167):
                    raise ValueError(('R219 backing', a, b))
            if abs(u) == 3:
                if get(x+u, 74, 648) != 13986 or get(x+4*inside, 74, 644+u) != 13986:
                    raise ValueError(('R219 end', x, u))
        for a in (x-4, x+4):
            for b in (640, 648):
                if get(a, 68, b) != 80 or any(get(a, h, b) != 5949 for h in range(69, 74)):
                    raise ValueError(('R219 jet', a, b))
    for x, y, z, now in pending:
        A[z-oz, y-low, x-ox] = now
    return len(pending)

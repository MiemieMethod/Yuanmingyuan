"""R216. Five bamboo pavilions. Northern faces of the two long galleries."""

NAME = '五竹亭东西长廊门肩与折台'
# Offsets from the fountain axis, world Z, old bed at Y68.
LIP = ((15,684,11166),(16,684,11166),(17,684,11166),(19,684,11166),(19,685,5),(20,685,5),
       (20,684,11166),(21,684,5),(22,684,5))
# The seven exposed infill bays on either side. None in the openings.
SKIRT = ((19,686),(20,686),(22,685),(27,681),(29,679),(31,678),(32,678))
# Two staggered jambs at each narrow passage. Upper birch steps form a
# half-block rise towards the crown. Existing soffit and door width remain.
HEAD = ((24,683),(24,684),(25,682),(25,683))


def cases(ox=0, oz=0):
    return [('europe', NAME, 3740 + side*24 - ox, 683 - oz)
            for side in (-1, 1)]


def edits():
    for side in (-1, 1):
        # Keep the existing half stone on the forward corner. Bed it on stone.
        yield (3740 + side*18, 68, 684, 9, 5)
        for u, z, _ in LIP:
            yield (3740 + side*u, 69, z, 0, 13962)
        for u, z in SKIRT:
            yield (3740 + side*u, 69, z, 24, 5)
        for u, z in HEAD:
            direction = -side if u == 24 else side
            yield (3740 + side*u, 73, z, 11076, 7787 if direction < 0 else 7807)


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3707 and ox + A.shape[2] > 3773 and oz <= 677
            and oz + A.shape[0] > 687 and low <= 67 and low + A.shape[1] > 75):
        raise ValueError('R216 bounds')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    # Read every bearing and throat before doing any writes.
    for side in (-1, 1):
        a = 3740 + side*18
        if get(a,69,684) != 13962 or get(a,67,684) != 10:
            raise ValueError(('R216 corner', a))
        for u,z,bed in LIP:
            x = 3740 + side*u
            if get(x,68,z) != bed or any(get(x,y,z) for y in (70,71,72)):
                raise ValueError(('R216 rim', x,z))
        for u,z in SKIRT:
            x = 3740 + side*u
            if get(x,68,z) != 5 or get(x,70,z) != 5947:
                raise ValueError(('R216 infill', x,z))
        for u,z in HEAD:
            x = 3740 + side*u
            if (get(x,69,z) != 11078 or any(get(x,y,z) for y in (70,71,72))
                    or get(x,74,z) != (24 if u == 24 else 536)):
                raise ValueError(('R216 gate', x,z))
    todo = []
    for x,y,z,old,new in edits():
        v = get(x,y,z)
        if v == old:
            todo.append((x,y,z,new))
        elif v != new:
            raise ValueError(('R216 occupied', x,y,z,v))
    for x,y,z,new in todo:
        A[z-oz, y-low, x-ox] = new
    return len(todo)

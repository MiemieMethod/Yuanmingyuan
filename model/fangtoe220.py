"""第82景 · 方河西北折岸。仅在原栏脚下接岸，不填主池或北沟。"""

NAME = '方河'
# x, z, old overlying ornament at y=69, backing west and north at y=66.
# These are five pockets under a single run, including both vase columns.
RUN = (
    (4672, 606, 9098, 5, 5),
    (4673, 605, 13962, 5, 7),
    (4674, 604, 13432, 7, 11165),
    (4675, 603, 13962, 11165, 11165),
    (4676, 602, 9098, 11165, 5),
)


def cases(ox=0, oz=0):
    return [('europe', NAME, 4674-ox, 604-oz)]


def apply(A, low, ox=0, oz=0):
    if not (ox <= 4671 and ox+A.shape[2] > 4677 and oz <= 601
            and oz+A.shape[0] > 607 and low <= 64 and low+A.shape[1] > 69):
        raise ValueError('R220 window')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    todo = []
    for x, z, rail, west, north in RUN:
        if ([at(x, h, z) for h in (65, 67, 68, 69)] != [80, 11165, 5, rail]
                or at(x-1, 66, z) != west or at(x, 66, z-1) != north
                or any(at(a, h, b) != 5 for a, b in ((x-1, z), (x, z-1))
                       for h in (64, 65))
                or at(x+1, 65, z) != 80 or at(x, 65, z+1) != 80):
            raise ValueError(('R220 shore', x, z))
        # Continue the original smooth-stone course at y=67 down to the waterline.
        stone = 11165
        state = at(x, 66, z)
        if state == 0:
            todo.append((x, z, stone))
        elif state != stone:
            raise ValueError(('R220 occupied', x, z, state))
    for x, z, stone in todo:
        A[z-oz, 66-low, x-ox] = stone
    return len(todo)

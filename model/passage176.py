"""正觉寺门外。Y007 石路签及展品三定丁字。保原阶脚、通行宽度和水位。
studyM 在正觉寺东南水关之后叠入。仅修平交口的分缝和向岸错续的亮石。
"""
BRICK, DRESS, PALE = 6538, 7, 11165
TURF, SOIL, NORTH = 9, 10, 7120


def _surface():
    # 保留北口。两边路的分缝均按 X 的六格节距，另将横路南边收齐。
    for z in range(3449, 3469):
        mid = 3317 if z < 3451 else 3318
        y = 68 - (z >= 3461) - (z >= 3465)
        for x in range(mid - 3, mid + 4):
            before = BRICK if abs(x - mid) == 3 else DRESS if z % 6 == 0 else PALE
            if z in (3460, 3464):
                before = after = NORTH
            elif z < 3454:
                after = DRESS if x % 6 == 0 else PALE
            elif z == 3454:
                after = BRICK
            else:
                after = TURF
            yield x, y, z, before, after


def apply(A, low, ox=0, oz=0, book=None):
    """A 为 Z,Y,X。先核旧铺、两级、垫土和净空。脚高不变，禁动原水和南岸。"""
    def at(x, y, z):
        key = (z - oz, y - low, x - ox)
        if not all(0 <= j < n for j, n in zip(key, A.shape)):
            raise ValueError(('R176 window', x, y, z))
        return key

    todo = []
    for x, y, z, before, after in _surface():
        key = at(x, y, z)
        got = int(A[key])
        if (got not in (before, after) or int(A[at(x, y - 1, z)]) != SOIL
                or any(int(A[at(x, y + h, z)]) for h in (1, 2))):
            raise ValueError(('R176 studyM conflict', x, y, z, before, got))
        if got != after:
            todo.append((key, (x, y, z, after)))
    for key, row in todo:
        A[key] = row[3]
        if book is not None:
            book.append(row)
    return len(todo)

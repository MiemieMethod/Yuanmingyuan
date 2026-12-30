"""安佑宫正殿。只按咸丰五龛底样补两端匣案和乐架旁不同的小件外形。"""

CASES = [('north', '安佑宫', 319, 470), ('north', '安佑宫', 361, 470), ('north', '安佑宫', 298, 494), ('north', '安佑宫', 381, 494)]


def edits215():
    # 正殿两端龛各一狭案，前方原有供案、后幅、两旁书格均保留。高低和足式推拟。
    for c in (319, 361):
        for x in (c - 1, c + 1):
            for y in (75, 76):
                yield x, y, 470, 0, 149
        for x in range(c - 2, c + 3):
            yield x, 77, 470, 0, 11060

    # 样035-4-2 两山乐架外侧。西方、长两座。东工形、十字、微小长方及方座。
    # 无逐件题记，按底脚留低轮廓，不配具体乐器。
    for x, z in ((297, 494), (299, 493), (299, 494), (379, 496), (381, 500)):
        yield x, 73, z, 0, 11030
    yield 382, 73, 491, 0, 11616
    yield 382, 74, 491, 0, 11060
    yield 381, 73, 494, 0, 149
    for x, z in ((380, 494), (382, 494), (381, 493), (381, 495)):
        yield x, 73, z, 0, 11060


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits215():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R215 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R215 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

"""R206 吉祥所外门北侧。仅适配 studyQ，先核实全批原格再写。"""
NAME = '吉祥所外门北侧两道折垣'
CASES = [('palace', NAME, x, 2474) for x in (1632, 1666)]


def blocks():
    # 样002-12及书00003892，夹房内沿折向外门。短边借既有两格横路留过梁。
    for end, step in ((1632, 1), (1666, -1)):
        for i in range(8):
            x = end + i * step
            yield x, 68, 2474, 9, 6538
            yield x, 69, 2474, 0, 6538
            for y in range(70, 73):
                yield x, y, 2474, 0, 9216 if i else 149
            yield x, 73, 2474, 0, 23274 if i else 150
            yield x, 74, 2474, 0, 23358
        # 端头附既有门柱北面，柱脚与挑檐不动。
        for y, block in enumerate((6538, 9216, 9216, 23274), 70):
            yield end + step * 8, y, 2474, 0, block
        for z in (2472, 2473):
            yield end, 73, z, 0, 150
            yield end, 74, z, 0, 23358


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('yamen206 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('yamen206 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

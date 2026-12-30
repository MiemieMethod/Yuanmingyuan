"""慎德堂中柱缝。三幅火前样的六格槛窗和内侧座床。"""
NAME = '慎德堂中进明间槛窗'
CASES = [('lake', '慎德堂', 1224, 2064)]


def blocks():
    # 样003-5、017-12、008-18。一间净七格，中梃两边各三格。
    # 横槛与首尾收边高度推配。仿纸窗的白色格面沿用本堂既有材质。
    for x in range(1221, 1228):
        yield x, 71, 2064, 0, 21
        yield x, 72, 2064, 0, 177
        for y in (73, 74, 75):
            yield x, y, 2064, 0, 178 if x == 1224 else 5946
        yield x, 76, 2064, 0, 177
        yield x, 77, 2064, 0, 21
        # 座后原概括为红实板。只退上三层，不动座沿、靠脚、额座和题字。
        for y in (73, 74, 75):
            yield x, y, 2065, 9230, 0


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('shende221 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('shende221 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

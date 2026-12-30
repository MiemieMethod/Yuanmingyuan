"""正觉寺最上楼。仅下层西山和两梯上方。以 studyP 实格为锚。"""

def edits202():
    # 570/189 述西山一排经柜。保留原四段书格，竖料、顶枋和内收脚推拟。
    for z in range(3125, 3137):
        if (z - 3125) % 3 == 0:
            for y in range(71, 76):
                yield 3292, y, z, 21, 149
        else:
            yield 3292, 71, z, 21, 9945
        yield 3292, 76, z, 21, 150

    # 西板墙罗汉床。原坐面、两端矮围子不动，补齐后围、前足与牙板。
    for z in range(3129, 3134):
        if z in (3129, 3133):
            yield 3297, 71, z, 21, 149
        else:
            yield 3297, 71, z, 21, 9945
            yield 3296, 73, z, 0, 22 if z == 3131 else 11066

    # 下层门口保持两格宽四格高，亮格与抵楼板的收头属构造推拟。
    for x, z0, a, b in ((3295, 3135, 3128, 3136), (3338, 3125, 3125, 3129)):
        for z in (z0, z0 + 1):
            yield x, 75, z, 16, 150
            yield x, 76, z, 16, 11604
            yield x, 77, z, 21 if x == 3295 else 16, 150
        for z in range(a, b + 1):
            yield x, 78, z, 0, 150


def apply(A, low, ox=0, oz=0):
    pending = {}
    for x, y, z, old, new in edits202():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R202 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R202 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)

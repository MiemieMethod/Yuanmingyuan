"""正大光明殿，咸丰十年景泰蓝大瓶二件。南面两端系试陈，非原位定说。"""

CASES = [('palace', '正大光明殿景泰蓝大瓶', 1266, 2430), ('palace', '正大光明殿景泰蓝大瓶', 1326, 2430)]


def edits216():
    # 588/79 约一米二。半米格，窄足、蓝腹、收口合高 2 + 6/16。
    # 不占后柱旁的乾隆蓝瓷两对，也不动两山画幅和陈设柜。
    for _, _, x, z in CASES:
        yield x, 71, z, 0, 14346
        yield x, 72, z, 0, 12535
        yield x, 73, z, 0, 8567


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits216():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R216 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R216 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

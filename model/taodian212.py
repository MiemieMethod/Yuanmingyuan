"""勤政亲贤，套殿南面支窗与东走道斜门。只在地平以上补接。"""
NAME = LABEL = '飞云轩套殿'
CASES = [('palace', LABEL, 1456, 2434)]


def blocks():
    # 西侧插屏门东，曲尺道南折接支窗西边，保留槛下原状。
    for z in (2438, 2439):
        yield 1451, 74, z, 0, 150
    yield 1451, 74, 2440, 0, 148
    yield 1451, 73, 2440, 0, 11028
    # 样002-2 与套殿条“南面安支窗”。开启状态从同院飞云轩取，保留中口。
    for x, pane in ((1453, 9246), (1454, 9262), (1458, 9247), (1459, 9246)):
        yield x, 73, 2440, pane, 6033
        yield x, 73, 2441, 0, 6033
    for x in (1452, 1460):
        yield x, 73, 2441, 0, 11028
    # 小窗对面门桶东端偏南，通梁下随门道退一格，压低半级，不触瓶门。
    for x, start, stop in ((1463, 2435, 2437), (1464, 2435, 2438), (1465, 2436, 2438)):
        for z in range(start, stop):
            yield x, 74, z, 0, 11028


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('taodian212 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('taodian212 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

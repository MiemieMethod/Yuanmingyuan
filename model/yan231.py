"""瑞应宫晏安殿。明间额枋与东次边间改样可分开撤换。"""
CASES = [("west", "晏安殿", 740, 876), ("west", "晏安殿东起第二间四牌共龛", 759, 871)]


def tablet():
    # 两端平接既有纵梁，横额不设字模。
    for x in range(738, 743):
        yield x, 77, 874, 0, 177
        yield x, 76, 874, 0, 2091 if x in (738, 742) else 9231


def niche():
    # 样020-4-1 南面九间。东起第二间，紫红木背，四牌依样020-4-3排列。
    for x in range(756, 763):
        for z in (870, 871):
            yield x, 70, z, 0, 10938
            yield x, 74, z, 0, 11060
        for y in (71, 72, 73):
            yield x, y, 870, 0, 9230 if x in (756, 762) else 21
        yield x, 71, 871, 0, 177
        if x % 2 == 0:
            yield x, 72, 871, 0, 2091
            yield x, 73, 871, 0, 2091
        yield x, 71, 872, 0, 11060
    for x in (756, 762):
        yield x, 70, 872, 0, 178


def blocks(part=None):
    for i, fn in enumerate((tablet, niche)):
        if part is None or part == i:
            yield from fn()


def register(lay62, A, low):
    # 两组采用各自的记录窗，逐组采集以免同格重复入册。
    return sum(lay62([case], lambda i=i: apply(A, low, part=i))
               for i, case in enumerate(CASES))


def apply(A, low, ox=0, oz=0, reverse=False, part=None):
    pending = []
    for x, y, z, old, new in blocks(part):
        if reverse:
            old, new = new, old
        k = z-oz, y-low, x-ox
        val = int(A[k])
        if val == new:
            continue
        if val != old:
            raise ValueError(('yan231', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

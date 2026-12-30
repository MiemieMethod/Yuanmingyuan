"""汇芳书院。按 studyQ 校验原格，可分别撤下南窗几席、砌卉与西院乔松。"""
CASES = [("north", "抒藻轩", 701, 503), ("north", "翠照轩", 675, 489)]


def study():
    # 人面南，书在右。西次间避开旧屏与明间，案端倒置阶，足与面合一，低几上陈文具。
    for x in range(692,697):
        if x in (692,696):
            yield x, 70, 507, 0, 9945 if x == 692 else 9965
        else:
            yield x, 70, 507, 0, 11058
    for x, b in enumerate((8567,10602,10587,10587),692):
        yield x, 71, 507, 0, b
    for x in range(693,696):
        yield x, 70, 505, 0, 11030
        yield x, 70, 504, 0, 16
        yield x, 71, 504, 0, 10595
    for z in (506,507,508):
        for y, b in enumerate((2096,2096,11060),70):
            yield 691, y, z, 0, b


    # 南砌外两簇低花，按本区旧花草调色。保留侧阶与台前横路。
    for x,z,b in ((692,513,2085),(693,513,2075),(695,513,2085),
                  (693,514,2085),(707,513,2075),(709,513,2085),(710,513,2075)):
        yield x, 69, z, 0, b


def pine():
    # 阶下坡脚留三面空地，主干上收，向院内错层挑枝。
    wood = {(0, y, 0): 134 for y in range(69,81)}
    leaves = set()
    for y, dx, dz, reach, radius in (
            (74, -1, 0, 2, 2), (75, 0, 1, 2, 1), (76, 1, 0, 2, 2),
            (77, 0, -1, 2, 1), (78, -1, 0, 1, 2), (79, 1, 0, 1, 1),
            (80, 0, 0, 0, 2)):
        for j in range(1,reach+1):
            wood[dx*j,y,dz*j] = 133 if dx else 135
        for i in range(-radius,radius+1):
            for k in range(-radius,radius+1):
                d = i*i+k*k
                if d <= radius*radius+1:
                    leaves.add((i+dx*reach,y,k+dz*reach))
                if d <= radius:
                    leaves.add((i+dx*reach,y+1,k+dz*reach))
    leaves.add((0,82,0))
    for x,y,z in sorted(set(wood)|leaves):
        yield x+675, y, z+489, 0, wood.get((x,y,z),290)


def blocks(part=None):
    for i, fn in enumerate((study, pine)):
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
            raise ValueError(('hui229', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

"""蕊珠宫西墙外夹地北口。studyO 末段接入，保持高台东阶、西墙门及两岸。
早画有门，晚图墙线，落位及扇向按邻墙推拟。参数为 [z,y-low,x] 实格。
"""
def plan():
    # 原白石高台最东两列挑边，墙脚在其下横接至原实心，侧向束腰不抹平。
    for x in (3251, 3252):
        for y in range(69, 72):
            yield x, y, 440, 0, 5
    # 仅接原角前的十五列。门扇朝南内收，明口三格，不起独立门顶。
    for x in range(3253, 3268):
        k = abs(x - 3262)
        if k > 2:
            yield x, 69, 440, 0, 6538
            for y in range(70, 74):
                yield x, y, 440, 0, 9230
        elif k == 2:
            yield x, 69, 440, 0, 7
            for y in range(70, 73):
                yield x, y, 440, 0, 184
            for z in (441, 442):
                yield x, 69, z, 0, 183
                for y in (70, 71):
                    yield x, y, z, 0, 22
                yield x, 72, z, 0, 183
        else:
            for z in (439, 440, 441):
                yield x, 68, z, 9, 7 if z == 440 else 6
        if k <= 2:
            yield x, 73, 440, 0, 183
        # 与西墙红身、砂石挑边、压顶等高。原转角檐下的一格半板换回通头。
        yield x, 74, 440, 11102 if x == 3267 else 0, 537
        yield x, 75, 440, 0, 11102
        yield x, 74, 439, 0, 11102
        if x < 3267:
            yield x, 74, 441, 0, 11102
    yield 3262, 69, 439, 2005, 0


def apply(A, low, ox=0, oz=0):
    def at(x, y, z):
        p = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(p, A.shape)):
            raise ValueError(('西夹地北口越界', x, y, z))
        return p

    for x, y, z, v in ((3250, 69, 440, 6538), (3252, 72, 440, 5),
                        (3268, 70, 440, 9230), (3268, 74, 440, 537),
                        (3268, 75, 440, 11102), (3267, 74, 441, 11102)):
        if int(A[at(x,y,z)]) != v:
            raise ValueError(('西夹地两端前置', x, y, z))
    pending = []
    done = 0
    for x, y, z, prior, new in plan():
        p = at(x, y, z)
        v = int(A[p])
        if v == prior:
            pending.append((p,new))
        elif v == new:
            done += 1
        else:
            raise ValueError(('西夹地北口异值', x, y, z, prior, v))
    if done and pending:
        raise ValueError(('西夹地北口局部已改', done, len(pending)))
    for p, v in pending:
        A[p] = v
    return len(pending)

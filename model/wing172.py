"""出入贤良门两翼及东罩门内纵屋。基准为 trial73/studyM。"""


def blocks():
    # 样001-2外梢与通墙相交。两台靠门侧已有垫砖，只补外梢与墙端。
    # 东侧有两处杂土，保留两翼既有的散水宽度和内侧土带。
    for lip, gable, joint in ((1239, 1240, 1238), (1353, 1352, 1354)):
        yield joint, 68, 2501, 9, 6538
        for x in (lip, gable):
            for z in range(2500, 2510):
                src = {(1353, 2504): 22388, (1352, 2505): 11}.get((x, z), 9)
                yield x, 68, z, src, 6538
        # 台帮转角。外梢与原靠门一头齐口。背面不改窗、不另凿便门。
        for z in (2500, 2509):
            yield lip, 69, z, 6, 7

    # 画本《正大光明》可见值房山面浅灰，临门及向外的两座东山
    # 原在梁上露一条木板。只收这两处可见的山尖，不抄到另一面。
    for x in (1272, 1352):
        for z in range(2503, 2508):
            yield x, 75, z, 16, 9216

    # 东罩门内。样001-2西贴纵墙，南接通墙，东面北间有门画，南间一点。
    # 原通间两山与纵墙间留有一格空隙，西墙根还残留七个朝墙的台阶。
    for z in range(2490, 2502):
        yield 1374, 68, z, 9, 6538
    for z in range(2492, 2499):
        yield 1374, 69, z, 7180, 14
    for z in (2490, 2500):
        for y, block in enumerate((6538, 9216, 9216), 70):
            yield 1375, y, z, 0, block
    # 中缝落梁，不隔断两间。保留北山、南山、墙头、旧室内陈设与屋瓦。
    for x in (1376, 1382):
        for y, block in enumerate((6, 163, 163), 70):
            yield x, y, 2495, 0, block
    for x in range(1377, 1382):
        yield x, 73, 2495, 0, 148
    yield 1383, 73, 2495, 0, 9945

    # 北间收扇时净三格。南间安槛窗，两格纸心分列中梃两旁。
    for z in range(2492, 2495):
        yield 1382, 69, z, 6538, 16
    for z, leaf in ((2491, 6053), (2495, 6037)):
        for y in range(70, 73):
            yield 1381, y, z, 0, leaf
    for z in (2496, 2497, 2498):
        yield 1382, 70, z, 0, 6538
        for y in (71, 72):
            yield 1382, y, z, 0, 163 if z == 2497 else 9251

    # 只留门前三格踏跺。窗下散水与阶前石脚取同院邻房做法，止于旧砖路。
    for z in range(2495, 2499):
        yield 1384, 69, z, 7160, 0
    for z in range(2490, 2501):
        yield 1384, 68, z, 9, 7 if z in (2490, 2500) else 6538
    for x in range(1385, 1389):
        for z in range(2492, 2495):
            yield x, 68, z, 9, 7 if x == 1385 else 6538


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('wing172 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('wing172 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

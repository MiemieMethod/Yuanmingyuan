"""若5石桥栏脚与多1干岸枕座。坐标按 studyQ 原桥面投影。
只填空格。既有木梁、石阶、题字、岸面及水列全部保留，材作可逆。
"""
CASES = [
    ('enclosure', '漾月漪澜石桥', 2558, 249),
    ('north', '北田南缘横河短渡', 1284, 352),
    ('north', '北田南缘横河短渡', 1284, 383),
]
STONE, CAP, TIE, EDGE = 6538, 14010, 162, 164


def blocks():
    # 石栏四端。侧脚落在干岸最后一排，向陆再退半级，不动正面七格。
    for z, bank in ((236, -1), (262, 1)):
        for s in (-1, 1):
            x = 2558 + 5*s
            yield x, 69, z, 0, STONE
            yield x, 70, z, 0, CAP
            yield x-s, 69, z+bank, 0, CAP
    # 田桥三根旧顺梁下。背贴砖阶，第二排横枕横接梁底，边板下接短托。
    for z, water in ((352, 1), (383, -1)):
        for x in range(1281, 1288):
            yield x, 69, z, 0, STONE
            yield x, 69, z+water, 0, TIE
            if x in (1281, 1287):
                yield x, 70, z, 0, EDGE
                yield x, 70, z+water, 0, EDGE


def apply(A, low, ox=0, oz=0, reverse=False):
    pending = []
    for x, y, z, old, new in blocks():
        if reverse:
            old, new = new, old
        k = z-oz, y-low, x-ox
        val = int(A[k])
        if val == new:
            continue
        if val != old:
            raise ValueError(('cross226', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

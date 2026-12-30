"""田字房东门与三井。仅作用于 studyP 完成的格网，坐标依次为 X、Y、Z。"""


def edits199():
    # 绢本二十东门上方的深蓝短件。仿既有南门跨三格，门名、材质及开合不定。
    for z in range(1199, 1202):
        yield 1451, 74, z, 0, 9227
        if z != 1200:
            yield 1451, 75, z, 0, 11615  # 端托向西回接门头双梃

    # 东、南两处低栏收头。横搭只补到端柱，不压开口。
    for sign in (-1, 1):
        yield 1453, 71, 1200 + 2 * sign, 0, 18536
        yield 1424 + 2 * sign, 71, 1229, 0, 18536

    # 把平放的腰档换成竖向连接的短棂。东面四整间依南面旧做法分格。
    for offset in range(-25, 26):
        if abs(offset) <= 4 or abs(offset) in (8, 12, 16, 20, 23):
            continue
        z = 1200 + offset
        yield 1450, 74, z, 6457, 11636
        if abs(offset) in (6, 10, 14, 18):
            for y in (72, 73, 75):
                yield 1450, y, z, 9251, 9699
        if abs(offset) > 20:
            yield 1424 + offset, 74, 1226, 6425, 11631

    # 余三井角柱外的两道接枋，参西南井现状。短托朝柱，井口内不伸梁。
    for cx, cz in ((1412, 1188), (1436, 1188), (1436, 1212)):
        for i in (-1, 1):
            for j in (-1, 1):
                x, z = cx + 6 * i, cz + 6 * j
                yield x + i, 76, z, 0, 148
                yield x, 76, z + j, 0, 150
                yield x + i, 75, z, 0, 18940 if i < 0 else 18920
                yield x, 75, z + j, 0, 18900 if j < 0 else 18880


def apply(A, low, ox=0, oz=0):
    pending = {}
    for x, y, z, old, new in edits199():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R199 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R199 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)

"""清音阁，图108后横板与图109前檐三提板。静态合板，台面齐平。"""
CASES = [('west', '清音阁福台前檐提环板', 1932, 1322),
         ('west', '清音阁仙楼', 1932, 1343)]
AIR, BOARD, EW, NS = 0, 16, 148, 150
LID, SEAT = 11058, 21  # 深色上半板与南沿实板，保持现有演出高程


def edits205():
    # 样021-16-17-3。仙楼上方一横框，四梯全在框外。提板南沿实边、托木推拟。
    for x in range(1929, 1937):
        for z in (1342, 1343):
            yield x, 79, z, BOARD, SEAT if z == 1343 else LID
        # 前后承边接回原柱头，不占扶栏和灯位。
        for z in (1341, 1343):
            yield x, 78, z, AIR, EW
    for x in (1928, 1937):
        for z in (1342, 1343):
            yield x, 79, z, BOARD, NS
        for z in (1341, 1342):
            yield x, 78, z, AIR, NS

    # 样021-16-17。福台内收的弧扇前，中板向后深，翼板到旧侧槛止。
    # 楞枋以原隔扇上方的横木为座，保留前缘一行连续台面及两边通路。
    for x in (1928, 1937):
        for z in (1321, 1322):
            yield x, 87, z, BOARD, NS
    for x in (1929, 1936):
        for z in (1321, 1322):
            yield x, 87, z, BOARD, LID
    for x in (1932, 1933):
        for z in range(1321, 1325):
            yield x, 87, z, BOARD, LID
    for x in (1931, 1934):
        for z in (1323, 1324):
            yield x, 87, z, BOARD, NS
        yield x, 86, 1324, AIR, NS
    for x in (1928, 1931, 1934, 1937):
        yield x, 86, 1322, AIR, NS


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits205():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R205 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R205 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)

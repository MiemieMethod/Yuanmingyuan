"""正大光明殿南金柱、御座侧屏和陈设桌柜，R175。"""


def blocks():
    # 样001-2、001-4 校八条柱线。两山先贯柱，六处内柱上沿进深梁接头。
    for x in (1264, 1328):
        yield x, 79, 2432, 148, 184
    for x in (1273, 1282, 1291, 1301, 1310, 1319):
        yield x, 81, 2432, 149, 150

    # 1860 见闻有两旁高屏上的红、碧点饰。借原屏两枚红点的尺度，
    # 碧点落在屏心红点下，避开内侧梃背面的活板。数量、位置属示意。
    for x in (1290, 1302):
        yield x, 74, 2415, 0, 18994

    # 保留原桌柜和陈设，倒梯半肩承托原上半板，柜中段留凹口。
    for x in (1267, 1321):
        yield x, 72, 2426, 11058, 9965
        yield x+4, 72, 2426, 11058, 9945
    for z in (2411, 2420):
        yield 1325, 72, z, 11058, 9925
        yield 1325, 72, z+4, 11058, 9905


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('throne175 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('throne175 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

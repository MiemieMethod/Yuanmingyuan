"""西跨院。两耳山间的顺脊木和后檐台沿两端。后墙不开门。
图7、图32定正耳相对位置。檩材、半级退让是构造推拟。
只作用于 studyO 后段原网格，不进入山体外扩。
"""


def blocks():
    # 西、东耳房的前后柱轴在 2406 和 2410。脊线位于中间。
    # 两山的砖尖保持，原纵梁上落一条横檩，上承脊瓦。
    for a in (1126, 1162):
        for x in range(a+1, a+10):
            yield x, 74, 2408, 0, 148     # dark_oak_log[axis=x]

    # 沿背檐外台绕至两侧山墙，在既有台石南头收半级。
    # 不延长台身，不动散水、檐柱、侧墙、山坡与岸。
    for x in (1125, 1173):
        yield x, 69, 2411, 6, 13632      # andesite_stairs facing north


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('westledge185 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('westledge185 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

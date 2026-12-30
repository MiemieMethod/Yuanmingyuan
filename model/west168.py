"""G037 西跨院。studyM 末段局部修补。样1203为山线，样001-2取柱缝。
山脚只接最低一层，外露石与托木均为推拟。无后房、额、过山门或新甬道。
"""


def blocks():
    # 背檐：各耳两间交缝。与原外檐头的成对木托同向，留原压瓦及中柱。
    for x in (1131, 1167):
        yield x, 73, 2405, 0, 150    # dark_oak_log[axis=z]
        yield x - 1, 73, 2405, 0, 9965
        yield x + 1, 73, 2405, 0, 9945
        yield x, 72, 2405, 0, 9925   # dark_oak_stairs[facing=south,half=top]

    # 北为小 Z。各段按原坡脚→新坡脚（均含南端草面）。
    # 两头仍顺现状退回，守住西侧折路，避免将沿山一线解释为墙。
    for xa, xb, old, toe in (
        (1146, 1147, 2393, 2394), (1148, 1150, 2392, 2395),
        (1151, 1153, 2391, 2396), (1154, 1154, 2390, 2397),
        (1155, 1157, 2390, 2397), (1158, 1160, 2390, 2396),
        (1161, 1163, 2390, 2396), (1164, 1164, 2391, 2396),
        (1165, 1165, 2392, 2396), (1166, 1167, 2393, 2396),
        (1168, 1170, 2394, 2396), (1171, 1175, 2394, 2397),
        (1176, 1178, 2394, 2396), (1179, 1183, 2394, 2395),
    ):
        for x in range(xa, xb + 1):
            for z in range(old + 1, toe + 1):
                yield x, 68, z, 9, 10      # 原草皮埋入土内
                yield x, 69, z, 0, 9       # 接原草面

    # 露石收东肩两侧；半块只在坡外，最南到2397，距路北皮仍留2398。
    for x, z in ((1167, 2397), (1168, 2397), (1169, 2397),
                 (1176, 2397), (1177, 2397), (1179, 2396)):
        yield x, 69, z, 0, 13968 if x in (1167, 1177, 1179) else 13998


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('west168 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('west168 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

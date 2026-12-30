"""R202 · 大宫门西夹道。按样001-2与样1203既有院界补门肩，不据旧记另挂署牌。"""


def blocks():
    # G1004 西北座。横垣伸出的下半瓦在屋角下留半格空，接至正瓦。
    # 西南座的西耳外已有小折，(1148,2660) 已实，不镜补。
    for x in (1151, 1159):
        for z in (2564, 2566):
            yield x, 74, z, 23358, 23274
        yield x, 74, 2573, 0, 11028
    for x in (1148, 1162):
        if x == 1162:
            yield x, 74, 2660, 23358, 23274
        for z in (2661, 2662, 2663, 2664, 2666):
            yield x, 74, z, 23358, 23274
        # 两列顶瓦在垣与山尖交接处高一格，压回两翼墙脊，檐下仍空。
        for z in (2664, 2665):
            yield x, 75, z, 0, 23274
        yield x, 74, 2669, 0, 11028

    # 南门座两耳隔线上的短承木。坐在原梁上，与两行脊檩正接。
    for x in (1152, 1158):
        for z in (2664, 2665):
            yield x, 75, z, 0, 21

    # G1873 西院南墙小门。砖肩之南，下半瓦与上一层坡瓦之间接实。
    for x in (1122, 1128):
        yield x, 74, 2666, 23358, 23274

    # G25 两条墙上的错门。按旧门肩落脚，面向院内各收一格平石。
    # 巷内侧留往来窄路，X1151 原脚位不动。两门间保留四格错距。
    for x, z, inward in ((1149, 2597, -1), (1161, 2593, 1)):
        for dz in (-3, 3):
            for dx in (-1, 0, 1):
                yield x + dx, 68, z + dz, 9, 6538
            yield x + 2 * inward, 68, z + dz, 9, 7


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('westlane202 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('westlane202 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

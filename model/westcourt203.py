"""正大光明西跨院。两厢南山与两列值房，只接现存房墙与台下旧线。"""


def blocks():
    # G37 五间正房南北出檐。保留檐柱与原挑头，用上半板贴瓦底。
    axes = (1137, 1142, 1146, 1152, 1156, 1161)
    for z in (2405, 2415):
        for left, right in zip(axes, axes[1:]):
            for x in range(left+2, right-1):
                yield x, 75, z, 0, 11028

    # 南墙的滴水瓦在两厢内穿过山面一格。每边只换室内六格，不动室外瓦挑。
    for ridge, posts in ((1131, (1127, 1133, 1135)), (1167, (1163, 1165, 1171))):
        for x in range(posts[0]+1, posts[-1]):
            if x != posts[1]:
                yield x, 74, 2438, 23358, 148
        yield ridge, 75, 2438, 0, 21

    # 东厢背柱到隔院转角。压在脚下的草皮收成砖基，墙南北的沿石不扩。
    for x in range(1173, 1182):
        yield x, 68, 2428, 9, 6538

    # G38 北七南五。两端山尖内侧，顺原中梁托住脊下连续空隙。
    # 北七间背檐补至原有挑头，南倒座背披紧挨墙顶，不向外出头。
    cols = (1145, 1150, 1155, 1160, 1165, 1170, 1174, 1179)
    for z, row in ((2483, cols), (2498, cols[2:])):
        for x in range(row[0]+1, row[-1]):
            yield x, 75, z, 0, 148
    for left, right in zip(cols, cols[1:]):
        for x in range(left+2, right-1):
            yield x, 74, 2479, 0, 11028

    # 倒座后坡与南墙相接处的半格漏缝。止于两山，偏门外独间不并入。
    for x in range(1155, 1180):
        yield x, 75, 2500, 23358, 23274
    for x in (1139, 1141):
        yield x, 74, 2500, 23358, 23274
    # 西界已有砖脚起头于2480，仅衬现有墙身。西山旁小巷保留露地及踏石。
    for z in range(2481, 2501):
        yield 1140, 68, z, 9, 6538


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('westcourt203 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('westcourt203 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

"""福园两所垂花门。短口与门耳据样017-1-2，接榫、柱脚推配。"""
NAME = '福园两所垂花门偏口与倒座交檐'
CASES = [('palace', '两所垂花门与倒座', x, 2465) for x in (1916, 2004)]


def blocks():
    # 自西向东，侧口从门身通耳房。两所各自错开，保留全部原扇。
    for c, openings in ((1916, (2466, 2463)), (2004, (2463, 2466))):
        for q, z in zip((-1, 1), openings):
            # 只取两格短口的近旁门梃，端梃落石，梃顶接现有顺枋。
            for j in (z-1, z+2):
                yield c+3*q, 70, j, 21, 11165
                for y in (71, 72):
                    yield c+3*q, y, j, 21, 163

            # 梃外原有收扇，上缘缺横接。小枋抵南北檐，脊下短木止于共山。
            for j in range(2463, 2468):
                yield c+4*q, 73, j, 0, 135
            for k in range(4, 9):
                yield c+k*q, 74, 2465, 0, 133

            # 门身柱轴高处的断格与前垂柱上端的空格。只在门扇以上接木。
            for j in (2461, 2469):
                yield c+3*q, 77, j, 0, 149
            yield c+2*q, 76, 2470, 0, 150


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('fuyuan220 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('fuyuan220 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

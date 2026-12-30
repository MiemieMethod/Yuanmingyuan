"""同乐园东穿堂以南。从道光十八年样021-18与021-2校短阶、山门与院界。
窗下旧横道留在看楼台沿，东侧小屋南界只补到低地尽端。
"""


def cases():
    # 两次记录区间在 Z1282 与 Z1283 相邻，均按现有登记名入账。
    return [('west', '后楼东院附房', 1967, 1267),
            ('west', '同乐园东顺山房', 1965, 1298)]


def blocks():
    # 居中三格踏步，两肩垂带与北面同法，既有石阶足面不增高。
    polish, half = 7, 11090
    for x in (1965, 1969):
        yield x, 69, 1281, 6, polish
        yield x, 69, 1282, 7120, polish
        yield x, 70, 1282, 0, half

    # 准样西山口北端斜笔。铰侧据图，单扇全开贴北内收，沿用室内隔扇做法。
    # 保留原白灰过口、梁和三格净宽。门外两侧石脚不占夹巷。
    lime, post, leaf = 9216, 163, 6037
    for z in (1294, 1298):
        yield 1955, 69, z, 0, polish
        yield 1955, 70, z, 0, half
        yield 1956, 70, z, lime, polish
        for y in range(71, 74):
            yield 1956, y, z, lime, post
    for x in range(1957, 1960):
        for y in range(70, 74):
            yield x, y, 1294, 0, leaf

    # 东山小屋东南角至看楼北台，止于原横道北缘，不在台上推造门洞。
    for z in (1302, 1303):
        for y, state in enumerate((6538, lime, lime, lime, 23274, 23358), 69):
            yield 1976, y, z, 0, state


    # 短界两面原为低地。砌墙后西侧会成为整级落差的死角。
    # 在看楼原台沿内外收半级，不改台沿横道，不将落脚解作史载门阶。
    for x in (1975, 1977):
        yield x, 69, 1303, 0, 7140


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        index = z - z0, y - LOW, x - x0
        found = int(A[index])
        if found == new:
            continue
        if found != old:
            raise ValueError(('east211', x, y, z, old, found))
        pending.append((index, new))
    for index, new in pending:
        A[index] = new
    return len(pending)


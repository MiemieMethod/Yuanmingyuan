"""同乐园后楼两山。按样021-2和021-18错进，保留北廊及窗前窄空。"""
def cases():
    # 后楼内侧两山分别落在两翼旧项的 31×31 采样窗内，不重复登记。
    return [('west', '后楼东西库房', 1898, 1260),
            ('west', '后楼东穿堂', 1965, 1260)]


def blocks():
    brick, stone, plaster = 6538, 11165, 9216
    tile, cap = 23274, 23358
    for outside, inside in ((1909, 1912), (1954, 1952)):
        inward = 1 if inside > outside else -1
        # 两山间既有散水和楼台不动。仅原草隙起石脚，窗外留凹，
        # 从北廊可至，南沿不再直穿。西二列、东一列从现成台明宽度折算。
        for x in range(outside+inward, inside, inward):
            for z in range(1256, 1264):
                yield x, 69, z, 0, brick if z == 1263 else stone
        # 两翼向南略出，收至正楼山柱。无开口证据，不在山面增辟过门。
        palms = [(outside, z) for z in range(1256, 1266)]
        palms.extend((x, 1263) for x in range(outside+inward, inside+inward, inward))
        for x, z in palms:
            yield x, 70, z, 0, brick
            for y in range(71, 74):
                yield x, y, z, 0, plaster
            yield x, 74, z, 0, tile
            yield x, 75, z, 0, cap


def apply(A, LOW, x0=0, z0=0):
    edits = []
    for x, y, z, old, new in blocks():
        idx = z-z0, y-LOW, x-x0
        value = int(A[idx])
        if value == new:
            continue
        if value != old:
            raise ValueError(('ku206', x, y, z, old, value))
        edits.append((idx, new))
    for idx, new in edits:
        A[idx] = new
    return len(edits)

"""曲院风荷、同乐园与花神庙。三处均可单撤，不写入原像、墙柱、踏步与题字。"""
CASES = [("west", "洛伽胜境", 1916, 1536), ("west", "同乐园殿藏阁帖与铜版图", 1914, 1286),
         ("west", "花神庙旧松", 1021, 1016)]


def backing():
    # 原供座后排尚有两肩。补旧像的背光和膝沿，留出后窗下横道。
    for dx in (-2, 2):
        yield 1916 + dx, 71, 1533, 0, 537
    for y, radius in [(72, 2), (73, 2), (74, 2), (75, 1), (76, 0)]:
        for dx in range(-radius, radius + 1):
            rim = abs(dx) == radius
            # 顶部半格收头，与旧楼板留半格净距。
            tile = (9220 if y < 74 else 2091) if rim else 9225
            yield 1916 + dx, y, 1533, 0, 11030 if y == 76 else tile
    for x in (1915, 1917):
        yield x, 72, 1535, 0, 11030

    # 沿座侧分置矮供桌，避开灯、绕行道和上层踏线投影。
    for x in (1913, 1919):
        for z in (1533, 1535):
            yield x, 70, z, 0, 9230
        for z in range(1533, 1536):
            yield x, 71, z, 0, 11060


def albums():
    # 西梢间西山内，避开北窗和南炕。满背板，前列下屉、上分两格，各一函。
    for z in range(1284, 1289):
        for y in range(71, 74):
            yield 1913, y, z, 0, 21
        for x in (1913, 1914):
            yield x, 74, z, 0, 11060
        if z % 2 == 0:
            for y in range(71, 74):
                yield 1914, y, z, 0, 178
        else:
            yield 1914, 71, z, 0, 16
            yield 1914, 72, z, 0, 179
            yield 1914, 73, z, 0, 10580 if z == 1285 else 11030


def pine():
    # 陈文波所见一松，确位未记。立在原院心花台东缘，以一格为干。
    # 借本景西坡同色干、枝和叶。斜出前先横接一格，最低枝离土六格。
    tree = {}
    def branch(y, points):
        for dx, dz in points:
            tree[1021+dx, y, 1016+dz] = 193
    for y in range(70, 78):
        tree[1021, y, 1016] = 134
    branch(77, [(-1, 0)])
    for y in range(78, 83):
        tree[1020, y, 1016] = 134
    branch(82, [(-1, -1)])
    tree[1020, 83, 1015] = 134
    branch(76, [(1, 0), (1, 1), (2, 1)])
    branch(78, [(-1, -1), (-1, -2), (-2, -2), (-2, -3)])
    branch(79, [(-2, 0), (-3, 0), (-3, 1)])
    branch(80, [(0, 0), (1, 0), (1, -1)])
    branch(81, [(-1, 1), (-1, 2), (0, 2)])
    # 各簇下层铺开，上一层略收。冠幅止于东侧路前。
    for dx, y, dz, r, s in [(2,77,1,1,2), (-2,79,-3,2,1), (-3,80,1,1,2),
                             (1,81,-1,2,1), (0,82,2,2,1), (-1,84,-1,2,2)]:
        for dy in (0,1):
            for i in range(-r,r+1):
                for j in range(-s,s+1):
                    if (i*i/r**2+j*j/s**2) <= (1.33 if dy == 0 else .39):
                        tree.setdefault((1021+dx+i,y+dy,1016+dz+j),266)
    for (x, y, z), b in sorted(tree.items()):
        yield x, y, z, 0, b


def blocks(part=None):
    for i, fn in enumerate((backing, albums, pine)):
        if part is None or part == i:
            yield from fn()


def register(lay62, A, low):
    # 三组采用各自的记录窗，逐组采集以免同格重复入册。
    return sum(lay62([case], lambda i=i: apply(A, low, part=i))
               for i, case in enumerate(CASES))


def apply(A, low, ox=0, oz=0, reverse=False, part=None):
    pending = []
    for x, y, z, old, new in blocks(part):
        if reverse:
            old, new = new, old
        k = z-oz, y-low, x-ox
        val = int(A[k])
        if val == new:
            continue
        if val != old:
            raise ValueError(('lotus232', x, y, z, val, old))
        pending.append((k, new))
    for k, v in pending:
        A[k] = v
    return len(pending)

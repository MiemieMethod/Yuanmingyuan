"""R169 · studyL 长春园大宫门外。合成末段 shore62 后、adjust 前。"""


def pattern():
    """绝对 (X, Y, Z) 对应 (原值, 新值)，不动木栅端柱、墙趾、台阶及原十三格宽甬路。"""
    cells = {}
    for x in (4352, 4532):
        for y in (70, 71):
            cells[x, y, 2162] = (0, 11636)  # 墙趾之上沿用原南北向木栅
    for side in (-1, 1):
        for offset in range(7, 13):
            x = 4442 + side * offset
            for z in (2200, 2201):
                cells[x, 68, z] = (9, 6538)  # 边阶及外沿石之下暗垫
            if offset < 12:
                cells[x, 68, 2202] = (9, 11165)  # 仅到踏面外缘，单行石接原甬路
    # Z2160 两段门外横墙本线。仅续原薄墙到厚垣，北面院内不伸瓦。
    for x in (4363, 4364, *range(4515, 4522)):
        for y, v in enumerate((6538, 9230, 9230, 9230, 9230, 9230, 23274, 23358), 69):
            cells[x, y, 2160] = (23358 if (x, y) == (4515, 75) else 0, v)
        cells[x, 75, 2161] = (0, 23358)
    return cells


def apply(A, low, x0=0, z0=0, book=None):
    """A[Z-z0, Y-low, X-x0]。先核对两侧实物，再一次性写入。返回实际改格数。"""
    def loc(x, y, z):
        index = (z - z0, y - low, x - x0)
        if any(i < 0 or i >= n for i, n in zip(index, A.shape)):
            raise ValueError(('R169 越界', x, y, z))
        return index

    def require(x, y, z, expected):
        v = int(A[loc(x, y, z)])
        if v != expected:
            raise ValueError(('R169 邻格变化', x, y, z, expected, v))

    for x in (4352, 4532):
        require(x, 69, 2162, 6538)
        for y in (70, 71):
            require(x, y, 2161, 7 if y == 70 else 9230)
            require(x, y, 2163, 184)
    for side in (-1, 1):
        require(4442 + 6 * side, 68, 2202, 11165)
        for offset in range(7, 13):
            x = 4442 + side * offset
            edge = offset == 12
            require(x, 69, 2200, 5 if edge else 6538)
            require(x, 70, 2200, 5 if edge else 7120)
            require(x, 69, 2201, 5 if edge else 7120)
            if not edge:
                for y in (69, 70, 71):
                    require(x, y, 2202, 0)
    for x in (4365, 4514):
        for y, v in enumerate((6538, 9230, 9230, 9230, 9230, 9230, 23274, 23358), 69):
            require(x, y, 2160, v)
        require(x, 75, 2161, 23358)
    for x in (4362, 4522):
        require(x, 70, 2160, 7)
        require(x, 76, 2160, 9230)
    for x in (4363, 4364, *range(4515, 4522)):
        require(x, 68, 2160, 9)
    plan = pattern()
    snapshot = {p: int(A[loc(*p)]) for p in plan}
    if all(snapshot[p] == pair[1] for p, pair in plan.items()):
        return 0
    for p, pair in plan.items():
        if snapshot[p] != pair[0]:
            raise ValueError(('R169 目标变化', p, pair[0], snapshot[p]))
    for (x, y, z), (_, v) in plan.items():
        A[loc(x, y, z)] = v
        if book is not None:
            book.append((x, y, z, v))
    return len(plan)

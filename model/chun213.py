"""春和镇西列，样1704横屋东头北折的短框。只补城台西、旧阶北侧的两跨。"""
NAME = '春和镇关西北折短屋'
AREA = 'enclosure'


def cases():
    return [(AREA, NAME, 2142, 1919)]


def blocks():
    # studyQ 的城台、旧阶、墙瓦与西列台明均沿用。北口和内隔为使用推拟。
    axes = (2137, 2142, 2147)
    for x in range(2137, 2148):
        end = x in (2137, 2147)
        door = x in (2139, 2140)
        if door:
            yield (x, 69, 1915, 0, 11126)
        for z in range(1916, 1924):
            if not (x == 2137 and z >= 1919):
                edge = end or z in (1916, 1922, 1923)
                floor = (7 if z == 1916 and door else 6538) if edge else 16
                yield (x, 69, z, 0, floor)
            if z == 1923:
                # 墙下塞砌至旧披瓦底，北阶墙顶整行旧瓦保持原状。
                for y in range(70, 73):
                    yield (x, y, z, 0, 6538)
                continue
            if z == 1916 and door:
                yield (x, 73, z, 0, 148)
            elif (z in (1916, 1922) and x in axes) or (z == 1916 and x in (2138, 2141)):
                for y in range(70, 74):
                    yield (x, y, z, 0, 7 if y == 70 else 163)
            elif z == 1916:
                for y, k in enumerate((16, 9246, 11631, 148), 70):
                    yield (x, y, z, 0, k)
            elif end or z == 1922:
                for y in range(70, 74):
                    yield (x, y, z, 0, 6538 if y == 70 else 9216)
            elif x == 2142 and z in (1917, 1921):
                for y in range(70, 74):
                    yield (x, y, z, 0, 163)
            elif z == 1921 and x in (2144, 2145, 2146):
                yield (x, 70, z, 0, 16)
            elif z == 1919 and x in (2139, 2145):
                yield (x, 73, z, 0, 18363)

        # 两架各五格，纵梁挑出一格，瓦顶低于城楼与原三间。西侧与原屋错山。
        for z in range(1915, 1924):
            beam = 150 if x in axes else 148 if z in (1915, 1916, 1919, 1922, 1923) else 16
            yield (x, 74, z, 0, beam)
            r = min(z-1915, 1923-z)
            for y in range(75, 75+r//2):
                yield (x, y, z, 0, 6538 if end else 16)
            yield (x, 75+r//2, z, 0, 23274 if r % 2 or r == 4 else 23358)


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        key = z-z0, y-LOW, x-x0
        found = int(A[key])
        if found == new:
            continue
        if found != old:
            raise ValueError((NAME, x, y, z, old, found, new))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)


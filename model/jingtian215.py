"""澹泊宁静东田北缘。只在原台前补窗、原折道上落檐，东山短框不凿原墙。"""
AREA = 'west'
NAME = '田字房东两殿接廊与东山小披'


def cases():
    return [(AREA, NAME, 1554, 1181)]


def blocks():
    # 样1081短线与绢本檐柱。廊身随原两山口和石道转折，旧路上四格全留。
    span = {(x, z) for x in range(1539, 1545) for z in range(1174, 1177)}
    span.update((x, z) for x in range(1542, 1545) for z in range(1177, 1181))
    span.update((x, z) for x in range(1542, 1547) for z in range(1181, 1184))
    for x, z in [(1540, 1174), (1544, 1174), (1542, 1177), (1542, 1183), (1546, 1183)]:
        for y in range(70, 74):
            yield (x, y, z, 0, 11165 if y == 70 else 163)
    for x, z in sorted(span):
        ridge = ((z == 1175 and x <= 1543) or (x == 1543 and 1175 <= z <= 1182)
                 or (z == 1182 and x >= 1543))
        yield (x, 74, z, 0, 150 if x in (1542, 1544) and 1175 <= z <= 1182 else 148)
        yield (x, 75, z, 0, 23274 if ridge else 23358)

    # 东梢格窗后退两格，保留原前檐柱及门前通廊，不拆分现有三间柱网。
    for x in range(1560, 1565):
        yield (x, 70, 1186, 11030, 6538)
        for y in range(71, 74):
            yield (x, y, 1186, 0, 163 if x == 1562 else 9246)
        yield (x, 74, 1186, 0, 148)

    # 样1081与样1704东凸约半间，画见矮墙柱檐。侧阶、坡向和材料为推拟。
    for x in range(1566, 1569):
        for z in range(1182, 1187):
            rim = z in (1182, 1186)
            if x > 1566:
                yield (x, 68, z, 9, 10)
                yield (x, 69, z, 0, 7160 if x == 1568 and not rim else 11165)
            if rim:
                yield (x, 70, z, 0, 11165 if x == 1568 else 6538)
                if x != 1567:
                    for y in range(71, 74):
                        yield (x, y, z, 0, 163)
            yield (x, 74, z, 0, 148 if rim else (150 if x == 1568 else 16))
            yield (x, 75, z, 0, 23358 if rim or x == 1568 else 23274)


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


"""舍卫城南台东侧，值房北排西山附格。studyQ 中 xifeng188 后调用。"""
def cases():
    return [('west', '舍卫城南台东值房西附间', 1908, 965)]


def blocks():
    # 图128五大格左端另有一深一浅两个小框。深框取低一层檐，
    # 山面另立架，不动原房。浅框收为无盖小围，门向及材料为推拟。
    brick, plaster, step, wood = 6538, 9216, 11126, 16
    post, cross, tie = 163, 148, 150
    tile, cap = 23274, 23358
    for x in range(1906, 1912):
        for z in range(959, 971):
            side = x in (1906, 1911)
            end = z in (959, 970)
            upright = side and z in (959, 960, 963, 965, 970)
            opening = (x == 1906 and z in (961, 962)) or (z == 970 and x in (1908, 1909))
            yield x, 69, z, 0, brick if side or end else wood
            if upright:
                yield x, 70, z, 0, 7
                for y in range(71, 74):
                    yield x, y, z, 0, post
            elif not opening and (end or x == 1906):
                yield x, 70, z, 0, brick
                for y in range(71, 74):
                    if z == 970:
                        yield x, y, z, 0, post if y < 73 else cross
                    else:
                        yield x, y, z, 0, plaster
            if z in (959, 960, 963, 965, 970):
                yield x, 74, z, 0, cross
            elif side:
                yield x, 74, z, 0, tie
    for z in range(959, 972):
        run = 6 - abs(z - 965)
        h = 75 + run // 2
        for x in range(1905, 1912):
            # 硬山与正房旧山面并接，西梢挑一格。坡折下收整瓦使每级有共面。
            if x in (1906, 1911) and z < 971:
                for y in range(75, h):
                    yield x, y, z, 0, tie if y == h - 1 else plaster
            elif run and not run % 2:
                yield x, h-1, z, 0, cross if z == 965 else tile
            yield x, h, z, 0, tile
            if run % 2 or z == 965:
                yield x, h+1, z, 0, cap
    for x in (1908, 1909):
        yield x, 69, 971, 0, step
    for z in (961, 962):
        yield 1905, 69, z, 0, step
    for z in range(959, 964):
        for x in range(1902, 1906 if z == 963 else 1903):
            yield x, 69, z, 0, brick
            yield x, 70, z, 0, plaster
            yield x, 71, z, 0, cap


def apply(A, LOW, x0=0, z0=0):
    changes = []
    for x, y, z, old, new in blocks():
        i = z-z0, y-LOW, x-x0
        value = int(A[i])
        if value == new:
            continue
        if value != old:
            raise ValueError(('bao205', x, y, z, old, value))
        changes.append((i, new))
    for i, value in changes:
        A[i] = value
    return len(changes)

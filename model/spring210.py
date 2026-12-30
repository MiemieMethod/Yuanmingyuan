"""武陵春色 · 桃花坞东院。样026-001两翼之间的南界，分开恒春堂东北旧亭。
南墙和小矩记依图。门式、柱间收墙、台阶与落脚按既有两翼和土坎推拟。
"""

NAME = '桃花坞东院南墙与小门'


def cases():
    # 沿墙分两窗，西到 X869，东从 X870 起，合为一件。
    return [('west', NAME, 854, 1164), ('west', NAME, 885, 1164)]


def blocks():
    grey, cap, boards, beam, post = 6, 7, 16, 148, 163
    brick, lime, tile, ridge = 6538, 9216, 23274, 23358
    north, south, west = 7120, 7140, 7160

    # 东房西南柱与西翼东檐之间，原土坎顶即门心。两端不碰檐枋。
    for x in (854, 886):
        for y in range(70, 74):
            yield x, y, 1164, 0, cap if y == 70 else post
    for x in range(855, 886):
        door = 868 <= x <= 870
        jamb = x in (867, 871)
        yield x, 69, 1164, 9 if 859 <= x <= 880 else 0, cap if door else brick
        if door:
            if x == 869:
                yield x, 70, 1164, 2005, 0
        else:
            for y in (70, 71, 72):
                old = 2005 if x == 880 and y == 70 else 0
                yield x, y, 1164, old, (cap if y == 70 else post) if jamb else lime
            yield x, 73, 1164, 0, post if jamb else tile
        if not (jamb or door):
            yield x, 74, 1164, 0, ridge

    # 单口三格，不挂字匾。平梁两端落柱，前后出檐各一格。
    for x in range(867, 872):
        yield x, 74, 1164, 0, beam
        yield x, 75, 1164, 0, tile
        yield x, 76, 1164, 0, ridge
        for z in (1163, 1165):
            yield x, 75, z, 0, ridge

    # 西翼借原有 Z1155/1161/1166 三柱分两间。留北间东西过道、
    # 南间朝院口、南北步廊，短槛上留亮，不隔断纵廊。
    for x in (850, 854):
        for z in (1159, 1160):
            yield x, 70, z, 0, boards
            yield x, 73, z, 0, boards
        for z in (1162, 1163, 1164, 1165):
            if x == 854:
                if z == 1164:
                    continue
                if z < 1164:
                    yield x, 73, z, 0, boards
                    continue
            for y in (70, 71, 72, 73):
                if x == 850 and z in (1163, 1164) and y in (71, 72):
                    continue
                yield x, y, z, 0, boards if y == 73 else lime
    for z in (1162, 1163):
        yield 855, 69, z, 0, west

    # 立在旧土坎，内外各半步。既有外廊 X870 有柱，落脚向西收一格。
    for x in (868, 869, 870):
        yield x, 69, 1163, 0, south
        yield x, 69, 1165, 9, north
    for x in (867, 868, 869):
        yield x, 69, 1169, 0, south
        yield x, 69, 1175, 0, north
    for x in (868, 869):
        for z in (1166, 1167, 1168):
            yield x, 68, z, 9, grey


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        key = z - z0, y - LOW, x - x0
        obs = int(A[key])
        if obs == new:
            continue
        if obs != old and not (old == 2005 and obs == 0):
            raise ValueError(('spring210', x, y, z, old, obs))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)

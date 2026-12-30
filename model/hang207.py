"""舍卫城前，双桥北堍东列折东处。仅作用于 studyQ 末段已有院界以内。"""


def cases():
    return [('west', '北街东列临河转角短房', 1878, 1170)]


def blocks():
    # 样1704的折角为双线横分格。借原院南界及东侧旧石边，不向门楼外伸。
    # 均为兼容模型的取整，三开间一层、通门与槛窗是形制推拟。
    wood, stone, brick, plaster = 16, 7, 6538, 9216
    post, tie, beam = 163, 148, 150
    tile, cap, step = 23274, 23358, 11126
    for z in range(1163, 1179):
        frame = z in (1163, 1168, 1173, 1178)
        end = z in (1163, 1178)
        for x in range(1874, 1883):
            side = x in (1874, 1882)
            if not (x == 1882 and z >= 1174):
                yield x, 69, z, 0, brick if side or end else wood
            if side and frame:
                yield x, 70, z, 0, stone
                for y in (71, 72, 73):
                    yield x, y, z, 0, post
            elif end or (x == 1882 and z >= 1174):
                # 南端东山与原横排错接，贴山不留暗窗。
                for y in range(70, 74):
                    yield x, y, z, 0, brick if y == 70 else plaster
            elif side and not 1169 <= z <= 1172:
                yield x, 70, z, 0, wood if x == 1874 else brick
                yield x, 73, z, 0, wood
                if z in (1165, 1176):
                    for y in (71, 72):
                        yield x, y, z, 0, post
            if frame or side:
                yield x, 74, z, 0, tie if frame else beam
            run = 4-abs(x-1878)
            h = 75+run//2
            if end:
                for y in range(75, h):
                    yield x, y, z, 0, plaster
            elif run in (2, 4):
                yield x, h-1, z, 0, tie if frame else beam
            yield x, h, z, 0, tile
            if run % 2 or run == 4:
                yield x, h+1, z, 0, cap
        yield 1873, 75, z, 0, tile
        if z < 1173:  # 再往南即为临河长排既有出檐
            yield 1883, 75, z, 0, tile
    # Z1179 留出旧墙瓦口下的窄缝，连廊脚与散水均不写入。
    for x in (1873, 1883):
        for z in range(1169, 1173):
            yield x, 69, z, 0, step


def apply(A, LOW, x0=0, z0=0):
    changes = []
    for x, y, z, old, new in blocks():
        i = z-z0, y-LOW, x-x0
        value = int(A[i])
        if value == new:
            continue
        if value != old:
            raise ValueError(('hang207', x, y, z, old, value))
        changes.append((i, new))
    for i, value in changes:
        A[i] = value
    return len(changes)

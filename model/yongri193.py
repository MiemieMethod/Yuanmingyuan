"""永日堂西配殿南山下。只在试装末段使用，网格顺序为 Z、Y、X。"""


def blocks():
    # 样021-18、021-2均有东纵界、横隔和两个短记。以山端至看楼北头
    # 为本段尺度。两口、槛宽、白墙颜色和收瓦高度均属推拟，不动原朱墙。
    air, grass, brick, white = 0, 9, 6538, 9216
    stone, jamb, lintel = 7, 163, 150
    tile, cap = 23274, 23358
    for z in range(1284, 1305):
        opening = z in (1289, 1290, 1300, 1301)
        post = z in (1288, 1291, 1299, 1302)
        if opening:
            # 两处石槛上面与原地面齐。无扇，无高门楼。
            yield 1984, 68, z, grass, stone
        else:
            # 北端直接坐于山面外沿原散水，保留整段既有柱网。
            if z != 1284:
                yield 1984, 69, z, air, stone if post else brick
            for y in (70, 71):
                yield 1984, y, z, air, jamb if post else white
        yield 1984, 72, z, air, lintel if opening or post else white
        yield 1984, 73, z, air, tile
        yield 1984, 74, z, air, cap

    # 中隔、南收。砌至旧墙东面，不切西侧通道。原瓦挑头收实于丁字交口。
    for z in (1293, 1304):
        for x in range(1979, 1984):
            yield x, 69, z, air, brick
            for y in (70, 71, 72):
                yield x, y, z, air, white
            yield x, 73, z, cap if x == 1979 else air, tile
            yield x, 74, z, air, cap


def apply(A, low, ox=0, oz=0):
    """核完全部原格再落笔。局部切片与全图用同一坐标。"""
    edits = {}
    for x, y, z, old, new in blocks():
        pos = z - oz, y - low, x - ox
        if not all(0 <= k < n for k, n in zip(pos, A.shape)):
            raise IndexError((x, y, z))
        state = int(A[pos])
        if state == new:
            continue
        if state != old or pos in edits:
            raise ValueError(('永日堂南山夹墙原格有差', x, y, z, state, old))
        edits[pos] = new
    for pos, state in edits.items():
        A[pos] = state
    return len(edits)

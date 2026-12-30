"""碧桐书院西北折院。只补两张地盘均能对出的短横排和横界旁的两小座。"""

CASES = (
    ("lake", "书院西北院北厅东南短屋", 1532, 1491),
    ("lake", "书院西北院隔墙与两侧短屋", 1527, 1501),
)


def plan():
    changes = {}
    stone, foot = "stone_bricks", "smooth_stone"
    white, column = "white_terracotta", "stripped_warped_stem[axis=y]"
    tiles = "deepslate_tiles"
    cap = "deepslate_tile_slab[type=bottom,waterlogged=false]"

    def put(x, y, z, name):
        key = x, y, z
        if key in changes:
            raise ValueError(("R217 重复", key))
        changes[key] = slot, name

    def house(x0, z0, end, posts, dx, dz, toward, entrance=1):
        # u 沿面阔，v 自外檐向后。均低于北厅，面阔分段和低脊檐式推拟。
        def place(u, y, v, state):
            put(x0+u*abs(dz)+v*dx, y, z0+u*abs(dx)+v*dz, state)
        rail = "dark_oak_log[axis=z]" if dx else "dark_oak_log[axis=x]"
        tie = "dark_oak_log[axis=x]" if dx else "dark_oak_log[axis=z]"
        pane = ("white_stained_glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]" if dx
                else "white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]")
        for u in range(end + 1):
            for v in range(5):
                side, face = u in (0, end), v in (0, 4)
                place(u, 69, v, foot if side or face else "spruce_planks")
                if face and u in posts:
                    for y in range(70, 74):
                        place(u, y, v, foot if y == 70 else column)
                elif side or v == 4:
                    for y in range(70, 74):
                        place(u, y, v, stone if y == 70 else white)
                elif v == 0:
                    if posts[entrance] < u < posts[entrance+1]:
                        place(u, 69, -1, "stone_brick_stairs[facing="+toward+",half=bottom,shape=straight,waterlogged=false]")
                        place(u, 73, 0, rail)
                    else:
                        place(u, 70, 0, stone)
                        place(u, 71, 0, rail)
                        place(u, 72, 0, pane)
                        place(u, 73, 0, rail)
                if u in posts or face:
                    place(u, 74, v, tie if u in posts else rail)
                place(u, 75, v, tiles)
                if 1 <= v <= 3:
                    place(u, 76, v, tiles if v == 2 else cap)
                if v == 2:
                    place(u, 77, v, cap)
            for v in (-1, 5):
                place(u, 75, v, cap)
        for u in (-1, end+1):
            for v in range(5):
                place(u, 75, v, cap)

    slot = 0
    # 旧北厅正门 X1524、东界 X1540、旧路 Z1495 均保持畅通。
    house(1526, 1493, 12, (0, 4, 8, 12), 0, -1, "north")
    slot = 1
    # 低座相向。偏西让原院树、点石，东面收至旧门柱旁。南边收一格，留出两屋背后的转身处。
    house(1520, 1501, 6, (0, 3, 6), -1, 0, "west")
    house(1533, 1501, 6, (0, 3, 6), 1, 0, "east", 0)
    # 两屋北山之间续横界，不抬高原甬路，不添额门。
    for x in (*range(1512, 1516), *range(1521, 1529), 1532, 1538):
        if x != 1512:  # 借原纵屋侧台边
            put(x, 69, 1501, stone)
        for y in (70, 71, 72):
            put(x, y, 1501, white)
        put(x, 73, 1501, cap)
    return changes


def apply(A, low, ox=0, oz=0, sid=None, phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    air = sid("air")
    for (x, y, z), (slot, name) in plan().items():
        if phase is not None and slot != phase:
            continue
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R217 越界", x, y, z))
        old, new = int(A[q]), sid(name)
        if old == new:
            continue
        if old != air:
            raise ValueError(("R217 原位有物", x, y, z, old))
        todo.append((q, new))
    for q, state in todo:
        A[q] = state
    return len(todo)

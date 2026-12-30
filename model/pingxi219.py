"""平安院两排值房间的西墙小口。只占原墙和院内门扇，不向山上铺路。"""

CASES = (("lake", "平安院西墙小门", 1247, 1590),)


def plan():
    wall, base = "white_terracotta", "stone_bricks"
    pivot = "stripped_spruce_log[axis=y]"
    lintel = "dark_oak_log[axis=z]"
    sill = "polished_andesite_slab[type=bottom,waterlogged=false]"
    changes = {}

    # 原墙瓦顶连贯，门框收在檐下。北侧台边与南侧廊台均不动。
    for z in (1589, 1590, 1591, 1592):
        changes[1247, 72, z] = wall, lintel
        if z in (1590, 1591):
            changes[1247, 69, z] = base, sill
            for y in (70, 71):
                changes[1247, y, z] = wall, "air"
        else:
            for y in (70, 71):
                changes[1247, y, z] = wall, pivot
            # 借院南屏门的收扇方式，朝院内折。用材、门心、开合方向均属推配。
            for y in (69, 70, 71):
                changes[1248, y, z] = "air", ("spruce_planks" if y == 70
                                                else "dark_oak_log[axis=x]")
    return changes


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R219 越界", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R219 原格已改", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

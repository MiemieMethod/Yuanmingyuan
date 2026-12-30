"""R202 天然图画。准底两梢间北折用敞口木框示意，过水廊两屋各接两梁。"""


def apply(A, low, ox=0, oz=0, sid=None, *, group=None):
    """0 竹深荷静，1 苏堤春晓桥廊。可在带平移的局部块中合验。"""
    if sid is None:
        from blockstates import sid
    if group not in (None, 0, 1):
        raise ValueError(group)
    todo = {}

    def add(x, y, z, state):
        key = (z - oz, y - low, x - ox)
        if not all(0 <= k < dim for k, dim in zip(key, A.shape)):
            raise ValueError(("R202 超出窗口", x, y, z))
        v = int(A[key])
        if v == sid(state):
            return
        if v != sid("air") or key in todo:
            raise ValueError(("R202 旧位有物", x, y, z, v))
        todo[key] = sid(state)

    if group != 1:
        # 书00004844 转北，两端均在东侧折北。短段留中口，不封次间。
        for start, post in ((1624, 1625), (1652, 1652)):
            corner = post + 3
            for x in (post, corner):
                for y in range(71, 75):
                    add(x, y, 1720, "stripped_spruce_log[axis=y]")
            for x in range(start, corner + 2):
                add(x, 75, 1720, "dark_oak_log[axis=x]")
            for z in (1718, 1719):
                add(corner, 75, z, "dark_oak_log[axis=z]")
                add(corner, 71, z, "spruce_planks")
                add(corner, 72, z, "spruce_slab[type=bottom,waterlogged=false]")
    if group != 0:
        # 窄廊两枋止在外柱的斜邻。向屋内续过一格，枋侧与柱身共面。
        for x in (1742, 1786):
            for z in (1762, 1766):
                add(x, 74, z, "dark_oak_log[axis=z]")
    for key, state in todo.items():
        A[key] = state
    return len(todo)

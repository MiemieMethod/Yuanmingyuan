"""R222 / 第12景静知春事佳、第18景自远轩。地物索引承担名称，额座不刻拟字。"""
CASES = (("lake", "静知春事佳", 1699, 1739),
         ("enclosure", "自远轩", 145, 2303))


def plan():
    entries = {}
    def put(x, y, z, new, old="air"):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z, old, new))
        entries[x, y, z] = old, new

    blue = "dark_prismarine"
    rim = "stripped_mangrove_log[axis=y]"
    post = "stripped_warped_stem[axis=y]"
    seat = "polished_andesite"
    xbeam, zbeam = "dark_oak_log[axis=x]", "dark_oak_log[axis=z]"

    # Y012墨底，后殿东南的西向一排。自北第二口上留可卸额座。
    # 第二、三间之间只做两侧短隔，留出南北向原过廊。
    for z in range(1738, 1742):
        put(1699, 73, z, rim if z in (1738, 1741) else blue)
    for x in (1701, 1702, 1705):
        put(x, 70, 1741, "spruce_planks" if x == 1701 else seat)
        for y in (71, 72):
            put(x, y, 1741, "white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]" if x == 1701 else post)
        put(x, 73, 1741, xbeam)
    # 西檐内出短枋接隔扇。仍可从门扇内向南北回转。
    for z in range(1738, 1741):
        put(1701, 73, z, zbeam)

    # 904图2-31。北三间周廊依现屋外柱轴向两山绕行。
    # 仅退入屋檐下的四个墙头，保留外围墙帽、墙座和现有月洞门。
    for x, z, lintel in ((133, 2312, xbeam), (157, 2312, xbeam),
                         (134, 2303, zbeam), (156, 2303, zbeam)):
        for y in (70, 71, 72):
            put(x, y, z, "air", "white_terracotta")
        put(x, 73, z, lintel, "white_terracotta")

    def pier(x, z):
        put(x, 70, z, seat)
        for y in range(71, 75):
            put(x, y, z, post)

    # 沿用明间北阶、前廊及原椽。后廊跨中收额座，不改既有匾签。
    for x in range(135, 156):
        if x not in range(142, 149):
            put(x, 69, 2302, "smooth_stone")
        if x in (135, 141, 149, 155):
            pier(x, 2302)
        put(x, 75, 2302, xbeam)
    for x in range(143, 148):
        put(x, 75, 2303, xbeam)
        put(x, 74, 2303, rim if x in (143, 147) else blue)
    for x in (132, 158):
        for z in range(2303, 2316):
            if z == 2312:
                continue
            put(x, 69, z, "smooth_stone")
            if z in (2304, 2309, 2314):
                pier(x, z)
            put(x, 75, z, zbeam)
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R222 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R222 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

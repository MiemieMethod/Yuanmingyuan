"""山高水长北折院。样018-7西小间南隔接土脚，保留四格院口。"""


def apply(A, low, ox=0, oz=0, sid=None):
    """R203。仅补原有两门以西的坡脚和隔墙根，不补贴签、过水和第二道门。"""
    if sid is None:
        from blockstates import sid
    todo = {}

    def add(x, y, z, name):
        key = (z - oz, y - low, x - ox)
        if not all(0 <= a < size for a, size in zip(key, A.shape)):
            raise ValueError(("R203 超出窗口", x, y, z))
        if key in todo:
            raise ValueError(("R203 重复格", x, y, z))
        v = int(A[key])
        state = sid(name)
        if v == state:
            return
        if v != sid("air"):
            raise ValueError(("R203 旧位有物", x, y, z, v))
        todo[key] = state

    # 歇在横隔以北的檐下。原有小间南山与横隔都从 Y69 起，间距一格。
    for x in range(588, 595):
        add(x, 69, 1716, "stone_bricks" if x != 594 else "polished_andesite")
    # 细线在山色前转南，不能证明还有一道高墙。只收西半幅墙脚。
    add(593, 69, 1718, "stone_bricks")
    add(593, 70, 1718, "stone_bricks")
    add(593, 71, 1718, "stone_brick_slab[type=bottom,waterlogged=false]")
    add(593, 69, 1719, "stone_bricks")

    # 北肩止于小间北山，西肩接原岗，南趾在旧院口西缘收头。草面、级数均推拟。
    grass = "grass_block[snowy=false]"
    for z, x0, x1 in (
        (1703, 583, 586), (1704, 583, 589), (1705, 583, 592),
        (1706, 583, 594), (1707, 583, 586), (1708, 583, 586),
        (1709, 583, 586), (1710, 583, 586), (1711, 583, 586),
        (1712, 583, 586), (1713, 583, 586), (1714, 583, 586),
        (1715, 583, 586), (1716, 584, 586), (1717, 584, 586),
        (1717, 594, 594), (1718, 584, 592), (1718, 594, 594),
        (1719, 584, 586), (1719, 589, 592), (1719, 594, 594), (1720, 585, 586),
        (1720, 589, 594), (1721, 591, 594), (1722, 591, 592)
    ):
        for x in range(x0, x1 + 1):
            raised = (1708 <= z <= 1712 and x == 584 or
                      1709 <= z <= 1711 and x == 585 or
                      z == 1718 and 585 <= x <= 587 or
                      z == 1719 and 585 <= x <= 586 or
                      z == 1720 and x == 586)
            if raised:
                add(x, 69, z, "dirt")
                add(x, 70, z, grass)
            else:
                add(x, 69, z, "moss_block" if (x, z) in {
                    (586, 1708), (586, 1714), (587, 1706), (590, 1718),
                    (589, 1719), (584, 1716), (593, 1720)} else grass)
    for key, state in todo.items():
        A[key] = state
    return len(todo)

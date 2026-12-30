"""天然图画西楼。恢复被栏和围檐覆写的柱脚及额枋，补东面所见小木。
只用在 studyP 的连接修正以后。中通，两层地面与洞窗开合均不动。
"""


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 1558 and ox+A.shape[2] > 1579 and oz <= 1716
            and oz+A.shape[0] > 1796 and low <= 76 and low+A.shape[1] > 86):
        raise ValueError("朗吟阁、北楼及中间短廊须同窗")
    pending = {}

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def put(x, y, z, old, new):
        key = x, y, z
        value = at(x, y, z)
        target = sid(new)
        if value == target:
            return
        if key in pending or value != sid(old):
            raise ValueError(("R197 原材变化", key, value, old))
        pending[key] = target

    tile = "deepslate_tiles"
    cap = "dark_prismarine_slab[type=top,waterlogged=false]"
    green = "stripped_warped_stem[axis=z]"
    beam = "dark_oak_log[axis=z]"
    cross = "stripped_warped_stem[axis=x]"
    skirt = "stripped_spruce_wood[axis=y]"
    post = "stripped_warped_stem[axis=y]"
    joint = "warped_fence[east=true,north=true,south=false,waterlogged=false,west=true]"

    # 短廊在先，阁北栏在后。两层同轴，补回被栏占的四格，不把贴边柱排入净口。
    for x in (1558, 1560, 1568, 1570):
        if at(x, 80, 1776) != sid(post):
            raise ValueError(("短廊柱缺失", x))
        put(x, 79, 1776, joint, post)
        for z in (1774, 1775):
            put(x, 85, z, tile, beam)

    # 东向下檐。围檐原有两层厚度，取下皮承枋，外口显青，横材端头对准柱心。
    # 材色、托长均为推拟。上皮原瓦一格不减。
    for z in range(1716, 1765):
        put(1578, 85, z, tile, beam)
    for x, a, b, axes in ((1579, 1716, 1764, (1716, 1719, 1727, 1735, 1745, 1753, 1761, 1764)),
                          (1575, 1776, 1796, (1776, 1779, 1786, 1793, 1796))):
        for z in range(a, b+1):
            if at(x, 86, z) != sid(tile):
                raise ValueError(("东檐位置变化", x, z))
            put(x, 85, z, tile, cross if z in axes else "dark_prismarine")

    # 图52明间保留中段净空。尽端短跨收头，阁东临廊两侧接柱上短托。
    for y in (76, 84):
        for z in (1717, 1737, 1743, 1763):
            put(1578, y, z, "air", cap)
        for z in (1781, 1784, 1788, 1791):
            put(1574, y, z, "air", cap)

    # 绢本第五景，东立面上层裙板与格心间有绿横槛。保留下层砖槛及明间门。
    for z in range(1720, 1761):
        if z not in (1727, 1753) and not 1735 <= z <= 1745:
            put(1574, 80, z, skirt, green)
    for z in range(1780, 1783):
        put(1571, 80, z, skirt, green)

    for (x, y, z), v in pending.items():
        A[z-oz, y-low, x-ox] = v
    return len(pending)

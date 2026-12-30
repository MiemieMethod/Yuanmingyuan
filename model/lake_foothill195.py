"""R195 碧桐书院西路。保留西山口原栅、所有门和台基标高。
延续已有白墙下的杂石带，在南墙与山脚之间保留可走的草地。
树形取第六景画意，具体根位、树种与石色不是晚期点测。
"""


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 1539 and ox + A.shape[2] > 1573 and oz <= 1578
            and oz + A.shape[0] > 1618 and low <= 67 and low + A.shape[1] > 81):
        raise ValueError("R195 西院校验窗不足")

    def read(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    changes = {}

    def put(x, y, z, state, was="air"):
        point = x, y, z
        val = sid(state)
        old = read(*point)
        if old == val:
            return
        if old != sid(was) or point in changes:
            raise ValueError(("R195 占位已变", point, old, was))
        changes[point] = val

    # 西侧只换露出室外的一列，南侧止于前排山墙原有台角石之前。
    tone = {"a": "andesite", "d": "dripstone_block", "t": "tuff"}
    def toe(x, z, key, was):
        if read(x, 70, z) != sid("white_terracotta") or read(x, 68, z) != sid("grass_block"):
            raise ValueError(("R195 旧墙或承土变化", x, z))
        put(x, 69, z, tone[key], was)

    for z, key in enumerate("daaddttadatddaattta", 1579):
        toe(1540, z, key, "smooth_stone")
    for x, key in enumerate("dtta", 1568):
        toe(x, 1604, key, "stone_bricks")
    if read(1572, 69, 1604) != sid("smooth_stone"):
        raise ValueError("R195 前房西山座已变")

    # 三段低缘顺原有草坡收头，半级在外。不横断墙前空地，不改地形或引水。
    rock = dict(tone, m="mossy_cobblestone",
                s="andesite_slab[type=bottom,waterlogged=false]",
                c="cobblestone_slab[type=bottom,waterlogged=false]")
    for z, x0, band in ((1612,1541,"tat"), (1612,1555,"tm"), (1612,1565,"aa"),
                        (1611,1541,"samts..c"), (1611,1554,"satc"),
                        (1611,1561,"sc.mtcs"), (1610,1542,"cs"),
                        (1610,1555,"s"), (1610,1564,"sc")):
        for x, key in enumerate(band, x0):
            if key == ".":
                continue
            if z != 1612:
                put(x, 68, z, "stone", "grass_block")
            put(x, 69, z, rock[key], "grass_block" if z == 1612 else "air")

    # 门西南墙前的分枝树。根在旧坡第一级，两枝错高，冠幅不盖墙头。
    root = (1558, 1613)
    put(root[0], 69, root[1], "dirt", "grass_block")
    logs = {}
    for x, z, bottom, top in ((1558,1613,70,76), (1556,1613,74,77),
                               (1560,1613,75,77), (1558,1614,77,78)):
        for y in range(bottom, top + 1):
            logs[x,y,z] = "y"
    for x, y, z in ((1557,73,1613), (1556,73,1613), (1559,74,1613),
                    (1560,74,1613), (1555,76,1613), (1561,76,1613)):
        logs[x,y,z] = "x"
    for x, y, z in ((1558,76,1614), (1556,75,1612), (1556,75,1611),
                    (1560,76,1614), (1560,76,1615)):
        logs[x,y,z] = "z"
    for (x,y,z),axis in logs.items():
        put(x, y, z, "oak_log[axis="+axis+"]")
    crown = set()
    for x, y, z, span in ((1555,77,1613,2), (1556,76,1611,1), (1557,78,1613,2),
                           (1558,79,1614,1), (1560,77,1615,2), (1561,77,1613,2),
                           (1559,78,1614,1)):
        for i in range(-span, span+1):
            for k in range(-span, span+1):
                for j in (-1,0,1):
                    if i*i + k*k + 3*j*j <= span*span + 1:
                        crown.add((x+i,y+j,z+k))
    for x,y,z in sorted(crown.difference(logs)):
        put(x, y, z, "oak_leaves[distance=7,persistent=true,waterlogged=false]")

    # 占用检查全过后再落格。
    for (x, y, z), val in changes.items():
        A[z - oz, y - low, x - ox] = val
    return len(changes)

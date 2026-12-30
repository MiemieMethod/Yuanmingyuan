"""碧桐书院西山口，地势与原路线处理完成、调整观测点之前调用。"""
from voxel import B
from blockstates import sid, string


def _tong_paling179(b):
    """第六景西山口。竖条出头，树旁细横线跨隙。材料和续存取意，不立门楼。"""
    z = 1558
    # 两边在原栅位上收细，取消栅上连续厚盖。最东一格贴屋檐，保留瓦边。
    for x in range(1504, 1539):
        if 1531 <= x <= 1533:
            b.set(x, 72, z, "oak_slab")
            continue
        b.set(x, 73, z, "air")
        if x in (1504, 1524, 1530, 1534):
            continue
        # 次桩仅取深色细挺，篱材难分竹木。栏顶露出梢头。
        if x in (1508, 1512, 1518):
            b.fill(x, 69, z, x, 72, z, "oak_fence")
        else:
            b.set(x, 70, z, "oak_fence")

    # 西端靠坡有浅石。绕口仍在 X1503，沿旧坡两道等高折面各借半级。
    # 石脚和缓步位置为游览推拟，不凿通山体，不延出石墙。
    for x, y, row, material in (
        (1499, 70, 1556, "andesite_slab"), (1501, 69, 1556, "cobblestone_slab"),
        (1499, 70, 1560, "cobblestone_slab"), (1501, 69, 1560, "andesite_slab"),
        (1500, 70, 1558, "andesite_slab"), (1501, 69, 1558, "tuff"),
        (1501, 69, 1559, "cobblestone_slab"),
        (1504, 69, 1557, "mossy_cobblestone"), (1505, 69, 1557, "andesite_slab"),
        (1504, 69, 1559, "andesite_slab"),
    ):
        b.set(x, y-1, row, "stone")
        b.set(x, y, row, material)

    # 绢本栅前浅带斜转，草中间露素土，树东原路和三格净隙不改。
    for x, row in ((1521, 1563), (1522, 1562), (1523, 1562), (1524, 1562),
                   (1525, 1562), (1526, 1562), (1527, 1561)):
        b.set(x, 68, row, "gravel" if x in (1523, 1526) else "coarse_dirt")

    # 左坡深色树丛掩住西段。只取一丛低枝，树种和根位不详。
    b.set(1509, 69, 1564, "dirt")
    b.fill(1509, 70, 1564, 1509, 73, 1564, "oak_log")
    b.fill(1510, 72, 1564, 1511, 72, 1564, "oak_log[axis=x]")
    b.set(1508, 73, 1564, "oak_log[axis=x]")
    leaves = set()
    for x, y, row in ((1508, 73, 1564), (1509, 74, 1564),
                      (1509, 73, 1563), (1511, 73, 1564), (1511, 72, 1565)):
        for u, h, v in ((0,0,0), (-1,0,0), (1,0,0), (0,0,-1), (0,0,1), (0,1,0), (0,-1,0)):
            leaves.add((x+u, y+h, row+v))
    for x, y, row in sorted(leaves):
        if not b.get(x, y, row):
            b.set(x, y, row, "oak_leaves[persistent=true]")


def _ridge186():
    """西栅外的旧低脊。只处理原有坡面，不改篱、路、岛边和山嘴。"""
    # 每条是接原坡的一段露土或石唇，标高为冻结格草皮顶上第一格。
    # 沿途保留原有苔、粗土、蕨和竹根。上下两道转折错开，避开谷中 X1506。
    shapes = (
        (1505, 69, 1535, 'a'),
        (1505, 69, 1538, 'gaa.gc'),
        (1505, 69, 1546, 'ag..cg'),
        (1505, 69, 1553, 'c'),
        (1503, 70, 1536, 'ca.a'),
        (1503, 70, 1542, 'agc'),
        (1503, 70, 1546, 'ca...a'),
        (1500, 71, 1542, 'aagc'),
        (1500, 71, 1547, 'c.a'),
        (1499, 71, 1552, 'c'),
        (1501, 70, 1553, 'c'),
        (1500, 70, 1554, 'a'),
        (1502, 69, 1555, 'a'),
        # 西端在旧草径以南重新露出，平缓地向树根收尖。
        (1499, 70, 1561, 'a'),
        (1500, 70, 1562, 'c'),
        (1501, 70, 1563, 'a'),
        (1502, 69, 1561, 'c'),
        (1504, 69, 1561, 'a'),
        (1503, 70, 1563, 'a.a'),
        (1504, 70, 1563, 'c'),
        (1505, 70, 1563, 'g.c'),
        (1506, 70, 1564, 'a'),
        (1507, 69, 1566, 'a'),
        (1508, 69, 1566, 'c'),
        (1509, 69, 1566, 'a'),
        (1510, 69, 1565, 'a'),
        (1504, 69, 1567, 'c'),
        (1502, 69, 1568, 'a'),
        (1503, 69, 1568, 'c'),
        (1499, 69, 1569, 'a'),
    )
    # 两道原本齐直的坡坎，内削半格形成短凹，另留破土可见的整石。
    for x, y, z, mat in (
        (1504, 69, 1545, 'andesite_slab'),
        (1504, 69, 1552, 'cobblestone_slab'),
        (1504, 69, 1539, 'andesite'),
        (1504, 69, 1543, 'mossy_cobblestone'),
        (1504, 69, 1553, 'tuff'),
        (1502, 70, 1542, 'tuff'),
        (1502, 70, 1544, 'mossy_cobblestone'),
        (1502, 70, 1547, 'andesite'),
        (1502, 70, 1552, 'tuff'),
        (1507, 69, 1562, 'mossy_cobblestone'),
        (1508, 69, 1562, 'tuff'),
        (1510, 69, 1564, 'andesite_slab'),
    ):
        yield (x, y, z), 'grass_block', mat
    for x, y, z, strip in shapes:
        for j, ch in enumerate(strip, z):
            if ch == '.':
                continue
            cap = {'c': 'cobblestone_slab', 'a': 'andesite_slab', 'g': 'grass_block'}[ch]
            support = 'dirt' if ch == 'g' else 'tuff' if ch == 'a' else 'andesite'
            yield (x, y-1, j), 'grass_block', support
            yield (x, y, j), 'air', cap


def apply(A, low, ox=0, oz=0):
    """只替换已核状态，局部试验可传格网原点。"""
    b = B()
    _tong_paling179(b)
    updates = []
    for (x, y, z), state in b.blocks.items():
        if z == 1558 and x >= 1504:
            if y == 73:
                prior = "birch_slab"
            elif 1531 <= x <= 1533:
                prior = "stripped_oak_log[axis=x]"
            elif x in (1508, 1512, 1518):
                prior = "stripped_oak_log"
            else:
                prior = "birch_fence[east=true,west=true]"
            if state == "oak_fence":
                state += "[east=true,west=true]"
        elif state == "stone" and (x, z) in ((1500, 1558), (1501, 1560)):
            prior = "coarse_dirt"
        elif state in ("dirt", "stone", "coarse_dirt", "gravel"):
            prior = "grass_block"
        else:
            prior = "air"
        index = (z - oz, y - low, x - ox)
        old = int(A[index])
        if old != sid(prior):
            raise ValueError(("碧桐书院西山口原状有变", x, y, z, string(old), prior))
        updates.append((index, sid(state)))
    if ox > 1499 or oz > 1535 or ox+A.shape[2] <= 1510 or oz+A.shape[0] <= 1569:
        raise ValueError("书院西脊须取足南北坡脚")
    for (x, y, z), prior, state in _ridge186():
        index = (z - oz, y - low, x - ox)
        old = int(A[index])
        if old != sid(prior):
            raise ValueError(("碧桐书院西脊坡脚原状有变", x, y, z, string(old), prior))
        updates.append((index, sid(state)))
    for index, block in updates:
        A[index] = block
    return len(updates)

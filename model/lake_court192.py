"""奉三无私东廊下阶及天地一家春西配殿后小院界墙。仅用于合成末段。
按样010-3、样011-3及卷569图80定位。折头、墙高和半阶为比例处理。
"""


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 1334 and ox + A.shape[2] > 1386 and oz <= 2101
            and oz + A.shape[0] > 2137 and low <= 68 and low + A.shape[1] > 73):
        raise ValueError("东廊及西配殿后院校验窗不足")

    def read(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    changes = []
    def put(x, y, z, material):
        current = read(x, y, z)
        new = sid(material)
        if current == new:
            return
        if current != sid("air"):
            raise ValueError(("院墙或阶口有占用", x, y, z, current))
        changes.append((x, y, z, new))

    # 东廊柱南侧两列既有铺面。北口不另开，原柱、东西向甬路与阶下旧线全留。
    for z in (2101, 2102):
        if read(1334,69,z) != sid("stone_bricks") or read(1335,68,z) != sid("polished_andesite"):
            raise ValueError(("廊台高差有变", z))
        put(1335,69,z,"smooth_stone_slab[type=bottom,waterlogged=false]")

    # 两端各东收一格，贴夹廊西南柱与北向倒座的台缘。廊南口原石步留在院内。
    # 贴屋一格已有台石，保留作墙脚。北端只接柱身，不堵夹廊与西巷。
    if read(1386,70,2118) != sid("smooth_stone") or read(1385,69,2136) != sid("smooth_stone"):
        raise ValueError("后院柱础或台边有变")
    run = [(1385,2118)] + [(1384,z) for z in range(2118,2137)] + [(1385,2136)]
    for x,z in run:
        if not read(x,68,z):
            raise ValueError(("后院墙脚悬空", x,z))
        if (x,z) != (1385,2136):
            put(x,69,z,"stone_bricks")
        put(x,70,z,"white_terracotta")
        put(x,71,z,"deepslate_tiles")
    for x,y,z,val in changes:
        A[z - oz, y - low, x - ox] = val
    return len(changes)

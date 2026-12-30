"""北田。两方屋沿用原位和原架。样1203冈脚与横渡相对位置，坡高及踏材推拟。"""


def plan():
    cells = {}

    def put(x, y, z, old, new):
        if (x, y, z) in cells:
            raise ValueError(('北田落点冲突', x, y, z))
        cells[x, y, z] = old, new

    # 长田南缘的旧渡。桥外两道干坎相错三格，低踏在水线内侧，不延桥板。
    for z in (347, 348, 349):
        put(1289, 67, z, 'grass_block', 'andesite')
        put(1289, 68, z, 'air', 'andesite_slab')
    for x, z, cover in ((1291, 350, 'fern'), (1291, 351, 'air'),
                        (1292, 351, 'grass'), (1293, 351, 'fern')):
        put(x, 66, z, 'grass_block', 'tuff')
        put(x, 67, z, cover, 'stone_slab')

    # 土冈沿现有草顶续接。低掩西屋南两肩，保留南口和田路。
    def shoulder(y, runs, plants):
        for z, a, b in runs:
            for x in range(a, b + 1):
                herb = plants.get((x, z))
                put(x, y - 1, z, 'grass_block', 'dirt')
                put(x, y, z, herb or 'air', 'grass_block')
                if herb:
                    put(x, y + 1, z, 'air', herb)

    shoulder(69, [(388,1404,1406), (389,1404,1407), (390,1408,1408), (391,1408,1408),
                  (386,1421,1421), (387,1420,1421), (388,1419,1421), (389,1418,1420),
                  (390,1417,1418), (391,1417,1418), (392,1418,1418)], {(1408,390):'grass'})

    # 东屋在河北。大冈由西北斜来，在田角西南收尖，留出东南临水沙岸。
    # 两级分别接旧坡同高草面，和北侧 G1890 短冈之间仍有低口。
    shoulder(69, [(312,1626,1628), (313,1630,1630), (314,1631,1631), (315,1629,1632),
                  (316,1628,1633), (317,1628,1633), (318,1626,1633), (319,1624,1632),
                  (320,1623,1631), (321,1623,1629), (322,1623,1627), (323,1622,1624)],
             {(1628,319):'grass', (1623,320):'grass', (1626,320):'fern', (1623,321):'grass'})
    shoulder(70, [(312,1619,1620), (313,1619,1622), (314,1619,1624), (315,1619,1626),
                  (316,1619,1625), (317,1619,1623), (318,1618,1620)],
             {(1625,315):'grass', (1619,316):'grass', (1621,317):'grass'})
    return cells


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string
    changed = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(sid(material))
        if old == new:
            continue
        if old != sid(expected):
            raise ValueError(('北田坡脚底图改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

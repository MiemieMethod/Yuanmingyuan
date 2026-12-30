"""春和镇东院南岗。顺原土肩接四处陡坎，补折墙两披在变高处的瓦口。
只在合成末段调整已知体量的局部交接，不立山门、不穿原墙。
"""


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 2198 and ox+A.shape[2] > 2231 and oz <= 1954
            and oz+A.shape[0] > 1980 and low <= 68 and low+A.shape[1] > 78):
        raise ValueError("春和镇西折墙取区过小")

    def read(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    delta = {}

    def expect(x, y, z, old, new):
        key = x, y, z
        current = read(x, y, z)
        target = sid(new)
        if current == target:
            return
        if key in delta or current != sid(old):
            raise ValueError(("R196 春和镇原格不符", key, current, old))
        delta[key] = target

    # 保留原脊及正对山口的低地。以下仅拟合阴坡短接，不按石级营造。
    grass = "grass_block[snowy=false]"
    lip = "andesite_slab[type=bottom,waterlogged=false]"
    worn = "cobblestone_slab[type=bottom,waterlogged=false]"
    for x, z, y, old, base, finish in (
        (2199, 1966, 68, grass, "tuff", lip),
        (2199, 1967, 68, grass, "dirt", grass),
        (2200, 1967, 69, grass, "tuff", "andesite"),
        (2199, 1973, 68, "coarse_dirt", "andesite", worn),
        (2199, 1975, 68, grass, "tuff", lip),
        (2200, 1975, 68, grass, "dirt", grass),
        (2200, 1976, 68, grass, "tuff", worn),
        (2206, 1957, 68, grass, "andesite", worn),
        (2209, 1957, 68, "coarse_dirt", "tuff", lip),
        (2221, 1956, 68, "moss_block", "tuff", lip),
        (2222, 1956, 68, grass, "dirt", grass),
        (2220, 1957, 68, grass, "andesite", worn),
        (2221, 1957, 68, grass, "dirt", grass),
        (2222, 1957, 69, grass, "tuff", lip),
        (2223, 1957, 69, grass, "dirt", grass),
        (2225, 1957, 70, grass, "tuff", worn),
    ):
        expect(x, y, z, old, base)
        expect(x, y+1, z, "air", finish)

    for x, y0, row in ((2223, 68, ("dirt", "tuff", worn)),
                        (2224, 68, ("dirt", "dirt", grass)),
                        (2225, 69, ("tuff", "andesite", lip))):
        for j, block in enumerate(row):
            expect(x, y0+j, 1956, grass if j == 0 else "air", block)

    # 对每一跌，半片盖低瓦高边，沿墙的两披重新面接。屋下净空不降。
    cap = "deepslate_tile_slab[type=bottom,waterlogged=false]"
    def tile(x, y, z):
        expect(x, y, z, "air", cap)

    for x, y in ((2219, 74), (2222, 75), (2225, 76), (2227, 77)):
        for z in (1954, 1956):
            tile(x, y, z)
    # 上端外转角，西向瓦接南向瓦，高棱和山墙不改。
    expect(2230, 77, 1955, "air",
           "deepslate_tile_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]")
    tile(2230, 77, 1954)
    for z, y in ((1974, 77), (1976, 76), (1978, 75), (1979, 74)):
        tile(2228, y, z)
    # 内披前三跌已经搭在附构的泛水上。仅补最南一处。
    tile(2230, 74, 1979)

    for (x, y, z), index in delta.items():
        A[z-oz, y-low, x-ox] = index
    return len(delta)

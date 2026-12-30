"""R206 贻兰庭，北折院东屋山窗、墙根和南短屋脊下承托。"""
CASES = [('fuhai', '贻兰庭北两屋与南折墙', 3226, 937),
         ('fuhai', '贻兰庭东南短屋', 3244, 996)]
CARDS = (1572, 1314)
PANE = 'white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'
SILL = 'stripped_spruce_log[axis=x]'
POST = 'stripped_spruce_log[axis=y]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MOSS = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'
WALL = 'white_terracotta'
GRASS = 'grass_block[snowy=false]'


def layout():
    out = {}
    # 绢本 36，北院较短的东屋南山一方窗。留两侧实壁与柱，坐沿不移。
    for x in range(3233, 3236):
        out[x,71,944] = WALL, SILL
        out[x,74,944] = WALL, SILL
        for y in (72,73):
            out[x,y,944] = WALL, (POST if x == 3234 else PANE)

    # 画中白墙下碎石，立面只换近地的外露一皮，门口与西屋台均保留。
    stones = ('andesite', 'stone', 'cobblestone', 'tuff', 'stone')
    for i in range(1,12):
        out[3210+i,69,943] = 'stone_bricks', stones[i % 5]
    # 山嘴贴短屋东南角。以错开的半层石过渡到东、南两侧原草坡。
    # 列内有走口，石上不立墙，不填死屋东空隙。
    for z,first,last in ((944,3241,3241),(945,3239,3241),(946,3237,3240),
                         (947,3238,3240),(948,3237,3238)):
        for x in range(first,last+1):
            out[x,68,z] = GRASS, ('tuff' if (x+z)%3 else 'andesite')
            out[x,69,z] = 'air', (MOSS if (2*x+z)%3 == 0 else HALF)

    # 南独屋两条内柱线，上梁正中空三格。按原柱位补短柱、横枋托檩。
    # 柱径、木色与小梁叠次为推拟，不改地面、外檐和脊线。
    for z in (994,998):
        for x in range(3242,3247):
            out[x,76,z] = 'air', SILL
        for x in range(3243,3246):
            out[x,77,z] = 'air', POST if x==3244 else 'dark_oak_planks'
        out[3244,78,z] = 'air', POST
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R206 贻兰庭旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)

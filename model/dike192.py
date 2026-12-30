"""西堤北口。只在各岸脚细化后落枕，不经地形预铺。"""
from blockstates import sid, string


def apply(A, low, x0=0, z0=0):
    tie = 'stripped_spruce_log[axis=x]'
    beam = 'stripped_dark_oak_log[axis=z]'
    deck = 'spruce_planks'
    wall = 'stone_bricks'
    edits = {}

    def put(x, y, z, old, new):
        k = z-z0, y-low, x-x0
        if k in edits or int(A[k]) != sid(old):
            raise ValueError(('西堤北口底格不合', x, y, z, old, string(int(A[k]))))
        edits[k] = sid(new)

    # 两台的最上排齐平承木。桥端石压顶仍落在木下。
    for j in range(7):
        put(2249+j, 69, 1197, wall, tie)
        put(2247+j, 69, 1210, beam if j in (0,6) else deck, tie)
        put(2247+j, 69, 1209, tie, beam)
    # 两折各有一对梁头，承错开的边枋。原来四隅只有侧面接木。
    for left, z, short_z, tail, tip in ((2248,1199,1198,2248,2255),(2247,1207,1208,2254,2247)):
        put(tail, 69, short_z, 'air', tie)
        for x in range(left, left+8):
            put(x, 69, z, 'air' if x == tip else beam, tie)

    # 只改原有承台，沉脚下两层与石底同材，上收一层毛石。
    # 迎水面和北岸外露侧面错缝收头，保留内砌芯、顶层及原河床高程。
    faces = {
        'A': 'andesite', 'S': 'stone', 'T': 'tuff',
        'C': 'cobblestone', 'M': 'mossy_cobblestone',
    }
    for x, first, last, wet, courses in (
        (2249,1194,1197,1197,('TTAASSS','AMMCCAA','SSAATTS','AASSCAA')),
        (2247,1210,1212,1210,('SSSTAAT','CCTTMMA','TAASSSC','SSCTTAA')),
    ):
        for z in range(first,last+1):
            for j in range(7):
                for y in (61,62,63):
                    put(x+j, y, z, wall, 'stone' if y < 63 else 'andesite')
                if z == wet:
                    for y, row in enumerate(courses,64):
                        put(x+j, y, z, wall, faces[row[j]])
                elif z == 1196 and j in (0,6):
                    for y, material in enumerate('TSCA' if not j else 'AASM',64):
                        put(x+j, y, z, wall, faces[material])
    # 南台水下四处泥底过渡到两侧的沙砾，水格不变。
    for x, s in enumerate(('gravel','sand','sand','gravel'),2248):
        put(x, 64, 1209, 'dirt', s)
    for k, v in edits.items():
        A[k] = v
    return len(edits)

"""第50景。读书堂南坳两院的山脚、窄院边界与七屋檩下。"""
# 门洞据既有横穿线留出。围合见书00005462、样1203。形制、木料、山石为推拟。
CASES = [('fuhai', '望瀛洲南河桥西北对屋院', 2156,1437),
         ('fuhai', '望瀛洲南河桥西北对屋院', 2125,1437)]
CASES += [('fuhai','河桥北窄院',x,z) for z in (1371,1402,1433) for x in (2195,2226)]
CARDS = (1547,1547) + (513,)*6
BEAM = 'dark_oak_log[axis=z]'
POST = 'stripped_spruce_log[axis=y]'
TILE = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
GRASS = 'grass_block[snowy=false]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MOSS = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'


def layout():
    out = {}
    # 北二横屋的东西墙头，三格宽人行净口维持。旧半瓦原位升一格压住过梁。
    for x in (2192,2228):
        for z in range(1375,1380):
            out[x,72,z] = (TILE if z in (1375,1379) else 'air'), BEAM
            out[x,73,z] = 'air', TILE
    # 借两山原有柱头承过梁，两端垫足到原瓦下，净口外两边台沿也能走。
    for x in (2193,2227):
        for z in range(1405,1410):
            out[x,73,z] = 'air', BEAM
            out[x,74,z] = 'air', (BEAM if z in (1405,1409) else TILE)

    # 依底本梁、檩交点补脊瓜柱。避两山原有透格。
    for z in (1370,1384):
        for x in (2202,2207,2213,2218):
            out[x,75,z] = 'air', POST
    for x in (2196,2224):
        for z in (1394,1400,1414,1419,1423,1427,1432):
            out[x,75,z] = 'air', POST
    for x in (2207,2213):
        out[x,74,1417] = 'air', POST

    # 绢本第三十景桥旁白垣下不规则黄褐石缝。只表现向南、向东的外露面，
    # 台高、内核、南门石踏和上皮原封。方块用于模拟色差，不作石种鉴定。
    pattern = ('dripstone_block','terracotta','granite','dripstone_block',
               'tuff','dripstone_block','terracotta','dripstone_block','granite')
    edge = [(x,1448) for x in range(2129,2160) if not 2141<=x<=2145]
    edge += [(2159,z) for z in range(1447,1423,-1)]
    for i,(x,z) in enumerate(edge):
        out[x,69,z] = 'andesite', pattern[(i+i//11)%len(pattern)]

    # 两道坡脚只顺现状叠半级。原草面改碎石根，东西坡中段保持草脊。
    def ledge(x,y,rows):
        for z in rows:
            out[x,y-1,z] = GRASS, ('tuff' if (x+z)%3 else 'andesite')
            out[x,y,z] = 'air', (MOSS if (x+2*z)%3==1 else HALF)
    ledge(2146,69,(1451,))
    ledge(2161,69,(1435,1436))
    ledge(2162,69,(1434,1436))
    ledge(2163,70,(1434,1435))
    ledge(2166,71,(1434,1435,1436))
    ledge(2184,71,(1407,1408))
    ledge(2187,70,(1406,1407,1408))
    ledge(2188,69,(1405,1406,1408,1409))
    ledge(2189,69,(1407,1408))
    for x,z in ((2162,1435),(2188,1407)):
        out[x,68,z] = GRASS, 'stone'
        out[x,69,z] = 'air', 'andesite'
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R207 读书堂南旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)

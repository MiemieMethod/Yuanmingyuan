"""R213 涵虚朗鉴。只接现存檐廊、南门扇及瓶门边，折扇方向、材料属推拟。"""
CASES = [('fuhai', '惠如春', 3211, 1193),
         ('fuhai', '雷峰夕照北游廊', 3218, 1214),
         ('fuhai', '北组临湖石台与月亮门', 3213, 1004)]
TIMBER = 'stripped_spruce_log[axis=z]'
EAVE = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
LIP = 'smooth_stone_slab[type=top,waterlogged=false]'


def links(kind, directions):
    # 沿用冻结底的完整连接态，不能让门心在转折处留下半片空隙。
    values = {n: str(n[0] in directions).lower()
              for n in ('east', 'north', 'south', 'west')}
    return (kind + '[east={east},north={north},south={south},'
            'waterlogged=false,west={west}]').format(**values)


def bar(d):
    return links('oak_fence', d)


def layout():
    edits = {}
    # 东间两侧各退一扇。原扇南面把手、中间三格和西间支摘不动。
    for x, side in [(3212, 'w'), (3216, 'e')]:
        for y in (70, 71):
            edits[x,y,1196] = 'air', 'spruce_planks'
        for y in (72, 73):
            edits[x,y,1197] = bar(side), bar(side+'n')
            edits[x,y,1196] = 'air', bar('s' if x==3212 else 'se')
        edits[x,74,1196] = 'air', TIMBER
    edits[3212,74,1197] = bar('ew'), TIMBER

    # 北游廊末跨压在大屋檐下，按北邻一排接到两山廊心门间，不再起脊。
    for x in (3218,3219):
        edits[x,74,1214] = 'air', TIMBER
        edits[x,75,1214] = 'air', 'spruce_planks'
    for x in (3217,3220):
        edits[x,75,1214] = 'air', 'deepslate_tiles'

    for x in (3216,3221):
        edits[x,74,1214] = 'air', 'dark_prismarine'
        edits[x,75,1214] = 'air', EAVE

    # 花瓶门。沿旧弧边续浅色边石，口沿在墙帽之下，九窗及下槛维持原位。
    for d in (-1,1):
        for off,y in [(2,74),(3,73),(3,69)]:
            edits[3222,y,1009+off*d] = ('stone_bricks' if y==69 else 'white_terracotta'), 'smooth_sandstone'
    for z in (1008,1009,1010):
        edits[3222,75,z] = 'air', LIP
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('涵虚朗鉴廊门旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

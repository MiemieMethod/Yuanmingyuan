"""R220 观澜堂后卷佛堂和南入口。042-11-2，图73及表四。
门边方端、槛窗和板壁有图据。收口、木色及通长压枋为复原处理。
"""
NAME = '观澜堂后卷佛堂'
CASES = [('fuhai', NAME, 3236, 1640)]
POST = 'stripped_dark_oak_log[axis=y]'
SASH = 'stripped_spruce_log[axis=y]'
TIE = 'stripped_dark_oak_log[axis=z]'
SILL = 'stripped_dark_oak_log[axis=x]'
HEAD = 'mangrove_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]'


def links(kind, directions):
    # 沿用冻结底的完整连接态，不能让门心在转折处留下半片空隙。
    values = {n: str(n[0] in directions).lower()
              for n in ('east', 'north', 'south', 'west')}
    return (kind + '[east={east},north={north},south={south},'
            'waterlogged=false,west={west}]').format(**values)


def pane(d):
    return links('white_stained_glass_pane', d)


def bar(d):
    return links('dark_oak_fence', d)


def layout():
    edits = {}
    # 佛堂西界。木板壁上沿原有一排洞，东向横梁伸入的一格保留。
    for z in range(1627, 1641):
        if z != 1630:
            edits[3232,79,z] = 'air', TIE

    # 佛堂南口向南隔半跨是另一道夹口。沿中缝两端短画止于方点。
    # 两侧从地面收梃，东西向的窗心接梃。中间三格仍通，不在此加门扇。
    for sign, side in [(-1,'w'), (1,'e')]:
        x = 3236 + sign*2
        for y, old in enumerate(('dark_oak_planks', SILL, bar(''), bar(''), bar(''), 'dark_oak_planks'), 72):
            edits[x,y,1648] = old, POST
        for y in range(74,77):
            edits[x+sign,y,1648] = pane(side), pane('ew')

    # 夹口南的转角槛窗。保留槛墙，前内柱缝分两档，东次间东缝一档。
    # 实梃与连通窗心相接，原顶端薄板下的空隙补成贯通上框。
    for z in range(1649,1655):
        edits[3232,77,z] = HEAD, TIE
        for y in range(74,77):
            if z in (1649,1654):
                edits[3232,y,z] = bar('n' if z==1649 else 's'), SASH
            if z in (1650,1653):
                edits[3232,y,z] = pane('s' if z==1650 else 'n'), pane('ns')
    for x in range(3233,3240):
        edits[x,77,1655] = HEAD, SILL
        for y in range(74,77):
            if x in (3233,3236,3239):
                old = 'w' if x==3233 else '' if x==3236 else ('es' if y==74 else 'e')
                edits[x,y,1655] = bar(old), SASH
            else:
                edits[x,y,1655] = pane('e' if x in (3234,3237) else 'w'), pane('ew')
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('佛堂入口旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

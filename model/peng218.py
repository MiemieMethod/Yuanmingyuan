"""R218 正殿槛窗与内檐透隔。只修既有槛墙和隔心，不动座床、藏匣、下槛及明间门洞。"""
CASES = [('fuhai', '蓬岛瑶台正殿', x, 1268) for x in (2692, 2723)]
STILE = 'stripped_spruce_log[axis=y]'
EDGE = 'stripped_dark_oak_log[axis=y]'


OLD = 'mangrove_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]'
RAIL = 'stripped_mangrove_log[axis=x]'


def links(kind, directions):
    # 沿用冻结底的完整连接态，不能让门心在转折处留下半片空隙。
    values = {n: str(n[0] in directions).lower()
              for n in ('east', 'north', 'south', 'west')}
    return (kind + '[east={east},north={north},south={south},'
            'waterlogged=false,west={west}]').format(**values)


def pane(d):
    return links('white_stained_glass_pane', d)


def inner(d):
    return links('light_blue_stained_glass_pane', d)


def layout():
    edits = {}
    for s in (-1, 1):
        # 南面内三间留门。外四间随北面已成的中梃和槛墙。
        for offset in (13, 19):
            mid = 2708+s*offset
            for x in range(mid-2, mid+3):
                edits[x,71,1281] = 'stripped_spruce_log[axis=x]', 'stone_bricks'
            for y in (73, 74, 76, 77):
                edits[mid-1,y,1281] = pane('w'), pane('ew')
                edits[mid,y,1281] = links('spruce_fence', ''), STILE
                edits[mid+1,y,1281] = pane('e'), pane('ew')
            # 原上半薄板在竖面留下空带。前后槛窗横抹接中梃，门扇折回处接内棂。
            for x in range(mid-2, mid+3):
                edits[x,75,1281] = OLD, STILE if x == mid else RAIL
        for offset in (7, 13, 19):
            mid = 2708+s*offset
            for dx in (-2, -1, 1, 2):
                edits[mid+dx,75,1255] = OLD, RAIL
        for offset in (3, 5, 9):
            x = 2708+s*offset
            edits[x,75,1281] = OLD, RAIL
            edits[x,75,1282] = links('dark_oak_fence',''), links('dark_oak_fence','n')
        edits[2708+s*2,75,1255] = OLD, RAIL
        edits[2708+s*3,75,1255] = OLD, EDGE
        edits[2708+s*3,75,1256] = links('dark_oak_fence',''), links('dark_oak_fence','n')
        # 北门只接原折扇，内折一列仍由原栅格接回，门中保留三格。
        side = 'w' if s < 0 else 'e'
        for y in (73, 74, 76):
            edits[2708+s*3,y,1255] = links('dark_oak_fence',side+'s'), EDGE
            edits[2708+s*2,y,1255] = pane(''), pane(side)
        # 座侧实裙板与顶枋之间原有七格，收在两边框内。两亮心等宽属推拟。
        old = [inner('s'), inner('n'), links('dark_oak_fence',''),
               inner('s'), inner('n'), links('dark_oak_fence',''), inner('')]
        new = [EDGE,inner('ns'),inner('ns'),STILE,inner('ns'),inner('ns'),EDGE]
        for y in range(73,76):
            for j,pair in enumerate(zip(old,new)):
                edits[2708+s*8,y,1257+j] = pair
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('蓬岛瑶台正殿槛窗或内隔旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

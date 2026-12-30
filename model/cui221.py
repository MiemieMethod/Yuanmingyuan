"""R221 纳翠楼南小间与折廊交接。先验全部旧态，后在 lay62 的同一个窗口写入。
图76与样1203定平面。梁位、瓦搭、柱脚材质、梯口与窗梃按原楼格架收合。
"""
NAME = '纳翠楼'
CASES = [('fuhai', NAME, 3144, 1848)]
SASH = 'stripped_spruce_log[axis=y]'
TIE = 'dark_oak_log[axis=z]'
CROSS = 'dark_oak_log[axis=x]'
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
    # 南小间与折廊共用的东端。只在两片瓦垄之间续檐，南侧露隙不合。
    for z in (1858, 1859):
        edits[3145,76,z] = 'air', 'deepslate_tiles'
    for z in (1857, 1858, 1859):
        edits[3145,75,z] = 'air', TIE
    for x in (3138, 3139, 3141, 3142, 3143):
        edits[x,74,1856] = 'air', CROSS
    edits[3144,69,1861] = 'air', 'stone_bricks'

    # 原梯两股保留。西下口有两格上枋被开梯截断，东上口不下槛。
    for z in (1842, 1843):
        edits[3140,75,z] = 'air', TIE
        edits[3140,74,z] = 'air', TIE
        edits[3148,81,z] = HEAD, TIE
        edits[3140,81,z] = HEAD, TIE
        for y in (79, 80):
            edits[3140,y,z] = pane('s' if z == 1842 else 'n'), pane('ns')
    for z, side in ((1841,'n'), (1844,'s')):
        for x, base in ((3140,70), (3148,77), (3140,77)):
            edits[x,base+4,z] = HEAD, TIE
            for y in (base+2,base+3):
                edits[x,y,z] = bar(side), SASH
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('纳翠楼旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

"""观澜堂前后明间与两次间。样式雷042-11-2 图73及图说。
沿用原来的四扇开合方向。起扇位置、框梃宽度和木色为推拟。
"""
NAME = '观澜堂'
CASES = [('fuhai', NAME, 3220, z) for z in (1626, 1670)]
POST = 'stripped_dark_oak_log[axis=y]'
CAP = 'stripped_dark_oak_log[axis=z]'
LIP = 'dark_oak_slab[type=top,waterlogged=false]'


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
    for z, side, outward, inward in [(1626,-1,'n','s'), (1670,1,'s','n')]:
        for sign, old in [(-1,'w'), (1,'e')]:
            # 两侧各一扇在金柱缝，另一扇向廊折出。门心只接外柱，
            # 原折角只有南北向细棂。补转角实梃，门心另一端接梃。
            x = 3220 + 2*sign
            for y in range(75,78):
                edits[x+sign,y,z] = pane(old),pane('ew')
                edits[x,y,z] = bar(outward),CAP if y == 77 else POST
            edits[x,77,z+side] = bar(inward),CAP
            # 两次间。原先挑起的两层窗扇尚在，中间五格未分框。
            # 保留两边各两格开口，支点抵下槛和上枋。
            mid = 3220 + 8*sign
            for y in range(73,78):
                edits[mid,y,z] = ('air' if y < 77 else bar('ew')),POST if y==77 else bar('')
            # 挑出半格厚的上口，连两端既有顶板，窗扇仍在其下。
            for dx in (-1,0,1):
                edits[mid+dx,77,z+side] = ('spruce_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]',
                                            CAP if dx==0 else LIP)
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('观澜堂门窗旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

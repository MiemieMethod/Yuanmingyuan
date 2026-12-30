"""R212 蓬岛瑶台镜中阁。只收门上三段空缝及一间阁窗。
南窗三格据绢本。其他面只收断口，不套南窗分格。颜料和尺度均属推拟。
"""
CASES = [('fuhai', '镜中阁', 2708, 1330)]
RED = 'stripped_mangrove_log[axis=y]'
BLUE = 'warped_planks'
CAP = 'dark_oak_log[axis=x]'
ACCENT = 'cut_copper'


def links(kind, directions):
    # 沿用冻结底的完整连接态，不能让门心在转折处留下半片空隙。
    values = {n: str(n[0] in directions).lower()
              for n in ('east', 'north', 'south', 'west')}
    return (kind + '[east={east},north={north},south={south},'
            'waterlogged=false,west={west}]').format(**values)


def pane(d):
    return links('white_stained_glass_pane', d)


def bar(d):
    return links('spruce_fence', d)


def layout():
    edits = {}
    # 两根南北向的旧梁分三段，门洞仍宽五格、高六格。
    for i in range(-10, 11):
        if abs(i) == 4:
            continue
        edits[2708+i,77,1332] = 'air', BLUE if abs(i) in (3,5,10) else CAP

    # 画中朝南小阁通面三格，横枋连两角，不拆柱脚、槛、外挑檐及梯旁实板。
    for sign, side in [(-1,'w'), (1,'e')]:
        post, light = 2708+sign, 2708+2*sign
        inward = 'e' if sign < 0 else 'w'
        edits[post,84,1333] = pane(inward), RED
        edits[light,84,1333] = bar(side), pane('ew')
        edits[light,85,1333] = bar('s'+side), BLUE
        edits[post,85,1333] = pane(inward), BLUE
        # 北面保留原有三格连窗。两山亦仅令窗心与边框实接。
        for y in (84,85):
            cross = '' if y == 84 else 'n'
            edits[post,y,1327] = pane(inward), pane('ew')
            edits[light,y,1327] = bar(side+cross), RED if y==84 else BLUE
            x = 2708+3*sign
            for dz, edge, back in [(-1,'n','s'), (1,'s','n')]:
                # 东南内角为倚梯板，板在处不换。
                if sign == -1 or dz == -1 or y == 85:
                    edits[x,y,1330+dz] = pane(back), pane('ns')
                edits[x,y,1330+2*dz] = bar(edge+(side if y==85 else ('n' if sign==dz==1 else ''))), RED if y==84 else BLUE
    edits[2708,85,1333] = pane('ew'), ACCENT
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('镜中阁门窗旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

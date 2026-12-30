"""平湖秋月西板桥两端低栏与吊桥东台阶边。recalc 后核完整原态，再一次写入。"""
CASES = [('north', '平湖秋月西板桥', 2309, 772),
         ('north', '平湖秋月西板桥', 2347, 772),
         ('north', '桥东登临台', 2661, 725)]
POST = 'stripped_mangrove_log[axis=y]'
CAP = 'warped_slab[type=bottom,waterlogged=false]'
BOTH = 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
E = BOTH.replace('west=true', 'west=false')
W = BOTH.replace('east=true', 'east=false')


def layout():
    edits = {}
    # 各坡低侧高柱顺接上一列。两段内柱随坡向下挪两格，柱数和桥心留空不变。
    for z in (769, 775):
        edits[2306,70,z] = CAP, POST
        edits[2306,71,z] = 'air', CAP
        edits[2307,70,z] = E, BOTH
        for x,sign in ((2309,1), (2348,-1)):
            edits[x,70,z] = W if sign == 1 else E, POST
            edits[x,71,z] = 'air', POST
            edits[x,72,z] = 'air', CAP
            edits[x+sign,71,z] = E if sign == 1 else W, BOTH
            edits[x+2*sign,71,z] = POST, BOTH
            edits[x+2*sign,72,z] = CAP, 'air'
    # 直阶两道斜缘补实下一皮，五列踏步、高程和基脚均不动。
    for x in (2661, 2667):
        for j in range(11):
            edits[x,79-j,730+j] = 'cobblestone', 'polished_diorite'
    # 台西立角下端与外折石相接，取一格深。颜色、石材与接缝概括。
    for z,side in ((711,-1), (729,1)):
        edits[2655,70,z] = 'cobblestone', 'polished_diorite'
        edits[2654,70,z] = 'andesite' if side < 0 else 'tuff', 'polished_diorite'
        edits[2655,70,z+side] = 'cobblestone' if side < 0 else 'tuff', 'polished_diorite'
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('平湖秋月栏石旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

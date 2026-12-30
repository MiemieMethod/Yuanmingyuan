"""R214  澄虚榭登舟台。只接朱槛上枋和踏旁台面下的两处石心，不移栏口。"""
CASES = [('fuhai', '澄虚榭登舟台', 2217, 1624),
         ('fuhai', '澄虚榭登舟台', 2217, 1656)]
RAIL = 'mangrove_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]'


def layout():
    changes = {}
    for side in (-1, 1):
        # 榭前两侧末端至低廊，仍用原横栏的窄上枋。
        for x in (2206, 2207):
            changes[x, 70, 1640 + side*22] = 'air', RAIL
        # 避开原四根望柱。转角逐面接续，随下层原栏退四格。
        for j in range(6, 23):
            x, z = 2228 - max(0, j-18), 1640 + side*j
            if j not in (6, 12, 18, 22):
                changes[x, 70, z] = 'air', RAIL
            if j > 18:
                changes[x+1, 70, z] = 'air', RAIL
        # 两条短回面止于原红踏侧帮，明暗色带与石种属表现取舍。
        z = 1640 + 5*side
        changes[2228, 67, z] = 'stone_bricks', 'granite'
        changes[2228, 66, z] = 'stone_bricks', 'polished_andesite'
    return changes


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('澄虚榭登舟台旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)

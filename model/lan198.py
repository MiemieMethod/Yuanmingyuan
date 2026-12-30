"""观澜堂北独立小屋。晚图定东短出，敞面与洞窗借接秀山房绢画，沿用原脊与通路。"""
CASE = ('fuhai', '观澜堂北山脚小屋', 3242, 1573)
WALL = 'white_terracotta'
GLASS = 'white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'
RAIL = 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
SEAT = 'dark_oak_slab[type=bottom,waterlogged=false]'
BEAM = 'dark_oak_log[axis=x]'
LOWER = 'polished_andesite_slab[type=bottom,waterlogged=false]'
UPPER = 'polished_andesite_slab[type=top,waterlogged=false]'


def layout():
    out = {}
    # 两山沿现成台沿做通透低栏，保留四角柱、室内坐凳和两端原山花。
    for z in (1566, 1580):
        for x in range(3239, 3246):
            out[x,73,z] = 'stone_bricks', RAIL
            for y in range(74, 79):
                old = GLASS if abs(x-3242) < 2 and y in (75,76) else WALL
                new = BEAM if y == 78 else 'air'
                if y == 77 and x in (3239,3245):
                    facing = 'west' if x < 3242 else 'east'
                    new = f'dark_oak_stairs[facing={facing},half=top,shape=straight,waterlogged=false]'
                out[x,y,z] = old, new
    # 借画中东白壁一孔。取东挑檐柱间，不使墙压到正间通道和南折下阶。
    for z in range(1571,1576):
        out[3250,73,z] = SEAT, 'smooth_stone'
        if abs(z-1573) == 2:
            for y in (74,75,76):
                out[3250,y,z] = 'air', WALL
        else:
            out[3250,77,z] = 'air', WALL
            if z != 1573:
                out[3250,74,z] = 'air', LOWER
                out[3250,76,z] = 'air', UPPER
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    todo = []
    for (x,y,z),(old,new) in layout().items():
        ix = z-z0, y-low, x-x0
        if int(A[ix]) != resolve(old):
            raise ValueError(('观澜堂北山脚小屋原格不符', x,y,z,old,int(A[ix])))
        todo.append((ix,resolve(new)))
    for ix,state in todo:
        A[ix] = state
    return len(todo)

"""别有洞天东溪折廊，保留原柱、原檐口与台面。角梁和短托为工艺推拟。"""
CASE = ('fuhai', '东溪石山与折廊', 3295, 1920)
# 三处阳角实柱，方向从柱心指向挑檐。中间一处反折。
CORNERS = ((3300,1918,1), (3290,1916,-1), (3292,1928,1))
# 两段顺进深廊的中缝对柱，各向外挑一格。
PAIRS = ((3298,1912,-1), (3300,1912,1), (3290,1922,-1), (3292,1922,1))
BX = 'dark_oak_log[axis=x]'
BZ = 'dark_oak_log[axis=z]'
TIP = 'dark_oak_slab[type=top,waterlogged=false]'


def arm(direction):
    return 'dark_oak_stairs[facing='+direction+',half=top,shape=straight,waterlogged=false]'


def layout():
    cells = {}
    for x,z,d in CORNERS + PAIRS:
        cells[x+d,74,z] = BX
        cells[x+d,73,z] = arm('west' if d==1 else 'east')
    for x,z,d in CORNERS:
        cells[x,74,z+d] = BZ
        cells[x,73,z+d] = arm('north' if d==1 else 'south')
        # 角下半木贴住原瓦底，同时与两根挑头上部面接。
        cells[x+d,74,z+d] = TIP
    return cells


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    todo = []
    for (x,y,z),state in layout().items():
        ix = (z-z0, y-low, x-x0)
        if int(A[ix]) != resolve('air'):
            raise ValueError(('东溪折廊旧格不符',x,y,z,int(A[ix])))
        if y == 74 and int(A[z-z0,75-low,x-x0]) != resolve('deepslate_tile_slab[type=bottom,waterlogged=false]'):
            raise ValueError(('东溪檐瓦不符',x,z))
        todo.append((ix,resolve(state)))
    for ix,state in todo:
        A[ix] = state
    return len(todo)

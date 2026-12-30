"""澹怀堂两山接廊与众乐亭两翼末跨。只补旧端架，台阶、亭门与水面原位。"""
CASES = [('changchun', '众乐亭', 4442, 1922),
         ('changchun', '众乐亭两翼回廊', 4413, 2008),
         ('changchun', '众乐亭两翼回廊', 4471, 2008)]

# 数值仅供 studyQ 小窗对照。实际合入由 sid 解析完整状态。
PALETTE = {'air': 0, 'smooth_stone': 11165, 'stripped_mangrove_log[axis=y]': 184,
           'dark_prismarine': 10324, 'mangrove_planks': 22,
           'dark_oak_log[axis=x]': 148, 'dark_oak_log[axis=z]': 150,
           'deepslate_tiles': 23274, 'polished_deepslate': 22863,
           'deepslate_tile_slab[type=bottom,waterlogged=false]': 23358}
for _i, (_east, _west) in enumerate((('true', 'true'), ('false', 'true'), ('true', 'false'))):
    _s = f'[east={_east},north=false,south=false,waterlogged=false,west={_west}]'
    _offset = (0, 16, 1)[_i]
    PALETTE['white_stained_glass_pane'+_s] = 9246 + _offset
    PALETTE['mangrove_fence'+_s] = 11631 + _offset


def edits215():
    edits = {}
    def put(x, y, z, new, old=0):
        assert (x,y,z) not in edits
        edits[x,y,z] = old, new

    for side in (-1, 1):
        def at(j): return 4442 + side*j

        # 北横廊自亭心向外十格是末对柱。原亭外檐横枋仍在，补至其下。
        for z in (1920, 1924):
            for y, state in enumerate((11165,184,184,10324),70):
                put(at(10),y,z,state)
        # 南面槛窗只缺靠亭一格。邻竖棂及挂落从单向改为东西相接。
        put(at(11),70,1924,22)
        for y, state in ((71,9246), (72,9246), (73,11631)):
            put(at(11),y,1924,state)
            put(at(12),y,1924,state,state+(16 if side<0 else 1))

        # 旧南横廊终柱到正殿山墙之间四格。顺两侧既有九间的瓦坡收至山面。
        # 靠南侧退回一道横枋，落在山面和原端柱托住的两条枋之间。留角柱旁过道。
        for j in range(27,31):
            for z in range(2005,2012):
                put(at(j),75,z,23358 if z in (2005,2011) else 23274)
            for z in range(2007,2010):
                put(at(j),76,z,22863 if z==2008 else 23358)
            put(at(j),74,2006,148)
            if j>28:
                put(at(j),74,2010,148)
        for z in range(2007,2011):
            put(at(28),74,z,150)
        put(at(27),74,2008,148)

    names = {v:k for k,v in PALETTE.items()}
    for (x,y,z),(old,new) in sorted(edits.items()):
        yield x,y,z,names[old],names[new]


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits215():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('dh215',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('dh215',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

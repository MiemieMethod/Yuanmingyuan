"""蒨园门殿水台东接岸带、垂花门台脚和内枋。只在网格的末段修本景。"""
CASES=[('changchun','蒨园七间门殿',3786,1942),('changchun','蒨园垂花门',3748,1972)]
TURF='grass_block[snowy=false]'
EAVE='deepslate_tile_slab[type=bottom,waterlogged=false]'
TRIM='mangrove_slab[type=top,waterlogged=false]'
XBEAM='dark_oak_log[axis=x]'
ZBEAM='dark_oak_log[axis=z]'
FLAG='polished_andesite'
BRICK='stone_bricks'
PALETTE={'air':0,TURF:9,'dirt':10,'gravel':118,'stone':1,'andesite':6,FLAG:7,
         EAVE:23358,TRIM:11064,XBEAM:148,ZBEAM:150,'dark_oak_planks':21,BRICK:6538}

def edits218():
    # 样067-1西幅，三道踏跺前的平台向东出一斜带。仅接现成干岸。
    # 靠水一侧收下三皮石脚，转折沿原土线退进，不从土格向湖里外推。
    for x in range(3782,3791):
        north=1942 if x<3786 else 1940
        south=1944 if x<=3786 else 1942
        for z in range(north,south+1):
            wet=(x<=3785 and z==1942) or (x==3786 and z in (1940,1941))
            if wet:
                for y in range(65,68):
                    yield x,y,z,'dirt','andesite' if (x+y+z)%3 else 'stone'
            old='gravel' if (x,z)==(3783,1943) else TURF
            yield x,68,z,old,FLAG if wet or north<z<south else 'andesite'
    # 原台在西门墙两侧各一阶。只给仍压草的台面和阶脚承石，不改过门标高。
    for x in range(3747,3753):
        for z in range(1968,1977):
            if abs(z-1972)<=1 or (x==3752 and abs(z-1972)==4):
                continue
            yield x,68,z,TURF,FLAG if x==3752 else BRICK
    # 墙瓦在门内原横贯两列，下半瓦离开上架。两头到柱内侧止瓦，改用枋下半木。
    for x in (3747,3749):
        for z in range(1969,1976):
            yield x,73,z,EAVE,'air' if z in (1969,1975) else TRIM
            yield x,74,z,'air',ZBEAM
    for z in (1969,1975):
        yield 3749,75,z,'air',XBEAM
        yield 3748,76,z,'air','dark_oak_planks'

def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits218():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('qy218',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('qy218',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

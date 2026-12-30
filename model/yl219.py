"""玉玲珑馆。仅补后殿西廊交接及朝晖亭南折墙的上口。"""
CASES=[('changchun','林光澹碧',4571,1528),('changchun','朝晖亭',4553,1632)]
TURF='grass_block[snowy=false]'
STEP='stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
BRICK='stone_bricks'
FLAG='smooth_stone'
TILE='deepslate_tiles'
X='dark_oak_log[axis=x]'
Z='dark_oak_log[axis=z]'
PALETTE={'air':0,TURF:9,STEP:7120,BRICK:6538,FLAG:11165,TILE:23274,X:148,Z:150}

def edits219():
    # 样070-1 西廊在后殿南步口尽端收转。只连原廊台、原山面外皮之间的一列。
    for z in range(1523,1532):
        if z<=1527:
            for x in range(4570,4573):
                yield x,68,z,TURF,BRICK
        yield 4571,69,z,'air',STEP if z==1531 else FLAG
    # 檐缝对正两根旧山柱，以短枋承接。保留原山窗和西北附院全部隔墙。
    for z in range(1524,1532):
        yield 4572,75,z,'air',TILE
    for z in (1527,1530):
        for x in (4571,4572):
            yield x,74,z,'air',X
    # 亭南单线转向正殿西侧游廊。只让墙帽与檐下接实，不用实墙堵原来的窄隙。
    yield 4540,73,1626,'air',TILE
    yield 4540,74,1626,'air',Z
    yield 4565,73,1636,'air',TILE
    yield 4565,74,1636,'air',X

def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits219():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('yl219',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('yl219',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

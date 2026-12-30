"""海岳开襟。仅补旧阁中层平座下的承木、两殿抱厦横承和南殿一对棂心。"""
CASES=[('changchun','海岳开襟',3736,1244),('changchun','林渊锦镜',3736,1297),
       ('changchun','秀挹岑清',3736,1212)]
XWOOD='dark_oak_log[axis=x]'
ZWOOD='dark_oak_log[axis=z]'
PANE='white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'
LATTICE='mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
PALETTE={'air':0,XWOOD:148,ZWOOD:150,PANE:9246,LATTICE:11631}

def edits221():
    # 正阁四角。内梁两头接旧十字梁。角下斜托沿阶梯形接满面，避开两跑梯井。
    for dx in (-1,1):
        for dz in (-1,1):
            for i in range(6,13):
                for j in range(6,13):
                    if i==12 or j==12 or i+j in (19,20):
                        wood=XWOOD if j==12 or (i<12 and i+j==19) else ZWOOD
                        yield 3736+i*dx,85,1244+j*dz,'air',wood
    # 两殿均南出。依两山现存中柱位置搭横架，避开正脊和前檐题字。
    for z in (1300,1212):
        for i in range(-11,12):
            if abs(i)>5:
                yield 3736+i,84,z,'air',XWOOD
            if abs(i)<=10:
                yield 3736+i,85,z,'air',XWOOD
    # 咸丰八年拆玻璃一对、找补窗棂。原文不定方位，借南殿东次间近明间两扇。
    for x in (3742,3743):
        for y in range(79,83):
            yield x,y,1293,PANE,LATTICE

def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits221():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('hy221',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('hy221',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

"""R222。复道至界北，鱼箱止于原水位以上。两件均为可撤换推拟。"""
CASES=[('changchun','通熙春园复道',4728,2322),('changchun','水院鱼箱',4832,798)]
AIR='air'
XX='dark_oak_log[axis=x]'
ZZ='dark_oak_log[axis=z]'
RED='stripped_mangrove_log[axis=y]'
OAK='dark_oak_planks'
FIR='spruce_planks'
WHITE='smooth_quartz'
EW='dark_oak_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
NS='dark_oak_fence[east=false,north=true,south=true,waterlogged=false,west=false]'
HALF='mangrove_slab[type=bottom,waterlogged=false]'
STEP='spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
CAP='deepslate_tile_slab[type=bottom,waterlogged=false]'
PALETTE={AIR:0,XX:148,ZZ:150,RED:184,OAK:21,FIR:16,WHITE:11167,EW:11599,NS:11604,HALF:11066,STEP:7677,CAP:23358}

def passage():
    # 过街楼已有上下两层，原楼上南端五格阑窗中启三格，两端留槛换边框。
    x=4728
    for i in range(-2,3):
        if abs(i)<2:
            yield x+i,78,2316,WHITE,AIR
        for y in range(79,82):
            yield x+i,y,2316,EW,RED if abs(i)==2 else AIR
    # 北边承于楼南台，南边在横界挑檐上收窄。梁下不落新墩。
    for z in range(2318,2330):
        r=2 if z<=2326 else 1
        for i in range(-r,r+1):
            yield x+i,77,z,AIR,ZZ if abs(i)==r else FIR
            if z in (2318,2322,2326,2329):
                yield x+i,76,z,AIR,XX
            elif i==0 or abs(i)==r:
                yield x+i,76,z,AIR,ZZ
        if z in (2328,2329):
            for i in range(-1,2):
                yield x+i,75,z,AIR,XX if z==2329 else ZZ
    for z in range(2317,2330):
        r=2 if z<=2326 else 1
        for i in (-r,r):
            post=z in (2317,2322,2326,2329)
            yield x+i,78,z,AIR,RED if post else NS
            if post and z!=2329:
                yield x+i,79,z,AIR,HALF
        if z==2326:
            for i in (-1,1):
                yield x+i,78,z,AIR,OAK
    # 只示对街方向的端框与闭扇，不跨入对园，不在墙下开门。
    for i in (-1,0,1):
        for y in range(78 if not i else 79,82):
            yield x+i,y,2329,AIR,RED if i else EW
        yield x+i,82,2329,AIR,XX
        yield x+i,83,2329,AIR,CAP

def basket():
    # 样073-2阁前，两道朱线之间以一格宽木格浮框表达。原水格一律不替换。
    for x in range(4817,4848):
        for z in range(792,804):
            ends=x in (4817,4847)
            side=z in (792,803)
            if not (ends or side):continue
            rib=(side and (x-4817)%5==0) or (ends and z in (797,798))
            landing=z==792 and 4831<=x<=4833
            yield x,66,z,AIR,RED if rib else (EW if side else NS)
            yield x,67,z,AIR,XX if landing else HALF
    # 北岸一段可收检修跳板。下留两格，既不填水也不接东西两口。
    for x in range(4831,4834):
        for z in range(788,792):
            yield x,68,z,AIR,STEP if z==791 else ZZ if x!=4832 else FIR

def edits222():
    yield from passage()
    yield from basket()

def apply(grid,low,ox=0,oz=0,part=None):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in (part or edits222)():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):raise IndexError(('ruyu222',x,y,z))
        v=int(grid[k])
        if v==sid(new):continue
        if v!=sid(old):raise ValueError(('ruyu222',x,y,z,v,old))
        if k in delta:raise ValueError(('overlap',x,y,z))
        delta[k]=sid(new)
    for k,v in delta.items():grid[k]=v
    return len(delta)

"""R200 湛然书屋北廊。按准底短折收台，不复芥舟，不在旧院开池。"""
AIR='air'
GRASS='grass_block[snowy=false]'
ROCK='andesite'
PAD='smooth_stone_slab[type=bottom,waterlogged=false]'
DECK='smooth_stone'
BRICK='stone_bricks'
RISE='stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'


def changes200():
    # 台西顶现廊，南抵书屋北檐。没有足够高度信息，外沿压低半级。
    for z in range(1560,1563):
        for x in (*range(4703,4709),4712):
            yield x,68,z,GRASS,ROCK
            yield x,69,z,AIR,(PAD if z==1560 or x in (4708,4712) else DECK)
    # X4709..4711 三列始终用原阶与原地坪，不改前院走线。


def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    def index(x,y,z):
        pos=z-oz,y-low,x-ox
        if not all(0<=a<b for a,b in zip(pos,grid.shape)):
            raise IndexError(pos)
        return pos
    def match(x,y,z,state):
        if int(grid[index(x,y,z)])!=sid(state):
            raise ValueError(('northcourt200',x,y,z,state))
    for z in range(1560,1563):
        match(4702,69,z,BRICK)
        for x in range(4709,4712):
            match(x,69,z,RISE if z==1562 else AIR)
    for x in range(4703,4713):
        match(x,69,1563,DECK)
    edits={}
    for x,y,z,was,now in changes200():
        pos=index(x,y,z)
        if int(grid[pos])==sid(now):
            continue
        match(x,y,z,was)
        edits[pos]=sid(now)
    for pos,v in edits.items():
        grid[pos]=v
    return len(edits)

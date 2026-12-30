"""R199 · 转香帆旧址两侧无题院。只补既有小披的收头与檐阶，两冈间不设屋、桥、墙。"""
AIR='air'
GRASS='grass_block[snowy=false]'
ROCK='andesite'
BRICK='stone_bricks'
POST='stripped_spruce_log[axis=y]'
PAD='smooth_stone_slab[type=bottom,waterlogged=false]'
BEAM='dark_oak_log[axis=x]'
NORTH='stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
SOUTH='stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'

# 每座现存模型门，外檐中心 X、南墙 Z、柱轴半宽、内枋东承点。柱距不由两短墨点决定。
GATES=((4380,777,2,4382),(4592,766,3,4594))
# 两肩 X，旧阶 Z，高侧朝向。东排背面只延用当前穿房通路。
LANDINGS=((4377,4383,765,-1),(4572,4576,754,-1),(4588,4596,754,-1),
          (4608,4612,754,-1),(4588,4596,742,1))


def changes199():
    for x,z,n,xp in GATES:
        # 北横枋下原有半斗。里端柱贴斗底，Z+1、+2 两行继续转东，东面不立回墙。
        if xp==4382:
            yield (xp,68,z-3,ROCK,BRICK)
        yield (xp,69,z-3,AIR,ROCK)
        for y in (70,71):
            yield (xp,y,z-3,AIR,POST)
    for lo,hi,z,_ in LANDINGS:
        for x in (lo,hi):
            yield (x,68,z,GRASS,ROCK)
            yield (x,69,z,AIR,PAD)


def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    def index(x,y,z):
        pos=z-oz,y-low,x-ox
        if not all(0<=a<b for a,b in zip(pos,grid.shape)):
            raise IndexError(pos)
        return pos
    def match(x,y,z,state):
        if int(grid[index(x,y,z)])!=sid(state):
            raise ValueError(('gang199',x,y,z,state))
    for x,z,n,xp in GATES:
        match(xp,73,z-3,BEAM)
        if xp==4594:match(xp,68,z-3,BRICK)
        match(x-n,71,z-3,POST)
        for row in (z-2,z-1):
            for y in (69,70,71):
                match(xp,y,row,AIR)
    for lo,hi,z,f in LANDINGS:
        for x,s in ((lo,1),(hi,-1)):
            match(x+s,69,z,NORTH if f<0 else SOUTH)
            match(x,69,z+f,ROCK)
            match(x,69,z-f,AIR)
    edits={}
    for x,y,z,was,now in changes199():
        pos=index(x,y,z)
        if int(grid[pos])==sid(now):
            continue
        match(x,y,z,was)
        edits[pos]=sid(now)
    for pos,v in edits.items():
        grid[pos]=v
    return len(edits)

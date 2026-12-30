"""思永斋南院。保留轴上旧步，按柱网接前阶及廊端窗。"""
CASES=[('changchun','思永斋',3756,1711),('changchun','思永斋南院',3729,1713),
       ('changchun','思永斋南院',3783,1713),('changchun','静便趣',3756,1756)]
STEP='stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
HALF='smooth_stone_slab[type=bottom,waterlogged=false]'
SILL='mangrove_slab[type=bottom,waterlogged=false]'
STONE='smooth_stone'
BASE='stone_bricks'
RED='mangrove_planks'
LIGHT='white_stained_glass'
TURF='grass_block[snowy=false]'
PALETTE={'air':0,STEP:7120,HALF:11090,SILL:11066,STONE:11165,BASE:6538,RED:22,LIGHT:5946,TURF:9}

def edits220():
    # 张绘的阶边在中三间外柱下。实宽从原柱列，端部每列降半级，保持阶前横走。
    for sign in (-1,1):
        for dx in range(4,12):
            x=3756+dx*sign
            for z in (1711,1712):
                if z==1712 and dx==11:
                    continue
                yield x,68,z,TURF,BASE
            if dx==4:
                # 旧明间两端竖帮接入新踏面，不动正中七列。
                yield x,70,1711,STONE,STEP
                yield x,69,1712,STONE,STEP
                continue
            if dx==11:
                yield x,69,1711,'air',HALF
                continue
            yield x,69,1711,'air',BASE if dx<=8 else STONE
            if dx<=9:
                yield x,70,1711,'air',STEP if dx<=8 else HALF
            yield x,69,1712,'air',STEP if dx<=9 else HALF

        # 三间配殿北角到前殿的低廊。原内栏位置接上槛和透光窗心，外侧可由旧阶上下。
        x=3756+18*sign
        for z in range(1712,1715):
            yield x,71,z,SILL,RED
            yield x,72,z,'air',LIGHT
            yield x,73,z,'air',RED

    # 五间宫门台明。三道旧阶各在左右收一片半石，台面以南的泊岸不动。
    for x in (3744,3748,3752,3760,3763,3767):
        yield x,69,1756,'air',HALF

def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits220():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('sy220',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('sy220',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

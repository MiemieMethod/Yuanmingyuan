"""R231 三处独立可撤配作。试写前核对全体旧值。"""
STATES={'air':0,'dark_oak_slab[type=top,waterlogged=false]':11058,'smooth_stone':11165,'polished_diorite':5,'polished_andesite':7,'andesite':6,'stone_bricks':6538,'grass_block[snowy=false]':9,'spruce_planks':16,'dark_oak_planks':21,'dark_oak_log[axis=x]':148,'dark_oak_log[axis=z]':150,'stripped_dark_oak_log[axis=y]':178,'white_terracotta':9216,'light_blue_terracotta':9219,'blue_terracotta':9227,'light_gray_terracotta':9224,'dark_oak_slab[type=bottom,waterlogged=false]':11060}
STATES.update({'coarse_dirt':11,'spruce_log[axis=y]':134,'dark_oak_log[axis=y]':149,
               'spruce_leaves[distance=7,persistent=true,waterlogged=false]':290,
               'cherry_leaves[distance=7,persistent=true,waterlogged=false]':402,
               'bamboo[age=1,leaves=none,stage=0]':12810,'bamboo[age=1,leaves=small,stage=0]':12812,
               'bamboo[age=1,leaves=large,stage=0]':12814,'bamboo[age=1,leaves=large,stage=1]':12815})
ID={v:k for k,v in STATES.items()}
NAMES=('待月楼南间壁题','三友轩北窗松竹梅','淳化轩毕本与初拓分函')
CASES=[('changchun',NAMES[k],x,z) for k,x,z in ((0,4140,1398),(1,4187,1383),(2,4261,1389))]
def edits231():
    d={}
    def put(x,y,z,t,old=0):
        assert (x,y,z)not in d and t!=old
        d[x,y,z]=(old,t)
    # 待月楼贴山内壁，不往东牖上题字。
    for x in range(4139,4142):
        for y in range(80,83):
            put(x,y,1398,148 if y!=81 else 9216 if x==4140 else 21)
    # 三友轩。依现石穴加土，石峰间留见隙。末节竹取封顶状态。
    put(4184,70,1383,11)
    for y in range(71,78):put(4184,y,1383,134)
    for y,r in ((74,2),(75,1),(76,2),(77,1),(78,0)):
        for i in (-1,0,1):
            for j in (-1,0,1):
                if abs(i)+abs(j)<=r and (i or j or y==78) and (y,i,j)not in ((74,1,1),(76,-1,-1),(76,1,-1)):
                    put(4184+i,y,1383+j,290)
    for x,y,z,h in ((4186,70,1384,6),(4187,71,1383,7),(4188,72,1384,5)):
        put(x,y,z,11)
        for j in range(h):
            put(x,y+j+1,z,12815 if j==h-1 else 12814 if j==h-2 else 12812 if j==h-3 else 12810)
    put(4193,70,1384,11)
    for y in range(71,75):put(4193,y,1384,149)
    for x in (4192,4194):put(x,74,1384,148)
    put(4194,74,1383,150)
    put(4192,75,1384,149)
    for y,x,z in ((76,4192,1384),(75,4194,1383)):
        for i,j in ((0,0),(1,0),(-1,0),(0,-1),(0,1)):
            put(x+i,y,z+j,402)
        put(x,y+1,z,402)
    # 沿东尽间旧书柜半掩一扇，不改架身与通道。
    for y,t in enumerate((21,16,9224,21),71):put(4261,y,1388,t)
    for y,t in ((72,9227),(74,9216)):put(4262,y,1389,t,9224)

    for (x,y,z),(s,v)in sorted(d.items()):yield x,y,z,ID[s],ID[v]
def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    changes={}
    for x,y,z,old,new in edits231():
        key=(z-oz,y-low,x-ox)
        if not all(0<=q<r for q,r in zip(key,A.shape)):raise IndexError((x,y,z))
        value=int(A[key])
        if value==sid(new):continue
        if value!=sid(old):raise ValueError(('fold231',x,y,z,value,old))
        if key in changes:raise ValueError(('overlap',x,y,z))
        changes[key]=sid(new)
    for key,value in changes.items():A[key]=value
    return len(changes)


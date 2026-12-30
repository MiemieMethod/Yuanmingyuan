"""R230 两处独立可撤配作。试写前核对全体旧值。"""
STATES={'air':0,'dark_oak_slab[type=top,waterlogged=false]':11058,'smooth_stone':11165,'polished_diorite':5,'polished_andesite':7,'andesite':6,'stone_bricks':6538,'grass_block[snowy=false]':9,'spruce_planks':16,'dark_oak_planks':21,'dark_oak_log[axis=x]':148,'dark_oak_log[axis=z]':150,'stripped_dark_oak_log[axis=y]':178,'white_terracotta':9216,'light_blue_terracotta':9219,'blue_terracotta':9227,'light_gray_terracotta':9224,'dark_oak_slab[type=bottom,waterlogged=false]':11060}
ID={v:k for k,v in STATES.items()}
STATES.update({'stone_brick_slab[type=top,waterlogged=false]':11124,'stone':1,'red_terracotta':9230})
ID={v:k for k,v in STATES.items()}
NAMES=('蕴真斋西尽间暖榻与火道','蕴真斋东尽间火道与梅缶')
CASES=[('changchun',NAMES[0],4209,1339),('changchun',NAMES[1],4255,1339)]
def edits230():
    d={}
    def put(x,y,z,t,old=0):
        assert (x,y,z)not in d and t!=old
        d[x,y,z]=(old,t)
    # 北部仙楼与现有陈设保持，南窗内以砖盖沟。下半空腔，原地面不动。
    for x0,k in ((4208,1),(4256,-1)):
        for z in range(1337,1341):
            for j in range(5 if z in (1337,1340) else 1):
                x=x0+k*j
                put(x,68,z,7,1)
                put(x,69,z,11124,6538)
            for x in (x0,x0-k):
                put(x,71,z,150 if x==x0 else 21)
    put(4257,72,1337,9224)
    put(4257,73,1337,9230)

    for (x,y,z),(s,v)in sorted(d.items()):yield x,y,z,ID[s],ID[v]
def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    changes={}
    for x,y,z,old,new in edits230():
        key=(z-oz,y-low,x-ox)
        if not all(0<=q<r for q,r in zip(key,A.shape)):raise IndexError((x,y,z))
        value=int(A[key])
        if value==sid(new):continue
        if value!=sid(old):raise ValueError(('fold230',x,y,z,value,old))
        if key in changes:raise ValueError(('overlap',x,y,z))
        changes[key]=sid(new)
    for key,value in changes.items():A[key]=value
    return len(changes)


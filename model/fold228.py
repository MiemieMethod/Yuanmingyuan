"""R228 三处独立可撤配作。试写前核对全体旧值。"""
STATES={'air':0,'dark_oak_slab[type=top,waterlogged=false]':11058,'smooth_stone':11165,'polished_diorite':5,'polished_andesite':7,'andesite':6,'stone_bricks':6538,'grass_block[snowy=false]':9,'spruce_planks':16,'dark_oak_planks':21,'dark_oak_log[axis=x]':148,'dark_oak_log[axis=z]':150,'stripped_dark_oak_log[axis=y]':178,'white_terracotta':9216,'light_blue_terracotta':9219,'blue_terracotta':9227,'light_gray_terracotta':9224,'dark_oak_slab[type=bottom,waterlogged=false]':11060}
ID={v:k for k,v in STATES.items()}
NAMES=('静莲斋花龛与供瓶','理心楼西间书架','含经堂梅诗壁面')
CASES=[('changchun',NAMES[k],x,z)for k,x,z in ((0,4184,1350),(1,4153,1326),(2,4205,1479))]
def edits228():
    d={}
    def put(x,y,z,t,old=0):
        assert (x,y,z)not in d and t!=old
        d[x,y,z]=(old,t)
    # 朝西。背后不压山窗，前供留见绣面。
    for z in range(1348,1353):
        for y in range(70,75):
            put(4184,y,z,150 if y in (70,74)else 178 if z in (1348,1352)else 9216 if (y,z) in ((73,1350),(72,1350),(71,1349),(71,1350),(71,1351))else 9227)
    for z in range(1348,1353):put(4183,70,z,178 if z in (1348,1352)else 11058)
    put(4183,71,1348,9219);put(4183,72,1348,5);put(4183,71,1352,11060)
    for y in range(70,75):
        for z in range(1324,1329):
            put(4153,y,z,178 if z in (1324,1328) else 150 if y%2==0 else (9216,9227,9224)[(y+z)%3])
    for z in (1478,1479):
        for y in range(72,76):put(4205,y,z,150 if y==72 else 9224 if z==1479 else 21 if y==73 else 9216 if y==75 else 5)

    for (x,y,z),(s,v)in sorted(d.items()):yield x,y,z,ID[s],ID[v]
def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    changes={}
    for x,y,z,old,new in edits228():
        key=(z-oz,y-low,x-ox)
        if not all(0<=q<r for q,r in zip(key,A.shape)):raise IndexError((x,y,z))
        value=int(A[key])
        if value==sid(new):continue
        if value!=sid(old):raise ValueError(('fold228',x,y,z,value,old))
        if key in changes:raise ValueError(('overlap',x,y,z))
        changes[key]=sid(new)
    for key,value in changes.items():A[key]=value
    return len(changes)


"""R227 三处独立可撤配作。试写前核对全体旧值。"""
STATES={'air':0,'dark_oak_slab[type=top,waterlogged=false]':11058,'smooth_stone':11165,'polished_diorite':5,'polished_andesite':7,'andesite':6,'stone_bricks':6538,'grass_block[snowy=false]':9,'spruce_planks':16,'dark_oak_planks':21,'dark_oak_log[axis=x]':148,'dark_oak_log[axis=z]':150,'stripped_dark_oak_log[axis=y]':178,'white_terracotta':9216,'light_blue_terracotta':9219,'blue_terracotta':9227,'light_gray_terracotta':9224,'dark_oak_slab[type=bottom,waterlogged=false]':11060}
ID={v:k for k,v in STATES.items()}
NAMES=('含经堂东配殿后厅临窗阅案','鹤安斋放鹤诗留题面','鉴园东溪南排两门阶脚')
CASES=[('changchun',NAMES[k],x,z)for k,x,z in ((0,4296,1532),(1,4662,1561),(1,4682,1561),(2,5051,1840))]
def edits227():
    d={}
    def put(x,y,z,t,old=0):
        assert (x,y,z)not in d and t!=old
        d[x,y,z]=(old,t)
    # 窗坐前留一格。两端分函位置不指认部次。书架仍留楼内。
    for z in (1525,1539):
        for x in range(4294,4299):put(x,70,z,178 if x in (4294,4298)else 11058)
        put(4294 if z==1525 else 4298,71,z,11060)
    # 借后抱厦两面实壁挂素面，明间和两山复廊无占用。
    for x in (4662,4682):
        for z in range(1559,1564):
            for y in range(71,75):
                put(x,y,z,150 if y in (71,74)else 178 if z in (1559,1563)else 9216 if z!=1561 else 9224)
    # 西檐阶底及柱下，接北山，未挖水、未抬地坪。
    for z in (*range(1826,1833),*range(1838,1847)):
        put(5051,68,z,6,9)
        if z>=1838:put(5050,68,z,7,9)
    for x in range(5051,5059):put(x,68,1825,6,9)
    for z in range(1826,1856):
        if z not in (1835,1836,1837,1847,1848,1849):put(5052,68,z,6,9)
    for z in (1827,1832,1837,1842,1846,1851,1855):
        for x in (5053,5058):put(x,68,z,6,9)
    for (x,y,z),(s,v)in sorted(d.items()):yield x,y,z,ID[s],ID[v]
def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    changes={}
    for x,y,z,old,new in edits227():
        key=(z-oz,y-low,x-ox)
        if not all(0<=q<r for q,r in zip(key,A.shape)):raise IndexError((x,y,z))
        value=int(A[key])
        if value==sid(new):continue
        if value!=sid(old):raise ValueError(('fold227',x,y,z,value,old))
        if key in changes:raise ValueError(('overlap',x,y,z))
        changes[key]=sid(new)
    for key,value in changes.items():A[key]=value
    return len(changes)


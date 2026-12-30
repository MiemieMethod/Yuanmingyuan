"""如园延清堂。原位复原与两翼补配逐项可撤，保留台面与通道。"""
STATES={'air':0,'smooth_stone':11165,'polished_diorite':5,'polished_andesite':7,'andesite':6,'stone_bricks':6538,'grass_block[snowy=false]':9,'spruce_planks':16,'dark_oak_planks':21,'dark_oak_log[axis=x]':148,'dark_oak_log[axis=z]':150,'stripped_dark_oak_log[axis=y]':178,'white_terracotta':9216,'light_blue_terracotta':9219,'blue_terracotta':9227,'light_gray_terracotta':9224,'dark_oak_slab[type=bottom,waterlogged=false]':11060}
ID={v:k for k,v in STATES.items()}
NAMES=('延清堂南月台西洋木架天棚','延清堂稍间瓷砖与罩隔','延清堂混沌阶条与石片散水')
CASES=[('changchun',NAMES[k],x,z)for k,x,z in ((0,4906,2087),(0,4937,2087),(1,4924,2056),(2,4893,2056),(2,4955,2056),(2,4893,2025),(2,4955,2025))]
POSTS=(4905,4912,4919,4929,4936,4943)
def edits226():
    d={}
    def put(x,y,z,t,old=0):
        assert (x,y,z)not in d
        if t!=old:d[x,y,z]=(old,t)
    # 两排磉位，临殿明间留出原额视线，开天井，不封布。
    for z in (2072,2078):
        for x in POSTS:
            if (x,z)!=(4943,2072):put(x,72,z,5)
            for y in range(73,79):put(x,y,z,178)
            for i in (-1,1):put(x+i,78,z,21)
        for x in range(4904,4945):
            if z==2072 and 4919<x<4929:continue
            put(x,79,z,148)
    for x in (*POSTS,4908,4916,4932,4940):
        for z in range(2072,2081):put(x,80,z,150)
    for z in (2073,2078,2080):
        for x in range(4904,4945):put(x,81,z,148)
    for z in (2074,2075,2076,2077,2079):
        for x in (4904,4919,4929,4944):put(x,81,z,150)
    # 两翼套顶仅表现局部木格
    for x in (4905,4908,4912,4916,4932,4936,4940,4943):
        for z in (2074,2075,2076,2077,2079):put(x,81,z,11060)
    # 西稍间原地坪等高嵌砖，不推摹彩画。
    for x in range(4909,4913):
        for z in range(2047,2055):
            t=(9216,9219,9216,9224)[(x+z)%4] if x in (4910,4911)and 2047<z<2054 else 9216
            if (x,z) in ((4910,2049),(4911,2052)):t=9227
            put(x,71,z,t,16)
    # 依室内样改绘，第二进两侧轻隔，前卷两处虚罩落在原内柱之间。
    # 不叠改原案床，旧线保持南端两格通口，拨开朝中厅的扇面。
    for x in (4913,4935):
        for z in range(2047,2058):
            put(x,77,z,150)
            if z in (2047,2051,2054,2057):
                for y in range(72,77):put(x,y,z,178)
            elif z in (2052,2053):
                for y in range(72,77):put(x,y,z,21 if y in (72,76)else 9219)
            else:put(x,76,z,21)
        for z in range(2059,2067):
            put(x,77,z,150)
            if z in (2059,2066):
                for y in (75,76):put(x,y,z,178)
            if z in (2060,2065):put(x,76,z,21)
        for z in (2061,2062,2063,2064):put(x,78,z,21)
    # 以长石分段贯穿阶条、陡板；留西侧台阶。
    for x in (4902,4946):
        for z in range(2033,2072):
            if x==4902 and 2042<=z<=2046:continue
            t=5 if z<=2037 or 2045<=z<=2051 or 2059<=z<=2065 else 11165
            for y in (69,70,71):put(x,y,z,t,11165 if y==71 else 6538)
    for x in (*range(4903,4909),*range(4940,4946)):
        for y in (69,70,71):put(x,y,2071,5,11165 if y==71 else 6538)
    for x in (4900,4901,4947,4948):
        for z in (range(2033,2059) if x>4924 else (*range(2047,2058),*range(2063,2072))):
            if (x,z) in ((4900,2055),(4900,2064),(4900,2066),(4901,2051),(4901,2064)):continue
            put(x,68,z,(7,6,7,11165,6,7,5)[(x+z*z+3*z)%7],9)
    for (x,y,z),(s,v)in sorted(d.items()):yield x,y,z,ID[s],ID[v]

def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    changes={}
    for x,y,z,old,new in edits226():
        key=(z-oz,y-low,x-ox)
        if not all(0<=q<r for q,r in zip(key,A.shape)):raise IndexError((x,y,z))
        value=int(A[key])
        if value==sid(new):continue
        if value!=sid(old):raise ValueError(('fold226',x,y,z,value,old))
        if key in changes:raise ValueError(('overlap',x,y,z))
        changes[key]=sid(new)
    for key,value in changes.items():A[key]=value
    return len(changes)


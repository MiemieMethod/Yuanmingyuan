"""翰林园西石板道与扇面湖东南细水。只改第60版 R145、146 叠放后的局部。
路水相交取无栏短盖，形制不作定名。东接园水留待园地专题，不切宫墙。
"""
from math import ceil

KNOTS=(
    (1871,2910),(1870,2925),(1863,2938),(1847,2952),(1834,2973),
    (1831,2995),(1831,3108),(1833,3122),(1840,3133),(1850,3138),
    (1866,3140),(1898,3141),(1908,3143),(1916,3150),(1918,3165),
    (1922,3195),(1923,3240),(1925,3325),(1924,3430),(1926,3515),
    (1928,3550),(1932,3580),(1933,3600),(1931,3630),(1929,3670),
    (1925,3740),(1925,3750))
STEPS=((2932,-1),(2948,-1),(2964,-1),(2977,-1),(2987,-1),
       (3022,1),(3040,1),(3055,1),(3070,1),(3092,1),
       (3648,-1),(3665,-1),(3683,-1),(3693,-1),(3704,-1))
WATER=((1871,3589),(1875,3591),(1881,3596),(1889,3599),
       (1904,3600),(1916,3599),(1929,3598),(1938,3598),
       (1943,3597),(1951,3594),(1968,3594),(1980,3595),(1990,3596))
HERBS={2005,2006,2075,2077,2078,2083,2085,2088}

def centres(nodes):
    out=[nodes[0]]
    for (x,z),(u,v) in zip(nodes,nodes[1:]):
        n=max(abs(x-u),abs(z-v))
        for k in range(1,n+1):
            out.append((round(x+(u-x)*k/n),round(z+(v-z)*k/n)))
    return out

def height(z):
    h=69
    for p,d in STEPS:
        if z<p:break
        if z==p:return h+d*.5
        h+=d
    return h

def paving():
    area={(x+i,z+j)for x,z in centres(KNOTS)for i in range(-2,3)
          for j in range(-2,3)if i*i+j*j<=5 and 2910<=z+j<=3750}
    keep={(x,z)for x,z in area if z<=2913 or z==2914 and x<=1870
          or 3627<=z<=3633 or z>=3747}
    return area,keep

def channel():
    cells=set()
    for x,z in centres(WATER):
        w=1 if 1926<=x<=1940 else 2
        if x>=1981:w=3
        if x>=1989:w=1991-x
        for i in range(-w,w+1):
            cells.add((x,z+i))
    return cells

def near(points):
    return {(x+i,z+j)for x,z in points for i,j in ((0,1),(1,0),(0,-1),(-1,0))}-points

def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,stone,rough,dress,grass,dirt,pale,brick,slab,water=map(sid,(
        'air','stone','andesite','polished_andesite','grass_block','dirt',
        'smooth_stone','stone_bricks','andesite_slab','water'))
    if water!=80:raise ValueError('请核静水码')
    full,keep=paving()
    stream=channel()
    rim=near(stream)
    cap={(x,z)for x in range(1930,1937)for z in range(3597,3600)}
    seats={(x,z)for x in range(1929,1938)for z in (3596,3600)}
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,y,z,label):raise ValueError(('翰林园西路与原状冲突',label,x,y,z,get(x,y,z)))
    for x,z in sorted(keep):
        y=height(z)-1
        if z>=3747 and get(x,y,z)!=(brick if z==3747 else dress if x%6==0 else pale):
            fail(x,y,z,'R146接石')
        if get(x,y,z)not in (stone,rough,dress,pale,brick):
            fail(x,y,z,'旧路')
        for k in range(y+1,y+4):
            if get(x,k,z)!=air:fail(x,k,z,'原路上空')
    for x,z in ((2061,3758),(2110,3759)):
        if get(x,63,z)!=pale:fail(x,63,z,'R145接石')
    for x,y,z in ((1871,65,3589),(1872,65,3589),(1873,65,3589)):
        if get(x,y,z)!=water:fail(x,y,z,'旧湖')
    # 先收齐全部写入。树木、建筑或水线变化时整批停写。
    todo={}
    def put(x,y,z,t):
        if get(x,y,z)!=t:todo[x,y,z]=t
        else:todo.pop((x,y,z),None)
    def bare(x,z,lo,hi,coast=False):
        surface={grass,11,rough,118,20940}if coast and x<=1878 else {grass}
        y=next((k for k in range(hi,lo-1,-1)if get(x,k,z)in surface),None)
        if y is None:fail(x,hi,z,'原坡')
        for k in range(y+1,hi+1):
            v=get(x,k,z)
            if v and v not in HERBS:fail(x,k,z,'树或旧构')
        return y

    for x,z in sorted(full-keep-stream-seats):
        h=height(z)
        y=ceil(h)-1
        old=bare(x,z,max(63,y-1),y+1)
        if old>68 or get(x,old-1,z)!=dirt or get(x,old-2,z)!=dirt:
            fail(x,old,z,'路基')
        for k in range(old+1,y+4):
            if get(x,k,z)not in HERBS|{air}:fail(x,k,z,'路上净空')
            put(x,k,z,air)
        if old>y:put(x,old,z,air)
        if old<y:put(x,old,z,dirt)
        edge=any(p not in full for p in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)))
        course=x if 1843<x<1913 and 3129<=z<=3151 else z
        t=slab if h%1 else rough if edge else dress if course%5==0 else pale
        put(x,y,z,t)

    # 沿原湖水面接短水口。只收开口土坡，原有水、实底和深层均不动。
    for x,z in sorted(stream|rim|seats):
        if get(x,65,z)==water:
            if x>1876:fail(x,65,z,'原岸位置')
            continue
        if (x,z)in full and (x,z)not in stream|seats:continue
        if get(x,64,z)!=dirt:
            fail(x,64,z,'床底')
        if get(x,63,z)in (air,water):fail(x,63,z,'虚底')
        old=bare(x,z,66,68,True)
        for k in range(65,old):
            if get(x,k,z)!=dirt:fail(x,k,z,'岸基')
        if (x,z)in stream:
            put(x,65,z,water)
            for k in range(66,old+2):put(x,k,z,air)
            if (x,z)in cap:
                put(x,67,z,stone)
                put(x,68,z,pale if 1931<=x<=1935 else dress)
        elif (x,z)in seats:
            for k in range(65,69):put(x,k,z,brick if k<68 else rough if x in (1931,1935)else pale if 1931<x<1935 else dress)
        elif old==68 and not 1927<=x<=1939:
            put(x,old+1,z,air);put(x,old,z,air);put(x,old-1,z,grass)
        else:continue
        if get(x,old+1,z)not in HERBS|{air}:fail(x,old+1,z,'植被')
        if (x,z)in cap|seats:
            for k in (69,70,71):
                if get(x,k,z)not in HERBS|{air}:fail(x,k,z,'盖顶净空')
                put(x,k,z,air)
    if sum(v==water for v in todo.values())!=570:raise ValueError('扇面湖旧岸变化')
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

"""翰林园西墙退进以南及西侧两湖之间的横口。仅接 R148 成品。
不动已交过水口、南水及两路。水片收头是本批施工界，短跨未定名。
"""
from math import ceil
from collections import deque

WALL=((2015,3308),(2015,3327),(1994,3327),(1994,3341),
      (1990,3374),(1989,3415),(1988,3472))
# 按北到南列 Z、西缘 X、东缘 X。只取两片水的西端，保留东向续作余地。
BANKS=((3370,2043,2051),(3373,2033,2060),(3379,2027,2065),
       (3388,2024,2068),(3395,2023,2074),(3402,2023,2083),(3409,2024,2085),(3415,2024,2078),
       (3425,2024,2064),(3438,2025,2058),(3451,2025,2053),
       (3466,2027,2044),(3474,2030,2040),(3479,2031,2039),
       (3487,2031,2039),(3496,2032,2042),(3510,2034,2048),(3522,2036,2053),(3531,2037,2059),(3538,2037,2069),
       (3544,2037,2081),(3550,2038,2086),(3556,2038,2084),(3560,2037,2069),
       (3563,2037,2054),(3567,2038,2045),(3572,2040,2043))
ZC=3483
STEPS=((2011,1),(2015,1),(2019,1),(2023,1),(2027,1),
       (2043,-1),(2047,-1),(2051,-1),(2055,-1),(2059,-1))
HERBS={2005,2006,2075,2077,2078,2083,2085,2088}

def wall():
    pts=[WALL[0]]
    for (x,z),(u,v)in zip(WALL,WALL[1:]):
        n=max(abs(u-x),abs(v-z))
        for k in range(1,n+1):
            i=round(x+(u-x)*k/n);j=round(z+(v-z)*k/n)
            if i!=pts[-1][0]and j!=pts[-1][1]:pts.append((i,j-1))
            pts.append((i,j))
    return pts

def pool():
    s=set()
    for (z,x,t),(v,u,w)in zip(BANKS,BANKS[1:]):
        for j in range(z,v+1):
            f=(j-z)/(v-z)
            s.update((i,j)for i in range(round(x+(u-x)*f),round(t+(w-t)*f)+1))
    return s

def near(ps):
    return {(x+i,z+j)for x,z in ps for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ps

def height(x):
    h=64
    for i,d in STEPS:
        if x<i:break
        if x==i:return h+d*.5
        h+=d
    return h

def way():
    return {(x,z)for x in range(2009,2062)for z in range(ZC-2,ZC+3)}

def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,stone,rough,ash,grass,dirt,grey,pale,slab,cap,water,plaster,tile,ridge,ridgecap,eave=map(sid,(
        'air','stone','andesite','polished_andesite','grass_block','dirt','stone_bricks',
        'smooth_stone','andesite_slab','polished_andesite_slab','water','light_gray_terracotta',
        'deepslate_tiles','deepslate_bricks','deepslate_brick_slab','deepslate_tile_slab[type=top]'))
    if water!=80:raise ValueError('核静水码')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,y,z,k):raise ValueError(('翰林园西墙南段冲突',k,x,y,z,get(x,y,z)))
    # 只依赖上一阶段。原端瓦和坡脚仍在原位，本批在挑檐下的原空气中落七格。
    for x,y,z,v in ((2015,74,3307,ridgecap),(2015,73,3307,tile),(2015,72,3307,ash),
            (2015,64,3308,grass),(2015,63,3308,dirt),(2015,72,3308,eave),
            (2014,72,3308,eave),(2016,72,3308,eave),(2029,65,3254,water),(2029,68,3254,pale)):
        if get(x,y,z)!=v:fail(x,y,z,'R148端部')
    todo={}
    def put(x,y,z,v):
        if not (1986<=x<=2090 and 3308<=z<=3576 and 63<=y<=72):raise ValueError(('越界',x,y,z))
        if z==3308 and not (x==2015 and 65<=y<=71 and get(x,y,z)==air):fail(x,y,z,'旧端瓦')
        if get(x,y,z)==v:todo.pop((x,y,z),None)
        else:todo[x,y,z]=v
    def peek(x,y,z):return todo.get((x,y,z),get(x,y,z))
    def base(x,z):
        k=next((i for i in range(65,62,-1)if get(x,i,z)==grass),None)
        if k is None:fail(x,63,z,'旧坡')
        if get(x,k-1,z)!=dirt or get(x,k-2,z)!=dirt:fail(x,k-1,z,'底床')
        return k
    # 西墙下接较低墙帽，回折中沿原树外缘缓偏。只往有实线处延伸。
    spine=set(wall())
    for x,z in spine:
        k=base(x,z)
        if z!=3308:
            for j in range(k,66):put(x,j,z,grey)
        else:put(x,65,z,grey)
        for j in range(66,70):put(x,j,z,plaster)
        put(x,70,z,ash)
        put(x,71,z,tile)
        if z>3308:put(x,72,z,ridgecap)
    shoulders={(x+i,z+j)for x,z in spine for i in range(-1,2)for j in range(-1,2)if z+j>3308}-spine
    for x,z in shoulders:put(x,70,z,eave)
    wet=pool()
    rim=near(wet)
    road=way()
    abut={(x,z)for x in (2030,2040)for z in range(3479,3488)}
    deck={(x,z)for x in range(2030,2041)for z in range(3480,3487)}
    bank={}
    for p in rim:bank[p]=66
    for x,z in road-wet:bank[x,z]=ceil(height(x))-1
    for p in abut:bank[p]=68
    q=deque(sorted(bank))
    while q:
        x,z=q.popleft();h=bank[x,z]-1
        if h<64:continue
        for t in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if t in wet or bank.get(t,0)>=h:continue
            bank[t]=h;q.append(t)
    # 沿用 Y65 水面和原土床。岸后每格至多退一层，桥头不截老路。
    fixed=wet|road|abut|rim
    for x,z in sorted(set(bank)|wet):
        k=base(x,z)
        if (x,z)in wet:h=65
        elif (x,z)in road:h=ceil(height(x))-1
        else:h=max(bank[x,z],k)
        if (x,z)not in fixed and h==k:continue
        if h<k:fail(x,k,z,'不削高地')
        for y in range(k+1,h+2):
            if get(x,y,z)not in HERBS|{air}:fail(x,y,z,'坡上树石')
            put(x,y,z,air)
        if (x,z)in wet:
            put(x,63,z,dirt);put(x,64,z,water);put(x,65,z,water)
        else:
            for y in range(k,h):put(x,y,z,dirt)
            put(x,h,z,grass)
    for x,z in road-deck:
        h=height(x)
        put(x,ceil(h)-1,z,slab if h%1 else rough if abs(z-ZC)==2 else ash if x%5==0 else pale)
    # 两岸紧口之上设短跨，以下不立水中墩。两端退坡只到草地。
    for x,z in abut:
        for y in range(64,68):put(x,y,z,grey)
        put(x,68,z,ash)
    for x,z in deck:
        if (x,z)not in abut:put(x,67,z,stone)
        put(x,68,z,ash if z in (3480,3486)or x in (2030,2040)else pale)
        if z in (3480,3486):put(x,69,z,grey if x in (2030,2040)else cap)
    for x,y,z in todo:
        if get(x,y,z)not in HERBS|{air,grass,dirt}:fail(x,y,z,'异物')
    for x,z in wet:
        if peek(x,66,z)!=air:fail(x,66,z,'净空')
    for x,z in road:
        for y in range(ceil(height(x)),ceil(height(x))+3):
            if peek(x,y,z)!=air:fail(x,y,z,'路面')
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

"""翰林园三楹西门。R145、146、147 之后一次接入。仅建西北门区。
图见三间与临水相对短跨。墙高、檐柱、板扇、素脊、平跨和岸高均为推拟。
"""
from math import ceil
from collections import deque

GATE=(2004,3255)
WALL=(((2019,3184),(2019,3197),(1999,3197),(1999,3244)),
      ((1999,3266),(1999,3293),(2015,3293),(2015,3307)))
ROAD=((1924,3263),(1968,3263),(1977,3261),(1984,3257),(1990,3255),
      (2010,3255),(2015,3254),(2051,3254))
# 逐行列 z、最西水格 x、最东水格 x，点间线性插值。
RIVER=((3198,2044,2047),(3201,2035,2051),(3204,2030,2052),
       (3207,2027,2048),(3211,2024,2040),(3217,2022,2036),
       (3228,2021,2033),(3241,2023,2033),(3250,2025,2033),
       (3258,2025,2033),(3261,2025,2036),(3266,2026,2041),
       (3274,2027,2041),(3282,2030,2043),(3285,2033,2044),(3288,2039,2041))
STEPS=((1932,-1),(1947,-1),(1962,-1),(1985,1),(1993,1),
       (2021,1),(2038,-1),(2042,-1),(2045,-1),(2048,-1),(2050,-1))
HERBS={2005,2006,2075,2077,2078,2083,2085,2088}
def line(nodes):
    out=[nodes[0]]
    for (x,z),(u,v)in zip(nodes,nodes[1:]):
        n=max(abs(u-x),abs(v-z))
        out.extend((round(x+(u-x)*k/n),round(z+(v-z)*k/n))for k in range(1,n+1))
    return out
def highway(x):
    h=69
    for i,k in STEPS:
        if x<i:break
        if x==i:return h+k*.5
        h+=k
    return h
def wet():
    area=set()
    for (z0,l,r),(z1,L,R)in zip(RIVER,RIVER[1:]):
        for z in range(z0,z1+1):
            t=(z-z0)/(z1-z0)
            for x in range(round(l+(L-l)*t),round(r+(R-r)*t)+1):area.add((x,z))
    return area
def road():
    return {(x,z+d)for x,z in line(ROAD)for d in range(-2,3)}
def wall():
    return {p for s in WALL for p in line(s)}
def near(cells):
    return {(x+i,z+j)for x,z in cells for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-cells

def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,stone,rough,ash,grass,dirt,grey,pale,slab,cap,water=map(sid,(
        'air','stone','andesite','polished_andesite','grass_block','dirt','stone_bricks',
        'smooth_stone','andesite_slab','polished_andesite_slab','water'))
    post,tie,trans,red,leaf,rail,wood,plaster,tile,ridge,ridgecap,eave,up,down,ke,kw=map(sid,(
        'stripped_dark_oak_log','stripped_dark_oak_log[axis=z]','stripped_spruce_log[axis=x]',
        'stripped_mangrove_log','mangrove_planks','stripped_mangrove_log[axis=x]','dark_oak_planks',
        'light_gray_terracotta','deepslate_tiles','deepslate_bricks','deepslate_brick_slab',
        'deepslate_tile_slab[type=top]','deepslate_tile_stairs[facing=east]',
        'deepslate_tile_stairs[facing=west]','dark_oak_stairs[half=top,facing=east]',
        'dark_oak_stairs[half=top,facing=west]'))
    if water!=80:raise ValueError('核静水码')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,y,z,k):raise ValueError(('翰林园西门前置冲突',k,x,y,z,get(x,y,z)))
    # 三批接点均只核不写。
    for x,y,z,v in ((2061,63,3758,pale),(1925,63,3750,pale),(1933,65,3598,water),
                    (1933,68,3598,pale),(1924,68,3263,pale)):
        if get(x,y,z)!=v:fail(x,y,z,'前批')
    for z in range(3261,3266):
        if get(1926,68,z)!=rough or any(get(1926,j,z)for j in (69,70,71)):
            fail(1926,68,z,'R147东肩')
    todo={}
    def put(x,y,z,t):
        if not (1927<=x<=2060 and 3176<=z<=3315 and 62<=y<=86):
            raise ValueError(('越出西门范围',x,y,z))
        if get(x,y,z)!=t:todo[x,y,z]=t
        else:todo.pop((x,y,z),None)
    def fill(x,y,z,X,Y,Z,v):
        for i in range(x,X+1):
            for j in range(y,Y+1):
                for k in range(z,Z+1):put(i,j,k,v)
    # 原路入门七十余格间随坡下行，向北稍折避实树。最后一段同门台逐级升高。
    cross=road()
    axes=wall()
    pool=wet()
    edge=near(pool)
    platform={(x,z)for x in range(1996,2013)for z in range(3243,3268)}
    deck={(x,z)for x in range(2024,2035)for z in range(3251,3258)}
    sockets={(x,z)for x in (2024,2034)for z in range(3250,3259)}
    # 门内水面沿用园水 Y65，旧低洼草地的承土仅补在岸旁和门台下。
    # 建立从岸、台、路缘逐格降低的局部坡面。旧地比坡面高时不铲平。
    bank={}
    def support(x,z,k):
        if x>=1927 and (x,z)not in pool:bank[x,z]=max(k,bank.get((x,z),0))
    for x,z in edge:support(x,z,66)
    for x,z in axes:support(x,z,65)
    for x,z in platform:support(x,z,67)
    for x,z in cross:support(x,z,ceil(highway(x))-1)
    for x,z in sockets:support(x,z,68)
    q=deque(bank)
    while q:
        x,z=q.popleft()
        h=bank[x,z]-1
        if h<64:continue
        for t in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if t[0]<1927 or t in pool or bank.get(t,0)>=h:continue
            bank[t]=h;q.append(t)
    old={}
    mandatory=platform|axes|sockets|edge
    for x,z in sorted(set(bank)|pool):
        k=next((h for h in range(68,62,-1)if get(x,h,z)==grass),None)
        if k is None:fail(x,65,z,'低坡')
        if any(get(x,j,z)!=dirt for j in (k-1,k-2)):fail(x,k-1,z,'原土')
        old[x,z]=k
        new=bank.get((x,z),65)
        if (x,z)in cross and (x,z)not in pool:new=ceil(highway(x))-1
        if (x,z)in pool:
            if k>65:fail(x,k,z,'池床高')
        elif (x,z)not in cross and k>=new and (x,z)not in mandatory:continue
        elif (x,z)not in cross:new=max(new,k)
        if abs(k-new)>5:fail(x,k,z,'原地标高')
        for y in range(k+1,max(k+1,new+1)+1):
            if get(x,y,z)not in HERBS|{air}:fail(x,y,z,'草坡上部')
            put(x,y,z,air)
        if (x,z)in pool:
            put(x,63,z,dirt);put(x,64,z,water);put(x,65,z,water)
        else:
            for y in range(k,new):put(x,y,z,dirt)
            for y in range(new+1,k+1):put(x,y,z,air)
            put(x,new,z,grass)
    # 三间门台与素墙。两端在图中折线处收方，留待园区续接。
    for x,z in sorted(axes):
        for y in range(64,67):put(x,y,z,grey)
        fill(x,67,z,x,71,z,plaster)
        put(x,72,z,ash);put(x,73,z,tile);put(x,74,z,ridgecap)
    shoulders={(x+i,z+j)for x,z in axes for i in range(-1,2)for j in range(-1,2)}-axes
    for x,z in shoulders:put(x,72,z,eave)
    for x,z in platform:
        for y in range(max(63,old[x,z]),67):put(x,y,z,grey)
        put(x,67,z,ash if z in (3243,3267)or x in (1996,2012)else rough)
    for x,z in cross:
        if x<=1926 or (x,z)in deck:continue
        h=highway(x);j=ceil(h)-1
        if (x,z)in sockets:continue
        side=(x,z-1)not in cross or (x,z+1)not in cross
        put(x,j,z,slab if h%1 else rough if side else ash if x%5==0 else pale)
    # 两山包柱，正中一间启扇。侧间留前后檐下，隔扇与门枕均收在柱网内。
    cx,cz=GATE
    for s in (-1,1):
        for k in (10,11):
            z=cz+k*s
            fill(cx-5,68,z,cx+5,69,z,grey)
            fill(cx-5,70,z,cx+5,74,z,plaster)
            fill(cx-5,75,z,cx+5,76,z,ash)
            for u in range(-5,6):
                h=81-(2*abs(u)+1)//3
                fill(cx+u,77,z,cx+u,h-1,z,grey if k==11 else plaster)
        fill(cx,68,cz+(5 if s>0 else -9),cx,74,cz+(9 if s>0 else -5),leaf)
        for k in (5,7,9):
            fill(cx,68,cz+s*k,cx,74,cz+s*k,post)
        for k in (6,8):
            for j in (69,73):put(cx,j,cz+s*k,wood)
        z=cz+s*3
        fill(cx,68,z,cx+3,74,z,leaf)
        for i in (0,3):fill(cx+i,68,z,cx+i,74,z,red)
        for j in (69,71,73):fill(cx+1,j,z,cx+2,j,z,rail)
    for x in (cx-5,cx,cx+5):
        for z in (cz-9,cz-4,cz+4,cz+9):
            put(x,68,z,ash)
            fill(x,69,z,x,74,z,red if x!=cx else post)
        fill(x,75,cz-10,x,75,cz+10,wood)
        fill(x,76,cz-10,x,76,cz+10,tie)
    for z in (cz-9,cz-4,cz+4,cz+9):
        fill(cx-4,75,z,cx-1,75,z,trans);fill(cx+1,75,z,cx+4,75,z,trans)
        put(cx-6,75,z,ke);put(cx+6,75,z,kw)
    for s in (-1,1):
        fill(cx+s*6,76,cz-10,cx+s*6,76,cz+10,tie)
        fill(cx+s*7,76,cz-11,cx+s*7,76,cz+11,eave)
        for i in range(1,7):
            x=cx+s*i;top=81-(2*i+1)//3
            fill(x,top-1,cz-9,x,top-1,cz+9,tie)
            fill(x,top,cz-11,x,top,cz+11,tile if i%3==2 else up if s<0 else down)
            for k in (-1,1):
                put(x,top,cz+k*11,ridge)
                if i==6:put(x,top-1,cz+k*11,ash)
    fill(cx,77,cz-9,cx,80,cz+9,tie)
    fill(cx,81,cz-11,cx,81,cz+11,ridge)
    fill(cx,82,cz-11,cx,82,cz+11,ridgecap)
    for s in (-1,1):put(cx,82,cz+11*s,ridge)
    # 两岸断口相向，平跨下保持明水。端石、石面、承梁与低沿不用于断代。
    for x,z in sockets:
        fill(x,64,z,x,67,z,grey)
        put(x,68,z,ash)
    for x,z in deck:
        if (x,z)not in sockets:put(x,67,z,trans)
        put(x,68,z,ash if z in (3251,3257)or x in (2024,2034)else pale)
        if z in (3251,3257):
            put(x,69,z,grey if x in (2024,2034)else cap)
    # 先拒树、成构、水面或上方障碍，再一次性写入。
    for (x,y,z),v in todo.items():
        if get(x,y,z)not in HERBS|{air,grass,dirt}:fail(x,y,z,'异物')
    for x,z in cross:
        h=ceil(highway(x))
        for y in range(h,h+3):
            if todo.get((x,y,z),get(x,y,z))!=air:fail(x,y,z,'人行净空')
    for x,z in pool:
        if todo.get((x,66,z),get(x,66,z))!=air:fail(x,66,z,'过水净空')
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

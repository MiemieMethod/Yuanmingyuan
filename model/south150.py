"""翰林园东界门位和门内短跨。按 R145 至 R149 顺序之后单次接入。
坐标独立，不接改西路、西墙及东侧绮春园外垣。小门尺度、过水做法推拟。
"""
from math import ceil
from collections import deque

CX,CZ=2281,3359
HERBS={2005,2006,2075,2077,2078,2083,2085,2088}
# 取图示近门狭段及南弯，端部供后续沿图核岸。北、南不做横堰。
BANK=((3318,2249,2252),(3323,2248,2253),(3333,2249,2254),
      (3341,2250,2256),(3349,2253,2260),(3355,2255,2261),
      (3363,2255,2261),(3369,2253,2262),(3376,2249,2260),
      (3380,2245,2257),(3384,2240,2254),(3388,2235,2250),
      (3392,2235,2244),(3396,2235,2239))
def pool():
    s=set()
    for (z,l,r),(w,u,v)in zip(BANK,BANK[1:]):
        for j in range(z,w+1):
            a=(j-z)/(w-z)
            s.update((x,j)for x in range(round(l+(u-l)*a),round(r+(v-r)*a)+1))
    return s
def near(ps):
    return {(x+i,z+j)for x,z in ps for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ps
def wall():
    return ([(CX,z)for z in range(3337,3431)if abs(z-CZ)>7]+
            [(x,3430)for x in range(CX-1,2268,-1)])
def way():
    return {(x,z)for x in range(2230,2295)for z in range(CZ-2,CZ+3)}
def height(x):
    if x>2268:return 68
    if x==2268:return 68.5
    h=65
    for k in (2233,2238,2243,2248):
        if x==k:return h+.5
        if x<k:break
        h+=1
    return h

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
    if water!=80:raise ValueError('静水码变化')
    if ox>2225 or oz>3310 or low>61 or A.shape[2]+ox<=2300 or A.shape[0]+oz<=3434 or A.shape[1]+low<=82:
        raise ValueError('请提供完整东界局部')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,y,z,k):raise ValueError(('翰林园东界冲突',k,x,y,z,get(x,y,z)))
    todo={}
    def put(x,y,z,v):
        if not (2226<=x<=2298 and 3313<=z<=3433 and 63<=y<=82):raise ValueError(('越界',x,y,z))
        if get(x,y,z)==v:todo.pop((x,y,z),None)
        else:todo[x,y,z]=v
    def fill(x,y,z,u,v,w,t):
        for i in range(x,u+1):
            for j in range(y,v+1):
                for k in range(z,w+1):put(i,j,k,t)
    def peek(x,y,z):return todo.get((x,y,z),get(x,y,z))
    wet=pool();rim=near(wet);road=way();axes=set(wall())
    platform={(x,z)for x in range(CX-6,CX+7)for z in range(CZ-8,CZ+9)}
    abut={(x,z)for x in (2254,2262)for z in range(CZ-4,CZ+5)}
    deck={(x,z)for x in range(2254,2263)for z in range(CZ-3,CZ+4)}
    bank={}
    for p in axes|rim:bank[p]=66
    for p in platform:bank[p]=67
    for p in road-wet:bank[p]=ceil(height(p[0]))-1
    for p in abut:bank[p]=68
    q=deque(sorted(bank))
    while q:
        x,z=q.popleft();h=bank[x,z]-1
        if h<64:continue
        for t in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if t not in wet and bank.get(t,0)<h:bank[t]=h;q.append(t)
    fixed=wet|road|axes|rim|platform|abut
    for x,z in sorted(set(bank)|wet):
        k=next((y for y in range(68,62,-1)if get(x,y,z)==grass),None)
        if k is None:fail(x,66,z,'原地面')
        if any(get(x,y,z)!=dirt for y in (k-1,k-2)):fail(x,k-1,z,'旧土')
        if (x,z)in wet:
            if k>66:fail(x,k,z,'水床过高')
            h=65
        else:
            h=ceil(height(x))-1 if (x,z)in road else max(k,bank[x,z])
            if (x,z)not in fixed and h==k:continue
            if h<k or h-k>4:fail(x,k,z,'不另削坡')
        for y in range(k+1,max(k,h)+2):
            if get(x,y,z)not in HERBS|{air}:fail(x,y,z,'护树')
            put(x,y,z,air)
        if (x,z)in wet:
            put(x,63,z,dirt)
            put(x,64,z,water);put(x,65,z,water)
            if k>65:put(x,66,z,air)
        else:
            for y in range(k,h):put(x,y,z,dirt)
            put(x,h,z,grass)
    # 只做图上小框所在的一段直墙和南回折。北部异色横记另议。
    for x,z in axes:
        fill(x,65,z,x,67,z,grey);fill(x,68,z,x,71,z,plaster)
        put(x,72,z,ash);put(x,73,z,tile);put(x,74,z,ridgecap)
    eaves={(x+i,z+j)for x,z in axes for i in range(-1,2)for j in range(-1,2)}-axes
    for x,z in eaves:put(x,72,z,eave)
    for x,z in platform-axes:
        put(x,66,z,grey);put(x,67,z,ash if abs(z-CZ)==8 or abs(x-CX)==6 else rough)
    for x,z in road-deck:
        h=height(x)
        put(x,ceil(h)-1,z,slab if h%1 else rough if abs(z-CZ)==2 else ash if x%5==0 else pale)
    # 小框骑墙。两山与墙头咬接，面西为园内，中间板扇朝西收起。
    for s in (-1,1):
        z=CZ+7*s
        for i in range(-4,5):
            h=79-(abs(i)+1)//2
            fill(CX+i,68,z,CX+i,69,z,grey)
            fill(CX+i,70,z,CX+i,74,z,plaster)
            fill(CX+i,75,z,CX+i,h-1,z,ash)
        for j in (4,5,6):
            fill(CX,68,CZ+j*s,CX,73,CZ+j*s,leaf if j==5 else post)
        z=CZ+s*3
        fill(CX-2,68,z,CX,73,z,leaf)
        fill(CX-2,68,z,CX-2,73,z,red)
        for y in (69,71,73):put(CX-1,y,z,rail)
    for x in (CX-4,CX,CX+4):
        for j in (-6,-3,3,6):
            put(x,68,CZ+j,ash)
            fill(x,69,CZ+j,x,73,CZ+j,post if x==CX else red)
        fill(x,74,CZ-6,x,74,CZ+6,wood)
        fill(x,75,CZ-6,x,75,CZ+6,tie)
    for j in (-6,-3,3,6):
        z=CZ+j
        fill(CX-3,74,z,CX-1,74,z,trans);fill(CX+1,74,z,CX+3,74,z,trans)
        put(CX-5,74,z,ke);put(CX+5,74,z,kw)
    for s in (-1,1):
        for i in range(1,6):
            x=CX+s*i;h=79-(i+1)//2
            fill(x,h-1,CZ-6,x,h-1,CZ+6,tie)
            fill(x,h,CZ-7,x,h,CZ+7,tile if i in (1,3) else up if s<0 else down)
            for j in (-7,7):put(x,h,CZ+j,ridge)
        fill(CX+s*6,75,CZ-7,CX+s*6,75,CZ+7,eave)
    fill(CX,76,CZ-6,CX,78,CZ+6,tie)
    fill(CX,79,CZ-7,CX,79,CZ+7,ridge)
    fill(CX,80,CZ-7,CX,80,CZ+7,ridgecap)
    for s in (-1,1):put(CX,80,CZ+s*7,ridge)
    # 下保两层原标高水位，低平盖面不附加石底，不题桥名。
    for x,z in abut:
        fill(x,64,z,x,67,z,grey)
        put(x,68,z,ash)
    for x,z in deck:
        if (x,z)not in abut:put(x,67,z,stone)
        put(x,68,z,ash if abs(z-CZ)==3 or x in (2254,2262)else pale)
        if abs(z-CZ)==3:put(x,69,z,grey if (x,z)in abut else cap)
    for x,y,z in todo:
        if get(x,y,z)not in HERBS|{air,grass,dirt}:fail(x,y,z,'旧构')
    for x,z in road:
        for y in range(ceil(height(x)),ceil(height(x))+3):
            if peek(x,y,z)!=air:fail(x,y,z,'门路净空')
    for x,z in wet:
        if peek(x,66,z)!=air:fail(x,66,z,'水面')
    for (x,y,z),v in sorted(todo.items()):
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

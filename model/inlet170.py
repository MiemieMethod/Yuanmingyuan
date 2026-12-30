"""R170 · 藻园外。样038-1来水图，保留已成高水闸及西沟两跨。"""
from math import sin,cos

# 西横水依次为 X 和南北两边的湿格。东南湾依次为 Z 和东西两边的湿格。
# 两段收浅分别止于外坡降至水面的地带以内。未刻意伸到地图边沿。
WEST = (
    (42,3659,3661), (44,3657,3664), (48,3656,3667), (51,3655,3668),
    (55,3655,3668), (59,3657,3667), (63,3657,3667), (67,3659,3668),
    (70,3659,3668), (74,3657,3667), (78,3655,3666), (82,3654,3664),
    (85,3654,3663), (89,3652,3662), (93,3651,3662)
)
SOUTH = (
    (3801,629,634), (3804,627,636), (3808,628,637), (3812,630,638),
    (3816,630,638), (3818,628,643), (3820,626,652), (3823,620,663),
    (3826,617,669), (3828,616,672), (3830,615,673), (3833,615,671),
    (3836,617,664), (3838,621,655), (3840,625,649), (3842,631,641),
    (3843,634,637)
)
# 高水闸的浅缘不动，以下逐行渐收。Y64 顺既有底部两头连接。
CHANNEL = (
    (3477,429,432), (3482,429,433), (3487,430,433), (3492,430,432),
    (3497,429,432), (3502,429,433), (3505,430,432)
)
# 只在旧翼两排首级及紧邻的岸肩收半级。远离中央铺板和原路线。
STEPS = ((3482,(418,419,441,442)), (3500,(419,420,442,443)))
TOES = ((418,3484),(418,3485),(442,3484),(419,3497),(443,3497))


def rows(curve):
    for (s,lo,hi),(t,u,v) in zip(curve,curve[1:]):
        for n in range(s,t):
            a=(n-s)/(t-s)
            yield n,round(lo+a*(u-lo)),round(hi+a*(v-hi))
    yield curve[-1]


def apply(A, low, ox=0, oz=0, book=None):
    """在岸脚、植物、旧步道落定后运行。与 studyM 不符时先停后查，不直接覆盖。"""
    from blockstates import NAME, WATER, AIR, sid
    if not (ox<=38 and oz<=3444 and ox+A.shape[2]>678 and oz+A.shape[0]>3847
            and low<=61 and low+A.shape[1]>73):
        raise ValueError('inlet170: window')
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    def need(x,y,z,*ok):
        if NAME[get(x,y,z)] not in ok:
            raise ValueError(('inlet170: context',x,y,z,NAME[get(x,y,z)],ok))

    writes={}
    def put(x,y,z,n):
        p=x,y,z
        k=sid(n)
        if p in writes and writes[p]!=k:
            raise ValueError(('inlet170: collision',p))
        if get(*p)!=k:
            writes[p]=k

    # 保护旧闸、初建低跨及沿岸树干。两个新低覆以原地面脚高 68 为准。
    for x,z in ((421,3491),(441,3491)):
        need(x,65,z,'polished_basalt')
    need(431,69,3491,'dark_oak_log')
    need(431,70,3491,'spruce_planks')
    need(375,67,3670,'dark_oak_log')
    need(99,67,3444,'dark_oak_log')
    grains=('clay','gravel','dirt','stone','sand')
    def lower(x,z):
        need(x,65,z,'water')
        need(x,64,z,'water',*grains)
        need(x,63,z,*grains)
        if get(x,64,z)!=WATER:
            need(x,63,z,'dirt')
            put(x,63,z,NAME[get(x,64,z)])
            put(x,64,z,'water')

    for z,lo,hi in rows(CHANNEL):
        for x in range(lo,hi+1):
            lower(x,z)
    for z,xx in STEPS:
        for x in xx:
            need(x,67,z,'smooth_stone')
            need(x,68,z,'air','smooth_stone_slab')
            put(x,68,z,'smooth_stone_slab[type=bottom]')
    for x,z in TOES:
        need(x,67,z,'grass_block','coarse_dirt','gravel')
        need(x,68,z,'air','andesite_slab')
        put(x,68,z,'andesite_slab[type=bottom]')

    # 图上的留白仅支持短隔。保留干地高程，用简短木覆表示过水，不附闸名。
    deck={}
    for x in range(60,63):
        for z in range(3657,3668):
            deck[x,z]='spruce_planks' if x==61 else 'dark_oak_log[axis=z]'
    for z in range(3813,3816):
        for x in range(630,639):
            deck[x,z]='spruce_planks' if z==3814 else 'dark_oak_log[axis=x]'
    seats={(x,z)for x in range(60,63)for z in (3656,3668)}
    seats.update((x,z)for x in (629,639)for z in range(3813,3816))
    wet={(x,z) for x,l,h in rows(WEST) for z in range(l,h+1)}
    wet.update((x,z)for z,l,h in rows(SOUTH)for x in range(l,h+1))
    def water(x,z):
        return (x,z) in wet or get(x,65,z)==WATER
    def bed(x,z):
        k=(x//5+z//4+round(sin(x*.47+z*.33))+(x*17+z*7)%3)%12
        return ('clay','gravel','sand','clay','gravel','stone',
                'gravel','dirt','clay','gravel','sand','clay')[k]
    shore=('dirt','grass_block','coarse_dirt','moss_block','tuff','andesite',
           'gravel','cobblestone','mossy_cobblestone','stone')
    flora=('air','grass','fern','dandelion','poppy','blue_orchid',
           'lily_of_the_valley','white_tulip','oxeye_daisy')
    # 防止重放时在未经核实的建筑上落水。不移树、不扫碰到的冠叶。
    def clear(x,z,y):
        for j in range(y,71):
            name=NAME[get(x,j,z)]
            if name.endswith('_leaves') and j>=69:
                break
            need(x,j,z,*flora,*shore)
            put(x,j,z,'air')

    for x,z in sorted(wet):
        deep=all(water(x+dx,z+dz) for dx,dz in
                 ((-3,0),(3,0),(0,-3),(0,3),(-2,-2),(-2,2),(2,2),(2,-2)))
        if get(x,65,z)==WATER:
            if deep and get(x,64,z)!=WATER:
                lower(x,z)
        else:
            for y in range(63,66):
                need(x,y,z,*shore)
            need(x,66,z,*shore)
            clear(x,z,66 if (x,z) not in deck else 68)
            put(x,65,z,'water')
            pocket=deep and 620<=x<=660 and 3821<=z<=3839 and (
                ((x-636)/15)**2+((z-3830+1.35*sin(.28*x))/5.5)**2 < 1+.13*cos(z*.55+x*.44))
            put(x,64,z,'water' if deep else bed(x,z))
            if deep:
                put(x,63,z,'water' if pocket else bed(x,z))
            if pocket:
                need(x,62,z,'dirt')
                put(x,62,z,bed(x,z))
        if (x,z) in deck:
            need(x,67,z,'grass_block','dirt','coarse_dirt','dark_oak_log','spruce_planks')
            need(x,66,z,'dirt','air')
            put(x,66,z,'air')
            put(x,67,z,deck[x,z])

    for x,z in sorted(seats):
        need(x,65,z,'dirt')
        for y in (66,67):
            need(x,y,z,*shore)
            put(x,y,z,'andesite')
        clear(x,z,68)
    # 首层岸脚只高水面一格，退一格接坡。原来较低的草坡不填高。
    def neighbors(points):
        return {(x+dx,z+dz) for x,z in points for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))}
    edge=neighbors(wet)-wet-seats
    tier=neighbors(edge)-wet-seats-edge
    for x,z in sorted(edge|tier):
        if water(x,z):
            continue
        if (x,z) in tier and NAME[get(x,66,z)] in flora:
            continue
        need(x,66,z,*shore)
        if any(NAME[get(x,y,z)].endswith(('_log','_wood')) for y in range(67,70)):
            continue
        y=66 if (x,z) in edge else 67
        if (60<=x<=62 and 3653<=z<=3671) or (625<=x<=642 and 3813<=z<=3815):
            y=67
        if NAME[get(x,y+1,z)] in flora:
            continue
        need(x,y,z,*shore)
        clear(x,z,y+1)
        foot=bed(x,z)
        put(x,y,z,('gravel' if foot=='gravel' else 'moss_block' if foot=='clay' else
                   'tuff' if foot=='stone' else 'grass_block') if y==66 else 'grass_block')
    # 沿干地到两处短隔，各借一处原有一级土坎收半级。
    for x,z in ((68,3671),(642,3814)):
        need(x,67,z,'grass_block')
        need(x+1,68,z,'grass_block')
        need(x,68,z,'air','andesite_slab')
        put(x,68,z,'andesite_slab[type=bottom]')
    for (x,y,z),block in sorted(writes.items()):
        A[z-oz,y-low,x-ox]=block
        if book is not None:
            book.append([x,y,z,block])
    return len(writes)

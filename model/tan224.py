"""R224 湖区七桥。坦东南依木板桥签，材种、跨数与踏口据地形概括。"""
# 名、定轴、两端、横距、是否南北向、上段梁区间
OLD = (
    ('坦坦荡荡西南木板桥',952,1968,2024,2,True,1980,2012),
    ('坦坦荡荡西木板桥',1904,844,900,1,False,857,891),
    ('茹古涵今西木板桥',2108,860,916,1,False,872,904),
    ('镂月开云南木桥',1644,2204,2244,2,True,2212,2236),
    ('镂月开云北木桥',1568,1948,2004,2,True,1957,1991),
    ('书院南桥',1586,1664,1688,2,True,1664,1672),
)
CASES = (('lake','坦坦荡荡东南木板桥',1074,1979),) + tuple(
    ('lake',name,c if ns else k,k if ns else c)
    for name,c,a,b,d,ns,_,_ in OLD
    for k in ((a+15,a+46) if b-a>30 else ((a+b)//2,)))


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    def axis(z):
        return 1064 + max(0,z-1972)

    def level(z):
        return 70 if 1972 <= z <= 1985 else 69

    stone = 'stone_bricks'
    half = 'spruce_slab[type=bottom,waterlogged=false]'
    tie = 'dark_oak_log[axis=x]'
    sill = 'dark_oak_log[axis=z]'
    # 北接旧土，南沿舌岸转东。半级只在原地面以上。
    for x in range(1062,1068):
        put(x,68,1968,stone)
    for x in range(1061,1068):
        put(x,68,1969,stone)
    for z in (1988,1989):
        for x in range(1078,1083):
            for y in range(67 if x <= 1080 else 68,69):
                put(x,y,z,stone)
    put(1077,68,1988,tie)
    for z,c in ((1968,1064),(1971,1064),(1986,1078),(1989,1080)):
        for x in range(c-(1 if z==1986 else 2),c+(2 if z==1986 else 3)):
            put(x,level(z)+(z in (1971,1986)),z,half)
    for x,y in ((1086,68),(1088,67)):
        put(x,y,1989,'andesite_slab[type=bottom,waterlogged=false]')
    put(1087,67,1989,stone)
    rails = set()
    for z in range(1969,1989):
        c,h = axis(z),level(z)
        for x in range(c-3,c+4):
            put(x,h,z,'spruce_planks')
        if z in (1972,1976,1984,1987):
            for x in range(c-3,c+4):
                put(x,h-1,z,tie)
            for x in (c-2,c+2):
                ground = {1062:66,1081:66}.get(x,63)
                for y in range(ground+1,h-1):
                    put(x,y,z,'spruce_log[axis=y]','water[level=0]' if y<=65 else 'air')
        elif 1970 <= z <= 1987:
            for k in {c,axis(z-1)}:
                for x in (k-2,k+2):
                    put(x,h-1,z,sill)
        rails.update(((c-3,z),(c+3,z)))
        if z >= 1973:
            rails.update(((c-3,z-1),(c+2,z)))
    for x in (1075,1079):
        put(x,68,1985,sill)
    # 斜边转角互接，升降处以高一格的端柱抱住上层横栏。
    for x,z in sorted(rails):
        h = level(z)+1
        if z in (1969,1971,1972,1976,1984,1985,1986,1988):
            put(x,h,z,'stripped_mangrove_log[axis=y]')
            if z in (1971,1986) and (x,z+1 if z==1971 else z-1) in rails:
                put(x,h+1,z,'stripped_mangrove_log[axis=y]')
        else:
            e,n,s,w = (str(pt in rails).lower() for pt in ((x+1,z),(x,z-1),(x,z+1),(x-1,z)))
            put(x,h,z,f'mangrove_fence[east={e},north={n},south={s},waterlogged=false,west={w}]')
    # 既设桥不动铺板、过水柱列和踏级。书院南桥中孔让出原航路，北孔避开原观景视线。
    for name,c,a,b,d,ns,l,r in OLD:
        for i in range(a+1,b):
            if (i-a)%8==0 or (a==1664 and i<1680):
                continue
            high = l<=i<=r
            h = 68+high+(a==1664)
            for j in (-d,d):
                t = c+j-int(a==1664 and i>1680)
                x,z = (t,i) if ns else (i,t)
                beam = sill if ns else tie
                put(x,h,z,beam)
                # 引坡低一层的枕木另加短托，梁端不与横枕斜角相触。
                heel = (a,i) in {(1968,1969),(1968,2023),(844,845),(844,891),(1948,1957),(860,861),(860,915),(1948,2003)}
                if heel or (i==l and (i-1-a)%8) or (i==r and (i+1-a)%8):
                    put(x,h-1,z,beam)
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R224 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R224 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

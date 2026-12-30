"""第68至69版 绮春园。两处可撤换推拟，独立接在终合成末段。
G964 仅嵌券上旧额。G974 保留原下廊及云溪亭，替换下廊中部罩瓦为楼板。
各处都有旧值检查。注记随牌文进入牌表，避免把推拟当作旧址确证。
"""
CASES=[('qichun','清澄秋爽旧水门',3071,2543),('qichun','栖云阁',3377,2484)]
def labels():
    return [[3071,73,2543,['','清澄秋爽','擬置','']],
            [3377,78,2478,['','棲雲閣','擬置','']]]

def gate207():
    # 券顶三格，宽高比依照片概括。仅换面心，不改拱石、压顶或水下。
    for x,b in ((3070,6),(3071,1),(3072,1)):
        yield x,73,2542,b,20941
    yield 3071,73,2543,0,4781

def pavilion207():
    # G2019 原西廊台基、柱、檐瓦及下层栏杆全留。拆旧脊，保留隔壁方亭。
    Y={}
    def put(x,y,z,n):
        Y[x,y,z]=n
    def row(x,u,y,z,n):
        for j in range(x,u+1):put(j,y,z,n)
    def col(x,y,z,h,n):
        for k in range(y,h+1):put(x,k,z,n)
    posts=(2477,2481,2486,2490)
    # 补东北角檐的承托，南端压在通往原南柱的纵梁上。
    put(3380,70,2477,11165)
    col(3380,71,2477,72,184)
    put(3380,73,2477,10324)
    for z in range(2477,2491):
        row(3374,3380,75,z,16)
        for x in (3374,3376,3380):put(x,75,z,150)
        if z in posts:row(3374,3380,75,z,148)
        for x in (3377,3378,3379):put(x,76,z,0)
        # 西面敞廊，东背板壁，南北端开明格。
        if z in (2477,2490):
            row(3374,3380,76,z,21)
            row(3374,3380,77,z,5946)
            row(3374,3380,78,z,16)
            row(3374,3380,79,z,148)
            put(3377,78,z,21)
        elif z not in posts:
            put(3374,76,z,21)
            put(3380,76,z,16)
            put(3380,77,z,5946 if z in (2478,2480,2482,2484,2487,2489) else 16)
            put(3380,78,z,16)
            put(3380,79,z,150)
        for x in (3374,3376,3380):
            if z in posts:
                col(x,76,z,78,184)
                put(x,79,z,10324)
            put(x,80,z,150)
        if z in posts:
            row(3373,3381,80,z,148)
            for x in (3373,3381):put(x,79,z,9965 if x==3373 else 9945)
        put(3374,79,z,10324 if z in posts else 150)
        # 两面挑檐，收山按旧廊瓦下檐做法。屋脊下保持梁间空腔。
        row(3376,3378,80,z,148 if z in posts else 16)
        for x in (3373,3381):
            put(x,80,z,22863)
        if z in (2479,2488):
            put(3375,80,z,148)
            put(3375,79,z,18363)
    # 梯从南向北六步。近东柱跨越一缝，移一段小雀替，保留原梁西段。
    for j in range(6):
        z=2488-j
        if j:put(3379,69+j,z,9925)
        for y in range(70+j,75 if j<2 else 77):put(3379,y,z,0)
        put(3379,70+j,z,7677)
        if j>=2:put(3378,76,z,21)
    # 梯口东南下，遮住向下敞口的南沿，保留最高一级的北出口。
    put(3379,76,2487,21);put(3378,76,2487,21)
    put(3377,78,2478,4781)
    for z in range(2476,2492):
        short=min(z-2476,2491-z)
        for x in range(3372,3383):
            j=min(x-3372,3382-x,short)
            y=81+j//2
            put(x,y,z,23358 if j%2==0 else 23274)
            if j%2==0 and j>0:put(x,y-1,z,23274)
            if j>=3:put(x,81,z,23274)
            if j>=5:put(x,82,z,23274);put(x,84,z,22863)
    for z in (2476,2491):
        for x in (3372,3382): put(x,81,z,22863);put(x,82,z,23358)
    # 坡转角下的暗枋，屋顶以整面接梁，避免只接棱角。
    for z in range(2476,2492):
        if z in (2476,2491):row(3373,3381,80,z,148)
        for x in (3372,3382):
            if z in (2476,2491):put(x,80,z,21)
    # 原屋面、脊线和梯井一缝。未列者原为空。
    def previous(x,y,z):
        if y==75 and 2477<=z<=2490 and 3375<=x<=3380:
            return 23358 if x==3375 else 23274
        if y==76 and 2477<=z<=2490 and 3377<=x<=3379:
            return 22863 if x==3378 else 23358
        if x==3379 and z==2486 and y==73:return 9965
        if x==3379 and z==2486 and y==74:return 148
        return 0
    for (x,y,z),n in sorted(Y.items()):
        o=previous(x,y,z)
        if n!=o:yield x,y,z,o,n

def apply(A,low,ox=0,oz=0):
    todo=[]
    for make in (gate207,pavilion207):
        for x,y,z,o,n in make():
            assert ox<=x<ox+A.shape[2] and oz<=z<oz+A.shape[0] and low<=y<low+A.shape[1]
            p=z-oz,y-low,x-ox
            v=int(A[p])
            if v==n:continue
            if v!=o:raise ValueError(('qichun207',x,y,z,v,o,n))
            todo.append((p,n))
    for p,n in todo:A[p]=n
    return len(todo)

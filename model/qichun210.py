"""绮春园 R210。折廊外两格和招凉榭靠砌长榻分项可撤换。"""
CASES = [
    ('qichun','皎镜涵空东廊两间小屋',2559,3173),
    ('qichun','招凉榭沿砌长榻',2182,2947),
]


def side210(x,z):
    # 展品三两格贴廊，向西两开。旧南屋另在，旧廊柱枋不动。
    for h in range(-6,7):
        v=z+h
        if h%6:
            yield x-6,70,v,11030,0
            yield x-5,70,v,11604,0
        for d in range(-4,6):
            u=x+d
            if h==-6 and -1<=d<=3:
                old=9
            else:
                old=0
            yield u,69,v,old,11165 if d==5 or abs(h)==6 else 6538
            # 东檐明窗，南北两山实砌。柱下石础，枋梁按廊架校高。
            if d==4 and h%6==0:
                for y,k in enumerate((11165,184,184,10324),70):
                    yield u,y,v,0,k
            elif abs(h)==6 and d<4:
                for y,k in enumerate((6538,9216,9216,9216),70):
                    yield u,y,v,0,k
            elif d==4:
                yield u,70,v,0,6538
                for y in (71,72):
                    yield u,y,v,0,5946 if 2<=abs(h)<=4 else 21
                yield u,73,v,0,150
            if d==4 or (-4<d<4 and h%6==0):
                yield u,74,v,0,150 if d==4 else 148
        if abs(h) in (1,5):
            for y in (70,71,72,73):
                yield x-4,y,v,0,21
        if 2<=abs(h)<=4:
            yield x-4,73,v,0,150
            yield x+3,70,v,0,11030
        if h==0:
            # 隔扇两端与贴柱短木，留内部通口。
            for d in (-4,-3,2,3):
                for y in range(70,74):
                    yield x+d,y,v,0,21 if y in (70,73)else 9216
    # 西坡借既有廊瓦边收沟。脊向南北，出檐仅一格，不压东岸。
    for h in range(-7,8):
        for d in range(-3,6):
            u,v=x+d,z+h
            b=abs(d)
            for y in range(75,78):
                if y==75 or (y==76 and b<=3) or (y==77 and b<=1):
                    if (y==75 and b==5) or (y==76 and b==3) or (y==77 and b==1):
                        k=23358
                    elif y==75 and b<=2 and abs(h)<=6:
                        k=148 if h%6==0 else 16
                    else:
                        k=23274
                    yield u,y,v,0,k
            if d==0:
                yield u,78,v,0,22863
        # 西坡脚与旧廊边半瓦相接，补齐接缝下枋。
        yield x-4,74,z+h,0,150


def daybed210(x,z):
    # 5-271 竹榻、6-213 木榻依砌长。仅一榻，深边和浅色席面示意。
    for d in range(-4,5):
        for v in (z-1,z):
            yield x+d,70,v,0,21 if d in (-4,0,4) else 11058
            yield x+d,71,v,0,16 if abs(d)==4 else 11030
    # 榻前短脚踏，不挡两山对穿。
    for d in range(-2,3):
        yield x+d,70,z+1,0,11060


def apply(A, low, ox=0, oz=0, which=None):
    changes=[]
    for j,fn in enumerate((side210,daybed210)):
        if which is not None and j!=which:
            continue
        for x,y,z,o,n in fn(*CASES[j][-2:]):
            p=z-oz,y-low,x-ox
            assert 0<=p[0]<A.shape[0] and 0<=p[1]<A.shape[1] and 0<=p[2]<A.shape[2]
            v=int(A[p])
            if v==n:
                continue
            if v!=o:
                raise ValueError(('qichun210',CASES[j][1],x,y,z,v,o,n))
            changes.append((p,n))
    for p,n in changes:
        A[p]=n
    return len(changes)

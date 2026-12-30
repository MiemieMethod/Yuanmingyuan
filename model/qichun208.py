"""绮春园第89景，样099-1侧框与旧记鼎炉的可拆复原。每件单独比对冻结格。
墙记方位取内院，开门方式为推拟。鼎位置东偏以避拜位，非门外燎炉。
"""
CASES = [
    ('qichun', '惠济祠山门东便门', 2604, 3684),
    ('qichun', '惠济祠殿东夹门', 2598, 3639),
    ('qichun', '惠济祠门内鼎炉', 2589, 3668),
    ('qichun', '河神庙门内鼎炉', 2533, 3659),
    ('qichun', '河神庙东西朵殿', 2509, 3635),
    ('qichun', '河神庙东西朵殿', 2547, 3635),
]


def south208(x, z):
    # 正门之东。保留南墙瓦脊，中开三格，薄檐压木枋，两扇朝内折。
    for i in range(-2, 3):
        u=x+i
        jamb=abs(i)==2
        yield u,69,z,6538,6541 if jamb else 0
        for y in (70,71):
            yield u,y,z,9230,184 if jamb else 0
        yield u,72,z,9230,148
        if jamb:
            for y in (69,70,71):
                yield u,y,z-1,0,22
            yield u,72,z-1,0,10324
            yield u,69,z+1,0,11090
        else:
            for dz in (-1,0,1):
                yield u,68,z+dz,9,11165 if dz==0 else 7
    for i in range(-3,4):
        for s in (-1,1):
            yield x+i,73,z+s,23358,23274
        yield x+i,74,z,23358,22863 if abs(i)==3 else 23274
    # 只做门前后几步。外接旧石道，留下一格苔面，内止院地。
    for k in (-5,-4,-3,-2,2,3,5,6):
        yield x,68,z+k,9,6 if abs(k)>2 else 7


def return208(x, z):
    # 取后厢南端短垣向正殿收口的一折。夹门窄口，原柱脚、山墙和厅檐不挖。
    yield x,69,z,6538,0
    for y in (70,71):
        yield x,y,z,9230,0
        for s in (-1,1):
            yield x,y,z+s,9230,184
    for k in (-1,0,1):
        yield x,72,z+k,9230,150
    for s in (-1,1):
        yield x+s,73,z-1,0,23274
        yield x+s,73,z,0,23358
    for k in (-1,0):
        yield x,74,z+k,0,23358
    for i in (-2,-1,0,1,2):
        yield x+i,68,z,9,11165 if i==0 else 6


def tripod208(x, z):
    # 三足、空膛、双耳。材色示铜，无火，无碑铭。
    for a in (-1,0,1):
        for b in (-1,0,1):
            yield x+a,69,z+b,0,11090 if a*b else 11165
    for a,b in ((-1,0),(1,0),(0,-1)):
        yield x+a,70,z+b,0,21919
    for k in (-1,1):
        yield x+k,71,z,0,21922
        yield x+k,72,z,0,22254
        yield x,71,z+k,0,21922
    yield x,71,z,0,7398


def aprons208(x, z):
    # 西庙朵殿既有三列踏跺。每处补阶下两进散水，不动台阶高程。
    for i in (-1,0,1):
        yield x+i,68,z+1,9,11165
        yield x+i,68,z+2,9,6
    for i in (-2,2):
        yield x+i,68,z+1,9,7
        yield x+i,69,z,0,11090


def apply(A, low, ox=0, oz=0, which=None):
    changes=[]
    for j,fn in enumerate((south208,return208,tripod208,tripod208,aprons208,aprons208)):
        if which is not None and j!=which:
            continue
        for x,y,z,o,n in fn(*CASES[j][-2:]):
            p=z-oz,y-low,x-ox
            assert 0<=p[0]<A.shape[0] and 0<=p[1]<A.shape[1] and 0<=p[2]<A.shape[2]
            v=int(A[p])
            if v==n:
                continue
            if v!=o:
                raise ValueError(('qichun208',CASES[j][1],x,y,z,v,o,n))
            changes.append((p,n))
    for p,n in changes:
        A[p]=n
    return len(changes)

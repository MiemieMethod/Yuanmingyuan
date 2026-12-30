"""若帆南溪停舟石栏、碧澜亭绨几及清旷楼庭竹。仅据 studyQ 空地及原岸，上游不改水床。"""
CASES=[('enclosure','耕云堂溪前石栏泊阶',2422,239),
       ('enclosure','碧澜亭绨几',2349,241),
       ('north','清旷楼前庭修竹',3231,250)]
# 诗注未记株数。两丛留楼中线、院门通道和西向踏地，略低于楼檐。
CANES=((3220,250,6),(3221,252,7),(3222,249,8),(3223,251,9),(3224,252,7),
       (3225,250,8),(3226,249,6),(3227,252,6),
       (3237,251,7),(3238,249,6),(3239,252,9),(3240,250,8),
       (3241,248,7),(3241,253,6),(3242,251,8),(3243,252,9),(3244,249,8),
       (3245,251,6),(3245,254,7),(3246,250,6),
       (3217,252,6),(3217,249,7),(3218,251,8),(3219,253,7))
def schedule():
    # 岸高三格。原石矶内退，北上两级，末踏用整格，站面高出水面一格。
    for x in range(2421,2424):
        yield x,68,237,6,7120
        yield x,68,238,(2353,9223,9223)[x-2421],0
        yield x,67,238,(20940,14,6)[x-2421],7120
        yield x,68,239,(20940,9223,20940)[x-2421],0
        yield x,67,239,(2353,9223,1)[x-2421],0
        yield x,66,239,(2353,9223,1)[x-2421],7
    # 西臂接岩，东臂错一格退让原路，中间不拦舟。矶侧小抱鼓。
    for x in range(2415,2431):
        if 2421<=x<=2423:continue
        z=239 if x<=2424 else 240
        post=x in (2415,2420,2424,2425,2430)
        yield x,69,z,0,7 if post else 13998
        if post:yield x,70,z,0,11102
    yield 2425,69,239,0,13998
    for x in (2420,2424):
        yield x,69,238,0,13998
    # 亭中低几，暗木两足托板，灰绨一幅，留中线与临栏余步。
    for x in range(2348,2351):
        yield x,71,241,0,11058 if x==2349 else 21
        yield x,72,241,0,10595
    for x,z,h in CANES:
        yield x,68,z,9,11
        for j in range(h):
            yield x,69+j,z,0,12815 if j==h-1 else 12814 if j==h-2 else 12812 if j==h-3 else 12810

def plan(A,low,ox=0,oz=0):
    rows=[]
    for x,y,z,b,t in schedule():
        old=int(A[z-oz,y-low,x-ox])
        if old==t:continue
        if old!=b:raise ValueError(('R227',x,y,z,b,old))
        rows.append([x,y,z,b,t])
    if rows and len(rows)!=sum(1 for _ in schedule()):raise ValueError('R227 复核部分重叠')
    return sorted(rows)

def apply(A,low,ox=0,oz=0):
    rows=plan(A,low,ox,oz)
    for x,y,z,b,t in rows:
        A[z-oz,y-low,x-ox]=t
    return len(rows)

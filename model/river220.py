"""R220  绮春园东横沟缺段与南北短跨。仅用于冻结 studyQ 的 lay62。
两端保持旧表水及纵向分流。两岸缓坡、无墩木梁和石脚为概括。
"""
from hashlib import sha256

CANAL = '绮春园东墙外横沟中段'
CROSS = '绮春园东墙外横沟中跨'
BX,BZ = 4580,3125
# X, 水带的南北分界中线（偶数宽，北起 Z-10，南止 Z+9）。
AXIS = [(4495,3125),(4500,3124),(4511,3120),(4523,3114),
        (4541,3119),(4566,3125),(4603,3125),(4645,3124),
        (4681,3126),(4718,3124),(4735,3119),(4759,3108),
        (4764,3108),(4775,3109),(4791,3121),(4801,3125),(4810,3125)]
SOIL = {1,6,9,10,11,14,112,118,2353,5798,20940,22388}
HERB = {0,2005,2006,2075,2077,2078,2083,2085,2088}
def axis():
    return {x:round(z+(t-z)*(x-u)/(v-u)) for (u,z),(v,t) in zip(AXIS,AXIS[1:]) for x in range(u,v+1)}

def band():
    return {(x,h) for x,z in axis().items() for h in range(z-10,z+10)}

def ring(points,n):
    rim=set(points)
    d={p:0 for p in rim}
    for k in range(1,n+1):
        rim={r for x,z in rim for r in ((x+1,z),(x-1,z),(x,z-1),(x,z+1)) if r not in d}
        d.update((p,k) for p in rim)
    return d

def plan(A,low,ox=0,oz=0):
    def old(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    out={}
    def setcell(x,y,z,t):
        b=old(x,y,z)
        if b not in SOIL|HERB|{80} or (b==80 and t!=80):
            raise ValueError(('横沟原位保护',x,y,z,b,t))
        if b==t:
            out.pop((x,y,z),None)
        else:
            out[x,y,z]=(b,t)
    water=band()
    edge=ring(water,12)
    inside=ring(set(edge)-water,7)
    def bed(x,z,h):
        # 不铺平底。旧床在汇口只顺接次层，表层原状。
        mat=(118,5798,118,10,5798,10,1,118,5798,112)[((x*7+z*3)^(x*z>>5))%10]
        if h<=62 and old(x,h,z) in (1,10) and (x+z)%2:mat=old(x,h,z)
        if h==64 and old(x,63,z)==9:setcell(x,63,z,10)
        setcell(x,h,z,mat)
        for y in range(h+1,66):setcell(x,y,z,80)

    middle=axis()
    for x,z in sorted(water):
        k=inside.get((x,z),8)
        if old(x,65,z)==80:
            if k>=3 and old(x,64,z)!=80:bed(x,z,63)
            continue
        # 深槽沿中段起伏，避免把原河底铺成齐平的人造面。
        dip=any((x-u)**2+13*(z-middle[x]-j)**2 < r*r
                for u,j,r in ((4511,0,13),(4560,-1,15),(4610,1,12),
                              (4668,-1,18),(4718,0,14),(4779,0,15)))
        dep=1+int(k>=3)+int(k>=6 and dip)
        bed(x,z,65-dep)
        for y in range(66,71):
            if old(x,y,z) and not (y>=69 and 180<=old(x,y,z)<=510):setcell(x,y,z,0)
    # 原状陡岸近水退台，干地低于水面处垫土，树干及其草根保留。
    roots=[(4522,3128,67),(4542,3132,66),(4760,3121,66),(4775,3125,67),(4791,3134,67)]
    for u,v,h0 in roots:
        assert old(u,h0,v)==9 and 128<=old(u,h0+1,v)<180
    for (x,z),k in sorted(edge.items()):
        if not k or x<4498 or x>4800 or old(x,65,z)==80:continue
        if abs(x-BX)<=4:continue
        h=next(i for i in range(69,61,-1) if old(x,i,z) in SOIL)
        if old(x,h+1,z) not in HERB:
            if h<65 and k<=2:raise ValueError(('根部过低',x,z))
            continue
        d=5+(x//18)%2
        if abs(x-BX)<16:d=max(d,8)
        target=65 if k<=d else 64 if k<=d+3 else 63
        top=max(h,target)
        if k<=4:top=min(top,65)
        elif k<=6:top=min(top,66)
        elif k<=8:top=min(top,67)
        # 在树根和原坡间留肩，不留下托树的孤立高柱。
        for u,v,h0 in roots:
            if abs(x-u)<=5 and abs(z-v)<=6:
                slope=h0-(abs(x-u)+abs(z-v)+1)//2
                if abs(x-u)<=2 and 0<=z-v<=6:
                    slope=max(slope,h0-1)
                top=max(top,min(slope,h))
        if top==h:continue
        for y in range(min(top,h),max(top,h)+2):
            if y>top and old(x,y,z)==0:continue
            setcell(x,y,z,0 if y>top else 9 if y==top else 10)
    # 短跨不设水中支墩。梁端抵两岸，石脚止于明水外。
    for u in range(-4,5):
        x=BX+u
        for j in range(BZ-10,BZ+10):
            if u in (-4,0,4):setcell(x,67,j,150)
            setcell(x,68,j,16)
            if abs(u)==4:setcell(x,69,j,150)
        for sign in (-1,1):
            for i in range(10):
                z=BZ+sign*(10+i)-int(sign<0)
                h=68-(i+1)//2
                for y in range(63,h+1):
                    t=10 if y<65 else 6
                    if i==0:t=6538 if y==67 else 1 if y<66 else 6
                    setcell(x,y,z,t)
                if i==0 and abs(u)==4:setcell(x,69,z,6538)
                if i%2:setcell(x,h+1,z,13998)
    return out

def pane(x,z):
    u=BX+31*round((x-BX)/31)
    v=3118+31*round((z-3118)/31)
    return (CROSS if u==BX else CANAL),u,v

# 每个窗口只记此次变化，桥台与桥面共用一个名称。
CASES=[('enclosure',CROSS if i==BX else CANAL,i,j) for j,centers in (
    (3087,(4518,4735,4766,4797)),
    (3118,range(4487,4798,31)),
    (3149,(4487,4518,4549,4580,4611,4642,4673,4704,4735,4797))) for i in centers]

def apply(A,low,ox=0,oz=0):
    import numpy as np
    if all(A[z-oz,y-low,x-ox]==v for x,y,z,v in (
        (4516,65,3116,80),(4580,68,3125,16),(4580,67,3125,150),
        (4580,65,3125,80),(4694,65,3125,80),(4775,65,3109,80),
        (4798,65,3122,80),(4576,69,3124,150))):
        return 0
    changes=plan(A,low,ox,oz)
    data=sorted((x,y,z,b,t) for (x,y,z),(b,t) in changes.items())
    digest=sha256(np.asarray(data,dtype='<i4').tobytes()).hexdigest()
    if digest!='59df5a0e2547bce40ad57d1100900c43d0cd86fa03921012d5bd0a609df179a0':
        raise ValueError(('R220 studyQ',len(data),digest))
    for x,y,z,_,t in data:
        A[z-oz,y-low,x-ox]=t
    return len(data)

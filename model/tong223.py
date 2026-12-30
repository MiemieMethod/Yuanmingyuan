"""R223 长春园澹1与含1至含3。板桥中孔合盖。东、西两处按地盘落位，单跨、做法均推拟。"""
NAMES=('西北十三孔板桥','含经堂东北溪口桥','含经堂西北斜桥','含经堂西南溪口桥')
CASES=[('changchun',NAMES[i],x,z)for i,x,z in (
    (0,4346,1829),(0,4346,1860),(0,4346,1891),(0,4346,1922),
    (1,4432,1243),(1,4463,1243),(2,4066,1285),(3,3856,1758),(3,3920,1758),
    (1,4401,1243),(1,4278,1220),(1,4226,1226),
    (2,4097,1281),(2,4092,1232),(2,4123,1221),(2,4155,1224))]
AIR='air'
PIER='stone_bricks'
ASH='polished_andesite'
PAV='smooth_stone'
DIO='polished_diorite'
SLAB='polished_diorite_slab[type=bottom,waterlogged=false]'
WALL='diorite_wall[east=none,north=low,south=low,up=false,waterlogged=false,west=none]'
XX='dark_oak_log[axis=x]'
ZZ='dark_oak_log[axis=z]'
POST='stripped_mangrove_log[axis=y]'
DECK='spruce_planks'
TRIM='dark_oak_planks'
HALF='mangrove_slab[type=bottom,waterlogged=false]'
EW='dark_oak_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
NS='dark_oak_fence[east=false,north=true,south=true,waterlogged=false,west=false]'
E='stone_brick_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'
W='stone_brick_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]'

def long223():
    # 园方969 原木栏、木枋及中孔盖板。保留原石墩、岸脚、受保护的中轴列。
    piers={1814+round(i*110/13) for i in range(14)}
    for z in range(1814,1925):
        for d in (-1,1):
            x=4346+5*d
            if z in piers:
                yield x,69,z,DIO,POST
                yield x,70,z,DIO,POST
                yield x,71,z,SLAB,HALF
            else:
                yield x,69,z,WALL,NS
                yield 4346+4*d,67,z,ASH,ZZ
            if 1865<z<1873:
                for k in range(1,5):
                    yield 4346+d*k,68,z,PAV,TRIM if z in (1866,1872)else DECK

def east223():
    # 直桥北临大湖。干岸承枕，两梢各以三石级就地收坡。现状红铁板桥不作历史依据。
    for x in range(4417,4456):
        k=min(x-4417,4455-x)
        side=E if x<4436 else W
        for dz in range(-3,4):
            z=1243+dz
            if k==0 and abs(dz)==3:continue
            if x in (4417,4418) and z<1243:yield x,67,z,AIR,PIER
            if (x==4419 and z<=1243) or (x==4453 and z>=1245):
                yield x,67,z,AIR,PIER
            if k in (1,2):
                if k==1 or x==4419 or z!=1241:
                    yield x,68,z,AIR,ASH
            if k==2:yield x,69,z,AIR,PIER
            if k>2 and (abs(dz)in (0,3) or x in (4420,4427,4436,4445,4452)):
                yield x,69,z,AIR,ZZ if x in (4420,4427,4436,4445,4452) else XX
            if 3<=k<=7 and dz in (0,-3,3):yield x,68,z,AIR,XX
            edge=abs(dz)==3
            y=68+min(k,2)
            yield x,y,z,AIR,(ASH if edge else side) if k<3 else (XX if edge else DECK)
            if edge:
                if x in (4418,4419,4427,4436,4445,4453,4454):
                    yield x,y+1,z,AIR,POST
                    yield x,y+2,z,AIR,HALF
                else:yield x,y+1,z,AIR,EW

def axis(x):
    return 1276+round((x-4052)*17/29)
def slant223():
    # 西桥图上西北至东南。顺格折，转角两格作咬合，板下不下桩。
    for z in range(1275,1278):
        if z==1277:yield 4051,68,z,AIR,ASH
        yield 4051,69,z,AIR,E
    for x in range(4052,4082):
        c=axis(x)
        turn=x>4052 and axis(x-1)<c
        left=c-3-int(turn)
        right=c+3 if x!=4081 else c+1
        for z in range(left,right+1):
            edge=z in (left,right) or (x,z)==(4080,1294) or (turn and z in (left+1,c+2))
            if x==4052 and z>=1278:yield x,67,z,AIR,PIER
            if x==4052 and z>1273:
                yield x,69,z,AIR,ASH
            if x==4081 and z<1293:
                yield x,69,z,AIR,ASH
            if x==4052 and z in (1276,1277,1278,1279):yield x,68,z,AIR,PIER
            if x==4081 and z==1289:yield x,68,z,AIR,PIER
            if x in (4052,4081):
                yield x,70,z,AIR,ASH if edge else E if x==4052 else W
            else:
                if not (z in (1294,1295) and x>=4079 or (x,z)==(4053,1273)):
                    if edge or z in (c,c-1)or x in (4053,4059,4066,4073,4080):
                        yield x,69,z,AIR,ZZ if x in (4053,4059,4066,4073,4080) else XX
                yield x,70,z,AIR,TRIM if edge else DECK
            if edge:
                post=x in (4052,4058,4064,4070,4076,4081) and z in (left,right)
                yield x,71,z,AIR,POST if post else XX
                if post:yield x,72,z,AIR,HALF

def south223():
    # 现模已有弓起桥身，保留整条桥路和券下净空。沿岸以短护石收住外露柱根。
    for x,d in ((3856,1),(3920,-1)):
        for z in (1754,1762):
            for j in range(3):
                yield x+d*j,69,z,AIR,DIO if j==0 else SLAB

def approach223():
    # 仅取高差一格的原坡脚，半石为行走折算，非复原一条新铺路。
    for x,y,z in ((4416,67,1241),(4278,67,1220),(4226,68,1226),
                  (4083,69,1289),(4094,69,1269),(4092,70,1232),(4122,70,1221),(4155,69,1224)):
        yield x,y,z,AIR,SLAB

def edits223():
    for part in (long223,east223,slant223,south223,approach223):
        yield from part()

def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    changes={}
    for x,y,z,old,new in edits223():
        key=(z-oz,y-low,x-ox)
        if not all(0<=q<r for q,r in zip(key,A.shape)):raise IndexError((x,y,z))
        value=int(A[key])
        if value==sid(new):continue
        if value!=sid(old):raise ValueError(('tong223',x,y,z,value,old))
        if key in changes:raise ValueError(('overlap',x,y,z))
        changes[key]=sid(new)
    for key,value in changes.items():A[key]=value
    return len(changes)


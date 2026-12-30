"""正觉寺山门外东行石路。样100-3、故宫Y007及展品3对读。北墙水关仍用原作。"""
from math import ceil

def road():
    knots=[(3321,3451),(3360,3450),(3400,3448),(3430,3445),(3499,3445),
           (3509,3448),(3532,3463),(3556,3476),(3570,3480)]
    return {x:round(z+(w-z)*(x-s)/(t-s)) for (s,z),(t,w) in zip(knots,knots[1:])
            for x in range(s,t+1)}

def surface(x):
    # 半宽、脚高。先桥随岸不齐，次桥沿原路两头低落的踏面接脚。
    if 3446<=x<=3498:
        d=min(x-3446,3498-x)
        w=5 if 1<=d<=4 else 4 if d in (5,6) else 3
        return w,(69,69.5,70,70,70.5,71,71,71.5,72,72,72,72.5,73)[min(d,12)]
    if 3691<=x<=3715:
        d=min(x-3691,3715-x)
        return (3 if d<4 else 2),min(67.5+d/2,71)
    return 3,69


def sites(east=True):
    for x,mid in road().items():
        w,h=surface(x)
        for z in range(mid-w,mid+w+1):
            if x==3321 and z>=3451:
                continue
            if x>=3549 and z>=(3478 if x<=3564 else 3477):
                continue
            yield x,z,mid,w,h
    if east:
        for x in range(3691,3716):
            w,h=surface(x)
            for z in range(3472-w,3473+w):
                yield x,z,3472,w,h


def apply(A,low,ox=0,oz=0,sid=None,east=True,book=None):
    if sid is None:
        from blockstates import sid
    air,water,stone,rough,dress,step,dirt,brick,pale,cap,grass,ledge=map(sid,(
        'air','water','stone','andesite','polished_andesite','andesite_slab',
        'dirt','stone_bricks','smooth_stone','stone_brick_slab','grass_block',
        'stone_brick_slab[type=top]'))
    herbs={2005,2006,2075,2077,2078,2083,2085,2088}
    bank={1,6,9,10,11,14,118,2353,20940,22388}
    bed={1,10,112,118,5798}
    # 逐排核转弯原岸，避免按方框填沟。基准是冻结版的原高和原材。
    shores=((3459,3489),(3459,3488),(3459,3487),(3459,3486),
            (3459,3486),(3457,3485),(3455,3484))
    todo={}
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def put(x,y,z,v):
        if get(x,y,z)!=v:
            todo[x,y,z]=v
    def fail(x,z):
        raise ValueError(('正觉寺东行桥路与原岸或障碍物冲突',x,z))

    # 对岸旧石路整坡成果保留。后桥西、东两台原踏面脚高均为 67。
    if east:
        for x in (3690,3716):
            for z in range(3470,3475):
                if get(x,66,z) not in (stone,rough,dress,brick,pale) or any(get(x,y,z)!=air for y in (67,68)):
                    fail(x,z)
    for x,z,mid,w,h in sites(east):
        first=3446<=x<=3498
        second=x>=3691
        edge=abs(z-mid)==w
        wet=second or (first and 3442<=z<=3448 and shores[z-3442][0]<=x<=shores[z-3442][1])
        top=ceil(h)-1
        if wet:
            y=65
            while y>=62 and get(x,y,z)==water:
                y-=1
            if y not in (62,63,64) or get(x,y,z) not in bed or get(x,66,z) not in (air,7271):
                fail(x,z)
            if any(get(x,j,z)!=air for j in range(67,77)):
                fail(x,z)
            put(x,66,z,air)
            if first:
                l,r=shores[z-3442]
                d=min(x-l,r-x)
                start=68 if d<=1 else 69 if d<=3 else 70 if d<=6 else 71
            else:
                d=min(x-3691,3715-x)
                start=67 if d<=3 else 68 if d<=6 else 69
                # 只在两端外角由旧岸横挑半块承石。保留下面的水与半格空隙。
                if d==0 and edge:
                    if get(3690 if x==3691 else 3716,66,z) not in bank|{dress,brick,pale}:
                        fail(x,z)
                    put(x,66,z,ledge)
        else:
            old=next((k for k in (68,67,66) if get(x,k,z) in bank),None)
            if (old is None or get(x,old-1,z) not in bank or get(x,65,z)==water
                or not first and (old<67 or get(x,old,z) not in (grass,rough))):
                fail(x,z)
            for y in range(old+1,top+4):
                v=get(x,y,z)
                if v!=air:
                    if v not in herbs and not (v==238 and 3400<=x<=3410 and y==71):
                        fail(x,z)
                    put(x,y,z,air)
            if old<top and get(x,old,z)==grass:
                put(x,old,z,dirt)
            start=old+1
        if not first and not second:
            put(x,68,z,brick if edge else dress if x%6==0 else pale)
            continue
        for y in range(start,top):
            put(x,y,z,brick if y==start or edge else stone)
        put(x,top,z,step if not edge and h!=int(h) else dress if edge or (x-mid)%5==0 else rough)
        if not edge or x in (3446,3498):
            continue
        post=x in (3447,3453,3459,3465,3472,3479,3485,3491,3497,3691,3695,3703,3711,3715)
        put(x,top+1,z,brick if post or h==int(h) else cap)
        if post:
            put(x,top+2,z,step)
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

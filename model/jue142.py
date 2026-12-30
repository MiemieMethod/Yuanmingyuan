"""正觉寺南垣外。故宫 Y007 和展品 3 定横石路、西偏过沟口。石券、路幅、桥坡与两端土坪推拟。"""
from math import ceil


def road():
    knots=[(3178,3468),(3197,3459),(3211,3459),(3228,3456),(3240,3454),
           (3252,3455),(3264,3451),(3273,3450),(3314,3451)]
    return {x:round(z+(w-z)*(x-s)/(t-s)) for (s,z),(t,w) in zip(knots,knots[1:])
            for x in range(s,t+1)}


def profile(z):
    d=min(z-3472,3502-z)
    if not 0<=d<=15:
        raise ValueError(z)
    width=5 if 1<=d<=3 else 4 if d==4 else 3
    # 脚面、腹底。两端平展，券顶厚两格。
    foot=(69,69.5,70,70,70.5,71,71,71,71.5,72)[min(9,d)]
    underside=None if d<6 else 68 if d<=7 else 69 if d<=10 else 70
    return width,foot,underside


def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,water,stone,rough,dress,step,dirt,trail,brick,pale,cap,grass=map(sid,(
        'air','water','stone','andesite','polished_andesite','andesite_slab',
        'dirt','coarse_dirt','stone_bricks','smooth_stone','stone_brick_slab','grass_block'))
    # 仅用于本版旧地被的白名单。先审整段，遇新建筑、树干、岸线变化时不落任何一格。
    herbs={2005,2006,2075,2077,2078,2083,2085,2088}
    bank={1,6,9,10,11,14,118,2353,20940,22388}
    todo={}
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    def put(x,y,z,v):
        if get(x,y,z)!=v:
            todo[x,y,z]=v
    def fail(x,z):
        raise ValueError(('正觉寺外沟岸路或净空变化',x,z))
    def clear(x,z,base,high):
        for y in range(base,high+1):
            v=get(x,y,z)
            if v==air:
                continue
            if v not in herbs and not (v==238 and 3499<=z<=3502 and x>=3230):
                fail(x,z)
            put(x,y,z,air)

    # 山门路原宽七格。只接西缘，原来通向北岸的铺面和石阶全部保留。
    for x,mid in road().items():
        for z in range(mid-3,mid+4):
            if x==3314 and z<3451:
                continue
            if get(x,68,z)!=grass or get(x,67,z)!=dirt:
                fail(x,z)
            clear(x,z,69,71)
            put(x,68,z,brick if abs(z-mid)==3 else dress if x%6==0 else pale)

    for z in range(3460,3506):
        bridge=3472<=z<=3502
        w,h,under=profile(z) if bridge else (2,69,None)
        top=ceil(h)-1
        for i in range(-w,w+1):
            x=3228+i
            edge=abs(i)==w
            if under is not None:
                # 留出整条外沟原水柱。浮叶不压入桥腹，水面上两至四格全净。
                bed=65
                while bed>=62 and get(x,bed,z)==water:
                    bed-=1
                if bed not in (62,63) or get(x,bed,z) not in {1,10,112,118,5798} or get(x,66,z) not in (air,7271):
                    fail(x,z)
                if any(get(x,y,z)!=air for y in range(67,76)):
                    fail(x,z)
                put(x,66,z,air)
                start=under
            else:
                old=next((y for y in (68,67,66) if get(x,y,z) in bank),None)
                if old is None or get(x,old-1,z) not in bank or get(x,65,z)==water:
                    fail(x,z)
                if z in (3477,3497) and old!=66:
                    fail(x,z)
                clear(x,z,old+1,top+3)
                start=old+1
            if not bridge:
                # 图上横路至北桥头之间留白。只按原高地接土坪，不另绘石甬路。
                if old<67:
                    fail(x,z)
                if old<68:
                    put(x,old,z,dirt)
                put(x,68,z,trail if (x+2*z)%7 else rough)
                continue
            if get(x,start-1,z)==grass:
                put(x,start-1,z,dirt)
            for y in range(start,top):
                put(x,y,z,brick if y==start or edge else stone)
            put(x,top,z,step if not edge and h!=int(h) else dress if edge or z%5==2 else rough)
            if not edge or z in (3472,3502):
                continue
            # 两侧收分，低栏仅作护边，柱头不仿今桥雕饰。
            post=z in (3473,3477,3482,3487,3492,3497,3501)
            put(x,top+1,z,brick if post or h==int(h) else cap)
            if post:
                put(x,top+2,z,step)
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

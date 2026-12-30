"""R226. Four removable crossings. All new work above water, independent per site."""
SITES = (('north', '安澜园西南汊斜桥', 2387, 474),
         ('qichun', '浩然亭东垣外北小桥', 4081, 2151),
         ('qichun', '浩然亭东垣外南小桥', 4158, 2260),
         ('qichun', '绮春园四宜书屋东北斜桥', 3085, 2460))
LAND = ((4071, 4092, 2151, 4078, 4084), (4148, 4172, 2260, 4151, 4165))


def cases(ox=0, oz=0):
    return [(a, n, x-ox, z-oz) for a,n,x,z in SITES[:3]] + [
        ('qichun', SITES[3][1], x-ox, 2460-oz) for x in (3069,3100)]


def diagonal(z):
    return 2394 - round((z-466)*13/15)


def edits(enabled=(0, 1, 2, 3)):
    # 圆四2沿唯一分布图斜线，两头收在原坡。木料、跨度和端石为可撤推拟。
    if 0 in enabled:
        for z in range(466,482):
            c=diagonal(z)
            for x in range(c-2,c+3):
                edge=abs(x-c)==2
                if z>=480 and x>=2384:
                    continue
                if z==479 and x==2385:
                    continue
                yield x,68,z,0,(7 if z in (466,481) else 150 if edge else 16)
                if (z==481 and x in (2379,2380)):
                    yield x,67,z,0,6
        for x in (2380,2381,2382):
            yield x,68,482,0,7
    # 浩3、浩4只据早样的横断方位。板下不落水中墩，双侧收木边，石肩止于干岸。
    for i,(a,b,z,lo,hi) in enumerate(LAND,1):
        if i not in enabled:
            continue
        for x in range(a,b+1):
            shore=x<lo or x>hi
            for j in range(z-2,z+3):
                edge=abs(j-z)==2
                if (i==1 and (4075<=x<=4077 or 4085<=x<=4088 or (4074==x and j<2151))
                    or i==2 and (x==4150 or 4166<=x<=4168)):
                    yield x,67,j,0,6
                old=2006 if (x,j)==(4170,2258) else 0
                yield x,68,j,old,(7 if x in (a,b,lo-1,hi+1) else 6) if shore else 148 if edge else 16
                if edge and lo-1<=x<=hi+1:
                    yield x,69,j,0,14010 if shore else 11060


    if 3 in enabled:
        # 绮四1。图圈在墙折以北、会5以南。避开东岸石墙，向东南微斜。
        # 西北、东南两端的原坡石作座。升一格，半级收两头；不以井字线定闸孔。
        for x in range(3066,3104):
            c=2455+round((x-3066)*9/37)
            for z in range(c-2,c+3):
                if (x,z) in ((3066,2453),(3103,2466)):
                    continue
                if (x==3066 and z==2457 or x==3067 and z>=2456 or x==3068 and z>=2454
                        or x==3069 and z<=2457 or x==3070 and z<=2455 or x==3071 and z==2454
                        or x==3099 and z>=2464 or x==3100 or x==3101 and z<=2465
                        or x==3102 and z<=2463):
                    yield x,67,z,0,6
                edge=abs(z-c)==2
                yield x,68,z,0,(7 if x<=3069 or x>=3100 else 148)
                if 3072<=x<=3097:
                    yield x,69,z,0,148 if edge else 16
                    if edge:
                        yield x,70,z,0,11060
                elif x in (3071,3098):
                    yield x,69,z,0,11060


def apply(A,low,ox=0,oz=0,enabled=(0,1,2,3)):
    todo=[]
    for x,y,z,old,new in edits(enabled):
        if not (0<=x-ox<A.shape[2] and 0<=z-oz<A.shape[0] and 0<=y-low<A.shape[1]):
            raise ValueError(('R226 window',x,y,z))
        cur=int(A[z-oz,y-low,x-ox])
        if cur==old:
            todo.append((x,y,z,new))
        elif cur!=new:
            raise ValueError(('R226 conflict',x,y,z,cur))
    for x,y,z,new in todo:
        A[z-oz,y-low,x-ox]=new
    return len(todo)

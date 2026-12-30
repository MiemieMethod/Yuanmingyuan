"""正觉寺东支外的纵水。studyJ 地表完成、R151 后调用，登记前。
不改旧水和老梁。只借既有的 65 水位。两处纵沟横跨、短支一跨和西界口均为概括。
"""
# (Z, 水心X, 半宽)。区间内线性取最近格。实作至故宫图南边以内，留干地收坡。
AXIS=((3594,3711,4),(3597,3710,5),(3608,3705,6),(3628,3696,6),
      (3659,3685,6),(3690,3681,5),(3717,3679,5),(3750,3679,5),
      (3805,3674,5),(3852,3672,5),(3878,3672,5),(3898,3668,5),
      (3920,3673,5),(3956,3671,5),(4015,3669,5),(4017,3669,4),(4019,3669,3))
# 盖面中心、沿沟半宽、是否支沟。支口对图 83 的短横笔。第三个远南白口不在此列。
SPANS=((3679,3743,5,False),(3672,3873,5,False),(3697,3734,2,True))
def shape():
    flow={}
    for (a,x,r),(b,u,s) in zip(AXIS,AXIS[1:]):
        for z in range(a,b+1):
            c=x+round((u-x)*(z-a)/(b-a))
            w=r+round((s-r)*(z-a)/(b-a))
            for i in range(-w,w+1):flow[c+i,z]=w-abs(i)
    for x in range(3685,3716):
        for z in range(3732,3737):
            flow[x,z]=min(2-abs(z-3734),3715-x)
    # 短支与纵沟交会的两列也随沟心取深，免在两段水床间残存横埂。
    for x in (3683,3684):flow[x,3734]=2
    # 西界只起低沿，北折的东西段只至共同可辨处。南面不接异期地块。
    rim=set()
    for z in range(3558,3752):
        for j in (z,max(3558,z-1)):rim.add((3664+round(max(3730-j,0)*.09),z))
    rim.update((x,3558)for x in range(3652,3680))
    return flow,rim

def plan(A,low,ox=0,oz=0,sid=None):
    if sid is None:
        from blockstates import sid
    if low>60 or ox>3640 or oz>3546 or A.shape[2]+ox<3735 or A.shape[1]+low<73 or A.shape[0]+oz<4035:
        raise ValueError('需含两岸、边口及南端接土的局部窗')
    air,water,g,d,stone,rough,cut,brick,half,lip=map(sid,(
        'air','water','grass_block','dirt','stone','andesite','polished_andesite',
        'stone_bricks','stone_brick_slab','stone_brick_slab[type=top]'))
    if (air,water,g,d,stone,rough,cut,brick,half,lip)!=(0,80,9,10,1,6,7,6538,11126,11124):
        raise ValueError('请核 studyJ 方块表')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,y,z,n):raise ValueError(('东支纵沟',n,x,y,z,get(x,y,z)))
    for x,z in [(i,3594)for i in range(3708,3716)]+[(i,3595)for i in range(3709,3715)]:
        if get(x,65,z)!=water or get(x,64,z)not in (1,10,112,118,5798):fail(x,65,z,'旧水与床')
    flow,rim=shape()
    # 只垫近水一带。岸面头三格 66，此后分降至 63。门前同样顺坡，不接石路。
    h={};cap={}
    def slope(x,z,r):
        for j in range(-r,r+1):
            for i in range(-r,r+1):
                dist=i*i+j*j
                if dist>r*r or z+j<3594:continue
                v=66 if dist<=10 else 65 if dist<=42 else 64
                t=x+i,z+j
                if t not in flow and z+j<=3634 and dist<=10:
                    cap[t]=min(cap.get(t,68),66 if dist<=5 else 67)
                if t not in flow and h.get(t,0)<v:h[t]=v
    for (x,z),depth in flow.items():
        if depth==0 or z in (3594,4019):slope(x,z,10)
    for x in range(3661,3673):slope(x,3743,10)
    # 绕开原树根，干侧每一格最多退一级。树干和叶均不削。
    roots=((3683,3628),(3704,3684),(3714,3713),(3658,3716),(3691,3758),
           (3685,3805),(3689,3894),(3678,3898),(3663,3920),(3661,3933),(3681,3956))
    for x,z in roots:
        for i in range(-3,4):
            for j in range(-3,4):
                p=x+i,z+j
                if p in h:h[p]=min(h[p],(65 if z==3628 else 63)+max(abs(i),abs(j)))
    todo={}
    def put(x,y,z,v):
        if get(x,y,z)!=v:todo[x,y,z]=v
        else:todo.pop((x,y,z),None)
    def val(x,y,z):return todo.get((x,y,z),get(x,y,z))
    def top(x,z):
        if get(x,60,z)!=stone:fail(x,60,z,'下层石')
        if get(x,61,z)!=d:fail(x,61,z,'下层原土')
        for y in range(62,69):
            c=get(x,y,z)
            if c==d:continue
            if c in (g,6,11,118,20940,22388):return y
            fail(x,y,z,'原地表')
        fail(x,68,z,'地表超高')
    def clear(x,y,z):
        for j in range(y+1,70):
            v=get(x,j,z)
            if v==air:break
            if v in (2005,2006,2075,2077,2078,2083,2085,2088)or (v==5799 and (x,z)==(3711,3596)):
                put(x,j,z,air)
            else:break
    for (x,z),depth in sorted(flow.items()):
        if get(x,65,z)==water:
            if z>3595 or get(x,64,z)not in (1,10,112,118,5798):fail(x,65,z,'异水')
            continue
        y=top(x,z)
        if y<63:fail(x,y,z,'底床')
        clear(x,y,z)
        for j in range(y+1,68):
            if val(x,j,z):fail(x,j,z,'水上空间')
        if get(x,68,z)not in (0,9,2005,2006,2075,2077,2078,2083,2085,2088,5799,294,350,462,378,490,266,238):
            fail(x,68,z,'树冠下异物')
        bed=63 if depth>=2 and z<4018 else 64
        # 河床保持石基层与两层及以上承土，边浅心深。118 砾、5798 黏土、112 沙沿用原床。
        if y<bed:put(x,y,z,d)
        put(x,bed,z,(118,5798,118,d,112,5798,118)[(x*31+z*43+x*z)%7])
        for j in range(bed+1,66):put(x,j,z,water)
        for j in range(66,y+1):put(x,j,z,air)
    for (x,z),goal in sorted(h.items()):
        if z<=3595 and get(x,65,z)==water:continue
        y=top(x,z)
        if y>cap.get((x,z),68):
            target=cap[x,z]
            clear(x,y,z)
            put(x,target,z,g)
            for j in range(target+1,y+1):put(x,j,z,air)
            continue
        if y>=goal:continue
        clear(x,y,z)
        for j in range(y+1,goal+1):
            if val(x,j,z):fail(x,j,z,'岸上有物')
        for j in range(y,goal):put(x,j,z,d)
        put(x,goal,z,g if goal!=66 or (x*7+z*5)%13>1 else (118 if x%2 else 11))
    # 地界仅留一层低边和一口，两座方脚间留五格，不拟门屋。
    for x,z in sorted(rim):
        y=max(top(x,z),h.get((x,z),0))
        clear(x,top(x,z),z)
        if val(x,y+1,z):fail(x,y+1,z,'西界')
        put(x,y,z,stone)
        if abs(z-3743)>2:put(x,y+1,z,rough if (x+z)%5 else stone)
    for z in (3740,3746):
        for x in (3663,3664):
            if val(x,66,z)not in (g,11,118,stone):fail(x,66,z,'门脚承土')
            if any(val(x,j,z)for j in (68,69,70)):fail(x,68,z,'西口净空')
            for j,v in enumerate((brick,brick,cut,half),66):put(x,j,z,v)
    for cx,cz,w,branch in SPANS:
        for i in range(-w-1,w+2):
            k=w+1-abs(i)
            r=1 if branch or k>1 else 2
            for j in range(-r,r+1):
                x,z=(cx+j,cz+i)if branch else(cx+i,cz+j)
                if any(val(x,y,z)for y in range(67,72)):fail(x,67,z,'横跨净空')
                if k==0:
                    if val(x,66,z)not in (g,11,118) or val(x,65,z)!=d:fail(x,66,z,'肩土')
                    put(x,66,z,brick);put(x,67,z,half)
                else:
                    if val(x,65,z)!=water or val(x,66,z)!=air:fail(x,65,z,'梁下水路')
                    if k==1:put(x,66,z,lip)
                    put(x,67,z,rough if abs(j)==r else cut if k==1 else stone)
    # 未识别的建筑、题签、木料不得被覆盖。后值检查在写入之前。
    for x,y,z in todo:
        if get(x,y,z) not in (0,9,10,6,11,118,20940,22388,2005,2006,2075,2077,2078,2083,2085,2088,5799):
            fail(x,y,z,'冲突')
    return todo

def apply(A,low,ox=0,oz=0,sid=None,book=None):
    todo=plan(A,low,ox,oz,sid)
    for (x,y,z),v in sorted(todo.items()):
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)

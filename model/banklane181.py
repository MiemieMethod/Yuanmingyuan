"""绮春园南垣外。道光两图桥南向东分路，沿冻结地势续出两侧界脚。"""
def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    if ox>2350 or oz>3863 or A.shape[0]+oz<4092 or A.shape[2]+ox<2741 or low>63 or A.shape[1]+low<72:
        raise ValueError('banklane181: 冻结底窗口不足')
    turf,dirt,soil,grit,earth,slab,stone,step,air=map(sid,(
        'grass_block','dirt','coarse_dirt','gravel','packed_mud','mud_brick_slab',
        'andesite','andesite_slab','air'))
    soft={air,*map(sid,('grass','fern','blue_orchid','dandelion','white_tulip','lily_of_the_valley'))}
    pending={}
    def index(x,y,z):
        return z-oz,y-low,x-ox
    marks=((2428,68,3890),(2428,64,3956),(2494,64,4035),(2468,64,4018))
    done=[A[index(*p)]==i for p,i in zip(marks,(soil,step,step,sid('brick_slab')))]
    if all(done):return 0
    if any(done):raise ValueError('banklane181: partial overlay')
    def plan(x,y,z,to):
        key=index(x,y,z)
        if key in pending and pending[key]!=to:raise ValueError(('duplicate',x,y,z))
        if A[key]!=to:pending[key]=to
    def top(x,z):
        for y in range(68,62,-1):
            if A[index(x,y,z)]==turf:
                if A[index(x,y+1,z)] not in soft:raise ValueError(('tree',x,y,z))
                return y
        raise ValueError(('surface',x,z))
    def path(x,z,edge=False,tread=False):
        h=top(x,z)
        value=(soil,soil,grit,soil,earth,soil,soil,earth,grit)[(x*x+z*7+x*z)%9]
        if edge:value=soil if (x+z)%4 else grit
        plan(x,h,z,stone if tread else value)
        plan(x,h+1,z,step if tread else air)
    # 旧碎石止于3889，偏东绕3898的树干。南段贴坡的五道落差保留原高差。
    for z in range(3890,4089):
        c=2428 if z<3892 or z>=3951 else 2429 if z<3894 or z>=3902 else 2430
        half=1 if z>4083 else 2
        for j in range(-half,half+1):
            x=c+j
            if (x==2428 and 3896<=z<=3900) or (x==2426 and 3975<=z<=3983) or (x<=2427 and 4077<=z<=4083):continue
            if z>4085 and abs(j) and (x+z)%2:continue
            path(x,z,abs(j)==half,z in (3904,3917,3930,3943,3956))
    # 东侧两界之间接入草土支路。东段收于本次据图范围，保留土坡，不把夹地铺满。
    for x in range(2431,2741):
        for z in (4036,4037,4038):
            if x>2734 and z!=4037 and (x+z)%3:continue
            path(x,z,z!=4037)
    for x in (2493,2494,2495):
        path(x,4035,tread=True)
    # 沿原矮基接出，坡变时让高列只留地脚，与低侧露头相贴。
    def bank(line,cap,level):
        tt=[top(x,z) for x,z in line]
        for i,((x,z),h) in enumerate(zip(line,tt)):
            toe=min(tt[max(i-1,0):i+2])
            plan(x,h,z,earth)
            if toe<h:plan(x,h-1,z,earth)
            if level(x,z) or h>toe:plan(x,h+1,z,air)
            else:plan(x,h+1,z,cap)
    bank([(2384,z) for z in range(3895,4089)],slab,lambda x,z:z>=4086)
    bank([(2468,z) for z in range(3895,4019)]+[(x,4018) for x in range(2469,2741)],
         sid('brick_slab'),lambda x,z:x>=2738 or 2700<=x<=2710)
    bank([(2468,z) for z in range(4088,4055,-1)]+[(x,4056) for x in range(2469,2741)],
         sid('brick_slab'),lambda x,z:z>=4086 or x>=2738)
    bank([(x,3863) for x in range(2537,2613)]+[(x,3864) for x in range(2612,2689)]+
         [(x,3865) for x in range(2688,2741)],sid('brick_slab'),lambda x,z:x>=2738)
    # 书00005462 西长、东北短而中段东鼓、东南只取北梢。由两侧原土肩向外退让树脚。
    def shoulder(pairs):
        cover={}
        for (z0,l0,r0),(z1,l1,r1) in zip(pairs,pairs[1:]):
            for z in range(z0,z1):
                a=(z-z0)/(z1-z0)
                left=round(l0+(l1-l0)*a)
                right=round(r0+(r1-r0)*a)
                for x in range(left,right+1):
                    h=next((j for j in range(67,62,-1) if A[index(x,j,z)]==turf),None)
                    if h is None or any(A[index(x,j,z)] not in soft for j in range(h+1,h+4)):continue
                    deep=min(x-left,right-x,z-pairs[0][0],pairs[-1][0]-z)>4
                    cover[x,z]=[h,1+int(deep and h<=64)]
        # 与原坡相接处只收本次加土，四邻落差不超过一格。
        for _ in range(3):
            for (x,z),(h,d) in cover.items():
                for i,j in ((-1,0),(1,0),(0,-1),(0,1)):
                    n=cover.get((x+i,z+j))
                    roof=sum(n) if n else next(k for k in range(68,62,-1)
                                               if A[index(x+i,k,z+j)]==turf)
                    d=min(d,max(0,roof+1-h))
                cover[x,z][1]=d
        for (x,z),(h,d) in cover.items():
            if not d:continue
            plan(x,h,z,dirt)
            if d==2:plan(x,h+1,z,dirt)
            plan(x,h+d,z,turf)
    shoulder([(3932,2368,2369),(3936,2363,2374),(3950,2359,2373),
              (3962,2365,2371),(3977,2361,2380),(3990,2363,2379),
              (4006,2365,2376),(4020,2361,2379),(4035,2364,2378),
              (4050,2363,2373),(4071,2367,2376),(4088,2370,2371)])
    shoulder([(3916,2476,2477),(3921,2473,2481),(3931,2474,2483),
              (3946,2472,2481),(3956,2473,2486),(3960,2471,2493),
              (3970,2472,2495),(3978,2472,2488),(3983,2471,2480),
              (3996,2472,2484),(4003,2473,2482),(4009,2476,2477)])
    shoulder([(4070,2479,2480),(4076,2475,2485),(4086,2474,2483),(4091,2477,2479)])
    for k,v in pending.items():A[k]=v
    return len(pending)

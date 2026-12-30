"""第九十六景。样101-1院界与池台，非同治重修的双廊。"""
def blocks():
    # 后山东尽处小框开在南北隔线上。隔墙接旧两横墙，西面出短檐。
    # 原有山脚及口内三格地坪全留，不另伸院、置额或割开北总墙。
    for z in range(2490,2512):
        side=abs(z-2498)
        if side>2:
            if z not in (2490,2507):
                yield 2670,69,z,0,6538
            for y in (70,71,72):
                yield 2670,y,z,0,9216
        elif side==2:
            for x in (2669,2670):
                yield x,69,z,0,11165
                for y in (70,71):
                    yield x,y,z,0,184
                yield x,72,z,0,148
        else:
            for x in (2669,2670):
                yield x,72,z,0,150
        yield 2670,73,z,23358 if z==2511 else 0,23274
        yield 2670,74,z,0,23358
        if side<=2:
            yield 2669,73,z,0,23274
            for x in (2668,2671):
                yield x,73,z,0,23358

    # 图100后殿西北角横隔。Z2512 外墙口之南另有一口，留原有出入轴。
    for x in range(2555,2577):
        d=abs(x-2565)
        if d>2:
            if x not in (2555,2576):
                yield x,69,2539,0,6538
            for y in range(71 if x==2576 else 70,73):
                yield x,y,2539,0,9216
        elif d==2:
            yield x,69,2539,0,11165
            for y in (70,71):
                yield x,y,2539,0,184
            yield x,72,2539,0,148
        else:
            yield x,72,2539,0,148
        if x!=2555:
            yield x,73,2539,0,23274
            yield x,74,2539,0,23358
        if d<=2:
            for z in (2538,2540):
                yield x,73,z,0,23358

    # 前后殿间西短墙。原有两头台明不动。留平口接穿堂西阶。
    x=2577
    for z in range(2563,2582):
        span=abs(z-2572)
        if span<=1:
            yield x,68,z,9,11165
            yield x,73,z,0,150
        elif span==2:
            yield x,69,z,0,11165
            for y in range(70,74):
                yield x,y,z,0,184
        else:
            if span<9:
                yield x,69,z,0,6538
                yield x,70,z,0,6538
            for y in range(71,74):
                yield x,y,z,0,9216
        yield x,74,z,0,23274
        yield x,75,z,0,23358
        if span<=3:
            for p in (-1,1):
                yield x+p,74,z,0,23358
                if span==2:
                    yield x+p,73,z,0,148
    # 东侧在图100朱线较浅，中部有折，重绘图未作整墙。
    # 只齐地标明此段界线，不据此添门楼或堵住通向馆前的地面。
    for z in range(2564,2581):
        yield 2631,68,z,9,6538 if abs(z-2572)>1 else 7
    # 凸台两肩按图100相对前殿柱距归到23格，最外各半级收边。
    # 只添干地上的石面、托石，原轴踏步和水下不延长。
    for d in (-1,1):
        for i in (9,10,11):
            x=2604+d*i
            for z in range(2618,2624):
                if i>=10 and z>=2622:
                    yield x,68,z,0,6538
                yield x,69,z,0,11090 if i==11 else 11165


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R200 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R200 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

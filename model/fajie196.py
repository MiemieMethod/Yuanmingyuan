"""R196 绮春园庄严法界。供 studyQ 的 lay62 调用，只改二殿后枋、北角檐和西壁短框。"""



def _north(x0,side,n):
    # Y007 方角墙脚保留，按展品三角线在内檐悬挑，西收小，东收大。
    # 内角第一排接实墙，内排贴着外排。脚面以上至少留出三格。
    for d in range(1,n+1):
        for s in range(1,n+3-d):
            x,z=x0+side*d,2620+s
            if d+s<=n+1:
                if d==1 or s==1:
                    yield x,72,z,0,9230
                    yield x,73,z,11102,537
                else:
                    yield x,73,z,0,537
            elif min(d,s)>1:
                yield x,73,z,0,11102



def blocks():
    yield from _north(3460,1,1)
    yield from _north(3508,-1,3)
    # 西边墙内凸小框。只做倚墙短罩，保留整道墙脚和墙心，不推断能出寺。
    for z in range(2638,2647):
        d=abs(z-2642)
        if d<=3:
            if d==3:
                yield 3460,69,z,6538,11165
                for y in range(70,73):
                    yield 3460,y,z,9230,184
            yield 3460,73,z,537,150
            if d>=2:
                yield 3461,72,z,0,11058 if d==2 else 21
        yield 3461,73,z,11102,537
        yield 3460,74,z,11102,537
        yield 3461,74,z,0,11102
        yield 3462,73,z,0,11102
        if d<=3:
            yield 3460,75,z,0,537
            if d==3:
                yield 3460,76,z,0,11102
        else:
            yield 3460,75,z,0,11102
    # 五间各排对穿柱间，在北槛上补一线木枋，与各自前檐同材。
    for z in (2626,2662):
        for x in range(3466,3503):
            if x not in (3472,3479,3489,3496):
                yield x,80,z,0,183



def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R196 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R196 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

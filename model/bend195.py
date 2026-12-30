"""R195 七孔闸外。南折支流东岸接原浅滩，沿两向干岸各露两格坡石。"""
AIR, DIRT, WATER, SLAB = 0, 10, 80, 13998

# 从北面 Z811 沿东岸向南读。扩浅滩的范围按旧岸截线内插，床料取邻格种类。
ROWS = (
    ((1,20940,6,1,118,14,6,14), (5798,118,118,10,5798,112,118,118)),
    ((20940,20940,1,2353,6), (5798,5798,118,112,118)),
    ((6,118,6), (118,5798,10)),
    ((22388,20940), (118,118)),
    ((1,22388), (112,5798)),
    ((118,), (118,)),
    ((6,), (10,)),
    ((6,), (5798,)),
)
TOES = ((5152,814,20940,0,1,20940),(5153,814,20940,0,1,6),
        (5146,817,20940,1,0,20940),(5146,818,14,1,0,20940))


def edits():
    for z, (tops, bed) in enumerate(ROWS,811):
        for x, (t, b) in enumerate(zip(tops,bed),5143):
            if b != DIRT:
                yield x,64,z,DIRT,b
            yield x,65,z,DIRT,WATER
            yield x,66,z,t,AIR
    for x,z,*_ in TOES:
        yield x,67,z,AIR,SLAB


def apply(A, low, ox=0, oz=0):
    """只改东岸原石角。碰到他批或新底变动，在任何写入前报坐标。"""
    def test(x,y,z,*ok):
        k = (z-oz,y-low,x-ox)
        if not all(0 <= p < n for p,n in zip(k,A.shape)):
            raise IndexError(('R195 裁框',x,y,z))
        v = int(A[k])
        if v not in ok:
            raise ValueError(('R195 折水口异动',x,y,z,v,ok))
        return v

    for z,(tops,bed) in enumerate(ROWS,811):
        test(5142,65,z,WATER)
        for x,b in enumerate(bed,5143):
            test(x,65,810,WATER)
            test(x,63,z,DIRT)
            if b == DIRT:
                test(x,64,z,DIRT)
            for y in (67,68,69):
                test(x,y,z,AIR)
    for x,z,t,dx,dz,u in TOES:
        test(x,66,z,t)
        test(x+dx,67,z+dz,u)
        for y in (68,69,70):
            test(x,y,z,AIR)
    plan = list(edits())
    count = sum(test(x,y,z,r,s)==s for x,y,z,r,s in plan)
    if count == len(plan):
        return 0
    if count:
        raise ValueError('R195 折水口仅有部分写入，请核合稿')
    for x,y,z,_,s in plan:
        A[z-oz,y-low,x-ox] = s
    return len(plan)

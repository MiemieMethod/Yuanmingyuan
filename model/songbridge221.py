"""R221 松风萝月。松1在临湖楼北汊，松2已由 G2002 承接。
梁板、低缘和两岸落脚为推拟。避开既有楼后曲丘，不更动水、河床或旧路。
"""
NAME = '北岸临湖楼背汊短桥'
CASES = [('qichun', NAME, 3451, 2131)]


def plan(A, low, ox=0, oz=0):
    def get(x,y,z):
        return int(A[z-oz, y-low, x-ox])
    delta = {}
    def put(x,y,z,t):
        k = get(x,y,z)
        if k == t:
            return
        if (x,y,z) in delta or k not in (0,6,9,10,11,118,2005,2006,20940,22388):
            raise ValueError(('R221 松1原格',x,y,z,k,t))
        delta[x,y,z] = (k,t)

    for x in range(3449,3454):
        rim = x in (3449,3453)
        # 两端水线各错一格，顺旧水际，桥头抵岸。两梁座均在明水外。
        for z in range(2127,2137):
            if get(x,65,z)==80:
                if get(x,66,z) or get(x,67,z):
                    raise ValueError(('R221 水上有物',x,z))
            elif not (z==2136 and x<3451 or z==2127 and x>3451):
                raise ValueError(('R221 水口变化',x,z))
            else:
                put(x,66,z,1)
                put(x,67,z,6)
            if x%2:
                put(x,68,z,150)
            elif (x,z) in ((3450,2136),(3452,2127)):
                put(x,68,z,6)
            put(x,69,z,150 if rim else 16)
            if rim:
                put(x,70,z,150)
        for seat,step in ((2126,-1),(2137,1)):
            for i in range(5):
                z = seat+step*i
                if get(x,65,z)!=10:
                    raise ValueError(('R221 桥脚失地',x,z))
                if not i:
                    put(x,66,z,1)
                    put(x,67,z,6)
                    put(x,68,z,6538)
                    put(x,69,z,6)
                    if rim:
                        put(x,70,z,149)
                        put(x,71,z,11060)
                else:
                    put(x,66,z,10)
                    put(x,67,z,6 if i<=2 or rim else 10)
                    put(x,68,z,6538 if rim or i==1 else 6)
                    if i==1:
                        put(x,69,z,6)
                    if i==2:
                        put(x,69,z,13998)
    # 岸接楼后平路，补南脚三处一格凹口，不入曲丘。
    for x in (3450,3451,3452):
        if x!=3451:put(x,67,2142,10)
        put(x,68,2142,6)
    return sorted((x,y,z,k,t) for (x,y,z),(k,t) in delta.items())


def apply(A, low, ox=0, oz=0):
    from hashlib import sha256
    import numpy as np
    changes=plan(A,low,ox,oz)
    if not changes:
        return 0
    if sha256(np.asarray(changes,dtype='<i4').tobytes()).hexdigest()!='2e7dfb7016691db034412db9ac78e51ed9649cc218c1e6acf7be1c908aced439':
        raise ValueError('R221 松1桥位与冻结底有异，请核 cells.json')
    for x,y,z,old,new in changes:
        A[z-oz,y-low,x-ox]=new
    return len(changes)

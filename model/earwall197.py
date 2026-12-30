"""R197 吉祥所东耳房。按样002-12收东山及西北转角，沿用背廊既有通口。"""
def blocks():
    for z0 in (2412,2377):  # 南起一、二院。近山两院另式。
        for z in range(z0+2,z0+5):
            # 东山留原台沿与上枋，续接北邻一格的墙身。
            yield 1669,70,z,0,14
            yield 1669,71,z,0,9216
            yield 1669,72,z,0,9216
            yield 1669,73,z,11028,9216
        for x in (1664,1665):
            # 两山交接处抵至内柱，1667 仍可出背廊。
            yield x,70,z0,0,14
            yield x,71,z0,0,9216
            yield x,72,z0,0,9216

def apply(A,LOW,x0=0,z0=0):
    pending = []
    for x,y,z,old,new in blocks():
        ijk = (z-z0,y-LOW,x-x0)
        v = int(A[ijk])
        if v==new:
            continue
        if v!=old:
            raise ValueError(('吉祥所东耳房',x,y,z,v,old))
        pending.append((ijk,new))
    for ijk,v in pending:
        A[ijk]=v
    return len(pending)

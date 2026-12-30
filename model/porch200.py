"""洞天深处横溪东板桥南。东值房北折小屋，既有 G92 内收山。"""


def blocks():
    # 图119小屋西侧厚线。补足粉墙与木枋之间的六个缺格。
    for z in range(2382,2386):
        yield 1821,74,z,0,135
    for z in (2383,2384):
        yield 1821,75,z,0,9216

    # 延至现有挑出的一格，北端压在过道顶，南端接前枋。
    for z in range(2381,2387):
        yield 1820,74,z,0,133 if z in (2381,2386) else 135

    # 门两旁原柱向北束梁，梁上垫木承接原脊下两行瓦。
    for x in (1823,1827):
        for z in range(2382,2386):
            yield x,74,z,0,135
        for z in (2383,2384):
            yield x,75,z,0,16


def apply(A,LOW,x0=0,z0=0):
    pending = []
    for x,y,z,old,new in blocks():
        ijk = (z-z0,y-LOW,x-x0)
        if not all(0 <= i < n for i, n in zip(ijk, A.shape)):
            raise ValueError(('东板桥南东值房北折小屋范围不足', x,y,z))
        v = int(A[ijk])
        if v==new:
            continue
        if v!=old:
            raise ValueError(('东板桥南东值房北折小屋',x,y,z,v,old))
        pending.append((ijk,new))
    for ijk,v in pending:
        A[ijk]=v
    return len(pending)

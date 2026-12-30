"""翰林园西垣南折 · R173。图证见 method.md，山高与两端散踏为推拟。
仅核 studyM 局部原格，沿用 south149 的墙身及石色，纬向留口不加门。
"""
from math import floor

# z、岗底两边、脊高（相对原草皮）。以两边水口和旧墙为准，保留岸脚。
NORTH = ((3336, 2001, 2004, 1), (3341, 1999, 2013, 2),
         (3348, 1998, 2016, 3), (3354, 1997, 2013, 3),
         (3363, 1996, 2010, 2), (3373, 1998, 2009, 2),
         (3383, 2000, 2011, 3), (3393, 1998, 2013, 3),
         (3404, 1995, 2010, 2), (3413, 1996, 2009, 3),
         (3421, 1998, 2008, 2), (3432, 1996, 2011, 3),
         (3443, 1999, 2012, 3), (3451, 2001, 2011, 2),
         (3459, 2001, 2014, 3), (3465, 2005, 2017, 2),
         (3472, 2010, 2019, 2), (3476, 2015, 2018, 1))
SOUTH = ((3490, 2003, 2009, 1), (3494, 1997, 2014, 2),
         (3498, 1992, 2020, 2), (3503, 1991, 2022, 3),
         (3510, 1992, 2021, 3), (3515, 1994, 2024, 3),
         (3519, 1993, 2020, 2), (3523, 1993, 2010, 2),
         (3529, 1994, 2002, 2), (3536, 1994, 1997, 1))
ROOTS = ((1997, 3383), (1998, 3447), (2003, 3359), (2011, 3419), (2007, 3526))


def heights():
    # 先取断面，再收坡。树根、岸坡和中央横口为零高边界。
    m = {}
    for chain in (NORTH, SOUTH):
        for a, b in zip(chain, chain[1:]):
            for z in range(a[0], b[0]+1):
                u = (z-a[0])/(b[0]-a[0])
                lo, hi, h = (i+(j-i)*u for i, j in zip(a[1:], b[1:]))
                for x in range(round(lo), round(hi)+1):
                    d = (x-(lo+hi)/2)/((hi-lo)/2+1)
                    t = max(1, floor(h*(1-d*d)+0.45))
                    t = min(t, min(max(abs(x-i), abs(z-j)) for i,j in ROOTS))
                    if t:
                        m[x,z] = t
    for _ in range(3):
        m = {(x,z):min(t,1+m.get((x+1,z),0),1+m.get((x-1,z),0),
                       1+m.get((x,z+1),0),1+m.get((x,z-1),0)) for (x,z),t in m.items()}
    return m


def blocks(A, low, ox=0, oz=0):
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    # 原草花随土面上移，保留树木。初稿与已完成的列均可复查。
    for (x,z), h in sorted(heights().items()):
        raised = get(x,63,z)==10 and get(x,63+h,z)==9
        top = get(x,64+h if raised else 64,z)
        if top not in (0,2005,2006,2075,2077,2078,2083,2085,2088):
            raise ValueError(('hanlin173 herb', x,z,top))
        yield x,63,z,9,10
        for dy in range(1,h+1):
            yield x,63+dy,z,top if dy==1 else 0,9 if dy==h else 10
        if top:
            yield x,64+h,z,0,top
    # 取道光图到纸边可见的五格西返，不按示意图长边封堵岗口。
    for x in range(1983,1988):
        for y,new in enumerate((6538,6538,9224,9224,9224,9224,7,23274,23769),64):
            old = 9 if y==64 else 23356 if (x,y)==(1987,70) else 0
            yield x,y,3472,old,new
    for x in range(1982,1987):
        for z in (3471,3472,3473):
            if z!=3472 or x==1982:
                yield x,70,z,0,23356
    # 仅两道已有一格坡坎加薄石。旧西门硬路和桥前横路不延铺。
    for x in (1982,1983):
        yield x,65,3261,0,13998
    for z in (3482,3483,3484):
        yield 1989,64,z,0,13998


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks(A, low, ox, oz):
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('hanlin173 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('hanlin173 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)

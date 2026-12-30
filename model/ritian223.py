"""日天琳宇两处东水口、一道西南斜渡。仅写 studyQ 的空格。"""
CASES = [('west', '日天琳宇西南斜桥', 496, 993),
         ('west', '濂溪乐处西河北桥', 843, 908),
         ('west', '濂溪乐处西河南桥', 838, 990)]

# 南北两端顺土岸承台。每位为本列起砌脚高减66，6处原坪已平桥面。
LAND = {976: '33445566', 977: '23334455', 978: '11233344', 979: '2112233',
        1001: '54433221', 1002: '5544332', 1003: '66554433'}
STEPS = ((534,69,938,13652), (533,70,948,13672), (530,71,958,13652),
         (530,72,965,13652), (528,73,975,13672), (524,74,975,13672),
         (520,74,975,13692), (516,73,975,13692), (512,72,975,13692))
POLES = ((843,908,9), (838,990,10))


def center(z):
    return 496 - round(.7*(z-993))


def sides(z):
    return center(z)-3, center(z-1)+3


def edits223():
    # 样1196及1203定分汊与斜向，桥上做法不详。坡上只补半级，无削坡。
    for x,y,z,k in STEPS:
        yield x,y,z,0,k
    for x,z in ((509,975),(508,975),(489,1004),(490,1004)):
        yield x,71,z,0,7
    rails = set()
    posts = set()
    for z in range(976,1004):
        lo,hi = sides(z)
        rails.update(((lo,z),(hi,z)))
        if z in (976,981,987,992,998,1003):
            posts.update(((lo,z),(hi,z)))
        if z>976:
            # 斜边补角，两道栏都逐面相连。
            u,v = sides(z-1)
            rails.update(((u,z),(hi,z-1)))
        for x in range(lo,hi+1):
            if z in LAND:
                y0 = 66+int(LAND[z][x-lo])
                for y in range(y0,72):
                    yield x,y,z,0,7 if y==71 else 6538
            else:
                yield x,71,z,0,21 if x in (lo,hi) else 16
                # 桥面下三道顺枋在转格处相搭，端部和跨中横穿。
                if z in (980,986,991,996,1000):
                    yield x,70,z,0,148
                elif any(center(z)+a<=x<=center(z-1)+a for a in (-2,0,2)):
                    yield x,70,z,0,150
                if z in (980,981,999,1000) and -2<=x-center(z)<=2:
                    yield x,69,z,0,148
    for x,z in sorted(rails):
        if (x,z) in posts:
            yield x,72,z,0,178
            yield x,73,z,0,11060
        else:
            bits = sum(b for i,j,b in ((1,0,16),(0,-1,8),(0,1,4),(-1,0,1))
                       if (x+i,z+j) in rails)
            yield x,72,z,0,11616-bits

    # 绢本第十九景两对朱杆。原桩侧出短托，承浅色口石，保留原开口。
    # 杆上挑臂朝水口，悬铁、闸板及传动均不固化。
    for c,z,dist in POLES:
        for side in (-1,1):
            x = c+side*dist
            for dx in (-1,0,1):
                yield x+dx,69,z+3,0,7
            yield x,70,z+3,0,11165
            for y in range(71,78):
                yield x,y,z+3,0,184
            yield x,78,z+3,0,10324
            for j in (1,2,3):
                yield x-j*side,76,z+3,0,183
            yield x-side,75,z+3,0,22


def apply(A,low,ox=0,oz=0):
    def at(x,y,z):
        k = z-oz,y-low,x-ox
        if not all(0<=p<n for p,n in zip(k,A.shape)):
            raise ValueError(('R223 window',x,y,z))
        return k
    for c,z,dist in POLES:
        for x in (c-dist,c+dist):
            if int(A[at(x,69,z+2)])!=178:
                raise ValueError(('R223 pile',x,z))
    delta = {}
    for x,y,z,old,new in edits223():
        k = at(x,y,z)
        if k in delta or int(A[k])!=old:
            raise ValueError(('R223 anchor',x,y,z,int(A[k]),old))
        if new in (7,6538,13652,13672,13692) and x<600 and not (
                int(A[at(x,y-1,z)]) or at(x,y-1,z) in delta):
            raise ValueError(('R223 footing',x,y,z))
        delta[k]=new
    for k,new in delta.items():
        A[k]=new
    return len(delta)


def capture(lay62,fresh62,work):
    # 斜桥及九蹬分窗捕获，仍归一项。
    zone,label=CASES[0][:2]
    windows=[(zone,label,499,990),(zone,label,530,990),(zone,label,530,959),
             (zone,label,530,928)] + CASES[1:]
    first=len(fresh62)
    n=lay62(windows,work)
    rows=fresh62[first:]
    if len(rows)!=6 or sum(len(v[2]) for v in rows)!=n:
        raise ValueError('R223 lay62 capture')
    fresh62[first:first+4]=[[zone,label,[t for v in rows[:4] for t in v[2]]]]
    return n

"""R227｜四组木作，按旧号可分组撤回。列出的空位在写前全部核验。"""
CASES=[('west','抱朴草堂区域',1786,1330),('west','东西看楼',1892,1328),
       ('west','南倒座楼',1932,1379),('west','永日堂',2002,1324)]


def shelf(b):
    # 园方906/222只定插架，不定哪一室。北屋东北隅，背靠现有实墙。
    for x in (1796,1797):
        b[x,70,1314]=16
        b[x,71,1314]=b[x,72,1314]=2096
        b[x,73,1314]=11060


def posts(b):
    # 现有北头柱各悬四格。原头底面直下，过道和登阶仍在南侧。
    for x in (1896,1968):
        b[x,70,1307]=7
        for y in range(71,74):
            b[x,y,1307]=184


def windows(b):
    # 样021-16-17-3。上层南九、北八，北面明间板墙除外。
    # 沿旧窗上口内侧收一道木枋，两端小肩抵原柱侧。保留玻璃和旧案箱。
    cols=(1900,1907,1914,1921,1928,1936,1943,1950,1957,1964)
    for z in (1374,1384):
        for x in cols[1:-1]:
            b[x,80,z]=150
        for l,r in zip(cols,cols[1:]):
            if z==1374 and l==1928:
                continue
            for x in range(l+1,r):
                b[x,80,z]=148 if x in (l+1,r-1) else 11058


def entry(b):
    # 图102南出一间前沿。取两边抱框和横向上槛，不拟门扇开启方向。
    for x in (2000,2004):
        for y in range(70,74):
            b[x,y,1371]=178
    for x in range(2001,2004):
        b[x,74,1371]=148


def edits227(only=None):
    b={}
    for i,fn in ((286,shelf),(289,posts),(298,windows),(299,entry)):
        if only in (None,i):fn(b)
    if not b:raise ValueError(only)
    for (x,y,z),new in sorted(b.items()):
        yield x,y,z,0,new


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    pending=[]
    for x,y,z,old,new in edits227(only):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R227 window',x,y,z))
        if undo:old,new=new,old
        if int(A[k])!=old:
            raise ValueError(('R227 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    # 31格捕获框。南楼三框互不压列，归并为原卡。
    windows=[(*c[:2],x,z) for c,points in zip(CASES,(
        ((1796,1315),),((1896,1307),(1968,1307)),
        ((1901,1379),(1932,1379),(1963,1379)),((2002,1371),))) for x,z in points]
    first=len(fresh62)
    n=lay62(windows,work)
    rows=fresh62[first:]
    if len(rows)!=7 or sum(len(v[2]) for v in rows)!=n:
        raise ValueError('R227 lay62 capture')
    fresh62[first:]=[[a,b,[p for area,label,items in rows if (area,label)==(a,b) for p in items]]
                     for a,b,_,_ in CASES]
    return n

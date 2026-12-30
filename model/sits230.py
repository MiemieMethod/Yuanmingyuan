"""两处可独立撤除。廊柱及楼槛据早画与后样对位，门扇、梯栏按原开口推配。"""
CASES=[('west','同乐园正楼',1932,1288),('west','多宝阁',1876,956)]


def seats(b):
    # 正楼明间外两柱。按两层实存横枋与四根旧外柱分节，不占明间。
    for side in (-1,1):
        for base in (71,79):
            for j in range(5):
                b[1932+5*side,base+j,1296]=9230 if j else 11165
        # 只补正楼两侧开间，原中央俯看寿台处不横断。下沿以半板表示。
        for i in (*range(6,12),*range(13,20)):
            b[1932+i*side,79,1296]=11060
    # 东梢登楼口回护。三格横头、三格顺井长边，南面顶步外留转身地。
    for (x,z),mask in { (1949,1287):20,(1950,1287):17,(1951,1287):17,
                        (1949,1288):12,(1949,1289):12,(1949,1290):8 }.items():
        b[x,79,z]=11616-mask


def doors(b):
    # 南面两扇向北收入内侧。门边朝向已有抱框，留原净门洞和外廊横路。
    for x in (1873,1879):
        for h in range(81,86):
            b[x,h,958]=184
            b[x,h,959]=22 if h<83 else (11636 if h<85 else 185)


def edits230(only=None):
    b={}
    for i,fn in ((288,seats),(320,doors)):
        if only in (None,i):
            fn(b)
    if not b:raise ValueError(only)
    for (x,y,z),new in sorted(b.items()):
        yield x,y,z,0,new


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    pending=[]
    for x,y,z,old,new in edits230(only):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R230 window',x,y,z))
        if undo:old,new=new,old
        if int(A[k])!=old:
            raise ValueError(('R230 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    # 一座正楼分两窗，无共格，按原卡合回。
    first=len(fresh62)
    windows=[(*CASES[0][:2],x,1288) for x in (1916,1947)]+[CASES[1]]
    n=lay62(windows,work)
    rows=fresh62[first:]
    if len(rows)!=3 or sum(len(a[2]) for a in rows)!=n:raise ValueError('R230 capture')
    fresh62[first:]=[[a,b,[p for area,label,items in rows if (area,label)==(a,b) for p in items]]
                     for a,b,_,_ in CASES]
    return n

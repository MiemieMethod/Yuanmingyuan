"""R229 · 北廊两层的过枋和短梁，另补湛然室内原壁两边的收头。"""
CASES=[('west','扮戏楼',1932,1358),('west','湛然室',1936,843)]


def dressing(b):
    # 图107、108、109。北内柱之间，较南内檐同高收枋，留出两道横梯。
    cols=(1918,1927,1938,1947)
    for h in (77,86):
        for a,c in zip(cols,cols[1:]):
            for x in range(a+1,c):
                if h==86 and x in (1923,1942):
                    continue  # 原梯口纵向挂灯木
                b[x,h,1351]=177
        # 北内柱到共柱，保留既有上层外两根及其下悬灯。
        for x in (cols if h==77 else cols[1:3]):
            for z in (1349,1350):
                b[x,h,z]=150


def study(b):
    # 北墙左右各一列原本直通书架背和佛座背。只作内收口，不命名新门。
    for x in (1933,1939):
        for y in range(70,75):
            b[x,y,839]=178 if y in (70,74) else 21


def edits229(only=None):
    b={}
    for i,fn in ((297,dressing),(327,study)):
        if only in (None,i):
            fn(b)
    if not b:raise ValueError(only)
    for (x,y,z),new in sorted(b.items()):
        yield x,y,z,0,new


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    pending=[]
    for x,y,z,old,new in edits229(only):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R229 window',x,y,z))
        if undo:old,new=new,old
        if int(A[k])!=old:
            raise ValueError(('R229 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    return lay62(CASES,work)

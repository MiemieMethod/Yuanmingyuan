"""第42景。朝向、房位据地盘，器用取诗意所及，位置与细木尺度可单撤。"""
CASES=[('north', '湛存斋', 2068, 672), ('north', '影山楼', 2072, 612), ('north', '绮吟堂', 2232, 692)]


def reading(b):
    # 书室俯水，坐读。北次间靠东留一格窗路，避明间及门扇，不指书名。
    for z in (666,667,668):
        b[2068,70,z]=11028 if z==667 else 16
    b[2066,70,667]=11060


def upper(b):
    # 东窗内，卷至上沿。两端座贴既有窗柱，内横杆留出两边槛窗下的视线。
    for c in (606,618):
        for z in range(c-2,c+3):
            b[2074,81,z]=150
            b[2074,80,z]=21 if abs(z-c)==2 else 11028
    # 南次间一几，退窗一格，两头落地。北次间给通梯。
    for z in (617,618,619):
        b[2073,77,z]=11058 if z==618 else 21


def writing(b):
    # 绮吟堂。东间沿原坐板南侧，留一整格就坐。坐板和门路均不改。
    for x in (2236,2237,2238):
        b[x,70,691]=11028 if x==2237 else 21


def edits228(only=None):
    b={}
    for i,fn in ((445,reading),(447,upper),(451,writing)):
        if only in (None,i):fn(b)
    if not b:raise ValueError(only)
    for (x,y,z),new in sorted(b.items()):
        yield x,y,z,0,new


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    pending=[]
    for x,y,z,old,new in edits228(only):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R228 window',x,y,z))
        if undo:old,new=new,old
        if int(A[k])!=old:
            raise ValueError(('R228 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    return lay62(CASES,work)

"""第68–69版 R224。两处弱证推拟分别封装，均可原位撤换。仅以 studyQ 空格为底。"""
CASES = [('palace','西跨院后小屋',1155,2389),
         ('palace','东厢外另一列库房',1685,2370)]
# 每行从西至东，原坪上第一个空格高度减 69。坡地随坡垫起，不切山。
BASE = (
    '0011111111111111111222222',
    '0011111111111111111112222',
    '0011111111111111111111111',
    '0000111111111111111111111',
    '0001111111111111111111111',
    '0001111111111111111111111',
    '0001111111111111111111111',
    '0001111111111111111111111',
    '0001111111111111111111111',
    '0011111111111111111111111')
AXES = tuple(range(2325,2411,5))+(2414,)


def west39(b):
    # 正中三间与两耳，耳房各退一格。台下保留原坡，檐后不动。
    for z in range(2385,2395):
        left,right = ((1147,1163) if z==2385 else (1143,1167) if z<2394
                      else (1153,1157))
        for x in range(left,right+1):
            foot=69+int(BASE[z-2385][x-1143])
            if foot==69:
                b[x,69,z]=6538
            if foot<=70:
                b[x,70,z]=11165 if z>=2393 or x in (1143,1167) else 16
    for x in (1144,1145,1146):
        if x==1144:
            b[x,69,2394]=6538
        b[x,70,2394]=b[x,69,2395]=13632
    for x in (1165,1166):
        b[x,70,2394]=b[x,69,2397]=13632
    for x in (1154,1155,1156):
        b[x,70,2395]=b[x,69,2398]=13632

    for x in range(1143,1168):
        main=1147<=x<=1163
        posts=x in (1143,1147,1152,1158,1163,1167)
        for z in ((2385,2393) if main else (2386,2392)):
            door=(z==2393 and 1154<=x<=1156) or (z==2392 and x in (1144,1145,1165,1166))
            for y in range(71,76 if main else 75):
                if posts:
                    b[x,y,z]=163
                elif door:
                    if y>=74:b[x,y,z]=148
                elif y==71:
                    b[x,y,z]=21
                elif y in (72,73) and x not in (1146,1153,1157,1164):
                    b[x,y,z]=9246
                else:
                    b[x,y,z]=16 if y==74 else 148
            if not main:b[x,75,z]=148

    for x in (1143,1147,1163,1167):
        inner=x in (1147,1163)
        for z in range(2386,2393):
            for y in range(71,76):
                if inner and 2389<=z<=2390 and y<74:continue
                b[x,y,z]=150 if y==75 or (inner and y==74 and 2389<=z<=2390) else (
                    163 if z in (2386,2392) or inner and z in (2388,2391) else
                    16 if inner else 6538 if y==71 else 9216)
    for x in (1147,1152,1158,1163):
        for z in range(2385,2394):
            b[x,76,z]=150
    # 主屋挑檐低一线，耳房降一层。填两山，梁端与柱头面接。
    for x in range(1142,1169):
        main=1147<=x<=1163
        k=5 if main else 4
        for t in range(-k,k+1):
            z=2389+t
            h=(76 if main else 75)+(k-abs(t))//2
            if x in (1143,1147,1163,1167):
                for y in range(76,h):b.setdefault((x,y,z),9216)
            if main and abs(t)<5:
                b.setdefault((x,76,z),148 if t in (-4,0,4) else 16)
            if h>=78:b.setdefault((x,77,z),148)
            b[x,h,z]=23274 if abs(t)!=k else 23358
            if not t:b[x,h+1,z]=23358
    # 低板和壁架为中性示意，不署值房或库名。
    for x in (1149,1150,1151,1159,1160,1161):
        b[x,71,2386]=21
        b[x,72,2386]=11060
    for x in (1144,1166):
        for z in (2387,2388):
            b[x,71,z]=16


def east81(b):
    # 东夹巷只占东缘。十八间按六组设门，端部双列通道与原路重合。
    for i,(start,end) in enumerate(zip(AXES,AXES[1:])):
        for z in range(start+1,end):
            entry=i%3==1 and z-start in (2,3)
            if entry:
                b[1682,73,z]=150
            else:
                for y in range(69,74):
                    b[1682,y,z]=(6538 if y==69 else 21 if y==70 else
                                9251 if y in (71,72) and i%3!=1 else 16)
            # 后墙前一格为低架，不设特定藏物。
            if i%3!=1:
                b[1685,69,z]=21
                b[1685,70,z]=11060
                if z in (start+1,end-1):
                    for y in (70,71):b[1685,y,z]=163
                b[1685,72,z]=150
    for z in range(AXES[0],AXES[-1]+1):
        axis=z in AXES
        for y in range(69,74):
            b[1686,y,z]=6538 if y<71 else 9216
            if axis:
                b[1682,y,z]=b[1685,y,z]=163
        if axis:
            for x in (1683,1684):b[x,73,z]=148
        # 不重写 x1686 的原垣瓦口，坡面回收到老墙内侧。
        b[1681,74,z]=23358
        for x in range(1682,1686):
            b[x,74,z]=148 if axis else 150 if x in (1682,1685) else 16
            b[x,75,z]=23274
            if x in (1683,1684):b[x,76,z]=23274
        b[1684,77,z]=23358


def edits224(only=None):
    b={}
    if only not in (None,39,81):raise ValueError(only)
    if only!=81:west39(b)
    if only!=39:east81(b)
    for (x,y,z),k in sorted(b.items()):
        yield x,y,z,0,k


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    pending=[]
    for x,y,z,old,new in edits224(only):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R224 window',x,y,z))
        if undo:old,new=new,old
        if int(A[k])!=old:
            raise ValueError(('R224 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    area,label=CASES[1][:2]
    windows=CASES[:1]+[(area,label,1685,z) for z in (2340,2371,2402)]
    first=len(fresh62)
    n=lay62(windows,work)
    rows=fresh62[first:]
    if len(rows)!=4 or sum(len(v[2]) for v in rows)!=n:
        raise ValueError('R224 lay62 capture')
    fresh62[first+1:]=[[area,label,[t for v in rows[1:] for t in v[2]]]]
    return n

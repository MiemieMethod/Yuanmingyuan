"""R227 • 北翼。坐标为原格心。仅调整拱外墙、石脚与篱带。"""
from hashlib import sha256
from struct import pack

LABEL='大水法塔池北弧篱与东折篱'
CASES=[('europe',LABEL,4204+k*m,p) for k in (-1,1) for m,p in ((55,610),(81,620))]
# u=40..46 斜门中线，47..77 为 224 篱顶中线。
SOUTH=(685,684,683,682,682,681,680,679,679,678,678,678,678,678,
       *([677]*12),*([676]*10),675,675)
# 原西、东收头不等长，分别按南侧实有折线投影，保留接缝的所有连续格。
RET={-1:((671,675),(668,671),(665,668),(663,665),(661,663),(659,661),(657,659),(655,657),(654,655))+((654,654),)*5,
      1:((672,676),(669,672),(667,669),(665,667),(663,665),(662,663),(660,662),(658,660),(657,658))+((657,657),)*5}
def band(k,u):
    if u<78:
        s=SOUTH[u-40]
        return s,s
    return RET[k][u-78]

def trace(k):
    # 返回墙心和咬合格。圆弧阶差用等高石肩，墙心顶用细白压条标出。
    centre=set()
    keys=set()
    for u in range(40,92):
        lo,hi=band(k,u)
        centre.update((u,1288-s) for s in range(lo,hi+1))
        if u<77 and lo>band(k,u+1)[1]:
            keys.add((u,1289-lo))
    return centre,keys

def clearance(k,u,z):
    # 保留原折径宽度，恰穿两折的区段在原路之上让空。无新门扇或额。
    if u<77:return 0
    a,b=(83,619) if k==-1 else (85,623)
    d=min(max(0,u-a,abs(z-b)),max(0,b-z,abs(u-a)))
    return 5 if d==0 else 4 if d==1 else 0

def design(k):
    core,joint=trace(k)
    wall=core|joint
    desired={}
    def column(u,z,ys,values):
        for y,v in enumerate(values,ys):
            desired[u,y,z]=v
    for u,z in sorted(wall):
        # 埋脚、墙身、挑檐、压条。内折垫块不冒出白色墙心线。
        t=clearance(k,u,z)
        seq=[5,5]+[11166]*6+[537,13986 if (u,z)in core else 11102]
        if t:
            seq[:t]=[0]*t
            seq[t]=11167
            seq[t+1]=9096 if t==4 else 537
        column(u,z,69,seq)
    # 两头回贴旧壁，檐线降半级，收在造型侧边原石下，不写入雕龛。
    for z in range(599,603):
        column(40,z,69,[5,5]+[11166]*5+[9096,11167])
    # 北弧六柱各自重归墙前；石脚连续，柱身起线与篱下短干分开。
    # 收弯处用大面向院的嵌柱，不占旧踏线。
    for u in range(40,92):
        zs=sorted(z for a,z in wall if a==u)
        z=zs[-1]+1
        pil=u in (47,55,63,71,79,87)
        if u<=77 or u>=87:
            if pil:column(u,z,69,[5]+[9098]*6+[9096,11167,11102])
            elif u!=49:
                column(u,z,69,[5,6538,537,11448 if not u%2 else 0]+[290]*5)

        elif pil:
            z=zs[0]
            if not clearance(k,u,z):
                column(u,z,69,[5]+[9098]*6+[9096,11167,13986])
    # 急弯部分用篱带包转，窄处在通行层以上接过梁，两肩用白石收住。
    # 只向院里挑一格，Y78 墙心读数独立，不用侧檐充作墙心。
    for z in range(614,635 if k<0 else 632):
        front=[u for u,b in wall if b==z]
        if not front: continue
        u=min(front)
        if u<78:continue
        a=u-1
        if (a,75,z) not in desired:
            column(a,z,75,[290,290,11167])
        if not clearance(k,u,z) and any(clearance(k,v,t) for v,t in wall if abs(v-u)+abs(t-z)==1):
            if desired.get((u,75,z))==11166:
                column(u,z,69,[5,5,11167,11167,9096,11167])
    return desired

STAMP='3623a5506aad788f72bc1f0af7ecab40e529e5592285ad6349092e47801e249b'
def plan(a,low,ox=0,oz=0):
    groups=[[] for _ in CASES]
    digest=sha256()
    for side,k in enumerate((-1,1)):
        def old(u,y,z):return int(a[z-oz,y-low,4204+k*u-ox])
        target={}
        for u in range(40,92):
            for z in range(599,636):
                # 以脚石和石砖双检旧墙篱。保留两塔本身、原树、路径及独立石座。
                foot=old(u,69,z)
                hedge=foot==5 and old(u,70,z)==6538
                solid=(foot==5 and old(u,70,z)==5 and old(u,74,z)==11166)
                fluted=foot==9098 and old(u,75,z)==9098
                if not (hedge or solid or fluted):continue
                for y in range(69,80):target[u,y,z]=0
                if hedge and z<618 and old(u,78,z+1)==290:
                    target[u,78,z+1]=0
        target.update(design(k))
        for (u,y,z),v in sorted(target.items()):
            b=old(u,y,z)
            if b==v:continue
            if b not in (0,5,290,537,6538,9096,9098,11102,11166,11167,11432,11440,11447,11448,11455,11456):
                raise ValueError((u,y,z,b,v))
            row=[4204+k*u,y,z,b,v]
            groups[2*side+(u>70)].append(row)
            digest.update(pack('<5H',*row))
    if STAMP and digest.hexdigest()!=STAMP:raise ValueError('R227 北弧原格有异，停止覆写')
    return groups,digest.hexdigest()

def install(a,low,lay62,ox=0,oz=0):
    groups,_=plan(a,low,ox,oz)
    for (area,name,x,z),rows in zip(CASES,groups):
        def put():
            for i,h,j,b,v in rows:a[j-oz,h-low,i-ox]=v
        lay62([(area,name,x-ox,z-oz)],put)
    return sum(map(len,groups))

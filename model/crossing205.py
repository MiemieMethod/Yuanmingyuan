"""R205 清净地前山以南第二道横水，成对短跨。边界为本地实格。"""
import numpy as np

WEST='清净地前山南溪西桥'
EAST='清净地前山南溪东桥与山口'
# 桥中线，南北两头，河心两排桩
CROSSES=((332,1596,1626,(1606,1616)),(380,1599,1626,(1608,1617)))
FLOWERS=(2005,2006,2075,2077,2078,2083,2085,2088)
RAMP=((374,69,1505),(373,70,1507),(373,71,1511),(373,72,1526),(372,73,1538),(377,73,1574),(380,72,1588),(380,71,1591),(380,70,1593),(380,69,1597),(332,69,1595),(311,70,1586),(311,70,1555),(311,69,1543))
CASES=[('west',WEST,322,z) for z in (1549,1580,1611)]+[
    ('west',EAST,373,z) for z in (1518,1549,1580,1611)]
def plan(A,low,ox=0,oz=0):
    changed={}
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    def put(x,y,z,t):
        p=(x,y,z)
        if p in changed:raise ValueError(p)
        b=get(*p)
        if b!=t:changed[p]=(b,t)
    # 北侧山线在晚图与同治前后图中均留一道回折窄口，压低中央而不削平横岗。
    q=A[1534-oz:1591-oz,66-low:81-low,357-ox:391-ox]
    if q.shape!=(57,15,34):raise ValueError(q.shape)
    z,x=np.mgrid[1534:1591,357:391]
    h=80-(q[:,::-1,:]==9).argmax(1)
    h[~(q==9).any(1)]=80
    axis=np.interp(z,[1534,1548,1558,1565,1576,1590],[376,374,372,372,377,380])
    y0=np.interp(z,[1534,1548,1558,1566,1576,1590],[72,72.7,73,73,72.3,72])
    v=np.minimum(h,np.rint(y0+.57*np.maximum(0,abs(x-axis)-2)).astype(int))
    j,i=np.where(h<80)
    fix=~np.isin(q[j,h[j,i]-65,i],(0,)+FLOWERS)
    v[j[fix],i[fix]]=h[j[fix],i[fix]]
    v[h==80]=80
    for _ in range(7):
        p=np.pad(v,1,mode='edge')
        v=np.minimum(h,np.maximum.reduce((v,p[:-2,1:-1]-1,p[2:,1:-1]-1,p[1:-1,:-2]-1,p[1:-1,2:]-1)))
    for j,i in zip(*np.where(v<h)):
        new,old=int(v[j,i]),int(h[j,i])
        top=int(q[j,old-65,i])
        for y in range(new-2,old+2):
            put(i+357,y,j+1534,10 if y<new else 9 if y==new else top if y==new+1 else 0)
    for cx,n,s,piles in CROSSES:
        for z in range(n,s+1):
            end=min(z-n,s-z)
            # 顺向边梁、横枕、侧栏。桩只落两侧，床面不铺底。
            for x in range(cx-2,cx+3):
                side=abs(x-cx)==2
                if end==0:
                    put(x,67,z,6538)
                elif end in (1,2):
                    put(x,67,z,148)
                if side:
                    if z in piles or end in (0,2):
                        for y in range(62 if z in piles else 68,70+(end>0)):
                            put(x,y,z,178)
                        put(x,70+(end>0),z,11060)
                    elif end==1:
                        put(x,68,z,164)
                        put(x,69,z,11604)
                    else:
                        put(x,68,z,150)
                        put(x,69,z,164)
                        put(x,70,z,11604)
                else:
                    if z in piles:
                        put(x,68,z,148)
                    elif end==2 or (end>2 and x==cx):
                        put(x,68,z,150)
                    if end==2:
                        put(x,69,z,7697 if z==n+2 else 7677)
                    else:
                        put(x,68+(end>2),z,16)
    # 封在木梁下的原草顶改用土，保留旁侧自然土坡。
    for (x,y,z),(_,t) in list(changed.items()):
        if t in (148,150,178,164,6538) and get(x,y-1,z)==9 and (x,y-1,z) not in changed:
            put(x,y-1,z,10)
    for x,y,z in RAMP:
        for t,b,d in [(y-1,9,10),(y,0,13998)]:
            k=(x,t,z)
            prev=changed.get(k,(get(*k),get(*k)))
            if t==y-1 and prev[1]!=9:continue
            if t==y and prev[1] not in (0,13998)+FLOWERS:raise ValueError(k)
            if prev[0]==d:changed.pop(k,None)
            else:changed[k]=(prev[0],d)
    return changed

def apply(A,low,ox=0,oz=0):
    p=plan(A,low,ox,oz)
    if not p:return 0
    # 所有交集含水下桩座都要与冻结底一致，冲突时不进行部分写回。
    from hashlib import sha256
    rows=np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t)in p.items()),dtype='<i4')
    if sha256(rows.tobytes()).hexdigest()!='53dd514fa4460b3c0b82749241b2fd12cef086bdf054492d62a3e48ddcddaa35':
        raise ValueError(("R205 studyQ",len(p)))
    for (x,y,z),(src,dst) in p.items():A[z-oz,y-low,x-ox]=dst
    return len(p)

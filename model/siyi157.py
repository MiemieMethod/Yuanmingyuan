"""四宜书屋东北，撤两墙间旧斜铺，留桥西踏步外的南折坪。仅供 studyK 成品层。"""

# 原分区 qichun 第12823行的这一笔，共65列。另笔中轴始于 Z2572。
# 十二格是河桶折垣墙芯，另七格在后院北墙下，均原状保护。
_TURN = {(3031,2551),(3031,2552),(3031,2553),(3032,2550),(3032,2551),
         (3033,2550),(3034,2549),(3034,2550),(3035,2549),
         (3036,2548),(3036,2549),(3037,2548)}
_NORTH = {(x,2568) for x in range(2984,2991)}


def plan(A,low,ox=0,oz=0):
    def read(x,z,y,h):
        if not (0<=z-oz<A.shape[0] and 0<=x-ox<A.shape[2] and 0<=y-low<=h-low<A.shape[1]):
            raise ValueError(('局部窗缺列',x,z))
        return [int(A[z-oz,k-low,x-ox]) for k in range(y,h+1)]
    for x,z in _TURN:
        p=read(x,z,68,76)
        if p[:2]!=[6538,7] or p[6:]!=[6538,22863,23769] or any(v not in (1,6,14,6538,20940) for v in p[2:6]):
            raise ValueError(('折墙已变',x,z))
    for x,z in _NORTH:
        if read(x,z,69,74)!=[6538,9216,9216,9216,23274,23358]:
            raise ValueError(('院北墙已变',x,z))
    for z in range(2572,2575):
        if read(3031,z,68,74)!=[11165,0,0,0,0,150,23358]:
            raise ValueError('北便门已变')
    for z in range(2546,2551):
        if read(3049,z,69,71)!=[7737,0,0]:
            raise ValueError('桥西木阶已变')
    rows=[]
    vals=[]
    for x in range(2984,3049):
        mid=2568-round((x-2984)*16/40) if x<3024 else 2552-round((x-3024)*4/24)
        for z in range(mid-2,mid+3):
            old=6538 if abs(z-mid)==2 else 6
            if (x,z) in _TURN or (x,z) in _NORTH:
                continue
            soil,actual,*air=read(x,z,67,72)
            if soil!=10 or any(air):
                raise ValueError(('承土或上空已变',x,z))
            # 只用旧铺内的24格，保留西北削角和 X3048 木阶前全幅。
            if x>=3044 and z<=2550:
                new=6538 if x==3044 or z==2546 or (x,z)==(3048,2550) else 6
                why='桥头南折'
            else:
                new=9
                west=x<3031 or (x<=3037 and z<min(k for i,k in _TURN if i==x))
                why='院内残角' if z>2568 else '墙间斜铺' if west else '桥前余铺'
            if old==new:
                if actual!=old:raise ValueError(('桥前原铺已变',x,z))
                continue
            rows.append((x,68,z,old,new,why))
            vals.append(actual)
    if len(rows)!=288:raise ValueError('斜铺范围不符')
    if vals==[r[4] for r in rows]:return []
    if vals!=[r[3] for r in rows]:raise ValueError('旧铺已变或部分重放')
    return rows


def apply(A,low,ox=0,oz=0):
    rows=plan(A,low,ox,oz)
    for x,y,z,old,new,why in rows:
        A[z-oz,y-low,x-ox]=new
    return len(rows)

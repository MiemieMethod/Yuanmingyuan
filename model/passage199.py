"""含晖楼射场北缘两翼小门。仅用于 studyP 成品格尾段，无地形和水工写入。"""
PORTS199=(
    ('含晖楼西两横房间小门',2371,2707),
    ('含晖楼西横房近院小门',2421,2712),
    ('含晖楼东横房近院小门',2571,2712),
    ('含晖楼东两横房间小门',2618,2709))
def plan199():
    # G1770 东肩原地整格高起。沿旧安山岩半级降一格顶面，脚下两层土保留。
    yield 2206,69,2838,9,13998
    # 改旧短墙中的五列，原西翼折墙位置不动。石扇座沿用，三列通行。
    for _,cx,z in PORTS199:
        for t in range(-2,3):
            x=cx+t
            yield x,68,z,9,6538 if abs(t)==2 else 7
            if abs(t)<2:
                yield x,69,z,6538,0
                if cx!=2618:
                    for j in (-1,1):
                        yield x,68,z+j,9,6
            for y in (70,71,72):
                yield x,y,z,9216,178 if abs(t)==2 else 0
            yield x,73,z,23274,148
            yield x,74,z,23358,23274
            yield x,75,z,0,23358
            for j in (-1,1):
                yield x,73,z+j,23358,21
                yield x,74,z+j,0,23358

def apply(A,low,ox=0,oz=0):
    """整批先验。仅接受原状或整体已做，绝不叠开。"""
    def at(x,y,z):
        k=z-oz,y-low,x-ox
        if not all(0<=i<s for i,s in zip(k,A.shape)):
            raise ValueError(('passage199越界',x,y,z))
        return k
    edits=[];done=0
    for x,z,y,v in ((2205,2838,68,1),(2205,2837,69,13998),(2206,2838,68,10),(2207,2838,68,9),(2205,2839,65,80)):
        if int(A[at(x,y,z)])!=v:raise ValueError(('passage199闸东岸',x,y,z))
    for _,x,z in PORTS199:
        for d in (-3,3):
            if [int(A[at(x+d,h,z)]) for h in range(69,75)]!=[6538,9216,9216,9216,23274,23358]:
                raise ValueError(('passage199接墙',x+d,z))
        for d in (-2,2):
            if int(A[at(x+d,69,z)])!=6538:raise ValueError(('passage199门脚',x+d,z))
        for d in (-1,0,1):
            for j in (-1,1):
                if any(A[at(x+d,y,z+j)] for y in range(69,73)):
                    raise ValueError(('passage199通道',x+d,z+j))
    for x,y,z,b,a in plan199():
        k=at(x,y,z);v=int(A[k])
        if v==b:edits.append((k,a))
        elif v==a:done+=1
        else:raise ValueError(('passage199前态',x,y,z,v,b))
    if edits and done:raise ValueError('passage199非完整差分')
    for k,v in edits:A[k]=v
    return len(edits)

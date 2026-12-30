"""R215 长春园大宫门。牌楼两翼退去若干直抵实墙的异色铺，东朝房南按考古记述保留一段干沟。"""
DRAIN='长春园大宫门东朝房南排水道'
CASES215=(('changchun','大宫门内牌楼',4390,2112),
          ('changchun','大宫门内牌楼',4494,2112),
          *(('changchun',DRAIN,4501,z) for z in (2256,2287,2318)),
          ('changchun',DRAIN,4494,2349),('changchun',DRAIN,4463,2349))
# 样074-1-1核门位，考古综述只定东朝房以南、南北向折西至影壁。
# 本地取朝房中线及影壁东肩。覆石、进深、转角及里程都是推拟。无水源、沟外不另凿出水口。
AXIS215=tuple([(4501,z) for z in range(2242,2347)]+[(x,2346) for x in range(4500,4471,-1)])
CAP215=((4501,2242),(4501,2243),(4501,2244),(4501,2345),(4501,2346),(4500,2346))
def edits215():
    for a in (4390,4494):
        for x in range(a-1,a+2):
            for z in range(2109,2115):
                yield x,68,z,6,1
    # 仅占一列内腔。下穿甬路时原路石和其下整层原土都不动。
    edges=set()
    for x,z in AXIS215:
        yield x,64,z,10,6538
        yield x,65,z,10,0
        yield x,66,z,10,11165
        edges.update(((x-1,z),(x+1,z),(x,z-1),(x,z+1)))
    for x,z in sorted(edges.difference(AXIS215)):
        yield x,65,z,10,6538
    for x,z in CAP215:
        # 沟头及折处三格石盖上达原地面，不引成一条新甬路。
        yield x,67,z,10,6538
        yield x,68,z,9,7

DELTA215=tuple(edits215())
def apply(A,LOW,X=0,Z=0):
    def key(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('宫门内外越界',x,y,z))
        return k
    def get(x,y,z):
        return int(A[key(x,y,z)])
    todo=[]
    for x,y,z,b,v in DELTA215:
        t=get(x,y,z)
        if t==b:todo.append((key(x,y,z),v))
        elif t!=v:raise ValueError(('宫门内外异态',x,y,z,t,b))
    if todo and len(todo)!=len(DELTA215):raise ValueError('宫门内外混合前态')
    if any(get(4501,68,z)!=11165 or get(4501,67,z)!=10 for z in range(2286,2299)):
        raise ValueError('东横甬路或其垫层已变')
    for a,d in ((4390,8),(4494,-8)):
        if (get(a,69,2108)!=6538 or get(a+d,69,2108)!=0 or
            any(get(a,68,z)!=6 for z in (2115,2116,2117))):
            raise ValueError('牌楼两翼路向已改')
    for k,v in todo:A[k]=v
    return len(todo)

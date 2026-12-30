"""第十六景。样024-2北抱厦明间两侧另见石形，向池侧以低石接廊。"""
CASES217 = (('lake', '素心堂', 992, 1933),)
# 正北阶及南阶保持原样。两隅石的落脚面和层数按现廊高推配。
# 6 安山岩，13998 同材下半板。两处高点均对柱位，步行从柱间过。
DELTA217 = tuple((x,69,z,0,v) for z,stones in (
    (1932, ((979,13998),(980,13998),(1005,13998))),
    (1933, ((978,13998),(979,6),(980,13998),(981,13998),(982,13998),
            (1003,13998),(1004,13998),(1005,6),(1006,13998))),
) for x,v in stones)

def apply(A, LOW, X=0, Z=0):
    def key(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('抱厦越界',x,y,z))
        return k
    def get(x,y,z):
        return int(A[key(x,y,z)])
    todo=[]
    for x,y,z,b,v in DELTA217:
        t=get(x,y,z)
        if t==b:
            todo.append((key(x,y,z),v))
        elif t!=v:
            raise ValueError(('北檐石位有变',x,y,z,t,b))
        if get(x,68,z)!=6538 or get(x,69,1934)!=11165:
            raise ValueError(('砖地或廊沿异态',x,z))
    if todo and len(todo)!=len(DELTA217):
        raise ValueError('抱厦两隅混合前态')
    for x in (980,981,1003,1004):
        if get(x,69,1935)!=11165 or get(x,69,1931)!=0 or any(
                get(x,h,z)!=0 for h in range(70,73) for z in range(1931,1936)):
            raise ValueError(('抱厦北口有障碍',x))
    for k,v in todo:
        A[k]=v
    return len(todo)

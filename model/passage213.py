"""R213 宝相寺合翠、平远。只在连接态整理后补两座方屋的四处收头。"""
CASES213=(('changchun','合翠',3995,792),('changchun','平远',4041,792))

def edits213():
    # 取 Frame.post 原柱础。栏只占外半间，留原来楣下的两列脚面。
    # 西屋剩下一格栏向西接柱，东屋反向。显式处理东、南、北、西连接位。
    for side,feet,tip,link in ((-1,(11588,11592),11615,11647),
                                ( 1,(11603,11607),11600,11632)):
        outer=4018+side*25
        for z,old in zip((789,795),feet):
            yield outer,70,z,old,5
            yield outer-side,70,z,11631,link
            yield outer-2*side,70,z,tip,0
            yield outer-side,74,z,0,183

DELTA213=tuple(edits213())

def apply(A,LOW,X=0,Z=0):
    def key(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('宝相寺方屋越界',x,y,z))
        return k
    def get(x,y,z):
        return int(A[key(x,y,z)])
    todo=[]
    for x,y,z,b,v in DELTA213:
        t=get(x,y,z)
        if t==b:todo.append((key(x,y,z),v))
        elif t!=v:raise ValueError(('方屋门角异态',x,y,z,t,b))
    if todo and len(todo)!=len(DELTA213):raise ValueError('方屋混合前态')
    for i in (-1,1):
        for z in (789,795):
            x=4018+25*i
            if ([get(x,y,z) for y in (69,71,72,73,74)]!=[11165,184,184,184,150]
                or get(x-i,71,z)!=11058 or get(x-2*i,74,z)!=183
                or any(get(x-j*i,h,z) for j in (2,3) for h in (71,72))):
                raise ValueError(('方屋原柱、枋或净空已变',x,z))
    for k,v in todo:A[k]=v
    return len(todo)

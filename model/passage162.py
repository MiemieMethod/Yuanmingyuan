"""G1599 东端既有南北路。只试补路下短跨，不改宫墙及已成的 G1772。"""
# 旧草肩、泥砂坡脚和五格路面均逐列验版。所用块态仅配 studyK。
def _layout():
    for x in range(1075,1085):
        edge=x in (1075,1084)
        for z in range(2533,2539):
            side=z in (2533,2538)
            j=z-2533
            old66={1075:(22388,20940,11,118,6,20940),1084:(6,118,11,20940,6,118)}
            old67={1076:(11,11,9,9,9,11),1083:(9,9,9,11,9,9)}
            # 下面两排为肩脚。水道同现有短沟和墙涵，底上仅一层水。
            if side:yield x,63,z,10,6538
            yield x,64,z,10,6538 if side else 6
            yield x,65,z,10,6538 if side else 80
            yield x,66,z,old66[x][j] if edge else 10,6538 if side else 0
            yield x,67,z,0 if edge else old67[x][j] if x in old67 else 10,7 if edge else 6538
PATCH=tuple(_layout())

def apply(A,low,ox=0,oz=0):
    """放在弓河西口墙涵及二次整地以后。局部亦可传西北坐标，形如 A[z,y,x]。"""
    if not (0<=1074-ox<=1105-ox<A.shape[2] and 0<=2533-oz<=2538-oz<A.shape[0]
            and 0<=62-low<=74-low<A.shape[1]):
        raise ValueError('R162 复核窗口不全')
    def at(x,y,z):return int(A[z-oz,y-low,x-ox])
    for z in range(2533,2539):
        if any(at(x,65,z)!=80 or at(x,66,z)!=0 or at(x,64,z)in (0,80)for x in (1074,1085,1099)):
            raise ValueError(('R162 临水岸有变',z))
        if [at(1105,y,z)for y in range(68,75)]!=[14]*3+[9216]*3+[23274] or (
                z in range(2534,2538)and [at(1105,y,z)for y in range(64,68)]!=[6,80,0,7]):
            raise ValueError(('R162 先核 G1772',z))
        for x in range(1075,1085):
            surface=(11,118,6542) if 1077<=x<=1081 else (11,9) if x==1082 else (0,)
            if at(x,62,z)!=10 or at(x,68,z)not in surface or any(at(x,y,z)for y in range(69,72)):
                raise ValueError(('R162 路面或基础有变',x,z))
    todo=[]
    for x,y,z,prev,new in PATCH:
        k=at(x,y,z)
        if k==prev:todo.append((x,y,z,new))
        elif k!=new:raise ValueError(('R162 旧格有变',x,y,z,k))
    if todo and len(todo)!=len(PATCH):raise ValueError('R162 局部已改，先核差分')
    for x,y,z,k in todo:A[z-oz,y-low,x-ox]=k
    return len(todo)

"""R216 绮春园。样100-3、088-1的二门前成对小框，另接朝房廊端。不动宫墙、桥和御路。"""
PAIR216='绮春园二宫门前两处方址'
CASES216=(('qichun',PAIR216,3844,3250),
          *(('qichun','东西朝房',x,z)for x in (3784,3904)for z in (3336,3368)))
# 两端仅改台沿半级。两房南北各有前、后两道廊，手段为推拟。
LIPS216=tuple((x,z)for x in (3778,3790,3898,3910)for z in (3336,3368))
# 二门前两处小框。图示位置相对，内物、材质、高度均未明，半级浅石表示。
SITES216=tuple((x,z) for x in (3832,3833,3855,3856)for z in (3249,3250,3251))
DELTA216=tuple((x,69,z,11165,11090)for x,z in LIPS216)+tuple(
    (x,y,z,b,v)for x,z in SITES216 for y,b,v in ((68,9,6538),(69,0,11090)))
def apply(A,LOW,X=0,Z=0):
    def key(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('宫门复核越界',x,y,z))
        return k
    def get(x,y,z):return int(A[key(x,y,z)])
    todo=[]
    for x,y,z,b,v in DELTA216:
        t=get(x,y,z)
        if t==b:todo.append((key(x,y,z),v))
        elif t!=v:raise ValueError(('二门或朝房异态',x,y,z,t,b))
    if todo and len(todo)!=len(DELTA216):raise ValueError('绮春园宫门混合前态')
    for x,z in LIPS216:
        d=1 if z==3336 else -1
        if get(x,69,z+d)!=6538 or get(x,69,z-d)!=0 or get(x,68,z-d)!=9 or get(x,68,z)!=9:
            raise ValueError(('廊口内外有变',x,z))
        if any(get(x,y,z+w)!=0 for y in (70,71)for w in (-1,0,1)):
            raise ValueError(('廊口过窄',x,z))
    if any(get(x,67,z)!=10 or get(x,70,z)!=0 for x,z in SITES216):
        raise ValueError('二门前地面有变')
    for k,v in todo:A[k]=v
    return len(todo)

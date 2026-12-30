"""R214 安佑宫内渠北岸两翼。图像定有栏，接头、柱距、驳石深度拟。"""
CASES214=tuple(('north','内三桥',x,628) for x in (236,267,413,444))
# 顺序均从垣内向桥，末两格随现有八字桥肩向北折一格。
SURFACE214=(
 (9, 9, 9, 9, 9, 11, 9, 9, 118, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 6, 9, 22388, 9, 9, 9, 9, 9, 9, 20940, 9, 9, 9, 11, 9, 11, 118, 9, 9, 9, 9, 9, 20940, 9, 9, 9, 9, 9, 9, 22388, 9),
 (9, 11, 9, 9, 9, 6, 9, 9, 9, 11, 9, 9, 9, 9, 9, 9, 9, 9, 11, 118, 9, 9, 9, 118, 118, 9, 9, 9, 20940, 6, 22388, 9, 9, 9, 9, 9, 9, 9, 9, 9, 11, 9, 20940, 9, 20940, 9, 11, 118, 20940, 9, 9, 9, 9, 9, 9, 9, 9))
def bank214(s):
    return [(340+s*d,628) for d in range(119,64,-1)]+[(340+s*65,627),(340+s*64,627)]

def edits214():
    for s,skin in zip((-1,1),SURFACE214):
        for i,((x,z),b) in enumerate(zip(bank214(s),skin,strict=True)):
            # 与小桥内侧北岸同高、同下脚。避开 Y65 原水位，不写水、河床或墙面。
            yield x,66,z,10,6538
            yield x,67,z,10,6538
            yield x,68,z,b,5
            if i in (0,7,14,20,27,34,40,47,54):
                yield x,69,z,0,9098
                yield x,70,z,0,11144
            else:
                # 朱栏为东西通。向桥转角从南来，分别接东和西，预写连接态。
                v=11631 if i!=55 else (11628 if s==-1 else 11643)
                yield x,69,z,0,v

DELTA214=tuple(edits214())


def apply(A,LOW,X=0,Z=0):
    def key(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('安佑宫岸栏越界',x,y,z))
        return k
    def get(x,y,z):
        return int(A[key(x,y,z)])
    todo=[]
    for x,y,z,b,v in DELTA214:
        t=get(x,y,z)
        if t==b:todo.append((key(x,y,z),v))
        elif t!=v:raise ValueError(('岸栏异态',x,y,z,t,b))
    if todo and len(todo)!=len(DELTA214):raise ValueError('岸栏混合前态')
    for s in (-1,1):
        wall=340+s*120
        tip=340+s*63
        if get(wall,69,628)!=6538 or [get(tip,y,627) for y in (68,69,70)]!=[5,9098,11144]:
            raise ValueError(('原垣或桥柱已变',s))
        if any(get(x,65,z)==80 or get(x,71,z)!=0 for x,z in bank214(s)):
            raise ValueError(('北岸高程已变',s))
    for k,v in todo:A[k]=v
    return len(todo)

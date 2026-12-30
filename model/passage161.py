"""R161 影壁南外河三桥北堍。studyK。三条短接，旧石路及桥头不覆写。"""
# 石路圆头的最西列只有 Z2528 一格。遇原铺停笔。三道均循现有脚高。
def _targets():
    for z in (2528,2529,2530):
        for x in range(4409,4426):
            if (x,z)==(4425,2528):continue
            yield x,z,(11,118,6542,11,118,11,6542)[(x+3*z)%7]
    for cx in (4410,4442,4472):
        for z in range(2531 if cx==4410 else 2532,2534):
            for x in range(cx-1,cx+2):
                yield x,z,6 if z==2533 else (118 if x==cx else 11)
PATCH=tuple(_targets())

def apply(A,low,ox=0,oz=0):
    """在三桥、土坡和旧路均已写完后调用。A[z-oz,y-low,x-ox]，异版整组停写。"""
    if not (0<=4409-ox<4473-ox<A.shape[2] and 0<=2528-oz<2555-oz<A.shape[0] and 0<=65-low<73-low<A.shape[1]):
        raise ValueError('R161 所需窗口不全')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    for x,z,k in ((4425,2528,6),(4426,2529,1),(4426,2530,1),(4442,2531,11165),(4472,2531,6)):
        if get(x,68,z)!=k:raise ValueError(('R161 石路已变',x,z))
    for cx,cz in ((4410,2555),(4442,2554),(4472,2554)):
        if get(cx,65,cz)!=80 or get(cx,72,cz)!=7 or get(cx,69,cz-17)!=7140:
            raise ValueError(('R161 桥位或河道已变',cx,cz))
        for x in range(cx-1,cx+2):
            if get(x,68,2534)!=6:raise ValueError(('R161 北堍已变',x))
    todo=[]
    for x,z,k in PATCH:
        s=tuple(get(x,y,z)for y in range(66,72))
        if s[:2]!=(10,10) or s[2]not in (9,k)or any(s[3:]):raise ValueError(('R161 北岸请复核',x,z,s))
        if s[2]==9:todo.append((x,z,k))
    if todo and len(todo)!=len(PATCH):raise ValueError('R161 铺面局部已有改动')
    for x,z,k in todo:A[z-oz,68-low,x-ox]=k
    return len(todo)

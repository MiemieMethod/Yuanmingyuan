"""R231 日日平安报好音。薄面只标记西墙贴落的幅式，不提交实体画像。"""
CASES=[('fuhai','西北方亭楼',2674,1261)]
def veneer(species):
    return species+'_trapdoor[facing=east,half=bottom,open=true,powered=false,waterlogged=false]'
# 视点居东面西，画面从南向北读。仅示素底及屏、几大块偏深色阶。
INK, SILK, WASH = map(veneer,('dark_oak','birch','spruce'))
def layout():
    return {(2669,75-i,1263-j):('air',(SILK,WASH,INK)[int(c)])
            for i,row in enumerate(('01000','01110','10201'))
            for j,c in enumerate(row)}


def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R231 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)

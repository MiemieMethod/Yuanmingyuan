"""R227 南岸内檐与窗下承木。横眉按031-11与绢本分证，其余工艺推拟。
只填空气。任一前态不合即整包退出，undo 原位撤回。
"""
CASES = [('fuhai','夹镜鸣琴',2644,1854),('fuhai','南屏晚钟',2928,1860),('fuhai','活画舫',3098,1918)]
LIP='dark_oak_slab[type=top,waterlogged=false]'
def knee(face):
    return 'dark_oak_stairs[facing='+face+',half=top,shape=straight,waterlogged=false]'

def layout():
    out={}
    for j in range(-3,4):
        out[2644+j,78,1847]=('air',LIP if abs(j)<3 else knee('west' if j<0 else 'east'))
        for x in (2637,2651):
            out[x,78,1854+j]=('air',LIP if abs(j)<3 else knee('north' if j<0 else 'south'))
    # 十字亭四臂，端柱旁的出挑枋头与下托。
    for end in (-9,9):
        for t in (-4,4):
            for x,z,face,axis in [(2928+end,1860+t,'south' if t<0 else 'north','z'),
                                  (2928+t,1860+end,'east' if t<0 else 'west','x')]:
                out[x,75,z]=('air','dark_oak_log[axis='+axis+']')
                out[x,74,z]=('air',knee(face))
    # 三对篷窗上方两边各一托，避让中口。
    for x in (3090,3093,3095,3098,3104,3107):
        out[x,75,1917]=('air',knee('south'))
    return out

def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R227 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)

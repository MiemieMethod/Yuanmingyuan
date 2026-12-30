"""R228 在藏密楼南牖与观澜堂西阶加可撤木作。窗色与槛有诗证，分格和落点推拟。"""
CASES=[('enclosure','藏密楼',2879,672),('fuhai','观澜堂西廊与水阶',3192,1648)]
SILL='stripped_warped_stem[axis=x]'
JAMB='stripped_warped_stem[axis=y]'
POST='stripped_mangrove_log[axis=y]'
RAIL='mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
HEAD='dark_oak_slab[type=bottom,waterlogged=false]'

def layout():
    out={}
    # 两组六格。紧靠旧梃的外皮，原窗棂、下扇和内梯口都留着。
    for a in (2870,2883):
        for x in range(a,a+6):
            for y in (81,85):
                out[x,y,676]=('air',SILL)
        for x in (a,a+5):
            for y in (82,83,84):
                out[x,y,676]=('air',JAMB)
    # 踏步外原石帮落差一格。西望柱落低石，东端插接高石。
    for z in (1644,1652):
        for y in (68,69):
            out[3187,y,z]=('air',POST)
        out[3187,70,z]=('air',HEAD)
        for x in (3188,3189):
            out[x,69,z]=('air',RAIL)
    return out

def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R228 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)

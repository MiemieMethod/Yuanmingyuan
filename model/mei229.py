"""R229。畅襟楼五首诗与澄虚榭卷幔均有文字依据。分挂、颜色及位置可撤。"""
CASES=[('fuhai','畅襟楼',2741,1306),('fuhai','澄虚榭',2198,1640)]
FIELD='stripped_birch_log[axis=y]'
EDGE='stripped_dark_oak_log[axis=y]'
BASE='dark_oak_slab[type=top,waterlogged=false]'
TOP='dark_oak_slab[type=bottom,waterlogged=false]'
CLOTH='warped_planks'
PIVOT='stripped_spruce_log[axis=z]'
BAYS=((1292,1296),(1298,1301),(1304,1308),(1311,1314),(1316,1320))


def layout():
    out={}
    # 东楣内面原梁西侧。五组浅心木框，上下各收半格，绝不占屋名题牌。
    for lo,hi in BAYS:
        for z in range(lo,hi+1):
            out[2746,85,z]=('air',EDGE if z in (lo,hi) else FIELD)
            out[2746,86,z]=('air',TOP)
            out[2746,84,z]=('air',BASE)
    # 正榭东面，室内横梁下收起两帘。明间不加遮挡，次间原花窗及外卷保留。
    for lo in (1630,1645):
        for z in range(lo,lo+6):
            out[2200,77,z]=('air',PIVOT if z in (lo,lo+5) else CLOTH)
            out[2200,76,z]=('air',BASE)
    return out

def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R229 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)

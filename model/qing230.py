"""R230 澄虚榭南书房功能示意。限南翼室内借位，不改房名，整组可撤。"""
CASES=[('fuhai','含清晖',2211,1674)]
BOOK='bookshelf'
EDGE='stripped_dark_oak_log[axis=y]'
CAP='dark_oak_slab[type=bottom,waterlogged=false]'
PAPER='white_carpet'
COVER='cyan_carpet'
BAYS=((1671,2211,2215),(1677,2212,2214))


def layout():
    out={}
    # 三间中央，沿前后窗槛内各一具矮书格，侧板、书心与压沿不遮开扇。
    for z,lo,hi in BAYS:
        for x in range(lo,hi+1):
            out[x,71,z]=('air',EDGE if x in (lo,hi) else BOOK)
            out[x,72,z]=('air',CAP)
    # 东间原几上留一格素面，薄层示书纸与书衣。蓝白只借画中设色。
    out[2216,72,1674]=('air',COVER)
    out[2217,72,1674]=('air',PAPER)
    return out

def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R230 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)

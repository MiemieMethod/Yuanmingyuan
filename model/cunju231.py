"""R231 北远山村。畦边秧马与采叶筐，初夏农事陈设。室内木架及确址推拟。"""
PANES = [('north', '村北田畦与秧马', 2207, 297), ('north', '北岸东院', 2229, 321)]
NAMES = {0: 'air', 150: 'dark_oak_log[axis=z]', 163: 'stripped_spruce_log[axis=y]', 7717: 'spruce_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]', 7737: 'spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]', 11030: 'spruce_slab[type=bottom,waterlogged=false]', 11072: 'bamboo_slab[type=bottom,waterlogged=false]', 262: 'oak_leaves[distance=7,persistent=true,waterlogged=false]', 6037: 'spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]', 6053: 'spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]', 6069: 'spruce_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=false]', 6085: 'spruce_trapdoor[facing=east,half=bottom,open=true,powered=false,waterlogged=false]'}

# 按每一固定 XZ 自 Y69 起，逐行保留旧态与目标态。只列实际变化，重复调用无增量。
def plan():
    cells = {}
    for y,b,t in [(69, 0, 7717)]: cells[2206,y,297] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 11030)]: cells[2207,y,297] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 11030)]: cells[2208,y,297] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 7737)]: cells[2209,y,297] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 6069)]: cells[2223,y,320] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 6037)]: cells[2224,y,319] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 262)]: cells[2224,y,320] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 6053)]: cells[2224,y,321] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 6037)]: cells[2225,y,319] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 11072)]: cells[2225,y,320] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 6053)]: cells[2225,y,321] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 6085)]: cells[2226,y,320] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 6069)]: cells[2237,y,319] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 6069)]: cells[2237,y,320] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 163), (71, 0, 163), (72, 0, 163)]: cells[2238,y,318] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11072), (71, 0, 150), (72, 0, 11072)]: cells[2238,y,319] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11072), (71, 0, 150), (72, 0, 11072)]: cells[2238,y,320] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11072), (71, 0, 150), (72, 0, 262)]: cells[2238,y,321] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 163), (71, 0, 163), (72, 0, 163)]: cells[2238,y,322] = (NAMES[b],NAMES[t])
    return cells

def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        if not (0 <= z-oz < A.shape[0] and 0 <= y-low < A.shape[1] and 0 <= x-ox < A.shape[2]):
            raise IndexError((x,y,z))
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('北畦与院落原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

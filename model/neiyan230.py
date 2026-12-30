"""R230 故宫书00004286。北三间和岚镜舫按原轴取形，隔扇开法和坐具用途推拟。"""
PANES = [('north', '北折廊三间房', 1904, 546), ('north', '岚镜舫', 1926, 510)]
NAMES = {0: 'air', 21: 'dark_oak_planks', 22: 'mangrove_planks', 148: 'dark_oak_log[axis=x]', 150: 'dark_oak_log[axis=z]', 184: 'stripped_mangrove_log[axis=y]', 11060: 'dark_oak_slab[type=bottom,waterlogged=false]', 185: 'stripped_mangrove_log[axis=z]', 183: 'stripped_mangrove_log[axis=x]', 5946: 'white_stained_glass', 11058: 'dark_oak_slab[type=top,waterlogged=false]'}

# 按每一固定 XZ 自 Y69 起，逐行保留旧态与目标态。只列实际变化，重复调用无增量。
def plan():
    cells = {}
    for y,b,t in [(70, 0, 21)]: cells[1893,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21)]: cells[1893,y,549] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1894,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1894,y,549] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1895,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1896,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1897,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1898,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1898,y,549] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21)]: cells[1899,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21)]: cells[1899,y,549] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21), (71, 0, 185), (72, 0, 5946), (73, 0, 5946), (74, 0, 185), (75, 0, 150)]: cells[1900,y,543] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 184), (75, 0, 184)]: cells[1900,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 184), (75, 0, 184)]: cells[1900,y,548] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21), (71, 0, 185), (72, 0, 5946), (73, 0, 5946), (74, 0, 185), (75, 0, 150)]: cells[1900,y,549] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1908,y,546] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21), (71, 0, 183), (72, 0, 5946), (73, 0, 5946), (74, 0, 183), (75, 0, 148)]: cells[1909,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 11060)]: cells[1909,y,546] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 183), (75, 0, 148)]: cells[1910,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 183), (75, 0, 148)]: cells[1911,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 183), (75, 0, 148)]: cells[1912,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 183), (75, 0, 148)]: cells[1913,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 183), (75, 0, 148)]: cells[1914,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21), (71, 0, 183), (72, 0, 5946), (73, 0, 5946), (74, 0, 183), (75, 0, 148)]: cells[1915,y,544] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185), (71, 0, 5946), (72, 0, 5946), (73, 0, 185), (74, 0, 150), (75, 0, 150)]: cells[1921,y,508] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 184), (70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 184), (75, 0, 150)]: cells[1921,y,509] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 184), (70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 184), (75, 0, 150)]: cells[1921,y,511] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185), (71, 0, 5946), (72, 0, 5946), (73, 0, 185), (74, 0, 150), (75, 0, 150)]: cells[1921,y,512] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185)]: cells[1926,y,509] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185), (71, 0, 11060)]: cells[1926,y,510] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185)]: cells[1926,y,511] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 22)]: cells[1927,y,509] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 11060)]: cells[1927,y,510] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 22)]: cells[1927,y,511] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185), (71, 0, 5946), (72, 0, 5946), (73, 0, 185), (74, 0, 150), (75, 0, 150)]: cells[1931,y,508] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 184), (70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 184), (75, 0, 150)]: cells[1931,y,509] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 11058), (74, 0, 185), (75, 0, 150)]: cells[1931,y,510] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 184), (70, 0, 184), (71, 0, 184), (72, 0, 184), (73, 0, 184), (74, 0, 184), (75, 0, 150)]: cells[1931,y,511] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21), (70, 0, 185), (71, 0, 5946), (72, 0, 5946), (73, 0, 185), (74, 0, 150), (75, 0, 150)]: cells[1931,y,512] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21)]: cells[1933,y,508] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 21)]: cells[1933,y,512] = (NAMES[b],NAMES[t])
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
            raise ValueError(('舫内与北三间原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

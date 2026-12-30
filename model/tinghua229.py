"""R229 静香屋案梅、课农轩榴花、一堂和气庭兰。定物不定点，均可撤。"""
PANES = [('west', '静香屋', 1212, 1141), ('north', '课农轩', 2128, 355), ('north', '一堂和气前抱厦与东厢', 1909, 574)]
NAMES = {0: 'air', 21: 'dark_oak_planks', 148: 'dark_oak_log[axis=x]', 150: 'dark_oak_log[axis=z]', 163: 'stripped_spruce_log[axis=y]', 514: 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]', 8567: 'flower_pot', 10587: 'white_carpet', 9230: 'red_terracotta'}

# 按每一固定 XZ 在 Y69 以上，逐行保留旧态与目标态。只列实际变化，重复调用无增量。
def plan():
    cells = {}
    for y,b,t in [(70, 0, 9230), (71, 0, 514), (72, 0, 10587)]: cells[1210,y,1142] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21), (71, 0, 10587)]: cells[1213,y,1139] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 21), (71, 0, 8567)]: cells[1213,y,1140] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514)]: cells[1906,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1906,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514)]: cells[1906,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 10587)]: cells[1907,y,572] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1907,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 148), (74, 0, 163), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 10587)]: cells[1907,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1907,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 10587)]: cells[1907,y,576] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 10587)]: cells[1908,y,571] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 514), (77, 0, 514)]: cells[1908,y,572] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514), (79, 0, 10587)]: cells[1908,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 148), (73, 0, 163), (74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514)]: cells[1908,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514), (79, 0, 10587)]: cells[1908,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514)]: cells[1908,y,576] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1908,y,577] = (NAMES[b],NAMES[t])
    for y,b,t in [(76, 0, 514), (77, 0, 10587)]: cells[1909,y,570] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 10587)]: cells[1909,y,571] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 150), (75, 0, 163), (76, 0, 514), (77, 0, 514), (78, 0, 10587)]: cells[1909,y,572] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 150), (74, 0, 163), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514), (79, 0, 10587)]: cells[1909,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(69, 0, 163), (70, 0, 163), (71, 0, 163), (72, 0, 163), (73, 0, 163), (74, 0, 163), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514), (79, 0, 10587)]: cells[1909,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 150), (73, 0, 163), (74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514), (79, 0, 10587)]: cells[1909,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 150), (74, 0, 163), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 10587)]: cells[1909,y,576] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1909,y,577] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 10587)]: cells[1909,y,578] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 514), (77, 0, 514)]: cells[1910,y,571] = (NAMES[b],NAMES[t])
    for y,b,t in [(75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 10587)]: cells[1910,y,572] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514)]: cells[1910,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(71, 0, 148), (72, 0, 163), (73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514), (79, 0, 10587)]: cells[1910,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 514), (78, 0, 514)]: cells[1910,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1910,y,576] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 514)]: cells[1910,y,577] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (76, 0, 514), (77, 0, 10587)]: cells[1911,y,572] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 10587)]: cells[1911,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 148), (73, 0, 163), (74, 0, 514), (75, 0, 514), (76, 0, 10587)]: cells[1911,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 10587)]: cells[1911,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(74, 0, 514), (75, 0, 514), (76, 0, 10587)]: cells[1911,y,576] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 10587)]: cells[1912,y,573] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514)]: cells[1912,y,574] = (NAMES[b],NAMES[t])
    for y,b,t in [(73, 0, 514), (74, 0, 514), (75, 0, 514), (76, 0, 10587)]: cells[1912,y,575] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 9230)]: cells[2118,y,357] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 514)]: cells[2119,y,356] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 9230), (71, 0, 163), (72, 0, 514), (73, 0, 514)]: cells[2119,y,357] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 514)]: cells[2119,y,358] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 514), (73, 0, 9230)]: cells[2120,y,357] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 514), (73, 0, 9230)]: cells[2136,y,357] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 514)]: cells[2137,y,356] = (NAMES[b],NAMES[t])
    for y,b,t in [(70, 0, 9230), (71, 0, 163), (72, 0, 514), (73, 0, 514)]: cells[2137,y,357] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 514)]: cells[2137,y,358] = (NAMES[b],NAMES[t])
    for y,b,t in [(72, 0, 9230)]: cells[2138,y,357] = (NAMES[b],NAMES[t])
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
            raise ValueError(('三处花木原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

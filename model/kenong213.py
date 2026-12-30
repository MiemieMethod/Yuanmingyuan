"""北远山村。样040-1南向界线续接纵排，屋背环线按低土冈表现。
不仿早图重起阁楼。墙材沿用西段，折点、坡高及缓坡层次是格上推拟。
"""
NAME = '南岸横墙东段与临溪屋后低冈'
PANES = [('north', NAME, x, 411) for x in (2187,2218,2249)]
NAMES = {
    0: 'air',
    9: 'grass_block[snowy=false]',
    10: 'dirt',
    6543: 'mud_bricks',
    9216: 'white_terracotta',
    23358: 'deepslate_tile_slab[type=bottom,waterlogged=false]',
}


def ridge():
    # 临溪横房之南，南北纵房以西。两端回抱，西北另留一个矮肩。
    # 两片之间保留平地，冈脚不盖原树，不抬东檐和西侧巷面。
    lobes = ((2191,400,3.2,2.7,1.0),
             (2193,411,4.2,5.1,1.75),(2195,415,7.5,5.9,2.5),
             (2203,416,9.7,5,2.0),(2210,417,7.5,4.6,2.1),
             (2217,415,9.4,6.8,3.15),(2223,412,5.7,6.7,2.6),
             (2225,407,3.65,4.6,1.75))
    tops = {}
    for x in range(2187,2231):
        for z in range(397,423):
            h = max((1-((x-a)/rx)**2-((z-b)/rz)**2)*s
                    for a,b,rx,rz,s in lobes)
            n = int(h + .60 + (((x*19+z*37+x*z*13)%17)-8)*.019)
            if n > 0:
                tops[x,z] = n
    # 相邻各列最多一级。高点只准往下收，绝不改动原低地范围。
    for _ in range(3):
        for x,z in tops:
            tops[x,z] = min(tops[x,z],1+min(tops.get(p,0) for p in
                           ((x-1,z),(x+1,z),(x,z-1),(x,z+1))))
    return tops


def wall():
    # 接原横墙东头，向北两格借纵排南山外一格的旧石沿。东端原坡道不封。
    return ([(x,426,69) for x in range(2181,2236)] +
            [(2235,425,69)] + [(x,424,70) for x in range(2235,2246)])


def plan():
    out = {}
    def put(x,y,z,s,previous=0):
        assert (x,y,z) not in out and s != previous
        out[x,y,z] = NAMES[previous], NAMES[s]
    for x,z,base in wall():
        if base==69:
            put(x,69,z,6543)
        for y in (70,71,72):
            put(x,y,z,9216)
        put(x,73,z,23358)
    for (x,z),h in ridge().items():
        put(x,68,z,10,9)
        for j in range(1,h):
            put(x,68+j,z,10)
        put(x,68+h,z,9)
    return out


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
            raise ValueError(('北远山村南岸原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

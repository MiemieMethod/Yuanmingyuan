"""R226 长春仙馆两院。嘉庆咏景于现有阶槛和墙面表达，株位和墙段可撤换。"""
CASES = (('palace','随安室及东套殿',982,2320),
         ('palace','藤影花丛',912,2317),
         ('palace','藤影花丛',912,2349))


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    green = 'oak_leaves[distance=7,persistent=true,waterlogged=false]'
    light = 'azalea_leaves[distance=7,persistent=true,waterlogged=false]'
    stem = 'oak_log[axis=y]'
    # 阶竹从窗外土面生，不占东水法、北竹池。用止长竹梢。
    for x,z,h in ((976,2320,4),(977,2321,3),(978,2320,5),(979,2321,4)):
        for j in range(1,h+1):
            leaf = 'large' if j==h else 'small' if j==h-1 else 'none'
            put(x,68+j,z,f'bamboo[age=1,leaves={leaf},stage={int(j==h)}]')
    # 槛前南偏东的矮榴。冠下可见枝干，朱点示夏花。
    for y in range(69,72):
        put(984,y,2324,stem)
    for y,rows in [(71,('..go.','.g|g.','.rg..')),
                   (72,('.ggr.','ogggo','.ogo.')),
                   (73,('..o..','.og..','.....'))]:
        for z,row in enumerate(rows,2323):
            for x,q in enumerate(row,982):
                if q in 'ogr':
                    put(x,y,z,{'o':green,'g':light,'r':'red_terracotta'}[q])

    # 后垣两段各依墙起一藤，避开三处通口。
    for root,lo,top,mid,low in (
            (904,903,'ggogoog','o|g.ggo','.|..o..'),
            (920,917,'oggog','.og|o','.o.|.')):
        for y,row in [(70,low),(71,mid),(72,top)]:
            for x,q in enumerate(row,lo):
                if q in 'og':
                    put(x,y,2318,green if q=='o' else light)
                elif q=='|':
                    assert x==root
                    put(x,y,2318,stem)
        put(root,69,2318,stem)
    # 面南的右砌，春花后留疏密参差的绿丛。
    for z,row in enumerate(('...f.o...','.fog.gg.f','oggo..ogf','.ogf.fgo.','..f...f..'),2344):
        for x,q in enumerate(row,901):
            if q in 'ogf':
                put(x,69,z,{'o':green,'g':light,'f':'fern'}[q])
    for x,z in ((903,2346),(907,2346),(908,2347)):
        put(x,70,z,light)
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R226 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R226 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)

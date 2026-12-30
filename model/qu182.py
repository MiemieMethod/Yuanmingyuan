"""远瀛观后北渠两处干肩。只接已有石面，保留五间房、墙及原跨。
低盖和踏级是工程推拟，不据早图恢复北门或另出高桥。
"""


def apply(A, low, ox=0, oz=0, book=None):
    """在 qu168 与 turn175 之后执行。局部和总装均按 z,y,x 读写。"""
    from blockstates import sid
    def key(x, y, z):
        p = z - oz, y - low, x - ox
        if any(k < 0 or k >= n for k, n in zip(p, A.shape)):
            raise ValueError(('qu182 窗口', x, y, z))
        return p

    def require(x, y, z, names):
        if int(A[key(x, y, z)]) not in [sid(n) for n in names]:
            raise ValueError(('qu182 接点', x, y, z, names))

    # 原盖两沿及落脚只读，尤其保留东北半石所经旧线。
    require(4198, 67, 486, ['andesite_slab'])
    require(4199, 66, 486, ['andesite'])
    require(4200, 67, 486, ['stone'])
    require(4201, 68, 486, ['smooth_stone'])
    require(4209, 67, 486, ['andesite_slab'])
    for x in range(4201, 4208):
        for z in range(486, 497):
            require(x, 64, z, ['water'])
            require(x, 65, z, ['water'])
            require(x, 66, z, ['air'])
        require(x, 68, 499, ['polished_andesite_slab'])
        require(x, 67, 500, ['tuff','moss_block','stone','andesite','mossy_cobblestone'])
        require(x, 68, 502, ['grass_block'])
        require(x, 69, 501, ['air'])
    for x in range(4203, 4206):
        require(x, 68, 501, ['andesite_slab'])

    # 北侧西翼与原 Z485 上岸石同坡。另一翼留给 1491 折上原路。
    changes = [(4199,67,486,'andesite_slab','andesite'),
               (4200,68,486,'air','polished_andesite_slab')]
    # 南岸横石路从盖上退半级又半级后，往南接旧草岸。
    # 在原七宽投影内续两边半级。不升横路，不连墙，不换中间原三块踏面。
    for x, stone in enumerate(('tuff','andesite','stone','andesite','stone','andesite','tuff'), 4201):
        changes.append((x,67,501,'grass_block',stone))
        if abs(x-4204) > 1:
            changes.append((x,68,501,'fern' if x == 4207 else 'air','andesite_slab'))

    rows=[]
    for x,y,z,before,after in changes:
        current = int(A[key(x,y,z)])
        if current == sid(after):
            continue
        if current != sid(before):
            raise ValueError(('qu182 干肩原格变动',x,y,z,before,current))
        rows.append([x,y,z,int(sid(after))])
    for x,y,z,k in rows:
        A[key(x,y,z)] = k
    if book is not None:
        book.extend(rows)
    return len(rows)

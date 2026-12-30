"""如园北码头。按准底的临水横格补台外踏，踏宽、石色和收脚推拟。
保留入堂三道原阶和旧平台两梢，踏下的干石止于原水边。
"""
CASES = [('changchun', '延清堂北码头临水石阶', 4924, 2019)]
PALETTE = {
    'air': 0, 'grass_block[snowy=false]': 9, 'dirt': 10,
    'spruce_planks': 16, 'gravel': 118, 'tuff': 20940, 'moss_block': 22388,
    'stone_bricks': 6538, 'smooth_stone': 11165,
    'andesite_slab[type=bottom,waterlogged=false]': 13998,
    'stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]': 7140,
}


def edits213():
    names = {v:k for k,v in PALETTE.items()}
    def cell(x,y,z,a,b):
        return x,y,z,names[a],names[b]
    # 三排均向堂升。两侧收在木台边，外沿留原石、草及水面。
    for x in range(4919,4930):
        edge = x in (4919,4929)
        yield cell(x,68,2020,16,11165 if edge else 7140)
        for z,y,top in ((2019,67,{4923:20940,4924:118,4928:118}),
                        (2018,66,{4920:118,4926:22388,4927:118})):
            yield cell(x,y,z,10,6538 if edge else 7140)
            yield cell(x,y+1,z,top.get(x,9),13998 if edge else 0)
    # 中心既有干岸，西两格留坡，东三格不填水。
    for x in range(4922,4926):
        yield cell(x,66,2017,9,13998 if x==4922 else 0)
        yield cell(x,65,2017,10,11165)


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x,y,z,old,new in edits213():
        k=z-oz,y-low,x-ox
        if not all(0 <= i < n for i,n in zip(k,grid.shape)):
            raise IndexError(('ry213',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('ry213',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

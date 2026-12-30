"""studyQ，东溪石山内夹阶石脚。末段写入，不经分区地形外扩。"""
CASES = [('fuhai', '东溪石山与折廊', 3305, 1896)]
GRASS = 'grass_block[snowy=false]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MOSS = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'
UP = 'andesite_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'
STONES = dict(u=UP, t='tuff', a='andesite', r='stone', m='mossy_cobblestone', h=HALF, b=MOSS)

# X, Z, 原脚高（整格）, 从下至上添配石。b/h 仅在顶层，半级为工程拟合。
# 仅顺图76山内两股旧蹬道扶住阶肩。溪边、山北石带间草隙、折廊原样保留。
TOES = (
    (3303, 1895, 70, 'h'),
    (3303, 1897, 69, 'rtu'),
    (3303, 1898, 69, 'tarb'),
    (3300, 1896, 70, 't'),
    (3300, 1897, 69, 'rah'),
    (3300, 1898, 71, 'm'),
    (3305, 1894, 70, 'h'),
    (3305, 1896, 70, 'tb'),
    (3311, 1895, 70, 'rh'),
    (3311, 1896, 71, 'a'),
    (3311, 1897, 70, 'th'),
    (3304, 1891, 69, 'a'),
)

def layout():
    out = {}
    for x,z,y,stack in TOES:
        if y == 69:
            out[x,68,z] = ('coarse_dirt' if z == 1891 else GRASS, 'tuff')
        for j,ch in enumerate(stack):
            out[x,y+j,z] = ('air', STONES[ch])
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R204 东溪夹阶石脚旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)

"""南屏晚钟东桥外西横屋西南，干地山嘴。旧桥、岸脚和砾路原样保留。"""
CASES = [('fuhai', '东桥外临湖屋群', 3004, 1845)]
GRASS = 'grass_block[snowy=false]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MAT = dict(a='andesite', t='tuff', s='stone',
           m='mossy_cobblestone', h=HALF)
# Z、首 X、从原表上方起的新石层。中部叠高，北、西及向路一边出低茬。
# 原表西侧低坡为67，路边68，南段原石顶69。下文另列收在石下的草土。
BEDS = (
    (1842,3001,'h t ah'),
    (1843,3000,'h s ta sh h'),
    (1844,3000,'m th sa ta a h'),
    (1845,2999,'h at a tm th s h h'),
    (1846,2999,'a s ah ta as ta th a'),
    (1847,3000,'h s t a sh m'),
    (1848,3001,'h h m a h'),
    (1849,3003,'h h'),
)


def layout():
    out = {}
    for z,x0,line in BEDS:
        for x,column in enumerate(line.split(),x0):
            bottom = 68 if x < {1842:3004,1843:3004,1844:3004,1845:3001,1846:3000}.get(z,0) else 69
            if z >= 1847 and 3002 <= x <= 3003 + int(z == 1849):
                bottom = 70
            for y,token in enumerate(column,bottom):
                assert (x,y,z) not in out
                out[x,y,z] = 'air',MAT[token]
    for x,y,z,old,new in ((3001,67,1842,GRASS,'andesite'),
                          (3001,67,1844,GRASS,'tuff'),
                          (3004,68,1843,GRASS,'andesite'),
                          (3005,68,1844,GRASS,'stone'),
                          (3006,68,1845,GRASS,'tuff'),
                          (3006,68,1846,'coarse_dirt','andesite')):
        assert (x,y,z) not in out
        out[x,y,z] = old,new
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R203 东桥西南山嘴旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)

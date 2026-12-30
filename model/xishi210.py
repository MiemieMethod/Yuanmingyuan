"""西水关东，舫西首隔水的两簇岸石。只在网格末段沿原床逐列搭接。"""
NAME = '活画舫西首溪南叠石'
CASES = [('fuhai', NAME, 3067, 1933)]
WATER = 'water[level=0]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MOSS = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'

# Z、X 起点、露出水面半格数（十六进制）、从水面到原床的水格数。
# 留白位置不写入。西首较高，东簇南错，北口及东岬不接舫。
SHORE = (
    (1927, 3067, '01', '33'),
    (1928, 3066, '1340', '3333'),
    (1929, 3063, '..25752', '..33333'),
    (1930, 3065, '68A53', '33332'),
    (1931, 3063, '..9CA52', '..22222'),
    (1932, 3062, '4579BB72..120', '22222222..222'),
    (1933, 3065, '.A863..543', '.2222..222'),
    (1934, 3062, '....845357983', '....222222222'),
    (1935, 3063, '.46763457982', '.22222222222'),
    (1936, 3064, '2358874786', '2222222222'),
    (1937, 3064, '1567776773', '2222222221'),
    (1938, 3064, '1256666661', '2222221111'),
    (1939, 3064, '.145436', '.211111'),
    (1940, 3065, '13', '11'),
)
def layout():
    edits = {}
    for z,x0,profile,depth in SHORE:
        assert len(profile) == len(depth)
        for i,c in enumerate(profile):
            if c == '.':
                continue
            x = x0 + i
            h = int(c,16)
            end = 66 + h//2
            root = 66 - int(depth[i])
            for y in range(root,end):
                # 低部深色，出水后按层换石，避免齐缝。
                stripe = (x//2 + (z+1)//3 + y) % 7
                if y < 66:
                    stone = ('tuff','stone','tuff','andesite','andesite','tuff','stone')[stripe]
                elif y == 66 and stripe in (1,3):
                    stone = 'mossy_cobblestone'
                else:
                    stone = ('andesite','stone','stone','andesite','tuff','andesite','stone')[stripe]
                edits[x,y,z] = WATER if y < 66 else 'air', stone
            if h%2:
                edits[x,end,z] = 'air', MOSS if end < 68 and (x+z)%3 else HALF
    # 三片无根浮叶平移两格，保留水关内原有的五格连续净面。
    for x,z in ((3062,1921),(3064,1922),(3066,1922)):
        edits[x,66,z] = 'lily_pad','air'
        edits[x,66,z-2] = 'air','lily_pad'
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R210 溪南叠石旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)

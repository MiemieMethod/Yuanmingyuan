"""岩水澄华东部，溪西横屋折廊及方端。分区成形后落格，不外推岸线。

图76定折向，样1203与故宫书00005462校方端。平面按两横屋间距收窄，
以西屋东檐现成的通道接南端。檐高、瓦色、截角与坐槛均为推拟。
"""

NAME = '岩水澄华东部溪西折廊与方端'
CASE = ('fuhai', NAME, 3258, 1923)
TILE = 'deepslate_tiles'
HALF = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
BOARD = 'dark_oak_slab[type=top,waterlogged=false]'
STONE = 'andesite'
STEP = 'andesite_slab[type=bottom,waterlogged=false]'
COLUMN = 'stripped_spruce_log[axis=y]'
BX = 'dark_oak_log[axis=x]'
BZ = 'dark_oak_log[axis=z]'

# 方端北向敞开。廊轴先出东，再南下收回，南折借原横屋东檐，
# 保留 X3264、Z1931 以北的外路、东侧独石及两屋之间的视隙。
POSTS = ((3256,1921),(3260,1921),(3256,1925),(3260,1925),
         (3262,1922),(3263,1926),(3259,1928),(3261,1928),
         (3259,1932),(3261,1932),(3259,1936),(3263,1936),(3262,1934))


def footprint():
    rows = [(3256,3260),(3256,3262),(3256,3263),(3256,3263),(3256,3263),
            (3260,3263),(3259,3262)] + [(3259,3261)]*6 + [(3259,3264)]*4
    return {(x,z) for z,(l,r) in enumerate(rows,1921) for x in range(l,r+1)}


def layout():
    floor = footprint()
    cells = {}
    def put(x,y,z,block):
        cells[x,y,z] = block

    # 外缘以素石收边，南端同高搭接旧檐下台明。北端不伸入水中。
    for x,z in sorted(floor):
        edge = any((x+i,z+j) not in floor for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
        put(x,69,z,STONE if edge else 'stone_bricks')
    for x in (3263,3264):
        put(x,69,1933,STEP)
    for x,z in POSTS:
        put(x,70,z,'polished_diorite')
        for y in range(71,74):
            put(x,y,z,COLUMN)
    for z in (1922,1923,1924):
        put(3256,70,z,BOARD)
    for x in (3257,3258,3259):
        put(x,70,1925,BOARD)

    # 檐下各柱对穿枋，弧端用两次退进收束。挂落占最上层，留三格净空。
    for x,z in sorted(floor):
        if z in (1921,1925,1928,1932,1934,1936) or (z in (1922,1926) and x>=3260):
            beam = BX
        elif x in (3256,3259,3260,3261,3263):
            beam = BZ
        else:
            beam = 'dark_oak_planks'
        put(x,74,z,beam)
    for x,z in POSTS:
        for dx,dz,side in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
            a,b=x+dx,z+dz
            if (a,b) not in floor or (a,b) in POSTS:
                continue
            if (dx and z in (1921,1925,1928,1932,1936)) or (dz and x in (3256,3259,3261)):
                put(a,73,b,'dark_oak_stairs[facing='+side+',half=top,shape=straight,waterlogged=false]')

    # 方端四面收小脊，廊顶更低。西南树枝下只出木檐，不砍树。
    eaves = {(x+dx,z+dz) for x,z in floor for dx in (-1,0,1) for dz in (-1,0,1)} - floor
    for x,z in sorted(eaves):
        if x>=3264 or z>=1937 or (x<3258 and z>=1926):
            continue
        if all((x+i,z+j) not in floor for i,j in ((1,0),(-1,0),(0,1),(0,-1))):
            continue
        put(x,74,z,BOARD)
        put(x,75,z,HALF)
    for x,z in sorted(floor):
        crown = (3257<=x<=3259 and 1922<=z<=1924)
        spine = ((z==1923 and 3260<=x<=3262) or (x==3262 and 1924<=z<=1926)
                 or (z==1926 and 3260<=x<=3261) or (x==3260 and 1927<=z<=1935)
                 or (z==1935 and 3261<=x<=3263) or (x==3263 and z==1936))
        put(x,75,z,TILE if crown or spine or z==1937 else HALF)
        if crown or spine:
            put(x,76,z,TILE if (x,z)==(3258,1923) else HALF)
    return cells


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    air, grass = resolve('air'), resolve('grass_block[snowy=false]')
    change = []
    for (x,y,z),material in layout().items():
        column = A[z-z0,:,x-x0]
        if column[65-low] == resolve('water'):
            raise ValueError(('溪西折廊落水',x,z))
        if y==69 and column[68-low]==air:
            if column[67-low]!=grass:
                raise ValueError(('方端下无土肩',x,z))
            change.append((x,68,z,resolve('tuff')))
        old = int(column[y-low])
        if old!=air and not (y==69 and old==grass):
            raise ValueError(('溪西折廊有占格',x,y,z,old))
        change.append((x,y,z,resolve(material)))
    for x,y,z,value in change:
        A[z-z0,y-low,x-x0] = value
    return len(change)

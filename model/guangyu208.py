"""广育宫两角房门楣、北横屋窗下槛及西院台身。只在末段实格写入。"""
CASES = [('fuhai','广育宫下院两角房',2807,1856),
         ('fuhai','广育宫下院两角房',2852,1856),
         ('fuhai','广育宫西院北屋',2792,1889),
         ('fuhai','广育宫西侧小院',2775,1901),
         ('fuhai','广育宫西侧小院',2784,1932)]
CARDS = (1034,1034,1259,1035,1035)
TX = 'dark_oak_log[axis=x]'
TZ = 'dark_oak_log[axis=z]'
PANE = 'white_stained_glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]'
SILL = 'stripped_spruce_log[axis=z]'


def layout():
    out = {}
    # 下院南向门洞三格净高不变。两侧短搭抵内收扇上，门枋上接灰瓦底。
    for u,s in ((2804,-1),(2852,1)):
        for i in (-2,2):
            out[u+i,74,1858] = 'air', TZ
        for i in (-3,-1,0,1,3,4):
            out[u+s*i,75,1859] = 'air', 'dark_oak_planks'
        for z in range(1853,1859):
            out[u-4*s,71,z] = TX,TZ

    # 北屋东山窗下比照本屋南次间槛高，保留两道透光及中柱。
    for z in (1887,1889):
        out[2791,86,z] = PANE,SILL

    # 图139给毛石压沿的材料参考。顺旧台墙外缘，仅换西、南临空皮。
    # 数字是冻结版相邻山坡第一格空气标高，不改压沿和坡线。
    west = (81,81,81,81,81,82,82,82,81,81,81,81,81,82,82,82,
            82,82,82,82,82,82,82,82,82,82,82,82,81,81,81,80)
    south = (82,80,78,77,75,75,74,73,73,73,74,75,76,77,77,78,79,80,81,82)
    def face(x,z,foot):
        # 用分散的浅灰及青灰石斑，保留数块原色。赭石只排零星几点。
        rock = ('stone','andesite','tuff','cobblestone','andesite','stone','tuff','andesite')
        ochre = {(2778,80),(2782,77),(2783,77),(2789,79),(2790,80),
                 (2784,74),(2786,81),(2792,80),(2780,82)}
        for y in range(foot,83):
            u = x-2776 if z==1917 else 1917-z
            j = (u*59 + 103*y + 19*u*y + y*y*17 + 13*(u//2))%101
            stone = rock[j%len(rock)]
            if z==1917 and (x,y) in ochre:
                stone = 'granite'
            elif y==foot and j%5==2:
                stone = 'mossy_cobblestone'
            if stone!='cobblestone':
                out[x,y,z] = 'cobblestone',stone
    for i,b in enumerate(west):
        face(2776,1886+i,b)
    for i,b in enumerate(south):
        face(2776+i,1917,b)
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R208 广育宫旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)

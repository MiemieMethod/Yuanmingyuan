"""夹镜鸣琴。宫西山嘴背坡与隔河南屋，均在最终实格中补接。"""
# 这里的坐标是 lay62 截取的中心，山嘴在旧登记点以东，沿用原名。
CASES = {1759: ('fuhai', '夹镜鸣琴东湾山嘴', 2780, 1881),
         1712: ('fuhai', '夹镜鸣琴隔河南岸短屋', 2655, 1976)}
GRASS = 'grass_block[snowy=false]'
MOSS = 'moss_block'
BEAM = 'dark_oak_log[axis=z]'
# 从北到南，每行自 X2778 向东。只收旧土切面，不包砌墙、墙门和水岸。
TOE = (
    (69,),
    (70, 69),
    (71, 70, 69),
    (72, 71, 70, 69),
    (72, 71, 70, 70, 69),
    (73, 72, 71, 70, 70, 69),
    (74, 73, 72, 71, 70, 69, 69),
    (75, 74, 73, 72, 71, 70, 69, 69),
)
# 岩肋取窄，表面的草缝在两列石间断续，岩脚收在土里。
SKIN = ('g', 'gg', 'gmg', 'magg', 'tmmgg', 'gatmgg', 'ggmaggg', 'mggaatmg')


def layout(site):
    cells = {}
    if site == 1759:
        skin = {'g': GRASS, 'm': MOSS, 't': 'tuff', 'a': 'andesite'}
        for j, row in enumerate(TOE):
            z = 1877 + j
            for i, top in enumerate(row):
                x = 2778 + i
                base = max(68, 67+j-4*i)
                surface = skin[SKIN[j][i]]
                for y in range(68, top+1):
                    if y > base:
                        old = 'air'
                    elif (i,j,y) == (0,4,71):
                        old = MOSS
                    else:
                        old = GRASS if y in (68, base) else 'dirt'
                    new = surface if y == top else 'dirt'
                    if y == top-1 and surface in ('andesite', 'tuff'):
                        new = 'stone'
                    if old != new:
                        cells[x,y,z] = (old,new)
    elif site == 1712:
        # 只接南北柱轴上的进深梁。两层各退两格，沿老额枋、柱头至正脊。
        for x in (2652,2658):
            for y, span in ((76,3), (77,1)):
                for dz in range(-span,span+1):
                    cells[x,y,1976+dz] = ('air', BEAM)
    else:
        raise KeyError(site)
    return cells


def apply(A, low, site, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x,y,z),(old,new) in layout(site).items():
        ix = (z-z0, y-low, x-x0)
        if int(A[ix]) != resolve(old):
            raise ValueError(('夹镜鸣琴底格不符',site,x,y,z,old,int(A[ix])))
        changes.append((ix, resolve(new)))
    for ix,block in changes:
        A[ix] = block
    return len(changes)

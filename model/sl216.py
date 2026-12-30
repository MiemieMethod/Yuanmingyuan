"""G725。南山亭北阶迎水，西磴另从石间折进，后石沿现有台壁出挑。"""
CASES = [('changchun', '狮子林占峰亭', 4840, 866)]
LO = 'andesite_slab[type=bottom,waterlogged=false]'
HI = 'andesite_slab[type=top,waterlogged=false]'
UP = 'andesite_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
PALETTE = {'air':0, 'tuff':20940, 'stone':1, 'andesite':6, 'cobblestone':14,
           'mossy_cobblestone':2353, LO:13998, HI:13996, UP:13632}
ROCK = dict(t='tuff',s='stone',a='andesite',c='cobblestone',
            m='mossy_cobblestone',h=LO,u=HI)

def edits216():
    # 西北岔借既有岩脊登亭。一步顺北升，两石相接，东折落入外柱与台沿之间。
    yield 4834,76,864,'stone',UP
    yield 4834,77,863,'air',LO
    # 从基脚往上读。先接原阶底，向溪挑出短石，石槽东沿收半块。
    # 背面叠挑贴亭台，原来的墙下狭道、檐瓦与穿行净空均保留。
    for x,z,y,shape in (
        (4838,860,73,'atm'),
        (4839,860,72,'ttasa'),
        (4840,860,73,'amts'),
        (4841,860,76,'u'),
        (4839,859,71,'cstata'),
        (4840,859,72,'tstca'),
        (4841,859,73,'ath'),
        (4837,872,75,'s'),
        (4838,872,74,'ta'),
        (4839,872,73,'astc'),
        (4840,872,72,'mttsa'),
        (4841,872,73,'tcat'),
        (4842,872,74,'sta'),
        (4843,872,74,'ah'),
    ):
        for i,key in enumerate(shape):
            yield x,y+i,z,'air',ROCK[key]

def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits216():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('sl216',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('sl216',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)

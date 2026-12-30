"""万花阵东回墙。北小跨东落脚、横沟涵肩和花园门东折面。

在通水与夹道落定后施作。图91小跨指到墙脚，不因短笔另开北门。
"""
from blockstates import sid


def apply(A, low, ox=0, oz=0, book=None):
    """读 studyM 同顺序的 ZYX 格。整批核对无误再写，坐标使用世界 X,Y,Z。"""
    if not (ox <= 3557 and ox+A.shape[2] > 3584 and oz <= 339 and oz+A.shape[0] > 588
            and low <= 65 and low+A.shape[1] > 77):
        raise ValueError('万花阵回墙缺取样格')
    work = {}

    def read(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def require(x, y, z, *states):
        if read(x,y,z) not in {sid(s) for s in states}:
            raise ValueError(('东回墙原格变化',x,y,z,read(x,y,z),states))

    def put(x, y, z, name, old='air'):
        require(x,y,z,old)
        if (x,y,z) in work:
            raise ValueError(('东回墙重复格',x,y,z))
        if old != name:
            work[x,y,z] = sid(name)

    # 准底和三园地盘图。原跨东有三列岸地，中间凹一格。只让桥头抵墙，
    # 留 X3573 的旧线不动。两端半级落回原草沟，不在墙上开第二道门。
    for z in range(339,346):
        require(3574,67,z,'grass_block')
        end = z in (339,345)
        edge = z in (340,344)
        if not end:
            require(3571,68,z,'birch_planks')
            require(3571,65,z,'water')
            require(3576,69,z,'cobblestone')
            put(3575,68,z,'polished_diorite' if edge else 'andesite','grass_block')
            if edge:
                # 两道短笔只作贴地束头，仍是实壁，肩石不向路面突出。
                put(3576,69,z,'stone_bricks','cobblestone')
                put(3576,70,z,'cut_sandstone','polished_diorite')
        put(3574,68,z,'andesite_slab' if end else
            'polished_diorite' if edge else 'polished_andesite')

    # 样986收束处沿用原涵，不把对笔认作新闸。砖肩错叠只在上券三列负重下，
    # 贴既有两面干岸起挑。Y66 留整口，Y67 中间两列仍透空。
    for x in range(3575,3578):
        for z,side,d in ((553,'north',1),(558,'south',-1)):
            require(x,67,z-d,'andesite')
            for k in (z,z+d):
                require(x,65,k,'water')
                require(x,66,k,'air')
                require(x,68,k,'stone_bricks','andesite')
            put(x,67,z,'stone_brick_stairs[half=top,facing='+side+']')
            put(x,67,z+d,'stone_brick_slab[type=top]')

    # 故宫第四幅，自北向南，画左折面。沿原墙盖下接挑檐，一堂卷叶转向西，
    # 不伸到横沟墙口。树后及正面余间不推算堂数。留地面以上两格净高。
    for x in range(3557,3583):
        require(x,77,588,'cut_sandstone_slab')
        put(x,76,587,'smooth_sandstone_stairs[half=top,facing=south]')
    for z in range(574,588):
        require(3584,77,z,'cut_sandstone_slab')
        put(3583,76,z,'smooth_sandstone_stairs[half=top,facing=east]' if z<587 else
            'smooth_sandstone')
        m = min(z-575,586-z)
        if m < 0:
            continue
        if m == 0:
            for y in range(71,76):
                put(3583,y,z,'smooth_quartz' if y==71 else
                    'chiseled_quartz_block' if y==75 else 'cut_sandstone')
        elif m == 1:
            put(3583,72,z,'smooth_sandstone_stairs[half=top,facing=east]')
            put(3583,73,z,'cut_sandstone')
            put(3583,74,z,'smooth_sandstone_stairs[facing=east]')
        else:
            put(3583,71,z,'cut_sandstone_slab[type=top]')
            put(3583,75,z,'cut_sandstone_slab')
            facing = 'south' if z<581 else 'north'
            if m == 2:
                put(3583,72,z,'smooth_quartz_slab')
                put(3583,73,z,'chiseled_sandstone')
                put(3583,74,z,'smooth_quartz_slab[type=top]')
            elif m == 3:
                put(3583,73,z,'smooth_sandstone_stairs[facing='+facing+']')
            elif m == 4:
                put(3583,72,z,'smooth_quartz_stairs[half=top,facing='+facing+']')
                put(3583,74,z,'smooth_quartz_stairs[facing='+facing+']')
            else:
                put(3583,72,z,'smooth_quartz_slab[type=top]')
                put(3583,73,z,'chiseled_sandstone')
                put(3583,74,z,'smooth_quartz_slab')
    for (x,y,z),val in work.items():
        A[z-oz,y-low,x-ox] = val
        if book is not None:
            book.append([x,y,z,val])
    return len(work)

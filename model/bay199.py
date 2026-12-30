"""G592 船首第一卷。借展28三面敞口，平台、侧槛、花板、卷顶和全副舵桨留原。"""
CASE = ('fuhai', '福海御舟', 2523, 1488)


def line(wood, directions):
    return wood + '[' + ','.join(k + '=' + ('true' if k in directions else 'false')
                                for k in ('east','north','south','waterlogged','west')) + ']'


def arm(wood, face):
    return wood + '_stairs[facing=' + face + ',half=top,shape=straight,waterlogged=false]'


def grille(face):
    return 'warped_trapdoor[facing=' + face + ',half=top,open=true,powered=false,waterlogged=false]'


PANE = 'white_stained_glass_pane'
RAIL = 'mangrove_fence'
SIDE = line(PANE, ('north','south'))
LOW = line(RAIL, ('north','south'))


def layout():
    out = {}
    for side in (-1,1):
        # 前卷南北两面。保留原揭扇口、低栏及两端花板，只清柱边窗格并短托上枋。
        z = 1488 + 5*side
        for x,face in ((2528,'west'),(2531,'east')):
            out[x,71,z] = line(PANE,(face,)), 'air'
            out[x,72,z] = grille('south' if side<0 else 'north'), 'air'
            out[x,73,z] = 'stripped_dark_oak_log[axis=x]', arm('dark_oak',face)
        # 船首端。门两侧各退两扇，朱槛在原板线上转回，原中门三格通行不减。
        for d in (3,4):
            z = 1488 + d*side
            out[2532,70,z] = 'mangrove_planks', LOW
            for y in (71,72):
                out[2532,y,z] = SIDE, 'air'
        face = 'south' if side<0 else 'north'
        out[2532,73,1488+3*side] = line(RAIL,(face,)), arm('mangrove',face)
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    todo = []
    for (x,y,z),(old,new) in layout().items():
        ix = z-z0, y-low, x-x0
        if int(A[ix]) != resolve(old):
            raise ValueError(('御舟首卷原格不符',x,y,z,old,int(A[ix])))
        todo.append((ix,resolve(new)))
    for ix,state in todo:
        A[ix] = state
    return len(todo)

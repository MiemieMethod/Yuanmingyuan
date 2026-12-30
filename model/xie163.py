"""谐奇趣东角楼外临河折栏、路尾及石上斜树。R163，在地形、岸脚与植被落定后调用。
故宫南面一右下数栏，样986取转折。柱距、卵石镶边、树冠和根下片石概括。
"""

# 自月台东卷足旁起。格距按行进方向计，斜段用折线归整。
BAYS = ('EEEEEEEE',) * 7 + ('EEESEEEE', 'EEEEEEEE', 'ESEESSES')


def railing():
    x, z = 3509, 801
    yield x, z
    for section in BAYS:
        for direction in section:
            x += direction == 'E'
            z += direction == 'S'
            yield x, z


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """接收 ZYX 实格或截块。先完整核对原栏、坡脚和地面，再逐点提交。"""
    if sid is None:
        from blockstates import sid
    if not (ox <= 3509 and ox + A.shape[2] > 3590 and oz <= 795
            and oz + A.shape[0] > 809 and low <= 66 and low + A.shape[1] > 83):
        raise ValueError('谐奇趣栏尾局部窗不足')
    pending = {}
    air = sid('air')
    grass = sid('grass_block')
    sill = sid('smooth_quartz')
    pad = sid('cut_sandstone')
    post = sid('chiseled_quartz_block')
    rod = sid('sandstone_wall')
    top = sid('smooth_quartz_slab')
    finial = sid('cut_sandstone_slab')
    fillet = sid('smooth_sandstone')

    def read(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    def put(x, y, z, value, allowed=(air,)):
        here = x, y, z
        before = read(*here)
        if before not in allowed:
            raise ValueError(('东角楼岸脚或栏位与底本不符', here, before))
        if before != value:
            pending[here] = value

    # 只移东侧柱间与栏身。模板重建旧栏的合法状态，以免覆盖别处后加的构件。
    posts = (3509, 3519, 3528, 3538, 3548, 3558, 3567, 3577)
    previous = {}
    for i, x in enumerate(posts):
        previous[x, 801] = (post, post, finial if i % 2 else rod)
        if i:
            a = posts[i-1]
            for u in range(a + 1, x):
                m = air if u - a in (2, 4, 6, 8) else (rod if u - a in (3, 5, 7) else fillet)
                previous[u, 801] = (m, top, air)
    replace = {}
    for i, q in enumerate(railing()):
        replace[q] = ((post, post, finial if i % 16 else rod) if i % 8 == 0
                      else (air if i % 2 else rod, top, air))
    empty = (air, air, air)
    for q in sorted(previous.keys() | replace.keys()):
        x, z = q
        if q in previous:
            floor = sill
        elif x <= 3577:
            floor = pad
        else:
            floor = grass
        put(x, 68, z, sill if q in replace else pad, (floor,))
        for y, (u, v) in enumerate(zip(previous.get(q, empty), replace.get(q, empty)), 69):
            put(x, y, z, v, (u,))

    # 尽端一卷贴柱。外侧石脚止在原干岸，原水深和干湿边界不动。
    put(3584, 68, 807, sid('andesite'), (grass,))
    put(3584, 69, 807, sid('smooth_quartz_stairs[facing=north]'), (air,))
    put(3584, 70, 807, sid('stone_button[face=wall,facing=south]'))

    # 从东阶斜径与栏内横径的原交点向东南收窄，仍为原 Y69 脚面。
    for x, z in enumerate((797, 797, 797, 797, 798, 799, 800, 801, 802, 803, 804, 805, 805), 3578):
        for v in range(z-2, z+3):
            m = fillet if abs(v-z)==2 else sid(
                'polished_andesite' if (x*x+11*v+x*v) % 13 in (2, 6) else 'andesite')
            if read(x, 69, v) != air:
                raise ValueError(('卵石径须避让原叠石', x, v))
            put(x, 68, v, m, (grass,))

    # 折角外露的四块土面原位换石，止于常水位上方。无加宽、挖岸或填水。
    for z, y, m in ((804,66,'andesite'),(804,67,'stone'),(805,66,'tuff'),(806,66,'andesite')):
        put(3576,y,z,sid(m),(sid('dirt'),))
    put(3576,68,804,sid('tuff'),(sid('coarse_dirt'),))
    for x, z, stone in ((3576,805,'andesite_slab'), (3577,806,'stone_slab'),
                        (3578,806,'andesite'), (3579,806,'tuff'), (3579,807,'stone_slab'),
                        (3580,806,'stone'), (3580,807,'andesite'), (3580,808,'tuff')):
        if read(x,67,z) not in (sid('tuff'), sid('andesite'), sid('mossy_cobblestone')):
            raise ValueError(('片石须压原干岸', x, z))
        put(x,68,z,sid(stone))
    for x,z,m in ((3581,808,'andesite'), (3581,809,'stone'),
                  (3582,808,'tuff'), (3582,809,'mossy_cobblestone')):
        put(x,68,z,sid(m),(grass,))
    put(3581,69,809,sid('andesite_slab'))

    # 靠水一干斜起、再分二杈。与东楼后高石上的树列分开，不删原生树。
    wood = set()
    def limb(x, y, z, axis='y'):
        wood.add((x, y, z))
        put(x, y, z, sid('oak_log[axis=' + axis + ']'))
    for y in range(69, 73):
        limb(3582, y, 809)
    limb(3583, 72, 809, 'x')
    for y in range(73, 77):
        limb(3583, y, 809)
    limb(3584, 75, 809, 'x')
    limb(3584, 75, 808, 'z')
    limb(3584, 76, 808)
    limb(3585, 76, 808, 'x')
    limb(3585, 77, 808)
    limb(3583, 76, 808, 'z')
    limb(3583, 77, 808)
    limb(3582, 77, 808, 'x')
    limb(3582, 78, 808)
    limb(3582, 78, 807, 'z')
    limb(3581, 78, 807, 'x')
    limb(3581, 79, 807)
    leaf = sid('oak_leaves[persistent=true]')
    for cx, cy, cz, rx, ry, rz in ((3585,78,807,3,2,2),(3581,80,806,3,2,3),
                                   (3579,79,805,2,1,2),(3584,80,805,2,2,2)):
        for x in range(cx-rx,cx+rx+1):
            for y in range(cy-ry,cy+ry+1):
                for z in range(cz-rz,cz+rz+1):
                    d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2 + ((z-cz)/rz)**2
                    if d <= 1.1 and (x,y,z) not in wood:
                        put(x,y,z,leaf)

    for (x,y,z),block in pending.items():
        A[z - oz, y - low, x - ox] = block
        if book is not None:
            book.append([x,y,z,int(block)])
    return len(pending)

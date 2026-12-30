"""长春园狮子林。限北口斜溪两肩、南水关外弯与额南石嘴。
据样073-2墨岸与展43落岸石。红框与两拟坝均不入水，水面不移。
"""

# Z，外弯水东干岸首列 X，露石高出 Y66 的半级数。空行让原芦根。
# 首段沿南缘折向东。最狭处只托到原岸脚，不在水中塞石。
_EAST = (
    (865, 4891, '3.'), (866, 4893, '21'), (867, 4895, '3'),
    (869, 4896, '2'), (872, 4896, '1'), (873, 4897, '2'),
    (874, 4897, '3'), (875, 4897, '3'), (877, 4898, '1'),
    (878, 4898, '2'), (879, 4898, '3'), (880, 4898, '2'),
    (882, 4899, '4'), (883, 4899, '5'), (884, 4899, '3'),
    (885, 4899, '2'), (886, 4899, '1'), (887, 4899, '2'),
    (888, 4900, '2'), (889, 4900, '3'), (890, 4900, '3'),
    (891, 4900, '2'), (892, 4900, '2'), (893, 4900, '1'),
    (894, 4900, '1'), (895, 4900, '2'), (896, 4900, '3'),
    (897, 4900, '2'), (898, 4901, '1'), (899, 4901, '2'),
    (900, 4901, '1'), (901, 4901, '0'),
)
# 北水门以上，两岸贴水面可见的石脚。每组为 Z、X 起讫（含端点）。
_NORTH = (
    (753, 4854, 4855), (754, 4856, 4856), (755, 4857, 4857),
    (756, 4858, 4858), (757, 4859, 4859), (758, 4860, 4860),
    (759, 4861, 4861), (760, 4862, 4862), (761, 4863, 4863),
    (762, 4864, 4864), (763, 4865, 4865), (764, 4866, 4866),
    (765, 4867, 4867), (766, 4868, 4868), (767, 4868, 4868),
    (768, 4868, 4868),
    (757, 4842, 4844), (758, 4845, 4847), (759, 4848, 4849),
    (760, 4850, 4850), (761, 4851, 4851), (762, 4852, 4852),
    (763, 4853, 4853), (764, 4854, 4854), (765, 4855, 4855),
    (766, 4856, 4856), (767, 4857, 4857), (768, 4858, 4858),
    (769, 4859, 4859), (770, 4860, 4860),
)


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """ZYX。合成岸土、草木、步面之后一次核验再写；不改任何已有水格。"""
    if sid is None:
        from blockstates import sid
    if not (ox <= 4826 and ox+A.shape[2] > 4902 and low <= 63 and low+A.shape[1] > 69
            and oz <= 752 and oz+A.shape[0] > 902):
        raise ValueError('狮子林岸石核验窗不足')

    water, air, earth = sid('water'), sid('air'), sid('dirt')
    soil = {earth, sid('grass_block'), sid('coarse_dirt'), sid('gravel'), sid('moss_block')}
    rock = tuple(sid(k) for k in ('tuff', 'stone', 'andesite', 'tuff', 'mossy_cobblestone', 'andesite'))
    half = tuple(sid(k) for k in ('andesite_slab', 'stone_slab', 'mossy_cobblestone_slab'))
    plan = {}

    def old(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def put(x, y, z, target, allowed):
        prev = old(x, y, z)
        if prev != target:
            if prev not in allowed or (x, y, z) in plan:
                raise ValueError(('狮子林岸石有变', x, y, z, prev))
            plan[x, y, z] = target

    def toe(x, z, edge=True):
        if edge and not any(old(x+i, 65, z+j) == water for i, j in ((-1,0),(1,0),(0,-1),(0,1))):
            raise ValueError(('狮子林水线有变', x, z))
        for y in (64, 65):
            put(x, y, z, rock[(x+z//2+y//2) % 6], {earth})

    def face(x, z, h, edge=True):
        toe(x, z, edge)
        # 水面齐脚至高出两级半。高低错开，半石居上，岸线内低贴水。
        for i in range(3):
            y = 66+i
            val = (rock[(x//2+z+2*i) % 6] if h >= 2*i+2 else
                   half[(x+z) % 3] if h == 2*i+1 else air)
            if val in rock and old(x, y, z) in rock:
                continue
            put(x, y, z, val, soil | {air})

    # 斜溪仅将原露土石脚落到河床。石券、旧岸磴及草顶高程照旧。
    for z, left, right in _NORTH:
        for x in range(left, right+1):
            toe(x, z)
            for y in (66, 67):
                if old(x, y, z) == earth:
                    put(x, y, z, rock[(x//2+z+y) % 6], {earth})

    # 清淑斋月台至券内。台前旧砌石底落到原干岸，挑石仍出水。
    # 石面在接头处断了两列，另两处在外肩转角。保留所有原踏面。
    for z, left, right in ((852, 4827, 4856), (858, 4853, 4854),
                           (858, 4856, 4856), (854, 4873, 4873), (855, 4875, 4875)):
        for x in range(left, right+1):
            toe(x, z)
            for y in (66, 67):
                if old(x, y, z) == earth:
                    put(x, y, z, rock[(x+z+y) % 6], {earth})

    # 南口西岸。旧分区在折墙外侧放有16列出挑石，覆土掩住了原阶与半石。
    # 固定原石形，只卸石上覆土和砾。保留折墙下的整石基座和石匾台基。
    for x, z, d, levels in ((4866, 875, 'north', '1332123421'), (4877, 869, 'west', '123432')):
        for i, k in enumerate(levels):
            u, v = (x+i, z) if d == 'north' else (x, z+i)
            slab = 'cobblestone_slab' if k == '1' else (
                f'andesite_stairs[facing={d}]' if k == '2' else f'stone_stairs[half=top,facing={d}]')
            if old(u, 66, v) != sid(slab):
                raise ValueError(('狮子林旧石唇有变', u, v))
            if k in '34':
                hi = 'andesite_slab' if k == '3' else f'stone_stairs[facing={d}]'
                if old(u, 67, v) != sid(hi):
                    raise ValueError(('狮子林旧石脊有变', u, v))
            else:
                put(u, 67, v, air, {earth})
            put(u, 68, v, air, soil)
            toe(u, v, False)
    for x in (4875, 4876):
        toe(x, 868)
    # 现有石趾外的平直土裙收成低岩沿。X4866 Z876 是原明水缺口。
    face(4877, 868, 2)
    for z, k in enumerate('31102110', 868):
        face(4878, z, int(k))
    face(4877, 875, 1)
    face(4876, 875, 2, False)
    face(4865, 876, 2)
    for x, k in enumerate('1021012110', 4867):
        face(x, 876, int(k))

    # 额东对岸。水关前原站脚不动，岩面顺原坡分半级下降，接南向弯水。
    face(4879, 862, 5)
    face(4880, 862, 4, False)
    face(4881, 862, 4, False)
    face(4882, 862, 3, False)
    for x, k in enumerate('453212332', 4880):
        face(x, 863, int(k))
    for x, k in enumerate('12', 4889):
        face(x, 864, int(k))
    for z, x0, levels in _EAST:
        for i, k in enumerate(levels):
            if k == '.':
                toe(x0+i, z)  # 留原草根
            else:
                face(x0+i, z, int(k))

    # 弯顶靠背再出半石作一组，避免孤柱。
    face(4900, 883, 3, False)

    for (x, y, z), block in plan.items():
        A[z-oz, y-low, x-ox] = block
        if book is not None:
            book.append([x, y, z, int(block)])
    return len(plan)

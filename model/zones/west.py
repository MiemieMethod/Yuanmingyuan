"""西路诸景及后湖以北，见 notes/west.md。u,v 保留原图坐标，构件用格。"""

from math import sqrt
from random import Random

from voxel import P
from timber import hall, pavilion, gallery, wall, gate


def _land(b, u, v, U, V):
    b.land(*P(u, v), *P(U, V))


def _water(b, u, v, U, V):
    b.water(*P(u, v), *P(U, V))


def _point(b, name, u, v):
    x, z = P(u, v)
    assert not b.get(x, 69, z) or b.get(x, 69, z) == 'air', name
    assert not b.get(x, 70, z) or b.get(x, 70, z) == 'air', name
    b.fill(x - 1, 68, z - 1, x + 1, 68, z + 1, 'polished_andesite')
    b.land(x - 1, z - 1, x + 1, z + 1)
    b.mark(name, x, 69, z)


def _path(b, *points, width=5, paving='andesite'):
    for a, c in zip(points, points[1:]):
        x, z = P(*a)
        X, Z = P(*c)
        r = width // 2
        for i in range(-r, r + 1):
            dx, dz = (0, i) if abs(X - x) > abs(Z - z) else (i, 0)
            b.line(x + dx, 68, z + dz, X + dx, 68, Z + dz, 'stone_bricks' if abs(i) == r else paving)
        b.fill(x - r, 68, z - r, x + r, 68, z + r, paving)


def _wall(b, *points, color='white', height=5, tile='gray'):
    for a, c in zip(points, points[1:]):
        x, z = P(*a)
        wall(b, x, 69, z, *P(*c), height=height, color=color, tile=tile)


def _col(b, *points, width=5, y=69, tile='gray'):
    for a, c in zip(points, points[1:]):
        x, z = P(*a)
        gallery(b, x, y, z, *P(*c), width=width, tile=tile)


def _gate(b, u, v, facing='s', tile='gray', w=15):
    x, z = P(u, v)
    gate(b, x, 69, z, w=w, d=7, facing=facing, tile=tile)


def _ting(b, u, v, size=13, sides=8, tile='gray', levels=1):
    x, z = P(u, v)
    pavilion(b, x, 69, z, size=size, sides=sides, levels=levels, tile=tile)


def _hall(
    b,
    u,
    v,
    w,
    d,
    bays=3,
    style='garden',
    facing='s',
    roof='xie',
    tile='gray',
    levels=1,
    base=1,
    h=None,
    o=2,
    interior=True,
):
    x, z = P(u, v)
    hall(
        b,
        x,
        69,
        z,
        w,
        d,
        bays=bays,
        style=style,
        facing=facing,
        roof=roof,
        tile=tile,
        levels=levels,
        base=base,
        h=h,
        overhang=o,
        interior=interior,
    )


def _rock(b, u, v, size, seed, *, shore=False):
    """散置石峰，从台脚向上收成多股。"""
    x, z = P(u, v)
    rng = Random(seed)
    for j in range(10):
        X, Z = x + rng.randint(-size, size), z + rng.randint(-size, size)
        h = rng.randint(2, size * 2 + 2)
        # 水际石脚落到池底。岩尖偏挑时带一格咬合，不能只与下层棱线相接。
        base_r = min(2, h // 3)
        for i in range(X - base_r, X + base_r + 1):
            if any(a <= i <= c and k <= Z <= l for a, k, c, l in b.waters):
                b.fill(i, 61, Z, i, 68, Z, 'mossy_cobblestone')
            elif shore:
                # 总图的池岸常超出本区水面矩形。脚石入土两层，遇水由总装续到池底。
                b.set(i, 67, Z, 'mossy_cobblestone')
                if b.get(i, 68, Z) in (None, 'air'):
                    b.set(i, 68, Z, 'mossy_cobblestone')
        last = X
        for t in range(h):
            r = max(0, min(2, (h - t) // 3))
            b.fill(
                min(last, X - r),
                69 + t,
                Z,
                max(last, X + r),
                69 + t,
                Z,
                rng.choice(('andesite', 'mossy_cobblestone', 'cobblestone', 'tuff')),
            )
            last = X
            if t and rng.randrange(4) == 1:
                X += rng.choice([-1, 1])


def _bridge(b, u, v, U, V, width=7, rise=2, stone=False, quay=True, vermilion=False):
    """平直短桥，收坡至岸上步道。"""
    x, z = P(u, v)
    X, Z = P(U, V)
    assert (x == X) ^ (z == Z)
    x, X = sorted((x, X))
    z, Z = sorted((z, Z))
    n = max(X - x, Z - z)
    r = width // 2
    a, c = int(x != X), int(z != Z)
    # 桥端保留一格驳岸，木桩之外再出两格水，避免自动平地封住两侧。
    b.water(
        x + 2 * a - (r + 2) * c, z + 2 * c - (r + 2) * a, X - 2 * a + (r + 2) * c, Z - 2 * c + (r + 2) * a
    )
    piers = {round(i * n / max(1, round(n / 10))) for i in range(max(1, round(n / 10)) + 1)}
    rail, deck, post = (
        ('stone_brick_wall', 'stone_bricks', 'polished_andesite')
        if stone
        else ('dark_oak_fence', 'spruce_planks', 'stripped_dark_oak_log')
    )
    if vermilion:
        rail, post = 'mangrove_fence', 'stripped_mangrove_log'
    for t in range(n + 1):
        A, C = x + t * a, z + t * c
        h = 68 + min(rise, t // 3, (n - t) // 3)
        b.fill(A - r * c, h, C - r * a, A + r * c, h, C + r * a, deck)
        if t in piers:
            b.fill(
                A - r * c,
                h - 1,
                C - r * a,
                A + r * c,
                h - 1,
                C + r * a,
                'stone_bricks' if stone else ('dark_oak_log[axis=z]' if a else 'dark_oak_log[axis=x]'),
            )
        dist = min(t, n - t)
        if dist and dist % 3 == 0 and dist <= 3 * rise:
            facing = ('east' if a else 'south') if t < n // 2 else ('west' if a else 'north')
            b.fill(
                A - r * c,
                h,
                C - r * a,
                A + r * c,
                h,
                C + r * a,
                ('stone_brick' if stone else 'spruce') + '_stairs[facing=' + facing + ']',
            )
        for s in [-r, r]:
            i, k = A + s * c, C + s * a
            b.set(i, h + 1, k, rail)
            if t in piers:
                b.fill(i, 61, k, i, h + 1, k, post)
                cap = 'smooth_stone_slab' if stone else ('mangrove_slab' if vermilion else 'dark_oak_slab')
                b.set(i, h + 2, k, cap)
        if quay and (not t or t == n):
            b.land(A - r * c, C - r * a, A + r * c, C + r * a)


def _piles(b, u, v, U, V, y=68):
    x, z = P(u, v)
    X, Z = P(U, V)
    b.water(x, z, X, Z)
    for i in range(x + 1, X, 7):
        for k in range(z + 1, Z, 7):
            b.fill(i, 61, k, i, y, k, 'stripped_spruce_log')
    b.fill(x, y, z, X, y, Z, 'dark_oak_planks')


def _altar(b, x, z, f, count=3):
    """小型鎏金坐像，置于须弥座上。"""
    for i in range(count):
        X = x + i * 6 - 3 * (count - 1)
        b.fill(X - 2, f, z - 1, X + 2, f, z + 1, 'red_sandstone')
        b.fill(X - 1, f + 1, z - 1, X + 1, f + 1, z + 1, 'cut_sandstone')
        b.fill(X - 1, f + 2, z, X + 1, f + 3, z, 'gold_block')
        b.set(X, f + 4, z, 'raw_gold_block')
        b.set(X, f + 5, z, 'polished_blackstone_slab')
        b.set(X, f + 2, z + 1, 'yellow_terracotta')
        for s in (-1, 1):
            b.set(X + 2 * s, f + 1, z + 1, 'lantern')


def _tablet(b, x, y, z, title, north=False):
    """z 为额枋前沿；外侧留一格给可读的牌面。"""
    side = -1 if north else 1
    b.fill(x - 2, y, z, x + 2, y, z, 'polished_blackstone')
    for a in (-3, 3):
        b.set(x + a, y, z, 'yellow_terracotta')
    b.plaque(x, y, z + side, title, facing='north' if north else 'south')


def _measured_playhouse(b,u,v):
    """把寿台、禄台、扮戏楼和地下层统一放在半格轴心的柱网上。
    样021-16、021-16-17-3 及 021-14-2。通面阔 45.4 尺作 29 格柱距。
    正面柱轴 -14,-5,6,15，共柱侧不动，台口向北加一格。
    """
    from voxel import B
    x,z=P(u,v)
    a=B()
    _hall(a,547,627.5,45,19,5,'palace','n','xie',levels=2,base=3,h=9,interior=False)
    _stage(a,u,v)
    assert not (a.lands or a.waters)
    def columns(i):return (x,x+1)if i==x else (i+int(i>x),)
    def depths(j):return (z-1,z)if j==z else (j-int(j<z),)
    for (i,y,j),s in a.blocks.items():
        # 台明下调一格，台前及扮戏房的上台梯都从地面起两级。
        if y==69 and s.startswith('stone_brick_stairs') and (j<=z-16 or j>z+32):continue
        if (i,y,j)in a.labels:continue
        for I in columns(i):
            for J in depths(j):
                if y==69 and s=='air' and x-14<=I<=x+15 and z-14<=J<=z+23:
                    b.set(I,68,J,'cave_air')
                elif y==69 and s=='air' and I in (x-17,x+18):
                    # 气眼以外是院地。台明下调后，口下皮比院地低半格；
                    # 取窄石唇与内口齐，留光路，外侧不采完整空格或竖井。
                    assert J in (*range(z-13,z-10),*range(z-2,z+2),*range(z+9,z+12))
                    b.set(I,68,J,'stone_brick_slab[type=bottom]')
                else:b.set(I,y-1,J,s)
    for (i,y,j),label in a.labels.items():
        s=a.get(i,y,j)
        assert 'wall_sign'in s
        b.labels[i,y-1,j-int(j<z)]=label
        b.set(i,y-1,j-int(j<z),s)
    for name,i,y,j in a.marks:
        b.mark(name,i+int(i>x),y-1,j-int(j<z))
    _pit_detail(b, x, z)
    # 上层井架保留一处铜轴和垂索，横枋在半格轴边咬合。
    for i,j in ((x+1,z),(x,z-1),(x+1,z-1)):
        b.fill(i,89,j,i,90,j,'air')
        b.set(i,91,j,'spruce_log[axis='+('z'if i==x else 'x')+']')
    # 双排横枋的垂链各留一根。
    for i,j,axis in ((x-5,z-1,'z'),(x+6,z-1,'z'),(x+1,z-6,'x')):
        b.set(i,90,j,'air')
        b.set(i,91,j,'dark_oak_slab'if axis=='z'else'air')
    _well_cranks(b, x, z)
    # 台下明间轴线的照明只留一对。
    for i in (x-5,x+6):
        b.set(i,68,z-1,'cave_air')


def _stage(b, u, v):
    """清音阁。样 021-2 及 021-16，三间 14.1 + 17.2 + 14.1 尺约 29 格。"""
    x, z = P(u, v)
    # 台明与下层，台口向北。两道暗门进入南侧扮戏楼。
    # 通面阔四丈五尺四，台明再出三尺五寸，檐柱外留两格完整台沿。
    b.fill(x - 16, 69, z - 16, x + 16, 70, z + 14, 'stone_bricks')
    b.fill(x - 16, 71, z - 16, x + 16, 71, z + 14, 'smooth_sandstone')
    for i in range(3):
        b.fill(x - 3, 69 + i, z - 18 + i, x + 3, 69 + i, z - 18 + i, 'stone_brick_stairs[facing=south]')
        if i:
            b.fill(x - 3, 69, z - 18 + i, x + 3, 68 + i, z - 18 + i, 'stone_bricks')
    # 开敞下台及二层的周檐，三层卷棚歇山的轮廓用共用歇山顶。
    hall(
        b,
        x,
        89,
        z,
        21,
        21,
        bays=3,
        roof='xie',
        tile='gray',
        style='palace',
        facing='n',
        base=0,
        h=9,
        overhang=4,
        interior=False,
    )
    for j, (f, top, r) in enumerate(((72, 80, 14), (81, 88, 14), (89, 97, 10))):
        b.fill(x - r, f - 1, z - r, x + r, f - 1, z + r, 'spruce_planks')
        b.fill(x - r, f, z - r, x + r, top - 3, z - r + 3, 'air')
        for side in (-1, 1):
            for shift in range(-r, r + 1):
                for a, c in ((side * r, shift), (shift, -r)):
                    b.set(x + a, top - 2, z + c, 'dark_prismarine' if shift % 3 else 'yellow_terracotta')
                    b.set(x + a, top - 1, z + c, 'stripped_mangrove_log')
                    if abs(shift) in (5, r):
                        b.fill(x + a, f, z + c, x + a, top - 3, z + c, 'red_terracotta')
                        b.set(x + a, f, z + c, 'polished_andesite')
                    elif j:
                        b.set(x + a, f, z + c, 'mangrove_slab')
            if j < 2:
                for k in range(1, 4):
                    y = top - k // 2
                    slab = 'deepslate_tile_slab' if k % 2 else 'deepslate_tiles'
                    b.fill(x + side * (r + k), y, z - r - k, x + side * (r + k), y, z + r + k, slab)
                    b.fill(x - r - k, y, z + side * (r + k), x + r + k, y, z + side * (r + k), slab)
                for sign in (-1, 1):
                    b.set(x + 17 * side, top, z + 17 * sign, 'polished_deepslate')
                # 周檐挑出两格，挑檐木承接瓦带，角部也与檐枋咬合。
                for i in (-14, -9, -5, 0, 5, 9, 14):
                    b.fill(x + 14 * side, top - 1, z + i, x + 16 * side, top - 1, z + i, 'spruce_log[axis=x]')
                    if side < 0:  # 南面与扮戏楼合用一排柱，不出挑。
                        b.fill(x + i, top - 1, z - 14, x + i, top - 1, z - 16, 'spruce_log[axis=z]')
        for a in range(-r, r + 1):
            if not (5 <= abs(a) <= 7):
                b.fill(
                    x + a,
                    f,
                    z + r - 2,
                    x + a,
                    top - 1,
                    z + r - 2,
                    'stripped_mangrove_log' if a % 4 else 'red_terracotta',
                )
                b.set(x + a, f + 3, z + r - 2, 'yellow_terracotta' if a % 4 == 2 else 'dark_prismarine')
        b.fill(x - 4, top - 2, z - r, x + 4, top - 2, z - r, 'polished_blackstone')
        for a in (-9, -3, 3, 9):
            b.set(x + a, top - 3, z - r, 'lantern[hanging=true]')
    # 样021-16-17-3，禄台四周檐柱与金柱间留四格，内檐装槛窗。
    for side in (0, -1, 1):
        for i in range(-10, 11):
            a, c = (10 * side, i) if side else (i, -10)
            if abs(i) in (5, 10):
                b.fill(x + a, 81, z + c, x + a, 86, z + c, 'stripped_mangrove_log')
            elif abs(i) >= 6:
                b.set(x + a, 81, z + c, 'dark_oak_planks')
                b.fill(x + a, 82, z + c, x + a, 85, z + c,
                       'spruce_fence' if i % 2 else 'white_stained_glass_pane')
            b.set(x + a, 86, z + c, 'dark_prismarine')
            b.set(x + a, 87, z + c, 'dark_oak_planks')
    _lu_screen(b, x, z)
    # 福台擎檐柱外圈四丈九寸，收进的上层金柱三丈一尺九寸。
    for i in range(-13, 14):
        for a, c in ((i, -13), (-13, i), (13, i)):
            dx, dz = (0, 1) if c == -13 else (-1 if a > 0 else 1, 0)
            b.fill(x + a, 88, z + c, x + a + 2 * dx, 88, z + c + 2 * dz, 'spruce_planks')
            b.set(x + a, 89, z + c, 'mangrove_slab')
            if abs(i) in (5, 13):
                b.fill(x + a, 89, z + c, x + a, 94, z + c, 'stripped_mangrove_log')
            b.set(x + a, 95, z + c, 'dark_prismarine')
            b.set(x + a, 96, z + c, 'deepslate_tiles')
    # 186 页样 021-16-17-3。禄台中井、两侧长井及四隅小井不与内梯相交。
    # 图108、109、资料2第188至189页。取演出时两层中井敞开、寿台提板闭合的状态。
    # 中线展开后净口八格见方，四周用木边梁和连续扶栏，六处小井仍闭合，梯口独立。
    for f in (80, 88):
        b.fill(x-3,f,z-3,x+3,f,z+3,'air')
        for s in (-1, 1):
            b.fill(x+4*s,f,z-4,x+4*s,f,z+4,'dark_oak_log[axis=z]')
            b.fill(x-3,f,z+4*s,x+3,f,z+4*s,'dark_oak_log[axis=x]')
            b.fill(x+4*s,f+1,z-4,x+4*s,f+1,z+4,'dark_oak_fence')
            b.fill(x-3,f+1,z+4*s,x+3,f+1,z+4*s,'dark_oak_fence')
    for s in (-1, 1):
        for dz, half in ((-10, 1), (2, 2), (10, 1)):
            cover = 'dark_oak_trapdoor[half=top,facing=' + ('east' if s > 0 else 'west') + ']'
            # 角井在外柱和金柱之间，长井留出柱脚。
            b.fill(x + 11 * s, 80, z + dz - half, x + 13 * s, 80, z + dz + half, cover)
    # 寿台和仙楼从后台上禄台。再登福台走两侧的内梯。
    for sign in (-1, 1):
        A = x + sign * 8
        b.fill(A, 72, z + 9, A, 81, z + 9, 'dark_oak_planks')
        b.fill(A, 72, z + 10, A, 81, z + 10, 'ladder[facing=south]')
        b.fill(A - sign, 81, z + 8, A - sign, 84, z + 10, 'air')
        b.fill(x + 5 * sign, 72, z + 12, x + 7 * sign, 75, z + 19, 'air')
        b.fill(x + 5 * sign, 71, z + 12, x + 7 * sign, 71, z + 19, 'spruce_planks')
        b.fill(x + 5 * sign, 81, z + 12, x + 7 * sign, 84, z + 19, 'air')
        b.fill(x + 5 * sign, 80, z + 12, x + 7 * sign, 80, z + 19, 'spruce_planks')
    _loft_stairs(b, x, z)
    _tablet(b, x, 78, z - 14, '春台宣豫', True)
    _well_frame(b, x, z)
    _understage(b, x, z)
    _dressing_rooms(b, x, z)
    _stage_works(b, x, z)


def _lu_screen(b, x, z):
    """图108及图163，北面明间隔扇折进，两侧留开口，前方三组提板。按未展宽的柱网。"""
    for i in range(-4,5):
        a=x+i
        if abs(i)==2:
            b.fill(a,80,z-13,a,80,z-11,'stripped_dark_oak_log[axis=z]')
        else:
            b.set(a,80,z-13,'spruce_trapdoor[half=top,facing=south]')
            b.set(a,80,z-12,'stripped_spruce_log[axis=z]')
            b.set(a,80,z-11,'spruce_trapdoor[half=top,facing=north]')
    for s in (-1,1):
        for j in (-13,-11):
            b.fill(x+s*6,80,z+j,x+s*9,80,z+j,'stripped_dark_oak_log[axis=x]')
        b.fill(x+s*6,80,z-12,x+s*9,80,z-12,'spruce_trapdoor[half=top,facing=north]')
        # 折角的小段侧扇接金柱，内折两格。帘后至井栏留三格。
        for m,c in ((4,-10),(4,-9),(3,-9),(3,-8)):
            a=x+s*m
            b.fill(a,85,z+c,a,86,z+c,'dark_prismarine')
            b.set(a,87,z+c,'dark_oak_planks')
            if m==3:
                continue
            b.set(a,81,z+c,'mangrove_planks')
            b.fill(a,82,z+c,a,84,z+c,'spruce_fence' if c==-10 else 'stripped_mangrove_log')
        a=x+s*2
        b.set(a,85,z-8,'dark_prismarine')
        b.set(a,86,z-8,'yellow_terracotta')
        b.set(a,87,z-8,'dark_oak_planks')
    # 隔扇开合和纹样推定，中四扇合，左右各留两格供进出。
    for i in (-1,0,1):
        a=x+i
        b.set(a,81,z-8,'mangrove_planks')
        b.set(a,82,z-8,'mangrove_trapdoor[open=true,facing=north]')
        b.fill(a,83,z-8,a,84,z-8,'birch_trapdoor[open=true,facing=north]')
        b.set(a,85,z-8,'mangrove_planks')
        b.set(a,86,z-8,'dark_prismarine')
        b.set(a,87,z-8,'dark_oak_planks')


def _well_cranks(b, x, z):
    """图109与资料5第188页。收拢到合并后的半格中线，南面靠扮戏楼不设轴。"""
    # 北面图示四座。分段木轴、把柄用立木概括，不给定独立卷筒数。
    for i in range(-4,6):
        bearing=i in (-4,-1,2,5)
        b.set(x+i,88,z-6,'dark_oak_fence' if bearing else 'air')
        b.set(x+i,89,z-6,'waxed_cut_copper' if bearing else 'stripped_spruce_log[axis=x]')
    for i in (-3,1,4):
        b.set(x+i,90,z-6,'spruce_fence')
    # 东西两面木轴傍井架，不伸入楼梯。中点保留一线垂链示绳路。
    for a in (x-5,x+6):
        for j in range(-5,5):
            bearing=j in (-5,4)
            b.set(a,88,z+j,'dark_oak_fence' if bearing else 'air')
            b.set(a,89,z+j,'waxed_cut_copper' if bearing else 'stripped_spruce_log[axis=z]')
        for j in (-4,-2,2):
            b.set(a,90,z+j,'spruce_fence')


def _loft_stairs(b, x, z):
    """禄台内梯沿井侧南上。福台两口偏后，出口与中井之间可通行。"""
    for s in (-1, 1):
        for k in range(8):
            y, c = 81 + k, z - 4 + k
            for i in (7, 8):
                a = x + s * i
                if k:
                    b.set(a, y - 1, c, 'stripped_dark_oak_log[axis=x]')
                b.set(a, y, c, 'spruce_stairs[facing=south]')
                # 连上最后四级的层板开口，梁下实留三格。
                if k >= 4:
                    b.fill(a, y + 1, c, a, 91, c, 'air')
        for i in (6, 9):
            b.fill(x + i * s, 89, z - 1, x + i * s, 89, z + 3, 'spruce_fence')
        b.fill(x + 7 * s, 89, z - 1, x + 8 * s, 89, z - 1, 'spruce_fence')
        # 上层内圈侧边设转出口，保留金柱。南口接梯，北口通入前场。
        for t in (-1, 1):
            b.fill(x + 10 * s, 89, z + 6 * t, x + 10 * s, 92, z + 7 * t, 'air')
        for i in (6, 8):
            b.set(x + i * s, 89, z - 10, 'air')
    b.fill(x - 2, 89, z - 10, x + 2, 89, z - 10, 'air')


def _well_frame(b, x, z):
    """福台井架。卷 2 页 187、189 及卷 5 页 183，东、西、北各一辘轳。"""
    # 木架约 1.6 米。四角立柱高三格，上有横枋，中心铜轴略放大。
    for s in (-1, 1):
        a = x + 4 * s
        for t in (-4, 4):
            b.fill(a, 89, z + t, a, 91, z + t, 'stripped_spruce_log')
        b.fill(a, 92, z - 4, a, 92, z + 4, 'dark_oak_slab')
        b.fill(x - 3, 92, z + 4 * s, x + 3, 92, z + 4 * s, 'dark_oak_slab')
    # 井架滑车通向三个方向的绞轴。用相连的链条示意绳路，索头停在井口上方。
    b.fill(x - 4, 92, z, x + 4, 92, z, 'spruce_log[axis=x]')
    b.fill(x, 92, z - 4, x, 92, z - 1, 'spruce_log[axis=z]')
    b.set(x, 92, z, 'waxed_cut_copper')
    b.fill(x, 90, z, x, 91, z, 'chain')
    for dx, dz in ((-1, 0), (1, 0), (0, -1)):
        a, c = x + 5 * dx, z + 5 * dz
        # 轴座和把柄待半格中线展开后在 _well_cranks 同步安放。
        b.set(a, 91, c, 'chain')
        b.set(a, 92, c, 'chain[axis=x]' if dx else 'chain[axis=z]')


def _stage_works(b, x, z):
    """寿台后部仙楼和福台退进一槽的嵌扇。"""
    # 资料5第185页，仙楼北有四道梯，下层四方柱与扮戏楼四柱同承。
    # 资料2第195页图114仅作正面次序参照。架深按次间约三分之二取六格。
    # 梯各宽二格，横向错开后场门。直梯仍留在侧屏背后供上下层通行。
    b.fill(x-13,76,z+9,x+13,76,z+14,'spruce_planks')
    b.fill(x-13,76,z+9,x+13,76,z+9,'dark_prismarine')
    b.fill(x-13,77,z+14,x+13,79,z+14,'mangrove_planks')
    for s in (-1,1):
        for m in (4,10):
            a=x+s*m
            b.fill(a,72,z+9,a,79,z+9,'stripped_mangrove_log')
            b.set(a,76,z+9,'yellow_terracotta')
        for m in (5,11):
            for k in range(5):
                a,c=x+s*m,z+6+k
                if k:
                    b.fill(a,72,c,a+s,71+k,c,'dark_oak_planks')
                if k==3:
                    b.fill(a,76,c,a+s,76,c,'air')
                b.fill(a,72+k,c,a+s,72+k,c,'mangrove_stairs[facing=south]')
        a=x+s*8
        b.set(a,76,z+9,'dark_oak_planks')
        b.set(a,76,z+10,'ladder[facing=south]')
        b.fill(x+s*13,77,z+9,x+s*13,77,z+13,'mangrove_fence')
        # 侧屏居两梯之间，屏后让出原梯。下沿深色木枋，上作简化云纹。
        for m in (7,8,9):
            a=x+s*m
            b.set(a,72,z+8,'dark_oak_planks')
            facing='east' if s<0 else 'west'
            turns=('north',facing,'south') if s<0 else ('south',facing,'north')
            for y in (73,74):
                spin=turns[(m-7) if y==74 else (9-m)]
                b.set(a,y,z+8,'orange_glazed_terracotta[facing='+spin+']')
            b.set(a,75,z+8,'stripped_mangrove_log[axis=x]')
            b.set(a,76,z+8,'yellow_terracotta' if m==8 else 'red_glazed_terracotta[facing='+facing+']')
            b.set(a,77,z+8,'mangrove_fence')
            b.set(a,79,z+9,'stripped_mangrove_log[axis=x]')
        # 抱框内留高二格，四边均不跨越梯口。上层角落的灯仅供看清后屏。
        b.set(x+s*2,79,z+10,'lantern[hanging=true]')
        # 扮戏楼侧四根共柱不断截，后檐两门各通到一处转身位。
        for m in (5,14):
            b.fill(x+s*m,76,z+14,x+s*m,79,z+14,'stripped_mangrove_log')
        # 原寿台的彩帘跨到夹层，改挂在板底下；夹层两侧各保留二格通道。
        b.fill(x+s*6,75,z+12,x+s*7,75,z+12,'red_wool')
        b.fill(x+s*6,77,z+12,x+s*7,78,z+12,'air')
        b.fill(x+s*5,79,z+12,x+s*7,79,z+12,'red_wool')
        b.fill(x+s*5,77,z+12,x+s*5,78,z+12,'red_wool')
        b.set(x+s*2,75,z+11,'lantern[hanging=true]')
    # 八扇按半格中线展开。下用透格木扇，上用暗色背板，不把复原效果图的彩画当原样。
    for i in range(-3,4):
        a=x+i
        b.set(a,72,z+9,'stripped_mangrove_log')
        b.fill(a,73,z+9,a,74,z+9,'birch_trapdoor[facing=north,open=true]')
        b.set(a,75,z+9,'mangrove_planks')
        b.set(a,76,z+9,'yellow_terracotta' if abs(i)==2 else 'red_glazed_terracotta[facing=south]')
        b.set(a,77,z+9,'mangrove_fence')
        b.set(a,77,z+12,'mangrove_planks')
        b.set(a,78,z+12,'red_terracotta' if i%2 else 'mangrove_trapdoor[facing=north,open=true]')
        b.set(a,79,z+12,'dark_prismarine')
    for s in (-1,1):
        # 两端和中缝外的小立梃压在透格前，不遮上下场口。
        for j in (1,3):
            a=x+s*j
            b.set(a,72,z+8,'mangrove_stairs[facing=south]')
            b.fill(a,73,z+8,a,74,z+8,'mangrove_fence')
            b.set(a,75,z+8,'mangrove_stairs[facing=south,half=top]')
    # 禄台后场口的垂帘高度推拟，内缘提高一格，留三格净空。
    for s in (-1,1):
        b.fill(x+4*s,81,z+11,x+4*s,84,z+11,'mangrove_planks')
        b.fill(x+5*s,84,z+11,x+7*s,84,z+11,'red_wool')
        b.fill(x+5*s,82,z+11,x+5*s,83,z+11,'red_wool')
        b.set(x+5*s,81,z+11,'yellow_wool')
    # 样021-16-17。明间退到檐内，次间各留侧向出口。
    for a in range(-9, 10):
        c = -8 if abs(a) < 5 else -10
        if abs(a) in (5, 8):
            continue
        if abs(a) in (3, 4, 7, 9):
            b.fill(x + a, 89, z + c, x + a, 89, z + c, 'mangrove_planks')
            b.fill(x + a, 90, z + c, x + a, 93, z + c,
                   'spruce_fence' if a % 2 else 'white_stained_glass_pane')
        b.set(x + a, 94, z + c, 'dark_prismarine')
    for a in (-5, 5):
        b.fill(x + a, 89, z - 10, x + a, 94, z - 8, 'stripped_mangrove_log')


def _pit_detail(b, x, z):
    """以合并后的柱网放样。板面 Y70、承重 Y69、地皮 Y65。X 中线在 x 与 x+1 之间。"""
    # 图110样021-12六方井封板均横铺。北正中一座向南收，南角两组较长。
    # 以深木边、横木、端头扣板区别于台面。井深无据，盖下不另挖竖井。
    def covers(a,c,l,r):
        b.fill(x+a,65,z+c,x+l,65,z+r,'dark_oak_planks')
        for j in range(c+1,r):
            b.fill(x+a+1,65,z+j,x+l-1,65,z+j,
                   'stripped_spruce_log[axis=x]' if (j-c)%2 else 'spruce_planks')
            for i,f in ((a+1,'west'),(l-1,'east')):
                b.set(x+i,65,z+j,'spruce_trapdoor[half=top,facing='+f+']')
    for a,l in ((-12,-7),(8,13)):
        covers(a,-12,l,-7)
        covers(a,2,l,8)
    covers(-2,-10,3,-6)
    covers(-2,5,3,9)
    # 南中盖板两旁另见一对小方记，图110与112均有。只留齐地木端，不立附柱。
    for i in (-3,4):
        b.set(x+i,65,z+8,'stripped_dark_oak_log')
    # 图112样021-14-2有居中圆井，图110更清楚地画出中间方框及两侧长轴。
    # 方框每边四个圆点仅取为两排木架支脚。轴、扳柄形态和离地高度为示意。
    for i in range(-3,5):
        for j in range(-4,4):
            r=(i-.5)**2+(j+.5)**2
            if r<=13:
                b.set(x+i,65,z+j,'polished_deepslate' if r>6.5 else
                      'dark_oak_trapdoor[half=top,facing='+('west' if i<1 else 'east')+']')
    for s in (-1,1):
        a=x-3 if s<0 else x+4
        for j in (-4,-3,2,3):
            b.set(a,65,z+j,'dark_oak_planks')
            b.fill(a,66,z+j,a,68,z+j,'dark_oak_fence')
        b.fill(a,69,z-4,a,69,z+3,'spruce_log[axis=z]')
        c=a+2*s
        for j in (-4,3):
            b.set(c,66,z+j,'spruce_fence')
            b.set(c,67,z+j,'stripped_dark_oak_log')
        b.fill(c,67,z-3,c,67,z+2,'stripped_spruce_log[axis=z]')
        for j in (-3,2):
            b.set(c,67,z+j,'waxed_cut_copper')
        for j in (-3,-1,1):
            b.set(c+s,67,z+j,'dark_oak_fence')
    for j in (-4,3):
        b.fill(x-2,69,z+j,x+3,69,z+j,'spruce_log[axis=x]')
    # 图111样021-7按图下标南。中央前、后及偏东各有短楞收边，非满铺方格。
    def joist(a,c,l,r):
        b.fill(x+a,69,z+c,x+l,69,z+r,'spruce_slab[type=top]')
    for a,l in ((-12,-6),(7,13)):
        for j in (-12,-6,-5,-1,0,8,9,11,13):
            joist(a,j,l,j)
    for j in (-13,-11,-5,10):
        joist(-4,j,5,j)
    joist(-2,13,3,13)
    for a in (-3,4):
        joist(a,-10,a,-6)
    for a,l in ((-4,-2),(3,5)):
        for j in (7,9,11):
            joist(a,j,l,j)
    for a in (-2,3):
        joist(a,7,a,11)
    joist(9,-5,9,0)
    for j in (-4,-2):
        joist(7,j,8,j)
    # 梯下两侧补照明，仅供辨认石口与梯底，悬在实木板下。
    for a in (x-2,x+3):
        b.set(a,69,z+17,'lantern[hanging=true]')
    _lifting_boards(b,x,z)
    _pit_rebates169(b,x,z)


def _pit_rebates169(b,x,z):
    """清音阁台下。盖口与短楞独立作，沿用原提板、罐座、辘轳及其活动范围。"""
    # 样021-13画圆石口在方内，圆盖下有十字撑。只示井头，盖下托面仍在 Y65。
    # 保留 Y65 原有的整圈压口、24片活板与八足。方角收平，不将道具木架常设在井上。
    for i in range(-3,5):
        for j in range(-4,4):
            r=(i-.5)**2+(j+.5)**2
            if r>13 and b.get(x+i,65,z+j)=='polished_andesite':
                b.set(x+i,65,z+j,'smooth_stone')
            if r<=2.5:
                # 在旧盖底下用两向材示意十字撑。无井底标高，不开竖井或灌水。
                axis='x' if j in (-1,0) else 'z'
                bed='stripped_dark_oak_log[axis='+axis+']'
            elif r<=6.5:
                bed='smooth_stone'
            else:
                bed='stone_bricks'
            b.set(x+i,64,z+j,bed)

    # 图110，六方盖的板端均向东西。板下只示两侧沿口和横板搭头，不推定井深。
    for a,l,c,r in ((-12,-7,-12,-7),(8,13,-12,-7),(-2,3,-10,-6),
                    (-12,-7,2,8),(8,13,2,8),(-2,3,5,9)):
        for edge,seat in ((a,a+1),(l,l-1)):
            b.fill(x+edge,64,z+c,x+edge,64,z+r,'stone_bricks')
            b.fill(x+seat,64,z+c+1,x+seat,64,z+r-1,'stripped_spruce_log[axis=x]')

    # 图111，北间两根短楞与中方架南北端均抵内承重。只在整板下补足断头。
    for i in (-4,5):
        for j in (-8,-4,3):
            b.set(x+i,69,z+j,'spruce_slab[type=top]')

    # 图110、111为内宽外窄，释文称瓦片围砌圆口。半格轴展开后，中孔有两格中线。
    # 仅改台明最外一皮的瓦边，让上下口相向收进。墙外唇、内肩及六道透光中线均留。
    for i in (-16,17):
        for lo,hi in ((-13,-11),(-2,1),(9,11)):
            for j,face in ((lo,'north'),(hi,'south')):
                for y,half in ((68,'bottom'),(69,'top')):
                    b.set(x+i,y,z+j,'deepslate_tile_stairs[facing='+face+',half='+half+']')
            b.fill(x+i,68,z+lo+1,x+i,68,z+hi-1,'deepslate_tile_slab')


def _lifting_boards(b, x, z):
    """样021-16图107原图扮戏楼在上，转半周与图112对读。中块横铺，旁块纵铺。"""
    # 台上提环不能逐一刻画。用活动板端和不同木纹译出分区，分组都按闭合状态交付。
    for a in (-13,-5,6,14):
        b.fill(x+a,70,z-14,x+a,70,z+14,'stripped_dark_oak_log[axis=z]')
    def lengthwise(a,l,c,r):
        for i in range(a,l+1):
            b.fill(x+i,70,z+c,x+i,70,z+r,
                   'stripped_spruce_log[axis=z]' if (i-a)%2 else 'spruce_planks')
            for j,f in ((c,'south'),(r,'north')):
                # 仙楼梯脚下保留整木，阶前的活动板仍可单独揭起。
                if b.get(x+i,71,z+j) not in (None,'air'):
                    continue
                b.set(x+i,70,z+j,'spruce_trapdoor[half=top,facing='+f+']')
    for a,l in ((-12,-6),(7,13)):
        for j in (-14,-11,-6,0,8):
            b.fill(x+a,70,z+j,x+l,70,z+j,'stripped_dark_oak_log[axis=x]')
        lengthwise(a+2,l-2,-13,-12)
        lengthwise(a,l,-10,-7)
        lengthwise(a if a<0 else a+2,l,-5,-1)
        lengthwise(a,l,1,7)
    # 明间正中一组横板，两端留边，承重与楞木间可自下辨认开口。
    for j in (-11,-5,4,10):
        b.fill(x-4,70,z+j,x+5,70,z+j,'stripped_dark_oak_log[axis=x]')
    lengthwise(-3,4,-10,-6)
    lengthwise(-2,3,5,9)
    for j in range(-4,4):
        for i in (-3,4):
            b.set(x+i,70,z+j,'stripped_spruce_log[axis=x]')
        b.fill(x-2,70,z+j,x+3,70,z+j,
               'spruce_trapdoor[half=top,facing='+('north' if j<0 else 'south')+']')


def _understage(b, x, z):
    """样021-7、021-12、021-14-2，北在图112上方，南接扮戏楼。"""
    # 此处为展宽前标高。资料2第193页释图注，地皮至板下 1.98 米，至承重下 1.64 米。
    # 地井落脚在本地 Y67，整体下调后是 Y66。梁下三格，板下四格。
    b.fill(x-15, 66, z-15, x+15, 70, z+16, 'stone_bricks')
    b.fill(x-13, 67, z-13, x+13, 68, z+14, 'cave_air')
    b.fill(x-13, 69, z-13, x+13, 70, z+14, 'air')
    b.fill(x-13, 66, z-13, x+13, 66, z+14, 'polished_andesite')
    # 资料2第193页引样021-14-4的撑柱数，按图112的柱位与上层檐柱对线。
    for a in (-13,-5,5,13):
        b.fill(x+a,70,z-13,x+a,70,z+14,'dark_oak_log[axis=z]')
        for c in ((-13,-4,9,13) if abs(a)==5 else (-4,)):
            b.set(x+a,67,z+c,'polished_andesite')
            b.fill(x+a,68,z+c,x+a,69,z+c,'stripped_spruce_log')
    # 灯用来辨认井盖与柱脚，未把灯位认作档案复原。
    for c in (-9,0,7):
        for side in (-1,1):
            b.set(x+side*5,69,z+c,'lantern[hanging=true]')

    # 三尺九寸约 2.5 格。气眼内侧下皮在 Y69.5，向墙外收为棱圆口。
    for side in (-1,1):
        for c in (-11,0,10):
            for k in range(14,17):
                a=x+k*side
                for j in (-1,0,1):
                    b.set(a,69,z+c+j,'stone_brick_slab[type=bottom]')
                    # 图110、111口里大外小，图112为直口。取晚样，底层仍全宽透光，
                    # 仅在上部两肩由里往外做敞口、半砖、整砖。尺度不足以再砌圆瓦。
                    edge = ('air','stone_brick_slab[type=top]','stone_bricks')[k-14]
                    b.set(a,70,z+c+j,edge if j else 'air')
            # 侧面台沿宽一格。保持出口有净空，不在地面再凿竖井。
            a=x+17*side
            for j in (-1,0,1):
                if b.get(a,69,z+c+j)in (None,'air'):
                    b.set(a,69,z+c+j,'air')

    # 台下往南经平地入扮戏楼的中梯。保留原梯顶、两侧栏与两扇出场门。
    b.fill(x-3,66,z+13,x+3,70,z+23,'stone_bricks')
    b.fill(x-2,66,z+13,x+2,66,z+23,'polished_andesite')
    b.fill(x-2,67,z+13,x+2,68,z+23,'cave_air')
    b.fill(x-2,69,z+13,x+2,70,z+23,'air')
    b.fill(x-2,71,z+13,x+2,71,z+18,'spruce_planks')
    # 图110、111在梯脚和台底交界处两肩收进。只作一格石口，不定门扇。
    b.fill(x-2,66,z+14,x+2,66,z+14,'stone_bricks')
    for a in (x-2,x+2):
        b.fill(a,67,z+14,a,70,z+14,'stone_bricks')
    b.fill(x-1,70,z+14,x+1,70,z+14,'stone_brick_slab[type=top]')
    # 梯顶开口向北放宽一格，配套的北栏同时后退。五级的标高和位置不改。
    b.fill(x-2,71,z+19,x+2,71,z+19,'air')
    for j in range(5):
        c=z+19+j
        b.fill(x-2,67,c,x+2,67+j,c,'dark_oak_planks')
        b.fill(x-2,67+j,c,x+2,67+j,c,'spruce_stairs[facing=south]')
        for y in range(68+j,71+j):
            b.fill(x-2,y,c,x+2,y,c,'cave_air' if y<=68 else 'air')
    b.mark('清音阁台底',x,67,z+12)


def _costume_returns(b, x, z, s):
    """五间楼内曲尺梯。图104北上，图107、108、109旋回半周。沿山向北，平台折向明间。"""
    # 此时仍是 _measured_playhouse 展开明间、下调台明以前的局部坐标。
    # 准样南内柱线至北平台九格，三格宽。两格升一级，九次半级登至平台。
    a = x + s*15
    e = x + s*17
    for j in range(9):
        c = z+29-j
        h = 72+j//2
        if h>72:
            b.fill(a, h-1, c, e, h-1, c, 'dark_oak_planks')
        b.fill(a, h, c, e, h, c, 'spruce_slab' if j%2 == 0 else 'spruce_planks')
        # 两边梯帮，踏板下空处向北口透光。扶手样式推拟。
        for i in (a, e):
            if h>73:
                b.set(i, h-2, c, 'dark_oak_planks')
        if j%2:
            for i in (x+s*14, x+s*18):
                b.fill(i, h, c-1, i, h, c, 'stripped_spruce_log[axis=z]')
                b.fill(i, h+1, c-1, i, h+1, c, 'spruce_fence')
    # 借挂灯照踏口，照明点位为游览推拟。
    b.set(x+s*18, 79, z+24, 'chain')
    b.set(x+s*18, 78, z+24, 'lantern[hanging=true]')
    # 北端小平台下有柱脚。层间下穿门道保持通畅。
    b.fill(a, 76, z+18, e, 76, z+20, 'spruce_planks')
    for i in (a,e):
        for c in (18,20):
            b.fill(i, 72, z+c, i, 75, z+c, 'stripped_spruce_log')
    b.fill(a, 77, z+18, e, 77, z+18, 'spruce_fence')
    b.fill(e, 77, z+19, e, 77, z+20, 'spruce_fence')
    # 横向梯井只沿第二跑，楼板洞近前内柱，外沿和南侧设栏。
    for j in range(7):
        i = x+s*(14-j)
        h = 77+j//2
        b.fill(i, h, z+18, i, 80, z+20, 'air')
        b.fill(i, h-1, z+18, i, h-1, z+20, 'dark_oak_planks')
        b.fill(i, h, z+18, i, h, z+20, 'spruce_slab' if j%2 == 0 else 'spruce_planks')
        if j%2 == 0:
            for c in (18,20):
                b.set(i, h-2, z+c, 'dark_oak_stairs[facing=' + ('east' if s>0 else 'west') + ',half=top]')
    for c in (17,21):
        b.fill(x+s*8, 81, z+c, x+s*15, 81, z+c, 'spruce_fence')
    b.set(x+s*14, 81, z+17, 'stripped_mangrove_log')
    b.fill(a, 81, z+18, a, 81, z+20, 'spruce_fence')
    # 不改两层台口或井架。梯顶借一盏灯照出转角。
    b.fill(x+s*9, 87, z+17, x+s*9, 87, z+21, 'dark_oak_log[axis=z]')
    b.set(x+s*9, 86, z+19, 'chain')
    b.set(x+s*9, 85, z+19, 'lantern[hanging=true]')


def _dressing_rooms(b, x, z):
    # 楼内清掉普通厅堂预设楼梯，再按五开间分出东西两部曲尺梯。
    for f in (72, 81):
        b.fill(x - 21, f, z + 15, x + 21, f + 6, z + 32, 'air')
    b.fill(x - 21, 80, z + 15, x + 21, 80, z + 32, 'spruce_planks')
    for s in (-1, 1):
        for m in (5, 14, 22):
            for c in (14, 17, 30, 33):
                b.fill(x + s * m, 72, z + c, x + s * m, 87, z + c, 'stripped_mangrove_log')
        for f in (72, 81):
            b.fill(x + s * 4, f, z + 24, x + s * 8, f, z + 24, 'spruce_planks')
            b.fill(x + s * 4, f, z + 25, x + s * 8, f + 3, z + 25, 'dark_oak_planks')
            b.fill(x + s * 5, f + 1, z + 25, x + s * 7, f + 3, z + 25, 'light_gray_stained_glass')
            b.set(x + s * 6, f, z + 22, 'spruce_stairs[facing=north]')
            b.set(x + s * 4, f + 1, z + 24, 'lantern')
            b.set(x + s * 8, f + 1, z + 24, 'flower_pot')
            # 南北梯占尽间。下层柜架贴近山墙，侧门与梯间各留通道。
            if f==72:
                b.fill(x+s*21, f, z+22, x+s*21, f+1, z+26,
                       'barrel[facing=' + ('west' if s>0 else 'east') + ']')
                b.fill(x+s*21, f+2, z+22, x+s*21, f+2, z+26, 'dark_oak_slab')
                continue
            # 两侧箱柜与衣架，留出侧向出入和上下场门。
            b.fill(
                x + s * 20,
                f,
                z + 20,
                x + s * 20,
                f + 1,
                z + 27,
                'barrel[facing=' + ('west' if s > 0 else 'east') + ']',
            )
            b.fill(x + s * 19, f + 3, z + 20, x + s * 19, f + 3, z + 27, 'spruce_log[axis=z]')
            for k in (20, 27):
                b.fill(x + s * 19, f, z + k, x + s * 19, f + 2, z + k, 'spruce_fence')
            for j, color in enumerate(('cyan', 'red', 'yellow', 'blue')):
                b.set(x + s * 20, f + 2, z + 20 + 2 * j, color + '_wool')
            b.fill(x + s * 18, f, z + 27, x + s * 13, f, z + 27, 'dark_oak_planks')
            b.set(x + s * 14, f + 1, z + 27, 'loom')
            b.set(x + s * 17, f + 1, z + 27, 'potted_bamboo')
        _costume_returns(b, x, z, s)
        # 重新通开两层串联门，在里侧设彩帘。
        for f in (72, 81):
            b.fill(x + s * 6, f, z + 12, x + s * 7, f + 4, z + 18, 'air')
            b.fill(x + s * 6, f + 5, z + 12, x + s * 7, f + 5, z + 12, 'red_wool')
    # 最后切出中梯顶口，避免落地柜及厅面重新封口。
    b.fill(x - 2, 72, z + 20, x + 2, 76, z + 26, 'air')
    for s in (-1, 1):
        b.fill(x + s * 3, 72, z + 18, x + s * 3, 72, z + 23, 'dark_oak_fence')
    b.fill(x - 3, 72, z + 18, x + 3, 72, z + 18, 'dark_oak_fence')


def _north_audience_annex(b):
    """样021-2正楼北出三间抱厦。丹陛露天，后楼南檐与正楼北廊不再用顶廊相连。"""
    x = 1932
    # 后楼前沿 Y70，正楼 Y71。丹陛两旁小阶与抱厦正阶分设。
    b.fill(x-4,69,1267,x+4,69,1272,'smooth_stone')
    b.fill(x-3,69,1267,x+3,69,1271,'polished_andesite')
    for s, side in ((-1,'east'), (1,'west')):
        b.fill(x+s*5,69,1268,x+s*5,69,1270,'stone_brick_stairs[facing='+side+']')
        b.fill(x+s*6,68,1268,x+s*7,68,1270,'andesite')
        b.set(x+s*4,70,1272,'smooth_stone')
        b.fill(x+s*5,69,1272,x+s*14,69,1272,'stone_bricks')
        b.fill(x+s*5,70,1272,x+s*14,70,1272,'smooth_stone')
    b.fill(x-3,70,1272,x+3,70,1272,'stone_brick_stairs[facing=south]')
    # 下承灰砖，外缘收石，东西两边各余两格台明。内地与正楼北檐相平。
    b.fill(1918,69,1273,1946,69,1278,'stone_bricks')
    b.fill(1918,70,1273,1946,70,1278,'smooth_stone')
    b.fill(1919,70,1274,1945,70,1278,'polished_andesite')
    b.fill(1921,70,1276,1943,70,1281,'spruce_planks')
    b.fill(1931,70,1275,1933,70,1281,'dark_oak_planks')
    # 三间檐柱。正楼原廊明间略宽，内外两排柱错一格，以横枋承托。
    for i in (1920,1928,1936,1944):
        b.set(i,71,1275,'polished_andesite')
        b.fill(i,72,1275,i,75,1275,'stripped_mangrove_log')
        b.fill(i,76,1275,i,76,1279,'dark_oak_log[axis=z]')
        b.set(i,75,1274,'dark_oak_stairs[facing=south,half=top]')
        b.set(i,75,1276,'dark_oak_stairs[facing=north,half=top]')
    # 两山及北面次间在图上皆为整线。下砌砖，上留白面，西端一窄格留空。
    for a,c in ((1921,1927),(1937,1943)):
        b.fill(a,71,1275,c,72,1275,'stone_bricks')
        b.fill(a,73,1275,c,75,1275,'white_terracotta')
    for i in (1920,1944):
        b.fill(i,71,1276,i,72,1279,'stone_bricks')
        b.fill(i,73,1276,i,75,1279,'white_terracotta')
        b.fill(i,71,1280,i,75,1281,'mangrove_planks')
        b.fill(i,71,1280,i,75,1280,'stripped_mangrove_log')
    # 明间北门四分线。以外两扇留立、内两扇收向室内示开启，南口仍循原正楼。
    for d, face in ((-1,'east'),(1,'west')):
        a = x + 3*d
        b.fill(a,71,1275,a,75,1275,'mangrove_planks')
        b.fill(a,72,1275,a,74,1275,'mangrove_fence')
        b.fill(a-d,71,1275,a-d,74,1276,'dark_oak_trapdoor[open=true,facing='+face+']')
        b.set(a-d,75,1275,'dark_oak_stairs[facing='+('west' if d < 0 else 'east')+',half=top]')
    b.fill(1929,75,1275,1935,75,1275,'dark_oak_log[axis=x]')
    b.fill(1920,76,1275,1944,76,1275,'stripped_mangrove_log[axis=x]')
    b.fill(1920,76,1279,1944,76,1279,'dark_oak_log[axis=x]')
    # 西面窄隔及圆记只取分隔线，东面先横隔再开西向小口。门扇收向不定。
    b.fill(1922,71,1276,1922,75,1279,'spruce_planks')
    b.fill(1922,72,1277,1922,74,1278,'spruce_fence')
    b.fill(1922,76,1275,1922,76,1279,'spruce_log[axis=z]')
    b.fill(1936,71,1276,1936,75,1277,'spruce_planks')
    b.fill(1936,71,1277,1936,74,1277,'stripped_spruce_log')
    b.fill(1937,71,1277,1943,75,1277,'spruce_planks')
    b.fill(1938,72,1277,1942,74,1277,'spruce_fence')
    b.fill(1937,76,1277,1943,76,1277,'dark_oak_log[axis=x]')
    b.fill(1936,71,1280,1936,75,1281,'stripped_spruce_log')
    b.fill(1936,75,1278,1936,75,1279,'dark_oak_log[axis=z]')
    b.fill(1937,71,1278,1937,74,1278,'spruce_trapdoor[open=true,facing=south]')
    b.fill(1939,71,1277,1940,73,1277,'air')
    b.fill(1939,74,1277,1940,74,1277,'dark_oak_log[axis=x]')
    # 上收短坡到正楼二层槛下，屋面、瓦色和檐椽均属推排。两边下角略起翘。
    for i in range(1919,1946):
        for z in range(1273,1279):
            h = z - 1273 + int(i in (1919,1945))
            top = 76 + h//2
            if z > 1275 and i not in (1920,1922,1928,1936,1944):
                if not (z == 1277 and 1937 <= i <= 1943):
                    b.set(i,76,z,'spruce_planks' if i%2 else 'spruce_log[axis=z]')
            if top > 77:
                b.fill(i,77,z,i,top-1,z,'spruce_planks')
            b.set(i,top,z,'deepslate_tiles' if h%2 else 'deepslate_tile_slab')
        b.set(i,75,1273,'dark_oak_slab[type=top]')
        if i in (1919,1945):
            b.set(i,76,1274,'deepslate_tiles')
    b.fill(1919,76,1275,1945,76,1275,'stripped_mangrove_log[axis=x]')
    for i in (1925,1934,1941):
        b.set(i,75,1278,'lantern[hanging=true]')


def _auditorium(b):
    # 样021-2及图档三册页182。明间宝座朝南，罩后留绕行道。
    x, z = P(547, 610)
    _tablet(b, x, 84, z + 8, '同樂園')
    # 槛内看台，楼上原有一层外栏挡住俯看寿台的视线。
    b.fill(x - 19, 79, z + 9, x + 19, 79, z + 9, 'air')
    b.fill(x - 3, 76, z + 5, x + 3, 76, z + 8, 'air')
    b.fill(x - 3, 77, z + 5, x + 3, 77, z + 8, 'stripped_mangrove_log[axis=x]')
    for i in (-16, -8, 0, 8, 16):
        for f in (71, 79):
            b.fill(x + i - 3, f + 1, z + 5, x + i + 3, f + 4, z + 8, 'air')
            if i or f == 79:
                b.fill(x + i - 3, f, z + 5, x + i + 3, f, z + 5, 'dark_oak_slab')
                # 样021-2、021-18，东次间另装大玻璃，余间作方格窗。
                b.fill(x + i - 3, f + 1, z + 5, x + i + 3, f + 4, z + 5, 'glass_pane')
                if f == 71:
                    # 道光改样的前檐，东两扇、西四扇。用窄梃分格，不断明间视线。
                    for j in ((0,) if i > 0 else (-2,0,2)):
                        b.fill(x+i+j,f+1,z+5,x+i+j,f+4,z+5,'spruce_fence')
                elif i != 8:
                    for j in (-2, 2):
                        b.fill(x + i + j, f + 1, z + 5, x + i + j, f + 4, z + 5, 'spruce_fence')
                b.fill(x + i - 3, f, z + 8, x + i + 3, f, z + 8, 'air')
            if i and not (i == 16 and f == 79):
                b.fill(x + i - 2, f, z + 1, x + i + 2, f, z + 3, 'spruce_slab')
                side = 2 if i > 0 else -2
                b.set(x + i + side, f, z + 3, 'dark_oak_planks')
                b.set(x + i + side, f + 1, z + 3, 'flower_pot')
    b.fill(x - 5, 71, z - 2, x + 5, 71, z + 2, 'dark_oak_planks')
    b.fill(x - 4, 72, z - 2, x + 4, 76, z - 2, 'stripped_mangrove_log')
    for j in (-4, -2, 0, 2, 4):
        b.fill(x + j, 73, z - 2, x + j, 75, z - 2, 'yellow_terracotta')
    b.fill(x - 1, 72, z, x + 1, 72, z, 'dark_oak_stairs[facing=north]')
    b.set(x, 73, z - 1, 'gold_block')
    for s in (-1, 1):
        b.set(x + s * 2, 72, z, 'dark_oak_fence')
        b.set(x + s * 4, 72, z + 1, 'lantern')
        b.fill(x + s * 5, 72, z - 2, x + s * 5, 76, z + 2, 'stripped_dark_oak_log')
    b.fill(x - 4, 71, z + 3, x + 4, 71, z + 3, 'dark_oak_stairs[facing=north]')
    # 看戏正楼梯脚与北隔扇之间留平步，梯顶在槛窗内落地。
    b.fill(x + 18, 71, z - 5, x + 19, 78, z + 4, 'air')
    b.fill(x + 18, 78, z - 6, x + 19, 78, z + 4, 'spruce_planks')
    for j in range(8):
        c = z - 4 + j
        b.fill(x + 18, 71 + j, c, x + 19, 71 + j, c, 'spruce_stairs[facing=south]')
        b.fill(x + 18, 72 + j, c, x + 19, 74 + j, c, 'air')
        if j:
            b.fill(x + 18, 70 + j, c, x + 19, 70 + j, c, 'dark_oak_planks')
    b.fill(x + 16, 71, z - 5, x + 17, 74, z - 4, 'air')
    # 样021-2东梢前檐红注添宝座床深一尺六寸。贴下层槛内取一格，
    # 横向随原炕余宽配异色铺板，右止于梯带。层位、拼接和木色推拟。
    b.fill(x + 14, 71, z + 4, x + 17, 71, z + 4, 'oak_slab')
    # 夹院地面用灰砖分缝，中央过道留空。
    b.fill(x - 33, 68, z + 12, x + 33, 68, z + 26, 'stone_bricks')
    b.fill(x - 3, 68, z + 12, x + 3, 68, z + 26, 'polished_andesite')
    for s in (-1, 1):
        for f in (70, 78):
            for j in range(-3, 4):
                c = z + 40 + j * 6
                a = x + 36 * s
                # 七间一侧。低槛以上开启，外侧仍为背墙。
                b.fill(a, f, c - 2, a + s, f + 4, c + 2, 'air')
                b.fill(a + s, f, c - 2, a + s, f, c + 2, 'dark_oak_slab')
                if j != -3 or f > 70:
                    if j != 0:
                        b.set(a + s * 3, f, c, 'dark_oak_planks')
                        b.set(a + s * 3, f + 1, c, 'flower_pot')
                        for off in (-1, 1):
                            b.set(
                                a + s * 4,
                                f,
                                c + off,
                                'spruce_stairs[facing=' + ('west' if s < 0 else 'east') + ']',
                            )
                b.fill(a, f, c - 3, a, f + 4, c - 3, 'stripped_mangrove_log')
            # 通向市街、扮戏楼和北殿的沿廊通道。
            if f == 70:
                b.fill(x + 35 * s, 70, z + 19, x + 45 * s, 73, z + 21, 'air')
                b.fill(x + 35 * s, 69, z + 19, x + 45 * s, 69, z + 21, 'stone_bricks')
                b.fill(x + 35 * s, 70, z + 39, x + 38 * s, 73, z + 41, 'air')
            else:
                b.fill(x + 35 * s, f, z + 18, x + 35 * s, f, z + 62, 'mangrove_fence')
        # 原横梯占用了穿院门的位置。撤去旧折返段、转台，沿背墙另起纵梯。
        for k in (19, 20, 21, 59, 60, 61):
            for i in range(37, 44):
                a = x + i * s
                for f in range(70, 77):
                    state = b.get(a, f, z + k) or ''
                    if '_stairs[' in state or (f == 73 and state == 'spruce_planks'):
                        b.set(a, f, z + k, 'air')
                b.set(a, 77, z + k, 'spruce_planks')
        for j in range(8):
            c = z + 25 + j
            b.fill(x + 42 * s, 70 + j, c, x + 43 * s, 70 + j, c, 'spruce_stairs[facing=south]')
            b.fill(x + 42 * s, 71 + j, c, x + 43 * s, 73 + j, c, 'air')
            if j:
                b.fill(x + 42 * s, 69 + j, c, x + 43 * s, 69 + j, c, 'dark_oak_planks')


def _rear_loggia(b, x, z):
    """同乐园后楼临水面。准样北侧窄进取檐廊，借原五间柱轴，端阶接两库。"""
    # 平台已铺至 z，后楼台明原起于 z+2。接平一线，不能仍留朝向整墙的下阶。
    b.fill(x-20,69,z+1,x+20,69,z+1,'smooth_stone')
    for s in (-1,1):
        i=x+s*21
        b.fill(i,69,z+1,i,69,z+3,
               'stone_brick_stairs[facing='+('east' if s<0 else 'west')+']')
        b.fill(x+22*s,68,z+1,x+24*s,68,z+2,'andesite')
    # 楼上现有栏槛不移。廊顶在二层槛下收头，梁、枋与檐椽皆为尺度推拟。
    b.fill(x-19,76,z,x+19,76,z,'dark_oak_log[axis=x]')
    b.fill(x-19,76,z+1,x+19,76,z+1,'spruce_planks')
    b.fill(x-20,77,z,x+20,77,z+1,'deepslate_tile_slab')
    b.fill(x-20,76,z-1,x+20,76,z-1,'deepslate_tile_slab[type=top]')
    for k in (-19,-12,-5,5,12,19):
        i=x+k
        b.set(i,70,z,'smooth_stone')
        b.fill(i,71,z,i,75,z,'stripped_mangrove_log')
        b.fill(i,76,z,i,76,z+2,'dark_oak_log[axis=z]')
        b.set(i,75,z-1,'dark_oak_stairs[half=top,facing=south]')
        for d in (-1,1):
            b.set(i+d,75,z,'dark_oak_stairs[half=top,facing='+('east' if d<0 else 'west')+']')


def _wing_screens(b, w, e, n):
    """样 021-18、021-2 北檐有一窄进。按柱网排通道与板壁，开口与木作推拟。"""
    for u in (w, e):
        # 将门扇收在第二重柱后，柱北留横路。明间石地直贯。
        b.fill(u - 8, 69, n - 3, u + 8, 69, n - 3, 'spruce_planks')
        b.fill(u - 1, 69, n - 4, u + 1, 69, n + 4, 'smooth_stone')
        b.fill(u - 8, 74, n - 3, u + 8, 74, n - 3, 'spruce_log[axis=x]')
        b.set(u, 73, n - 3, 'lantern[hanging=true]')
        for s in (-1, 1):
            # 东翼内横线两处短折取门。西翼借相同净宽入库，门位不详。
            a = u + s * 3
            b.fill(a, 69, n - 2, a + 5 * s, 69, n + 3, 'spruce_planks')
            for i in (6, 7, 8):
                x = u + i * s
                b.set(x, 70, n - 2, 'dark_oak_planks')
                b.fill(x, 71, n - 2, x, 72, n - 2,
                       'spruce_fence' if i == 7 else 'stripped_spruce_log')
            b.fill(a, 73, n - 2, u + 8 * s, 73, n - 2, 'spruce_log[axis=x]')
            b.fill(u + 6 * s, 70, n - 1, u + 6 * s, 72, n - 1,
                   'spruce_trapdoor[open=true,facing=' + ('west' if s > 0 else 'east') + ']')
            if u == w:
                # 西库近南檐设板壁，明间留给出入与收发。
                b.fill(a, 70, n + 2, a, 73, n + 3, 'stripped_dark_oak_log')
                b.fill(a, 70, n - 1, a, 72, n - 1, 'spruce_planks')
                b.fill(a, 73, n - 1, a, 73, n + 1, 'dark_oak_log[axis=z]')
                b.set(a, 72, n + 3, 'spruce_fence')
                b.fill(a - s, 70, n - 1, a - s, 72, n - 1,
                       'dark_oak_trapdoor[open=true,facing=south]')
                if s > 0:
                    b.fill(u + 8, 70, n + 1, u + 8, 73, n + 1, 'stripped_dark_oak_log')
            else:
                # 东穿堂侧门内各有纵向细线。端部留原圆记所对柱位，低板搁具。
                x = u + 8 * s
                b.fill(x, 70, n - 1, x, 70, n + 2, 'spruce_slab[type=top]')
                b.fill(x, 72, n + 1, x, 72, n + 2, 'spruce_slab[type=top]')
                b.fill(a - s, 70, n + 2, a - s, 72, n + 2,
                       'dark_oak_trapdoor[open=true,facing=north]')
    # 西端柜架顺山墙转回，柜上只放空箱与叠板。
    b.fill(w - 8, 70, n - 1, w - 8, 73, n - 1, 'stripped_dark_oak_log')
    for h in (70, 72):
        b.fill(w - 8, h, n, w - 8, h, n + 1, 'spruce_slab[type=top]')
    b.set(w - 8, 71, n, 'barrel[facing=east]')
    b.set(w - 8, 71, n + 1, 'dark_oak_slab')


def _inner_returns(b, w, e, a, c):
    """021-18 与 021-2 两翼南面的小院。依短线收边，门宽及隔板细部推拟。"""
    # 两道内口与西侧夹道按原有步行线保留通行，不凿穿后楼山墙。
    for i in (w - 9, w + 8, e - 8):
        b.fill(i - 1, 68, c - 9, i + 1, 68, c - 7, 'andesite')
        for j in (c - 10, c - 6):
            b.set(i, 69, j, 'andesite')
            b.fill(i, 70, j, i, 73, j, 'stripped_spruce_log')
        j = c - 5
        if not b.get(i, 69, j) or b.get(i, 69, j) == 'air':
            b.set(i, 69, j, 'stone_bricks')
        b.fill(i, 70, j, i, 72, j, 'white_terracotta')
        if b.get(i, 73, j) in (None, 'air'):
            b.set(i, 73, j, 'dark_oak_log[axis=z]')
        b.fill(i, 73, c - 10, i, 73, c - 6, 'dark_oak_log[axis=z]')
        b.fill(i, 74, c - 10, i, 74, c - 6, 'deepslate_tiles')
        b.fill(i, 75, c - 10, i, 75, c - 6, 'deepslate_tile_slab')
        for d in (-1, 1):
            b.fill(i + d, 74, c - 10, i + d, 74, c - 6, 'deepslate_tile_slab')
    for i in (w - 9, e - 8):
        b.fill(i, 69, c - 4, i, 72, c - 4, 'white_terracotta')
        b.fill(i, 73, c - 5, i, 73, c - 4, 'deepslate_tiles')
        b.fill(i, 74, c - 5, i, 74, c - 4, 'deepslate_tile_slab')
    # 东院附房偏东，墙头折向山面。
    b.fill(a - 9, 70, c - 4, a - 9, 72, c - 4, 'white_terracotta')
    b.set(a - 9, 73, c - 4, 'deepslate_tiles')
    b.set(a - 9, 74, c - 4, 'deepslate_tile_slab')
    # 值房隔作休息与候值两处，门扇收在柱旁。留出从明间转向窗下的净空。
    for s in (-1, 1):
        i = w + 3 * s
        b.fill(i, 69, c - 3, w + s * 7, 69, c + 3, 'spruce_planks')
        for j in (c - 3, c + 2):
            b.fill(i, 70, j, i, 72, j + 1, 'spruce_planks')
            b.fill(i, 71, j, i, 72, j, 'dark_oak_fence')
        b.fill(i, 73, c - 3, i, 73, c + 3, 'dark_oak_log[axis=z]')
        b.fill(i - s, 70, c + 2, i - s, 72, c + 2,
               'spruce_trapdoor[open=true,facing=north]')
        b.fill(a + 3 * s, 69, c - 3, a + 7 * s, 69, c + 3, 'spruce_planks')


def _theatre_yards(b):
    # 样021-2。北临水楼的两翼各三间，东翼明间题“穿堂”。沿用原踏道。
    _rear_loggia(b,*P(547,601))
    for u in (538.5, 555.25):
        _hall(b, u, 603, 21, 11, 3, 'service', roof='gable', o=1, interior=False)
        _path(b, (u, 604.5), (u, 605), (547, 605), width=3)
    _hall(b, 538.5, 607, 17, 9, 3, 'service', roof='juan', o=1, interior=False)
    _wall(b, (535, 609), (541, 609), color='white')
    _path(b, (540, 605), (541.5, 605), (541.5, 612), width=3)
    # 东院短屋在样021-18与021-2中均有。三间位置按后楼和东界内净地取整。
    _hall(b, 555.75, 607, 17, 9, 3, 'service', roof='gable', o=1, interior=False)
    w, n = P(538.5, 603)
    e, _ = P(555.25, 603)
    a, c = P(555.75, 607)
    # 原有库房与值房之间留东西向院路，东穿堂和南附房的门相错两格。
    for u, v in ((w, w), (e, a)):
        b.fill(u - 1, 68, n + 7, v + 1, 68, c - 7, 'andesite')
        b.fill(u - 1, 68, n + 8, v + 1, 68, c - 8, 'polished_andesite')
    b.fill(a - 1, 68, c + 7, a + 1, 68, c + 9, 'andesite')
    # 北双翼后檐内另分窄进。南两屋开间略收，明间留足三格通路。
    def fit(u, v, typ):
        wing = typ in ('西库', '东穿堂')
        h = 10 if wing else 8
        d = 5 if wing else 4
        for j in (-3, 3):
            b.fill(u + j, 74, v - d, u + j, 74, v + d, 'dark_oak_log[axis=z]')
            for k in (-3, 3):
                b.set(u + j, 73, v + k,
                      'spruce_stairs[half=top,facing=' + ('north' if k < 0 else 'south') + ']')
        for j in (-d, d):
            t = v + j
            for i in range(-h + 1, h):
                x = u + i
                if abs(i) < 2:
                    b.fill(x, 70, t, x, 72, t, 'air')
                    b.set(x, 73, t, 'dark_oak_log[axis=x]')
                elif abs(i) == 3:
                    b.set(x, 70, t, 'polished_andesite')
                    b.fill(x, 71, t, x, 74, t, 'stripped_spruce_log')
                elif abs(i) == 2:
                    b.fill(x, 70, t, x, 72, t, 'stripped_dark_oak_log')
                    b.set(x, 73, t, 'spruce_fence')
                elif typ == '西库' or (typ == '东穿堂' and j < 0):
                    b.fill(x, 70, t, x, 71, t, 'stone_bricks')
                    b.set(x, 72, t, 'dark_oak_fence')
                    b.set(x, 73, t, 'dark_oak_planks')
                else:
                    # 值房面院开窗，东南短屋取下槛加支窗。只配门窗，不据模糊题记添匾。
                    b.set(x, 70, t, 'dark_oak_planks')
                    open_light = typ == '值房' and j < 0 and abs(i) in (5, 6)
                    b.fill(x, 71, t, x, 72, t, 'air' if open_light else
                           ('spruce_fence' if abs(i) in (5, 7) else 'white_stained_glass_pane'))
                    b.set(x, 73, t, 'spruce_planks')
                    if open_light:
                        b.set(x, 73, t - 1, 'spruce_trapdoor[facing=north,half=top]')
                        b.set(x, 70, t - 1, 'dark_oak_slab[type=top]')
            # 折到门后的一对木扇。通道不放地栿。
            for dx in (-2, 2):
                inside = t + ((3 if wing else 1) if j < 0 else -1)
                b.fill(u + dx, 70, inside, u + dx, 72, inside,
                       'spruce_trapdoor[open=true,facing=' + ('east' if dx < 0 else 'west') + ']')
        if wing:
            for i in (-3, 3):
                b.fill(u + i, 70, v - 2, u + i, 73, v - 2, 'stripped_spruce_log')
            b.fill(u - h + 1, 74, v - 2, u + h - 1, 74, v - 2, 'dark_oak_log[axis=x]')
        b.fill(u - h + 1, 74, v, u + h - 1, 74, v, 'spruce_log[axis=x]')
        # 室内梁上板底，堵住瓦下露出的窄缝。板隔占柱位，灯随槅扇让到次间。
        for x in range(u - h + 1, u + h):
            for t in range(v - d + 1, v + d):
                if b.get(x, 75, t) in (None, 'air'):
                    b.set(x, 75, t, 'stripped_spruce_log[axis=z]')
        for x in (u - h, u + h):
            for t in range(v - d + 1, v + d):
                if b.get(x, 75, t) == 'deepslate_tile_slab[type=top]':
                    b.set(x, 75, t, 'deepslate_tiles')
        for j in (-5, 5):
            b.set(u + j, 73, v, 'lantern[hanging=true]')

    fit(w, n, '西库')
    fit(e, n, '东穿堂')
    fit(w, c, '值房')
    fit(a, c, '东院附房')

    # 西库后檐留通路。两头借次间放架与宽箱，不定所藏何物。
    _wing_screens(b, w, e, n)
    for i in (-8, -5, -3):
        b.fill(w + i, 70, n + 2, w + i, 73, n + 2, 'stripped_dark_oak_log')
    b.fill(w - 8, 74, n + 2, w - 3, 74, n + 2, 'dark_oak_log[axis=x]')
    for i in (-7, -6, -4):
        for y in (70, 72):
            b.set(w + i, y, n + 2, 'spruce_slab[type=top]')
        if i != -6:
            b.set(w + i, 71, n + 2, 'barrel[facing=north]')
        else:
            b.set(w + i, 71, n + 2, 'dark_oak_slab')
    # 两只宽箱靠东山墙，中间留出一格；罩在上面的卷席属使用推配。
    for j in (-1, 2):
        b.fill(w + 7, 70, n + j, w + 8, 70, n + j + 1, 'barrel[facing=west]')
        b.fill(w + 7, 71, n + j, w + 8, 71, n + j + 1, 'spruce_slab')
        if j > 0:  # 北箱一角已贴门扇。
            b.set(w + 6, 70, n + j, 'dark_oak_trapdoor[open=true,facing=west]')
        b.set(w + 6, 70, n + j + 1, 'spruce_trapdoor[open=true,facing=west]')
    b.fill(w + 8, 71, n - 1, w + 8, 71, n, 'spruce_log[axis=z]')
    # 东翼留明间南北贯通，次间各有一门。依准样两边圆点示意木柱，不另认成井。
    for s in (-1, 1):
        x = e + 3 * s
        for j in (-1, 2, 3):
            b.fill(x, 70, n + j, x, 71, n + j, 'dark_oak_planks')
            b.set(x, 72, n + j, 'spruce_fence')
        b.fill(x, 73, n - 2, x, 73, n + 3, 'dark_oak_log[axis=z]')
        x = e + 7 * s
        b.set(x, 70, n, 'polished_andesite')
        b.fill(x, 71, n, x, 73, n, 'stripped_spruce_log')
        b.fill(e + 4 * s, 70, n + 3, e + 7 * s, 70, n + 3, 'spruce_planks')
        b.fill(e + 5 * s, 71, n + 3, e + 6 * s, 71, n + 3,
               'barrel[facing=north]' if s < 0 else 'dark_oak_slab')
    _inner_returns(b, w, e, a, c)
    # 西院值房。下首倚南墙短榻，案向北窗。案上纸册与茶盏仅表示候值。
    b.fill(w - 7, 70, c + 1, w - 4, 70, c + 3, 'spruce_planks')
    b.fill(w - 6, 71, c + 1, w - 5, 71, c + 3, 'light_gray_carpet')
    for i in (-7, -4):
        b.set(w + i, 71, c + 3, 'dark_oak_slab')
    b.fill(w - 6, 70, c, w - 5, 70, c, 'spruce_slab')
    b.fill(w + 4, 70, c - 1, w + 7, 70, c - 1, 'dark_oak_slab[type=top]')
    for i in (4, 7):
        b.set(w + i, 70, c - 1, 'dark_oak_planks')
    b.set(w + 4, 71, c - 1, 'flower_pot')
    b.set(w + 6, 71, c - 1, 'white_carpet')
    b.set(w + 5, 70, c + 1, 'spruce_stairs[facing=south]')
    b.fill(w + 6, 70, c + 2, w + 7, 71, c + 2, 'barrel[facing=north]')
    b.fill(w + 6, 72, c + 2, w + 7, 72, c + 2, 'dark_oak_slab')
    # 东院附房两道内隔，依图上红色门扇开启方向分出三间，东次间再分北格。
    for s in (-1, 1):
        x = a + 3 * s
        b.fill(x, 70, c - 3, x, 73, c - 2, 'stripped_spruce_log')
        b.fill(x, 70, c + 1, x, 73, c + 3, 'spruce_planks')
        b.fill(x, 73, c - 1, x, 73, c, 'dark_oak_log[axis=z]')
        b.fill(x, 71, c + 2, x, 72, c + 2, 'spruce_fence')
        b.fill(x - s, 70, c - 2, x - s, 72, c - 2,
               'dark_oak_trapdoor[open=true,facing=south]')
        b.fill(x + s, 70, c + 2, x + 4 * s, 70, c + 3, 'spruce_planks')
        b.fill(x + 2 * s, 71, c + 2, x + 3 * s, 71, c + 3, 'gray_carpet')
        b.fill(x + 2 * s, 70, c + 1, x + 3 * s, 70, c + 1, 'spruce_slab')
    # 东次间北小格原被整片板隔封死。内侧留两格口，外端搁板仅表意。
    b.set(a + 7, 70, c - 3, 'spruce_slab[type=top]')
    b.fill(a + 6, 70, c - 2, a + 7, 70, c - 2, 'dark_oak_planks')
    b.fill(a + 6, 71, c - 2, a + 6, 72, c - 2, 'stripped_spruce_log')
    b.fill(a + 7, 71, c - 2, a + 7, 72, c - 2, 'spruce_fence')
    b.fill(a + 4, 73, c - 2, a + 7, 73, c - 2, 'spruce_log[axis=x]')
    _yongri_courts133(b)
    _west_passage(b)


def _west_passage(b):
    """样021-2。五格穿堂北侧容两梯，南侧为横通道，低处隔房与上层转道分开。"""
    _north_house_fit(b)
    l, r = 1869, 1908
    n, s = 1288, 1295
    cols = (l, 1877, 1885, 1893, 1901, r)
    b.fill(l - 4, 68, n + 4, r + 2, 68, s - 1, 'andesite')
    b.fill(l, 69, n, r, 69, s, 'stone_bricks')
    b.fill(l, 69, n + 4, r, 69, s - 1, 'polished_andesite')
    b.fill(l, 77, n, r, 77, s, 'spruce_planks')
    for z in (n, s):
        for h in (70, 78):
            b.fill(l, h, z, r, h + 4, z, 'white_terracotta')
            b.fill(l, h, z, r, h, z, 'stone_bricks' if h == 70 else 'dark_oak_planks')
            for i in cols[:-1]:
                b.fill(i + 2, h + 1, z, i + 5, h + 3, z, 'spruce_fence')
            b.fill(l, h + 5, z, r, h + 5, z, 'dark_oak_log[axis=x]')
        b.fill(l, 76, z, r, 76, z, 'stripped_dark_oak_log[axis=x]')
        for x in cols:
            b.fill(x, 70, z, x, 83, z, 'stripped_mangrove_log')
    for x in cols:
        b.fill(x, 83, n, x, 83, s, 'dark_oak_log[axis=z]')
    # 左右山面下檐半开，上檐槛窗。腰檐止于街背，不入南街铺房。
    for x, f, sign in ((l, 'east', -1), (r, 'west', 1)):
        b.fill(x + sign, 69, n + 4, x + sign, 69, s - 1, 'stone_brick_stairs[facing=' + f + ']')
        b.fill(x, 70, n + 1, x, 75, n + 3, 'white_terracotta')
        b.fill(x, 71, n + 2, x, 73, n + 2, 'spruce_fence')
        b.fill(x, 70, n + 3, x, 75, n + 3, 'stripped_mangrove_log')
        b.fill(x, 75, n + 4, x, 76, s - 1, 'dark_oak_log[axis=z]')
        b.fill(x, 78, n + 1, x, 82, s - 1, 'mangrove_planks')
        for j in (1, 2, 4, 5, 6):
            b.fill(x, 79, n + j, x, 81, n + j, 'spruce_fence' if j != 5 else 'gray_stained_glass_pane')
        b.fill(x + sign, 76, n, x + sign, 76, s, 'deepslate_tiles')
        b.fill(x + sign, 77, n, x + sign, 77, s, 'deepslate_tile_slab')
        if sign == -1:
            b.fill(x - 2, 76, n, x - 2, 76, s, 'deepslate_tile_slab[type=top]')
        for z in (n, n + 3, s):
            b.set(x + sign, 75, z, 'dark_oak_stairs[half=top,facing=' + f + ']')
        for h in (76, 82):
            b.fill(x - 2 * sign, h, n, x - 2 * sign, h, s, 'spruce_log[axis=z]')
            b.set(x - 2 * sign, h - 1, s - 2, 'lantern[hanging=true]')
    for x in (1875, 1889, 1906):
        b.fill(x, 76, n + 4, x, 76, s - 1, 'stripped_spruce_log[axis=z]')
        b.set(x, 75, n + 4, 'lantern[hanging=true]')
    # 院口折入北明间，南明间接小屋。东梯与西梯均从山面侧起步，不穿正楼山墙。
    b.fill(1888, 70, n, 1891, 74, n, 'air')
    b.fill(1888, 69, n - 1, 1891, 69, n - 1, 'stone_brick_stairs[facing=south]')
    for i, sign in ((1877, 1), (1905, -1)):
        for j in range(8):
            x, y = i + j * sign, 70 + j
            if j:
                b.fill(x, y - 1, n + 1, x, y - 1, n + 3, 'dark_oak_planks')
            if j in (2, 5, 7):
                b.fill(x, 70, n + 1, x, y - 2, n + 3, 'stripped_spruce_log')
            b.fill(x, y, n + 1, x, y, n + 3,
                   'spruce_stairs[facing=' + ('east' if sign > 0 else 'west') + ']')
            if j >= 4:
                b.fill(x, y + 1, n + 1, x, y + 4, n + 3, 'air')
                b.set(x, 78, n + 4, 'dark_oak_fence')
    for j in range(-1, 9):
        d = min(j, 7 - j)
        h = 84 + d // 2
        b.fill(l - 1, h, n + j, r + 1, h, n + j, 'deepslate_tiles' if d % 2 else 'deepslate_tile_slab')
        if d >= 0:
            b.fill(l, h - 1, n + j, r, h - 1, n + j, 'spruce_planks')
        if d == 3:
            b.fill(l - 1, h + 1, n + j, r + 1, h + 1, n + j, 'polished_deepslate_slab')
    # 折南上通西看楼的旧门，下作一小间。只开既有山门位置。
    b.fill(1887, 69, 1296, 1894, 69, 1301, 'stone_bricks')
    b.fill(1887, 77, 1296, 1895, 77, 1304, 'spruce_planks')
    for x in (1887, 1895):
        b.fill(x, 70, 1296, x, 76, 1301, 'white_terracotta')
        b.fill(x, 78, 1296, x, 82, 1304, 'mangrove_planks')
        b.fill(x, 79, 1297, x, 81, 1302, 'spruce_fence')
        for z in (1296, 1300, 1304):
            b.fill(x, 78, z, x, 83, z, 'stripped_mangrove_log')
        b.fill(x, 83, 1296, x, 83, 1304, 'dark_oak_log[axis=z]')
    b.fill(1887, 70, 1301, 1895, 76, 1301, 'white_terracotta')
    b.fill(1889, 71, 1301, 1893, 73, 1301, 'spruce_fence')
    b.fill(1889, 70, s, 1891, 74, s, 'air')
    b.fill(1890, 78, s, 1893, 81, s, 'air')
    b.fill(1890, 82, s, 1893, 82, s, 'dark_oak_log[axis=x]')
    b.fill(1890, 78, 1304, 1893, 81, 1305, 'air')
    b.fill(1890, 82, 1305, 1893, 82, 1305, 'dark_oak_log[axis=x]')
    for j in range(-5, 6):
        x = 1891 + j
        h = 86 - abs(j) // 2
        b.fill(x, h, 1296, x, h, 1305, 'deepslate_tile_slab' if j % 2 else 'deepslate_tiles')
        if abs(j) < 5:
            b.fill(x, 83, 1296, x, h - 1, 1304, 'spruce_planks')
    b.fill(1891, 87, 1296, 1891, 87, 1305, 'polished_deepslate_slab')
    b.set(1891, 82, 1300, 'lantern[hanging=true]')
    _shunshan_rooms(b)


def _shunshan_rooms(b):
    """道光十八年准样中贴穿堂及东小院的两组二间房。按支摘窗示一启一闭。"""
    for west in (True, False):
        l, n, depth = (1895, 1295, 6) if west else (1956, 1293, 8)
        r, s = l + 14, n + depth
        m = l + 7
        b.fill(l, 69, n, r, 69, s, 'stone_bricks')
        b.fill(l + 1, 69, n + 1, r - 1, 69, s - 1, 'spruce_planks')
        if not west:
            b.fill(l, 70, n, r, 75, n, 'white_terracotta')
            for i in (l, m, r):
                b.fill(i, 70, n, i, 75, n, 'stripped_mangrove_log')
            b.fill(1966, 70, n, 1968, 73, n, 'air')
            b.fill(1966, 69, n - 1, 1968, 69, n - 1, 'stone_brick_stairs[facing=south]')
            b.fill(1958, 71, n, 1961, 73, n, 'spruce_fence')
        else:
            b.fill(1897, 70, n, 1899, 73, n, 'air')
            b.fill(1904, 70, n, 1907, 74, n, 'spruce_planks')
        for x in (l, m, r):
            b.fill(x, 70, n + 1, x, 74, s, 'spruce_planks' if x == m else 'white_terracotta')
            b.fill(x, 75, n + 1, x, 75, s, 'dark_oak_log[axis=z]')
            b.fill(x, 70, s, x, 74, s, 'stripped_mangrove_log')
        b.fill(m, 70, n + 2, m, 73, n + 3, 'air')
        b.fill(m - 1, 70, n + 1, m - 1, 73, n + 1, 'spruce_trapdoor[open=true,facing=north]')
        if not west:
            b.fill(l, 70, n + 2, l, 73, n + 4, 'air')
            b.fill(l - 1, 69, n + 2, l - 1, 69, n + 4, 'stone_brick_stairs[facing=east]')
        # 南面两间，下扇落槛，上扇一侧支起。内柱靠前，保留柱后横向过道。
        b.fill(l, 75, s, r, 75, s, 'dark_oak_log[axis=x]')
        b.fill(l, 75, n + 1, r, 75, n + 1, 'dark_oak_log[axis=x]')
        for i in (l + 3, m + 4):
            b.set(i, 70, s - 2, 'polished_andesite')
            b.fill(i, 71, s - 2, i, 75, s - 2, 'stripped_mangrove_log')
        b.fill(l, 75, s - 2, r, 75, s - 2, 'stripped_dark_oak_log[axis=x]')
        # 槛线退至前檐柱内一格，支出上扇不占看廊额枋。
        for x in (l, m, r):
            b.fill(x, 70, s - 1, x, 74, s - 1, 'stripped_mangrove_log')
        for u in (l, m):
            b.fill(u + 1, 70, s - 1, u + 6, 70, s - 1, 'dark_oak_planks')
            b.fill(u + 1, 71, s - 1, u + 6, 71, s - 1, 'spruce_fence')
            b.fill(u + 1, 72, s - 1, u + 6, 72, s - 1, 'stripped_spruce_log[axis=x]')
            b.fill(u + 1, 74, s - 1, u + 6, 74, s - 1, 'dark_oak_log[axis=x]')
            for j in (1, 2, 3, 4, 5, 6):
                x = u + j
                if (u == l) == west and j in (2, 3, 4, 5):
                    b.set(x, 74, s, 'spruce_trapdoor[facing=south,half=top]')
                else:
                    b.set(x, 73, s - 1, 'spruce_fence' if j in (1, 3, 6) else 'white_stained_glass_pane')
            b.set(u + 3, 74, n + 1, 'lantern[hanging=true]')
        # 两坡小屋，西端收在上层转道及看楼北檐之下。
        for z in range(n if west else n - 1, s + 2):
            d = min(z - n, s - z)
            h = 76 + d // 2
            if d > 0:
                b.fill(l, 76, z, r, h, z, 'spruce_planks')
            b.fill(l if west else l - 1, h, z, r, h, z, 'deepslate_tile_slab' if d % 2 == 0 else 'deepslate_tiles')
            if d == depth // 2:
                b.fill(l, h + 1, z, r, h + 1, z, 'polished_deepslate_slab' if d % 2 else 'polished_deepslate')
    # 进东院后向南看，紧贴两间房背后另有一道横界和短口。
    b.fill(1957, 69, 1291, 1970, 72, 1291, 'white_terracotta')
    b.fill(1957, 73, 1291, 1970, 73, 1291, 'deepslate_tiles')
    b.fill(1957, 74, 1291, 1970, 74, 1291, 'deepslate_tile_slab')
    b.fill(1966, 69, 1291, 1968, 72, 1291, 'air')
    b.fill(1966, 73, 1291, 1968, 73, 1291, 'dark_oak_log[axis=x]')
    for i in (1957, 1965, 1969):
        b.fill(i, 69, 1291, i, 72, 1291, 'stripped_dark_oak_log')
    b.fill(1970, 69, 1281, 1970, 72, 1292, 'white_terracotta')
    b.fill(1970, 73, 1281, 1970, 73, 1292, 'deepslate_tiles')
    b.fill(1970, 74, 1281, 1970, 74, 1292, 'deepslate_tile_slab')
    b.fill(1966, 68, 1283, 1968, 68, 1291, 'andesite')
    # 东山外另有较小一格，北面见口，未定用途。
    b.fill(1970, 69, 1295, 1976, 69, 1301, 'stone_bricks')
    for z in (1295, 1301):
        b.fill(1971, 70, z, 1976, 74, z, 'white_terracotta')
        b.fill(1972, 71, z, 1974, 73, z, 'spruce_fence')
    b.fill(1976, 70, 1295, 1976, 74, 1301, 'white_terracotta')
    b.fill(1972, 70, 1295, 1974, 73, 1295, 'air')
    b.fill(1972, 69, 1294, 1974, 69, 1294, 'stone_brick_stairs[facing=south]')
    for j in range(-4, 5):
        y = 77 - abs(j) // 2
        b.fill(1971, y, 1298 + j, 1977, y, 1298 + j, 'deepslate_tile_slab' if j % 2 else 'deepslate_tiles')
        if abs(j) < 4:
            b.fill(1971, 75, 1298 + j, 1976, y - 1, 1298 + j, 'spruce_planks')
    b.fill(1971, 78, 1298, 1977, 78, 1298, 'polished_deepslate_slab')


def _north_house_fit(b):
    """021-2北后楼西梢画梯，东梢有横隔。内口位置和上层收步按净空折算。"""
    for a in (1914, 1945):
        b.fill(a, 70, 1256, a + 5, 76, 1262, 'air')
        b.fill(a, 77, 1256, a + 5, 77, 1262, 'spruce_planks')
    for x, door in ((1919, 1259), (1944, 1260)):
        b.fill(x, 70, 1256, x, 75, 1262, 'spruce_planks')
        b.fill(x, 76, 1256, x, 76, 1262, 'dark_oak_log[axis=z]')
        b.fill(x, 70, door, x, 73, door + 1, 'air')
        for z in (door - 1, door + 2):
            b.fill(x, 70, z, x, 74, z, 'stripped_dark_oak_log')
        b.fill(x, 71, 1256, x, 73, door - 2, 'spruce_fence')
        b.fill(x, 74, door, x, 74, door + 1, 'spruce_log[axis=z]')
    b.fill(1945, 70, 1258, 1950, 75, 1258, 'spruce_planks')
    b.fill(1945, 70, 1258, 1946, 73, 1258, 'air')
    b.fill(1948, 71, 1258, 1949, 73, 1258, 'spruce_fence')
    b.fill(1945, 76, 1258, 1950, 76, 1258, 'dark_oak_log[axis=x]')
    b.fill(1949, 70, 1260, 1949, 70, 1262, 'spruce_stairs[facing=east]')
    b.fill(1947, 76, 1259, 1947, 76, 1262, 'spruce_log[axis=z]')
    b.set(1947, 75, 1261, 'lantern[hanging=true]')
    # 梯段纵向五级，接横向三级。留两格落脚，转向处用平板。
    b.set(1915, 79, 1260, 'air')
    b.fill(1914, 76, 1260, 1917, 78, 1262, 'air')
    for j in range(5):
        z = 1257 + j
        if j:
            b.fill(1914, 70, z, 1915, 69 + j, z, 'spruce_planks')
        b.fill(1914, 70 + j, z, 1915, 70 + j, z, 'spruce_stairs[facing=south]')
    b.fill(1914, 70, 1262, 1915, 74, 1262, 'spruce_planks')
    b.fill(1916, 70, 1261, 1918, 74, 1262, 'spruce_planks')
    for j in range(3):
        x = 1916 + j
        if j:
            b.fill(x, 75, 1261, x, 74 + j, 1262, 'spruce_planks')
        b.fill(x, 75 + j, 1261, x, 75 + j, 1262, 'spruce_stairs[facing=east]')
    b.fill(1914, 78, 1259, 1917, 78, 1259, 'dark_oak_fence')
    b.fill(1918, 78, 1260, 1918, 78, 1260, 'dark_oak_fence')
    b.fill(1917, 76, 1256, 1917, 76, 1259, 'spruce_log[axis=z]')
    b.set(1917, 75, 1257, 'lantern[hanging=true]')
    # 东穿堂两端各有一对小圆记，依柱位示意。附房两侧门扇均收向西。
    for x in (1958, 1972):
        b.set(x, 70, 1261, 'polished_andesite')
        b.fill(x, 71, 1261, x, 74, 1261, 'stripped_spruce_log')
        b.fill(x, 74, 1260, x, 74, 1262, 'spruce_log[axis=z]')
    b.fill(1965, 70, 1274, 1965, 72, 1274, 'air')
    b.fill(1963, 70, 1274, 1963, 72, 1274, 'spruce_trapdoor[open=true,facing=east]')

    # 两翼前后檐各外移一格。踏口仍归明间，不让次间前台沿把夹道抬断。
    for x in (1898, 1965):
        for f, d in (('south', -1), ('north', 1)):
            b.fill(x - 3, 69, 1260 + d * 7, x + 3, 69, 1260 + d * 7, 'air')
            b.fill(x - 2, 69, 1260 + d * 6, x + 2, 69, 1260 + d * 6,
                   'stone_brick_stairs[facing=' + f + ']')
            b.fill(x - 1, 69, 1260 + d * 5, x + 1, 69, 1260 + d * 5, 'smooth_stone')
        b.fill(x - 9, 69, 1256, x + 9, 69, 1256, 'spruce_planks')
        b.fill(x - 1, 69, 1256, x + 1, 69, 1256, 'smooth_stone')
        for side in (-1, 1):
            i = x + side * 3
            b.fill(i, 74, 1255, i, 74, 1258, 'spruce_log[axis=z]')
            b.fill(i, 70, 1264, i, 73, 1264, 'stripped_spruce_log')


def _costume_lights(b, l, r, z, y, high, door=0, screen=False):
    # 后楼外檐。下槛、支窗与落地槅扇分开处理，窗棂和着色为缩尺表达。
    mid = (l + r) // 2
    b.fill(l + 1, high, z, r - 1, high, z, 'stripped_mangrove_log[axis=x]')
    if screen:
        b.fill(l + 1, y, z, r - 1, high - 1, z, 'mangrove_planks')
        b.fill(l + 2, y + 1, z, r - 2, high - 2, z, 'red_terracotta')
        for x in (l+1, mid, r-1):
            b.fill(x, y, z, x, high-1, z, 'dark_oak_planks')
        return
    for x in range(l + 1, r):
        if door and abs(x - mid) < door:
            continue
        edge = door and abs(x-mid) == door
        b.set(x, y, z, 'mangrove_planks' if door else 'stone_bricks')
        b.fill(x, y + 1, z, x, high - 1, z,
               'stripped_dark_oak_log' if edge or (not door and min(x-l,r-x)%3 == 0) else 'light_gray_stained_glass')
        if high - y >= 5:
            b.set(x, high - 1, z, 'mangrove_planks' if not edge else 'stripped_dark_oak_log')


def _costume_east_lane(b):
    """样021-1-2、021-2重合的东山短房。两排不等长，中间留巷，东隔墙无门。"""
    # 檐内层高、屋面与灯位推定。西侧短房内缩，保留原东山廊 X1956 上台。
    for west, east, n, m, s, face in ((1957,1962,1355,1361,1365,1962),
                                       (1970,1977,1354,1361,1367,1970)):
        b.fill(west,69,n,east,69,s,'stone_bricks')
        for z in (n,m,s):
            b.fill(west,70,z,east,73,z,'white_terracotta')
            b.fill(west,74,z,east,74,z,'spruce_log[axis=x]')
        for x in (west,east):
            b.fill(x,70,n,x,73,s,'white_terracotta')
            b.fill(x,70,n,x,70,s,'stone_bricks')
            b.fill(x,74,n,x,74,s,'stripped_dark_oak_log[axis=z]')
            for z in (n,m,s):
                b.set(x,70,z,'polished_andesite')
                b.fill(x,71,z,x,74,z,'stripped_spruce_log')
        # 西列北格由原廊入，南格东向。东列北格门偏南，南格门居中偏北。
        for z in ((1362,) if face==east else (1358,1363)):
            b.fill(face,70,z,face,72,z+1,'air')
            b.fill(face,73,z,face,73,z+1,'dark_oak_log[axis=z]')
            inside = face + (1 if face==west else -1)
            b.fill(inside,70,z,inside,72,z,'spruce_trapdoor[open=true,facing=south]')
            if face == west:
                step = face-1
                b.fill(step,69,z,step,69,z+1,'stone_brick_stairs[facing=east]')
            else:
                b.fill(face+1,69,z,face+1,69,z+1,'stone_brick_stairs[facing=west]')
        if face==east:
            b.fill(1958,70,n,1959,72,n,'air')
            b.fill(1958,73,n,1959,73,n,'dark_oak_log[axis=x]')
        else:
            for z in (1355,1365):
                b.fill(west,71,z,west,72,z+1,'spruce_fence')
                b.fill(west,73,z,west,73,z+1,'spruce_log[axis=z]')
        # 每格木构从属小屋，未按签字臆定炉灶、箱案。面巷出檐，背墙收瓦。
        mid = (east+west)//2
        for x in range(west-1,east+(2 if face==east else 1)):
            rise = 4-abs(x-mid)
            top = 75+rise//2
            if x<west or x>east:
                b.fill(x,74,n+1,x,74,s-1,'dark_oak_slab[type=top]')
            for z in (n,s):
                b.fill(x,75,z,x,top,z,'stone_bricks')
            if west<=x<=east and top>75:
                b.fill(x,75,n+1,x,75,s-1,'spruce_planks')
            if x!=mid:
                b.fill(x,top,n,x,top,s,'deepslate_tile_slab' if rise%2==0 else 'deepslate_tiles')
            else:
                b.fill(mid,76,n,mid,76,s,'spruce_log[axis=z]')
                b.fill(mid,top,n,mid,top,s,'deepslate_tile_slab')
        b.fill(mid,75,n,mid,75,s,'spruce_log[axis=z]')
        for z in ((n+m)//2,(m+s)//2):
            b.fill(west+1,74,z,east-1,74,z,'spruce_log[axis=x]')
            b.set(mid,73,z,'lantern[hanging=true]')
    # 巷北接侧廊，南接石路。两处踏脚之间为通路，保持两楼间天沟下的蹬踏。
    b.fill(1964,68,1355,1968,68,1371,'andesite')
    b.fill(1963,68,1355,1963,68,1366,'stone_bricks')
    b.fill(1969,68,1354,1969,68,1368,'stone_bricks')
    b.fill(1964,69,1355,1966,69,1355,'stone_brick_stairs[facing=north]')
    b.fill(1957,68,1369,1965,68,1371,'andesite')
    _costume_lane_ends176(b)


def _costume_lane_ends176(b):
    """样021-1-2、021-2。短房横隔和南山出头，北侧靠廊台。"""
    # 北侧两线接到配楼南梢。侧廊与东列之间不留下一格深的盲沟。
    # 廊下依原三格踏脚留通道，不在两院之间另开门。
    b.fill(1968,69,1353,1977,69,1353,'stone_bricks')
    for a,c in ((1961,1963),(1968,1969)):
        b.fill(a,69,1354,c,70,1354,'stone_bricks')
        b.fill(a,71,1354,c,73,1354,'white_terracotta')
    b.fill(1968,74,1354,1969,74,1354,'spruce_log[axis=x]')
    b.set(1968,75,1354,'deepslate_tile_slab')
    # 两列门面均缩在横隔、山墙以内，西短东长。出头一格和抹灰做法系推拟。
    for x,z in ((1963,1355),(1963,1361),(1963,1365),(1969,1361),(1969,1367)):
        b.fill(x,69,z,x,70,z,'stone_bricks')
        b.fill(x,71,z,x,73,z,'white_terracotta')
        b.set(x,74,z,'spruce_log[axis=x]')
    # 西列北间小口向北，槛与过檐地平。折扇贴内山，不占踏脚。
    b.fill(1958,69,1355,1959,69,1355,'dark_oak_log[axis=x]')
    b.fill(1958,70,1356,1958,72,1356,'spruce_trapdoor[open=true,facing=east]')

    # 样021-16-17-3、021-16-17。两楼上层不相接，沟架上补承锡里的槽底。
    # 木胎为释文推测。两端随原槽口放宽，保留九架、吊灯及水平空槽。
    for x in range(1907,1959):
        if x not in (1910,1914,1921,1928,1932,1936,1943,1950,1955):
            b.set(x,77,1370,'dark_oak_slab[type=top]')
    for x in (1908,1957):
        for z in (1369,1371):
            b.set(x,77,z,'dark_oak_slab[type=top]')


def _yongri_courts133(b):
    """样021-2与样1203，戏场东界外。从南门至北穿堂，不与戏场打通。"""
    def paving(x,z,u,v,stone='andesite'):
        b.fill(x,68,z,u,68,v,stone)

    # 院路分到诸檐之间。两配殿的山墙在轴路以外，旧侧路在横墙前内转。
    paving(2001,1248,2003,1385)
    for x in (1983,2021):
        paving(x-1,1313,x+1,1384)
        paving(min(x,2002)-1,1312,max(x,2002)+1,1314)
        paving(min(x,2002)-1,1348,max(x,2002)+1,1350)
        paving(min(x,2004)-1,1383,max(x,2004)+1,1385)
    for x in (1989,2015):
        paving(x-1,1286,x+1,1306)
        for z in (1286,1306):
            paving(min(x,2002)-1,z-1,max(x,2002)+1,z+1)
    paving(1991,1274,2013,1276)
    paving(1985,1263,2020,1265)
    # 保留原中殿和三座像的位置。南佛屋明三间，带一对短耳及向南一间。
    _hall(b,564.5,619,29,15,5,'temple',tile='green',interior=False)
    _altar(b,2002,1320,70,3)
    hall(b,2002,69,1360,19,15,3,style='temple',base=1,h=9,overhang=2,interior=False)
    _altar(b,2002,1356,70,1)
    for sign in (-1,1):
        x=2002+sign*12
        hall(b,x,69,1360,5,9,1,style='service',roof='gable',base=1,h=6,overhang=1,interior=False)
        b.fill(x-1,70,1356,x+1,74,1356,'spruce_planks')
        b.fill(x-1,72,1356,x+1,73,1356,'spruce_fence')
        b.fill(x-1,70,1357,x+1,70,1357,'dark_oak_slab')
        b.fill(x-1,69,1354,x+1,69,1354,'air')
        b.fill(x-1,70,1364,x+1,72,1364,'air')
        b.fill(x-1,73,1364,x+1,73,1364,'spruce_log[axis=x]')
        b.fill(x-1,69,1366,x+1,69,1366,'stone_brick_stairs[facing=north]')
    hall(b,2002,69,1369,7,5,1,style='temple',roof='juan',base=1,h=7,overhang=1,interior=False)
    b.fill(2001,70,1364,2003,74,1371,'air')
    b.fill(2001,69,1365,2003,69,1369,'polished_andesite')
    b.fill(2001,69,1373,2003,69,1373,'stone_brick_stairs[facing=north]')

    # 图104西耳房后角接墙，线中有小门。图102东端仅存起线，留原东路，门宽推拟。
    for a,c,left,right in ((1979,1987,1982,1985),(2017,2027,2019,2023)):
        for x in range(a,c+1):
            if x<=left or x>=right:
                b.set(x,69,1356,'stone_bricks')
                b.fill(x,70,1356,x,72,1356,
                       'dark_oak_log' if x in (left,right) else 'white_terracotta')
            b.set(x,73,1356,'deepslate_tiles')
        b.fill(left,72,1356,right,72,1356,'dark_oak_log[axis=x]')
        for z in (1355,1357):
            b.fill(left-1,73,z,right+1,73,z,'deepslate_tile_slab')
        b.fill(left-1,74,1356,right+1,74,1356,'deepslate_tile_slab')

    # 图104横墙在五间殿后、三间殿前，墙心一门。保留戏场纵墙，不开侧洞。
    for x in range(1979,2028):
        if abs(x-2002)>1:
            b.fill(x,69,1309,x,70,1309,'stone_bricks')
            b.fill(x,71,1309,x,73,1309,'red_terracotta')
        b.set(x,74,1309,'deepslate_tile_slab')
    for x in (2000,2004):
        b.fill(x,70,1309,x,73,1309,'stripped_dark_oak_log')
        b.set(x,69,1309,'polished_andesite')
        b.set(x,72,1308,'spruce_trapdoor[open=true,facing=north]')
    b.fill(2000,73,1309,2004,73,1309,'dark_oak_log[axis=x]')
    for z in (1308,1309,1310):
        b.fill(1999,74,z,2005,74,z,'deepslate_tiles' if z==1309 else 'deepslate_tile_slab')
    b.fill(1999,75,1309,2005,75,1309,'polished_deepslate_slab')
    # 后院中三间。沿用原后殿一座概括像，后移至新柱列之内，两侧可绕。
    hall(b,2002,69,1296,19,13,3,style='temple',base=1,h=9,overhang=1,interior=False)
    _altar(b,2002,1294,70,1)
    for x in (1986,2018):
        s=1 if x==1986 else -1
        hall(b,x,69,1275,17,11,3,style='temple',facing='e' if s==1 else 'w',
             base=1,h=7,overhang=1,roof='gable',interior=False)
        # 明间向庭，背后不另留门。两端板隔前留内通道，未给配殿添像。
        a=x-5*s
        b.fill(a,70,1268,a,70,1282,'stone_bricks')
        b.fill(a,71,1268,a,74,1282,'white_terracotta')
        b.fill(a-2*s,69,1273,a-2*s,69,1277,'air')
        for j in (-3,3):
            b.fill(a,70,1275+j,a,75,1275+j,'stripped_mangrove_log')
            b.fill(x-4*s,70,1275+j,x,74,1275+j,'spruce_planks')
            b.fill(x-3*s,72,1275+j,x-s,73,1275+j,'spruce_fence')
            b.set(x+s,74,1275+2*j,'lantern[hanging=true]')
            b.set(x+s,75,1275+2*j,'dark_oak_log')
        b.fill(x+7*s,69,1274,x+7*s,69,1276,'stone_brick_stairs[facing='+('west' if s==1 else 'east')+']')

    # 北沿两侧各三格，中央三间穿堂正对小门。后墙接山墙，朝河只开明间。
    b.fill(1979,69,1252,2027,75,1252,'air')
    # 旧直墙两面出檐各一格。只撤已让给房排的悬瓦，保留两端转角，随后再起屋檐。
    for z in (1251,1253):
        b.fill(1980,73,z,2026,73,z,'air')
    for x in (1986,2019):
        hall(b,x,69,1257,15,7,3,style='service',base=1,h=6,overhang=1,roof='gable',interior=False)
        b.fill(x-7,70,1254,x+7,70,1254,'stone_bricks')
        b.fill(x-7,71,1254,x+7,74,1254,'white_terracotta')
        for j in (-7,-2,2,7):
            b.fill(x+j,70,1254,x+j,74,1254,'stripped_spruce_log')
        for j in (-5,0,5):
            b.fill(x+j-1,72,1254,x+j+1,73,1254,'dark_oak_fence')
        b.fill(x-2,69,1252,x+2,69,1252,'air')
        b.fill(x-1,70,1260,x+1,72,1260,'air')
        b.fill(x-1,69,1262,x+1,69,1262,'stone_brick_stairs[facing=north]')
        b.fill(x-5,70,1255,x+5,70,1255,'spruce_slab')
    hall(b,2002,69,1257,17,9,3,style='temple',base=1,h=8,overhang=1,roof='gable',interior=False)
    for a,c in ((1979,1979),(1993,1994),(2010,2012),(2026,2027)):
        b.fill(a,69,1254,c,70,1254,'stone_bricks')
        b.fill(a,71,1254,c,74,1254,'white_terracotta')
        b.fill(a,75,1254,c,75,1254,'deepslate_tiles')
    for x in (1979,2027):
        b.fill(x,69,1252,x,73,1253,'white_terracotta')
        b.fill(x,74,1252,x,74,1253,'deepslate_tile_slab')
    for z in (1253,1261):
        b.fill(2001,70,z,2003,73,z,'air')
        b.fill(2000,74,z,2004,74,z,'dark_oak_log[axis=x]')
    for z,d in ((1251,'south'),(1263,'north')):
        b.fill(2001,69,z,2003,69,z,'stone_brick_stairs[facing='+d+']')
    for x in (1999,2005):
        b.fill(x,75,1254,x,75,1260,'dark_oak_log[axis=z]')
        b.set(x,74,1257,'lantern[hanging=true]')
    # 图102、104西配殿北山至北排有窄折和两道短线。按短过檐，地面不封。
    for i,j in ((1979,1265),(1980,1265),(1981,1265),(1981,1266)):
        b.fill(i,69,j,i,70,j,'stone_bricks')
        b.fill(i,71,j,i,73,j,'white_terracotta')
        b.set(i,74,j,'deepslate_tile_slab')
    for i in (1989,1991):
        for j in (1262,1265):
            b.set(i,69,j,'polished_andesite')
            b.fill(i,70,j,i,73,j,'stripped_spruce_log')
        b.fill(i,73,1261,i,73,1266,'dark_oak_log[axis=z]')
    for i in range(1988,1993):
        b.fill(i,74,1261,i,74,1266,'deepslate_tiles' if abs(i-1990)<2 else 'deepslate_tile_slab')
    b.fill(1990,75,1261,1990,75,1266,'deepslate_tile_slab')
    # 西房散水贴戏场分墙，保留原墙脚。
    b.fill(1978,69,1253,1978,69,1261,'stone_bricks')
    _yongri_north175(b)
    _yongri_banks133(b)


def _yongri_north175(b):
    """样021-1-2、021-2，永日堂穿堂西翼。房山和东院界均照旧。"""
    # 南面仅西梢见短框。改成近西山的小口，门宽与踏跺从柱间折格。
    b.fill(1984,69,1262,1988,69,1262,'air')
    b.fill(1980,69,1262,1981,69,1262,'stone_brick_stairs[facing=north,half=bottom]')
    b.fill(1980,69,1260,1981,69,1260,'dark_oak_log[axis=x]')
    b.fill(1980,70,1260,1981,72,1260,'air')
    b.fill(1980,73,1260,1981,73,1260,'dark_oak_log[axis=x]')
    b.fill(1982,70,1260,1982,73,1260,'stripped_spruce_log')
    b.fill(1983,70,1260,1992,70,1260,'stone_bricks')
    b.fill(1983,71,1260,1992,73,1260,'white_terracotta')
    for x in (1984,1988):
        b.fill(x,70,1260,x,73,1260,'stripped_spruce_log')
    # 三间连续的细格都在北面。窗下连槛分段，过檐仍可从东西横穿。
    for a,c in ((1980,1983),(1985,1987),(1989,1992)):
        b.fill(a,71,1254,c,71,1254,'dark_oak_log[axis=x]')
        b.fill(a,72,1254,c,73,1254,'dark_oak_fence')
    # 折墙东边短过檐，原有两端柱列内各接一级。台面高差为模型值。
    for z,face in ((1262,'north'),(1265,'south')):
        b.set(1990,69,z,'stone_brick_stairs[facing='+face+',half=bottom]')
    # 样021-2北侧墨笔。西山转角、檐前及与穿堂交接处各收一小段散石。
    for x,z,h in ((1979,1251,69),(1980,1252,70),(1981,1252,69),
                  (1984,1252,69),(1985,1252,70),(1986,1252,70),(1987,1252,69),
                  (1986,1251,69),(1991,1252,69),(1992,1252,70),(1993,1251,69)):
        b.fill(x,69,z,x,h,z,'tuff' if x%3 else 'andesite')


def _yongri_banks133(b):
    # 书00005462、00004140及样1203。两道跨河口各绕墙角，不凿东界。
    # 宽、升降、木梁与桩列从简推拟，水面之上留四格。只在陆上起踏。
    b.fill(2001,68,1247,2032,68,1249,'andesite')
    b.fill(2030,68,1249,2032,68,1256,'andesite')
    b.fill(2030,68,1385,2034,68,1387,'andesite')
    b.fill(2030,68,1388,2032,68,1392,'andesite')
    b.fill(2004,68,1393,2007,68,1393,'andesite')
    b.fill(2008,68,1392,2032,68,1393,'andesite')

    def deck(a,c,z0,z1,posts):
        # 平缓尽头保持顺踏。斜段只移动中线，外侧扶手随折角补成连续面。
        def centre(x):
            return z0+round((z1-z0)*max(0,min(c-a-8,x-a-4))/(c-a-8))
        for x in range(a,c+1):
            z=centre(x)
            rise=min(x-a,c-x,3)
            y=69+min(2,rise)
            face='east' if x-a<3 else 'west'
            if rise<3:
                b.fill(x,68,z-2,x,y-1,z+2,'stone_bricks')
                b.fill(x,y,z-2,x,y,z+2,'stone_brick_stairs[facing='+face+']')
            else:
                b.fill(x,y,z-2,x,y,z+2,'spruce_planks')
                for j in (-2,0,2):
                    b.set(x,y-1,z+j,'dark_oak_log[axis=x]')
            if x in posts:
                for j in (-2,2):
                    b.fill(x,63,z+j,x,69,z+j,'stripped_spruce_log')
                b.fill(x,70,z-2,x,70,z+2,'dark_oak_log[axis=z]')

            for j in (-1,1):
                rim=z+2*j
                if rise<3:
                    b.set(x,y,rim,'polished_andesite')
                    b.set(x,y+1,rim,'stone_brick_wall')
                else:
                    b.set(x,y,rim,'dark_oak_planks')
                    b.set(x,y+1,rim,'spruce_fence')
                    if x in posts:
                        b.set(x,y+1,rim,'stripped_spruce_log')
                        b.set(x,y+2,rim,'spruce_slab')
                    if (centre(x-1)-z)*j>0 or (centre(x+1)-z)*j>0:
                        b.set(x,y,rim+j,'dark_oak_planks')
                        b.set(x,y+1,rim+j,'spruce_fence')

    deck(2033,2081,1255,1253,(2044,2054,2064,2072))
    deck(2035,2070,1386,1398,(2045,2054,2062))

    # 两桥间依图沿山脚通行，只在河道内折的窄颈处嵌石。
    b.fill(2072,68,1295,2072,68,1297,'andesite')
    b.set(2070,68,1338,'andesite')


def _yongri_entry(b):
    """图102、104。南墙中段一座小门。东西实肩，前后券口与双扇，门外通南岸。"""
    x,z = P(565,635)
    b.fill(x-4,69,z-2,x+4,73,z+2,'stone_bricks')
    b.fill(x-4,69,z-2,x+4,69,z+2,'smooth_stone')
    for sign in (-1,1):
        b.fill(x-1,69,z+3*sign,x+1,69,z+3*sign,
               'stone_brick_stairs[facing='+('north' if sign==1 else 'south')+']')
        b.fill(x-1,70,z+2*sign,x+1,73,z+2*sign,'air')
        for j in (-1,1):
            b.fill(x+2*j,70,z+2*sign,x+2*j,73,z+2*sign,'polished_andesite')
            b.set(x+j,73,z+2*sign,'stone_brick_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
            b.fill(x+j*3,70,z+2*sign,x+j*3,73,z+2*sign,'white_terracotta')
    b.fill(x-2,70,z-1,x+2,73,z+1,'air')
    for j in (-1,1):
        b.fill(x+2*j,70,z,x+2*j,72,z+1,
               'dark_oak_trapdoor[open=true,facing='+('east' if j<0 else 'west')+']')
    b.fill(x-4,74,z-2,x+4,74,z+2,'polished_andesite')
    # 门洞曲线仅为形制提示，覆瓦和照明推拟，不补匾。
    for j in range(-3,4):
        y=76-abs(j)//2
        if abs(j)<=1:
            b.fill(x-4,75,z+j,x+4,75,z+j,'stone_bricks')
        b.fill(x-5,y,z+j,x+5,y,z+j,'deepslate_tiles' if abs(j)%2==0 else 'deepslate_tile_slab')
    b.fill(x-5,77,z,x+5,77,z,'deepslate_tile_slab')
    b.set(x,73,z,'lantern[hanging=true]')


def _actors_rear_house(b):
    # 图104、105、107至109。南楼也是扮戏用，外山不接戏台，楼上两头自通。
    from timber import _Frame, _roof
    # 样021-2、021-9与图168剖面对读。以五间楼南檐 Z1367 为准，向南六格立北柱。
    cols = (1900,1907,1914,1921,1928,1936,1943,1950,1957,1964)
    b.fill(1900, 69, 1373, 1964, 69, 1385, 'stone_bricks')
    b.fill(1929, 69, 1373, 1935, 69, 1385, 'polished_andesite')
    # 五格明间门经台阶落到桥前石路。旧中路向北接至新门槛。
    b.fill(1929,68,1386,1935,68,1389,'andesite')
    for x in (1929,1935):
        b.fill(x,68,1390,x,68,1394,'andesite')
    b.fill(1929, 69, 1386, 1935, 69, 1386, 'stone_brick_stairs[facing=north]')
    b.fill(1900, 76, 1373, 1964, 76, 1385, 'spruce_planks')
    for x in (1900,1964):
        b.fill(x, 70, 1374, x, 81, 1384, 'white_terracotta')
        b.fill(x, 70, 1374, x, 70, 1384, 'stone_bricks')
    for x in cols:
        for h in (75,81):
            b.fill(x,h,1373,x,h,1385,'dark_oak_log[axis=z]')
        for z in (1373,1385):
            b.fill(x,70,z,x,81,z,'stripped_mangrove_log')
            b.set(x,70,z,'polished_andesite')
            for h in (75,81):
                b.set(x,h,z+(1 if z==1385 else -1),'dark_oak_stairs[facing=%s,half=top]' %
                      ('north' if z==1385 else 'south'))
    for l,r in zip(cols,cols[1:]):
        for z in (1373,1385):
            _costume_lights(b,l,r,z,70,75,door=3 if l==1928 else 0)
            _costume_lights(b,l,r,z,77,81,screen=(l==1928 and z==1373))
    # 图107南面槅扇与支窗。次间落地，梢间各以木板示支起的下缘。
    for l,r in zip(cols,cols[1:]):
        if l not in (1921,1928,1936):
            b.fill(l+1,73,1386,r-1,73,1386,'spruce_trapdoor[facing=north,half=top]')
        b.fill(l+1,76,1385,r-1,76,1385,'cyan_terracotta')
    # 明间留足五格门道，南侧不另设外廊。
    for x,facing in ((1929,'west'),(1935,'east')):
        b.fill(x,70,1384,x,73,1384,'dark_oak_trapdoor[facing='+facing+',open=true]')
        b.fill(x,70,1385,x,74,1385,'stripped_dark_oak_log')
    _roof(_Frame(b,1932,1379,'s'),82,65,13,2,'xie','gray','garden',tuple(x-1932 for x in cols))
    # 图168复原剖面南低北高。尽间直梯沿山，端头各留两格。上层内侧栏，梁下行走避开梯井。
    # 图107至109，尽间两梯靠山，梯口近三格宽，北上七格。
    for lo in (1901,1961):
        for i in range(7):
            z = 1382 - i
            if i:
                b.fill(lo,70,z,lo+2,69+i,z,'spruce_planks')
            b.fill(lo,70+i,z,lo+2,70+i,z,'dark_oak_stairs[facing=north]')
            # 下层踏面仍取两格，山侧加一道随梯升起的木边。楼板在木边上方一同开口。
            rim=1901 if lo==1901 else 1963
            b.set(rim,70+i,z,'dark_oak_log[axis=z]')
        b.fill(lo,76,1377,lo+2,76,1382,'air')

        rail=1904 if lo==1901 else 1960
        b.fill(rail,77,1376,rail,77,1382,'dark_oak_fence')
        b.fill(lo,77,1383,lo+2,77,1383,'dark_oak_fence')
    for x in (1907,1921,1928,1936,1943,1957):
        for h in (74,80):
            b.set(x,h,1379,'lantern[hanging=true]')
    # 供备场之用的长案、衣箱只在侧间点出，明间与两道横路留空。
    for l in (1908,1944):
        for h,z in ((70,1384),(77,1374)):
            b.fill(l+1,h,z,l+4,h,z,'dark_oak_slab[type=top]')
            for k in (l,l+5):
                b.set(k,h,z,'barrel')
            b.fill(l+2,h+1,z,l+3,h+1,z,'cyan_carpet' if h==70 else 'red_carpet')


def _actors_passage(b):
    # 图104、107。相向两柱间六格，扣两檐台沿，中间三格为石道及东西蹬踏。
    # 底层铺石保留到九间楼台座下，不从下方挖除已铺的路基。
    b.fill(1909,68,1369,1956,68,1377,'andesite')
    b.fill(1928,68,1369,1937,68,1377,'polished_andesite')
    b.fill(1900,69,1372,1964,69,1372,'stone_bricks')
    b.fill(1918,69,1369,1947,69,1371,'stone_bricks')
    b.fill(1918,70,1369,1947,70,1371,'polished_andesite')
    b.fill(1929,70,1372,1935,70,1372,'polished_andesite')
    # 图104、105、107。内蹬跺自明间北界退入约三格。高差一格以两半级承接。
    b.fill(1929,70,1374,1935,70,1374,'polished_andesite')
    b.fill(1929,70,1375,1935,70,1375,'smooth_stone_slab')
    b.fill(1930,70,1373,1934,70,1373,'polished_andesite')
    for x in (1929,1935):
        b.set(x,71,1374,'smooth_stone_slab')
        b.set(x,70,1375,'smooth_stone')
    # 南檐中央三间槅扇，外六间支窗，保留明间五格的取景和步行通口。
    for l in (1921,1936):
        b.fill(l+1,70,1385,l+6,71,1385,'mangrove_planks')
        b.fill(l+1,72,1385,l+6,72,1385,'dark_oak_log[axis=x]')
        for x in (l+1,l+3,l+4,l+6):
            b.fill(x,70,1385,x,74,1385,'stripped_dark_oak_log')
        for x in (l+2,l+5):
            b.fill(x,73,1385,x,74,1385,'light_gray_stained_glass')
    for x,side in ((1929,'west'),(1935,'east')):
        b.fill(x,70,1383,x,73,1383,'dark_oak_trapdoor[facing='+side+',open=true]')
    for dx,side in ((1918,-1),(1947,1)):
        for i in (1,2):
            x = dx + side*i
            if i==1:
                b.fill(x,69,1369,x,69,1371,'stone_bricks')
            b.fill(x,71-i,1369,x,71-i,1371,'stone_brick_stairs[facing=%s]' %
                   ('east' if side<0 else 'west'))
        x = dx + side*3
        b.fill(x,68,1369,x,68,1371,'polished_andesite')
    # 五间楼正南开中门。图107两山近北的斜口接两侧小廊，保持既有北道。
    cols = (1910,1918,1927,1938,1947,1955)
    for x in (1910,1955):
        b.fill(x,71,1352,x,74,1353,'air')
        b.fill(x,75,1352,x,75,1353,'dark_oak_log[axis=z]')
        b.fill(x,71,1354,x,75,1354,'stripped_mangrove_log')
        b.fill(x,71,1366,x,86,1366,'white_terracotta')
        # 现有小廊比台面低一格，门外半级接平，南北都留足两格宽。
        step = x + (-2 if x==1910 else 2)
        b.fill(step,70,1352,step,70,1353,
               'stone_brick_stairs[facing=%s]' % ('east' if x==1910 else 'west'))
    for l,r in zip(cols,cols[1:]):
        _costume_lights(b,l,r,1367,71,77,door=4 if l==1927 else 0)
        _costume_lights(b,l,r,1367,80,86)
    # 图107五间楼南面明间门，两次间槅扇、两尽间槛窗。楼上为槛窗。
    # 槛窗取上扇支开的一种状态，扇面分格和材色推定，不越入天沟的横架。
    for left, right in ((1918,1927), (1938,1947)):
        for i in range(1,9):
            u=left+i
            b.fill(u, 71, 1367, u, 72, 1367, 'mangrove_planks')
            b.fill(u, 73, 1367, u, 75, 1367, 'light_gray_stained_glass')
            if i in (1,4,5,8):
                b.fill(u, 71, 1367, u, 75, 1367, 'stripped_dark_oak_log')
        b.fill(left+1, 73, 1367, right-1, 73, 1367, 'dark_oak_log[axis=x]')
    for left, right in ((1910,1918), (1947,1955)):
        mid=(left+right)//2
        b.fill(left+1, 73, 1367, right-1, 75, 1367, 'air')
        b.fill(left+1, 72, 1367, right-1, 72, 1367, 'dark_oak_log[axis=x]')
        for u in (left+1,mid,right-1):
            b.fill(u, 73, 1367, u, 75, 1367, 'stripped_spruce_log')
        b.fill(left+1, 75, 1368, right-1, 75, 1368, 'spruce_trapdoor[facing=north,half=top]')
    # 图105五间楼山墙旁分注上檐歇山、下檐硬山。南披接天沟，山面在两端收住。
    # 坡长取现有沟北沿至上槛墙脚的余地，两端压面及灰瓦颜色推拟。
    b.fill(1911,79,1368,1954,79,1368,'deepslate_tile_stairs[facing=north]')
    for u in (1910,1955):
        b.set(u,79,1368,'stone_bricks')
    # 图104、107、108、109两尽间北侧上下层皆见窗，详图标方窗，横占柱距约四成，扇面高、槛高及格心为推拟。
    for edge,d in ((1910,1),(1955,-1)):
        for i in range(1,8):
            x = edge + d*i
            for f in (71,80):
                b.set(x,f+6,1351,'stripped_mangrove_log[axis=x]')
                b.set(x,f,1351,'mangrove_planks')
                b.fill(x,f+1,1351,x,f+5,1351,'white_terracotta')
                if 2 <= i <= 6:
                    b.fill(x,f+1,1351,x,f+5,1351,'stripped_dark_oak_log')
                    if 3 <= i <= 5:
                        b.fill(x,f+2,1351,x,f+4,1351,'light_gray_stained_glass')
                        for h in (f+1,f+5):
                            b.set(x,h,1351,'dark_oak_log[axis=x]')
        for i in range(9,17):
            x = edge + d*i
            b.set(x,86,1348,'stripped_mangrove_log[axis=x]')
            if i<15:
                b.fill(x,80,1348,x,81,1348,'mangrove_planks')
                b.fill(x,82,1348,x,85,1348,'stripped_dark_oak_log' if i in (9,12,14)
                       else 'light_gray_stained_glass')
        # 楼梯出口夜间识路，补灯位置为游览推拟。
        post = edge + d*8
        b.fill(post,86,1349,post,86,1350,'dark_oak_log[axis=z]')
        b.set(post,85,1350,'chain')
        b.set(post,84,1350,'lantern[hanging=true]')
    # 图108、109。九道沟架按后楼柱网分列，中间加一道。上层断开，木架下通行。
    b.fill(1910,80,1368,1955,80,1368,'air')
    for x in (1910,1914,1921,1928,1932,1936,1943,1950,1955):
        b.fill(x,77,1368,x,77,1372,'dark_oak_log[axis=z]')
        b.set(x,76,1372,'dark_oak_planks')
        b.set(x,78,1368,'stripped_mangrove_log')
    # 槽身两侧立薄边，端部略放宽。浅色仅示锡里。无蓄水或上层通廊。
    b.fill(1907,78,1370,1958,78,1370,'smooth_stone_slab')
    for z,face in ((1369,'north'),(1371,'south')):
        b.fill(1909,78,z,1956,78,z,'iron_trapdoor[facing='+face+',open=true]')
        for x in (1908,1957):
            b.set(x,78,z,'polished_andesite_stairs[facing='+face+']')
    for x in (1914,1928,1936,1950):
        b.set(x,76,1370,'lantern[hanging=true]')
    _tongle_dressing_frame(b)


def _tongle_dressing_frame(b):
    """样021-16、021-16-17-3，参021-2与 YSL 021-0011。以寿台四根旧共柱为北界。"""
    # 两山下层斜口在方窗以南。上层两山通到北檐，不能把小廊顶的空格贯穿二楼。
    # 不封 Z1350 底层旧檐路，也不碰 Z1352–1353 两山正口及梯台。
    for x in (1910, 1955):
        b.fill(x, 76, 1350, x, 77, 1350, 'white_terracotta')
        b.set(x, 80, 1350, 'stone_bricks')
        b.fill(x, 81, 1350, x, 86, 1350, 'white_terracotta')

    # 图107、108。两道内柱离前后檐均五尺，南廊对明间。地面青沙石。
    # 柱位及廊深不变。梁枋、短托、柱础、两层用材推拟。北侧留出上场口与横跑梯洞。
    for x in (1918, 1927, 1938, 1947):
        for z in (1351, 1364, 1367):
            b.set(x, 71, z, 'polished_andesite')
        for h in (77, 86):
            b.fill(x, h, 1365, x, h, 1366, 'dark_oak_log[axis=z]')
            b.set(x, h-1, 1365, 'spruce_stairs[half=top,facing=north]')
            b.set(x, h-1, 1366, 'spruce_stairs[half=top,facing=south]')
    for a, c in ((1910, 1918), (1918, 1927), (1927, 1938), (1938, 1947), (1947, 1955)):
        for h in (77, 86):
            b.fill(a+1, h, 1364, c-1, h, 1364, 'stripped_dark_oak_log[axis=x]')
            for x, side in ((a+1, 'west'), (c-1, 'east')):
                b.set(x, h-1, 1364, 'dark_oak_stairs[half=top,facing='+side+']')

    # 南面两门梃取明间中线 X1932.5 对称，图104、105、107开口约占明间六成至七成。
    # 门坎与石地齐平，上枋下净五格。扇折贴内侧，天沟下不占道。
    b.fill(1930, 70, 1367, 1935, 70, 1367, 'smooth_stone')
    b.fill(1930, 76, 1367, 1935, 76, 1367, 'dark_oak_log[axis=x]')
    for x, i, side in ((1929,1928,'east'), (1936,1937,'west')):
        b.fill(x, 71, 1367, x, 76, 1367, 'stripped_dark_oak_log')
        b.fill(i, 71, 1367, i, 72, 1367, 'mangrove_planks')
        b.set(i, 73, 1367, 'dark_oak_log[axis=x]')
        b.fill(i, 74, 1367, i, 75, 1367, 'light_gray_stained_glass')
        b.set(i, 76, 1367, 'mangrove_planks')
        b.fill(x, 71, 1366, x, 75, 1366, 'dark_oak_trapdoor[open=true,facing='+side+']')

    # 588 第158页立面与图107台边。两侧各四段，中央随演示留八格正阶。
    # 借上沿挑唇在台明外收栏，不侵占台板、原东沿旧线或东西两侧各三处气眼。石纹、栏色推拟。
    for start in (1916, 1937):
        for i in range(13):
            x = start+i
            b.set(x, 69, 1317, ('tuff', 'cobblestone', 'andesite', 'cobblestone')[i%4])
            b.set(x, 70, 1316, 'smooth_sandstone_stairs[facing=south,half=top]')
            b.set(x, 71, 1316, 'stripped_dark_oak_log' if i%3 == 0 else 'dark_oak_fence')


def _tongle_water_terrace(b):
    """样021-2北月台。临水一面中阶，两旁各一短阶。北在 -Z。"""
    x,z = P(547,601)
    n = z-24
    _piles(b,541.5,595,552.5,600.75)
    # 保持旧水界、承点和板下净空。柱脚、梁向和临水包边按模型桩列推排。
    for i in range(x-21,x+22,7):
        b.fill(i,68,n,i,68,z-1,'dark_oak_log[axis=z]')
        for j in range(n+1,z,7):
            b.fill(i,61,j,i,64,j,'stone_bricks')
            b.set(i,65,j,'andesite')
            b.set(i,66,j,'polished_andesite')
    for j in range(n+1,z,7):
        b.fill(x-22,68,j,x+22,68,j,'dark_oak_log[axis=x]')
    b.fill(x-22,68,n,x+22,68,n,'stripped_dark_oak_log[axis=x]')
    b.fill(x-22,69,n,x+22,69,z,'smooth_stone')
    # 北边两段各五档，圆点以望柱表示。退进和石色仅为辨认栏心。
    def parapet(i,j,pier,face):
        if pier:
            b.set(i,70,j,'chiseled_stone_bricks')
            b.set(i,71,j,'smooth_stone_slab')
        else:
            b.set(i,70,j,'stone_brick_stairs[half=top,facing='+face+']')
    for s in (-1,1):
        a=x+22*s
        face='east' if s<0 else 'west'
        for d in range(4,23):
            i=x+d*s
            parapet(i,n,d in (4,7,11,15,18,22),'south')
        for d in range(1,24):
            if 10<=d<=12:
                continue
            b.set(a,69,n+d,'polished_andesite')
            parapet(a,n+d,d in (3,6,9,13,17,21,23),face)

        # 图中两处圆记只在铺面点位，不指为井、树或器物。
        b.set(x+(-12 if s<0 else 13),69,n+5,'chiseled_stone_bricks')

        # 两翼口各三格。内一级分两半步，外接整石和半级，降至岸上脚高68。
        j=n+11
        for d in range(1,4):
            i=a+s*d
            b.fill(i,67 if d==1 else 64,j-2,i,67,j+2,'stone_bricks')
            if d==1:
                b.fill(i,68,j-2,i,68,j+2,'stone_bricks')
                b.fill(i,69,j-1,i,69,j+1,'stone_brick_stairs[facing='+face+']')
            elif d==2:
                b.fill(i,68,j-1,i,68,j+1,'smooth_stone')
            else:
                b.fill(i,68,j-1,i,68,j+1,'smooth_stone_slab')
            for k in (j-2,j+2):
                b.fill(i,68,k,i,max(68,70-d),k,'polished_andesite')
                if d<3:
                    b.set(i,71-d,k,'smooth_stone_slab')

        # 正阶两边的斜带贴踏步收头。下沿从旧阶挑出，不占邻水格。
        i=x+4*s
        # 图104只有中阶和斜带可据。斜带接正阶的侧面，下面原隔一层水又悬出一行砖。
        # 两行均还水，仍由原来两侧相接的沙砾、黏土与天然石收底。正阶基脚与承台桩不动。
        b.fill(i,64,n-4,i,64,n-1,'water')
        for d in range(1,5):
            j=n-d
            b.fill(i,66,j,i,70-d,j,'stone_bricks')
            b.set(i,71-d,j,'smooth_stone_slab')

    # 正阶可见约七带。前三排分作半级，末排半板收头，台缘本身留平。
    for d in range(1,5):
        j=n-d
        h=70-d
        b.fill(x-3,61,j,x+3,h-1,j,'stone_bricks')
        cap='smooth_stone_slab' if d==1 else 'stone_brick_stairs[facing=south]'
        b.fill(x-3,h,j,x+3,h,j,cap)
    _water(b,546,594,548,594.75)


def _tongle_east_partition(b):
    """样021-18、021-2。东穿堂南面旧山园一带，三间短房西山外的纵界。"""
    # 北口留在穿堂南墙下。西山与纵墙之间只余一格，向南开敞。
    for z in range(1273,1293):
        if z==1291:
            continue  # 保留原横墙西端木柱
        b.set(1957,69,z,'stone_bricks')
        b.fill(1957,70,z,1957,72,z,'white_terracotta')
        b.set(1957,73,z,'deepslate_tiles')
        b.set(1957,74,z,'deepslate_tile_slab')
    # 西山外的小台与南院相接。南端短折入横墙，避开顺山房西口。
    b.set(1958,69,1281,'stone_brick_stairs[facing=north]')
    b.fill(1958,69,1286,1958,69,1290,'stone_bricks')
    b.fill(1958,70,1286,1958,72,1290,'white_terracotta')
    b.fill(1958,73,1286,1958,73,1290,'deepslate_tiles')
    b.fill(1958,74,1286,1958,74,1290,'deepslate_tile_slab')
    # 两屋之间的通路由北口折向顺山房西踏步。草缘、铺材与宽度取意。
    for z in range(1270,1298):
        b.set(1955,68,z,'andesite' if z not in (1274,1283,1290) else 'tuff')
        b.set(1954,68,z,'andesite' if z>=1293 or z<1273 else 'coarse_dirt')
        if z in (1270,1271,1275,1280,1281,1282,1288,1289,1293):
            b.set(1956,68,z,'coarse_dirt')


def _tongle_annex_joints(b):
    """同乐园后楼两翼。021-18 对 021-2，丹陛以东不叠置旧园山石。"""
    def return_wall(x, z):
        b.set(x, 69, z, 'stone_bricks')
        b.fill(x, 70, z, x, 72, z, 'white_terracotta')
        b.set(x, 73, z, 'deepslate_tiles')
        b.set(x, 74, z, 'deepslate_tile_slab')

    # 西院东界从原门南柱背面转出，接既有横墙端 X1908、Z1284。
    # 山外净一格，南端在旧台边分半级，不穿墙，丹陛侧仍走 X1909–1910。
    return_wall(1907, 1271)
    for z in range(1271, 1284):
        return_wall(1908, z)
    b.set(1907, 69, 1281, 'stone_brick_stairs[facing=north]')
    # 东穿堂东山端短折入寺界，短屋东山与寺墙相逼处未见同样的横折，保留旧窄隙。
    for x,z in ((1976,1265),(1976,1266),(1977,1266)):
        return_wall(x, z)

    # 西院短屋北阶、东穿堂南阶、东院附房北阶。图中踏面窄于明间，
    # 借原五格踏口各收一边为垂带，石色、分缝及退让按现存柱网处理。
    for x, z, side in ((1898,1270,1), (1965,1266,-1), (1967,1270,1)):
        b.fill(x-1, 69, z+side, x+1, 69, z+side, 'smooth_stone')
        for d in (-1,1):
            i = x+2*d
            b.set(i, 69, z, 'polished_andesite')
            b.set(i, 70, z, 'smooth_stone_slab')
            b.set(i, 69, z+side, 'polished_andesite')

    # 值房三间。北门石槛与明间板地齐平，次间沿旧柱脚收边。保留原榻、案与南口。
    for z in (1272,1280):
        b.fill(1897, 69, z, 1899, 69, z, 'smooth_stone')
    for x in (1896,1900):
        b.fill(x, 69, 1273, x, 69, 1279, 'dark_oak_log[axis=z]')
    for z in range(1273,1280):
        b.fill(1897, 69, z, 1899, 69, z, 'spruce_planks')
    for z in (1273,1279):
        b.fill(1897, 69, z, 1899, 69, z, 'stripped_spruce_log[axis=x]')

    # 东穿堂两面中开，外梃下实上透。原南门之后是柱，北门之后另有一重横隔。
    # 扇数、启闭和槅心均推拟。北檐横路仍从扇后通过。
    for d in (-1,1):
        i = 1965+2*d
        for z in (1255,1265):
            b.set(i, 70, z, 'dark_oak_planks')
            b.fill(i, 71, z, i, 72, z, 'dark_oak_fence')
            b.set(i, 73, z, 'dark_oak_log[axis=x]')
        b.fill(i, 70, 1256, i, 72, 1256,
               'spruce_trapdoor[open=true,facing=' + ('east' if d < 0 else 'west') + ']')
        b.set(i+d, 70, 1264, 'polished_andesite')
        # 丹陛南阶外两条边线对抱厦明间柱脚。只收阶旁，不在露台上另立柱。
        a = 1932+4*d
        b.set(a, 70, 1272, 'polished_andesite')
        b.fill(a, 70, 1273, a, 70, 1274, 'smooth_stone')
        b.set(a, 71, 1272, 'smooth_stone_slab')


def _tongle_side_steps136(b):
    """样021-2图104及样021-1-2。临院两阶、南转角后梯，旧中路和北梯留用。"""
    for s in (-1,1):
        def x(k):
            return 1932+s*k
        facing = 'west' if s<0 else 'east'
        # 模板原先在西北、东南各剩半道横梯。去掉四踏、反托和悬着的半层踏板。
        end = 1306 if s<0 else 1350
        for j in range(4):
            b.set(x(39+j),70+j,end,'air')
            if j:
                b.set(x(39+j),69+j,end,'air')
        b.set(x(43),73,end,'air')

        # 北、南两处窄凸在上下两端次缝之间。前槛仅退三格，保留原柱和上下看席。
        for z in (1311,1346):
            for d in (-1,0,1):
                b.set(x(34),69,z+d,'stone_brick_stairs[facing='+facing+']')
                b.fill(x(35),69,z+d,x(37),69,z+d,'smooth_stone')
                b.set(x(37),70,z+d,'air')
            for d in (-1,1):
                b.set(x(34),69,z+2*d,'polished_andesite')
                b.set(x(35),69,z+2*d,'polished_andesite')
                b.set(x(36),74,z+d,'dark_oak_stairs[half=top,facing='+('south' if d>0 else 'north')+']')
            b.fill(x(36),75,z-1,x(36),75,z+1,'dark_oak_log[axis=z]')

        # 靠外墙上楼，梯口与横梁交处换枋。图上仅能确定梯段所在端与长向。
        # 在原柱网内取双宽八踏，梯口南端围栏。内侧留出看席背后的整条过道。
        for k in (42,43):
            for j in range(8):
                z=1349-j
                b.fill(x(k),71+j,z,x(k),73+j,z,'air')
                b.set(x(k),70+j,z,'spruce_stairs[facing=north]')
                if j:
                    b.set(x(k),69+j,z,'dark_oak_stairs[facing=south,half=top]')
            b.set(x(k),78,1346,'mangrove_fence')
        b.fill(x(41),77,1342,x(41),77,1346,'dark_oak_log[axis=z]')
        b.fill(x(42),77,1346,x(43),77,1346,'dark_oak_log[axis=x]')
        b.fill(x(41),78,1342,x(41),78,1346,'mangrove_fence')
        for z in (1342,1346):
            b.set(x(41),78,z,'stripped_mangrove_log')
            b.set(x(41),79,z,'dark_oak_slab')
        # 靠梯侧以木柱承转接梁，两柱间护住梯底。灯位仅为游览推配。
        for z in (1342,1345):
            b.fill(x(41),70,z,x(41),76,z,'stripped_mangrove_log')
        b.fill(x(41),74,1343,x(41),74,1344,'dark_oak_log[axis=z]')
        b.fill(x(41),75,1343,x(41),76,1344,'spruce_fence')
        for j in range(4):
            b.fill(x(41),70,1349-j,x(41),70+j,1349-j,'dark_oak_planks')
            b.set(x(41),71+j,1349-j,'dark_oak_fence')
        b.set(x(41),76,1349,'dark_oak_log[axis=x]')
        b.set(x(41),75,1349,'lantern[hanging=true]')

        # 图104后楼临水平台两侧短阶。最下一踏在原半板的北端，
        # 落向露岸。西侧中线的老路原位不动。底石在 Y67，不生水上新基。
        i=x(26)
        lip=1238 if s<0 else 1237
        b.land(i,lip,i,1238,67)
        b.fill(i,67,lip,i,67,1238,'andesite')


def _tongle_east_doors156(b):
    """样021-2穿堂南三间，两道隔扇同收西。旧园山石与后加东院不叠建。"""
    # 两扇的斜笔都从北梃向西南落。以全启代斜开，薄扇贴在北梃西侧南缘。
    # 内口净二格，地栿与板面齐平，南梃止于次间地台边，不截明间。
    for x in (1964, 1970):
        b.fill(x-1, 70, 1274, x-1, 72, 1274, 'dark_oak_trapdoor[open=true,facing=north]')
        b.fill(x, 70, 1277, x, 73, 1277, 'stripped_spruce_log')
        b.fill(x, 69, 1275, x, 69, 1276, 'dark_oak_log[axis=z]')
        b.fill(x, 73, 1274, x, 73, 1277, 'dark_oak_log[axis=z]')
    # 东次间北端的短隔。口宽依旧，板下收脚，上承原横枋。仍用原窗格。
    b.set(1973, 70, 1274, 'stripped_spruce_log')
    b.fill(1971, 69, 1274, 1972, 69, 1274, 'dark_oak_log[axis=x]')

    # 顺山房东小格在两样中均退北檐、贴东界。只收原北口，不通西山和寺界。
    # 门框、门内两扇、槛石与梁头是工艺推配，不据黑点认房名。
    for x, f in ((1971, 'west'), (1975, 'east')):
        b.set(x, 70, 1295, 'polished_andesite')
        b.fill(x, 71, 1295, x, 73, 1295, 'stripped_spruce_log')
        b.fill(x, 70, 1296, x, 73, 1296, 'spruce_trapdoor[open=true,facing='+f+']')
        b.fill(x, 74, 1296, x, 74, 1300, 'spruce_log[axis=z]')
        b.set(x, 74, 1294, 'dark_oak_stairs[half=top,facing=south]')
        b.set(x, 70, 1301, 'polished_andesite')
        b.fill(x, 71, 1301, x, 73, 1301, 'stripped_spruce_log')
    for z in (1295, 1301):
        b.fill(1971, 74, z, 1975, 74, z, 'dark_oak_log[axis=x]')
    b.fill(1972, 69, 1295, 1974, 69, 1295, 'smooth_stone')


def _theatre(b):
    _land(b, 535, 601, 571, 635)
    _path(b, (547, 603), (547, 635), width=9)
    _path(b, (531, 615), (561, 615))
    # 样021-2的临水平台直抵后楼。园墙在平台两角收头，后檐廊不断开。
    _wall(b, (535, 604), (535, 601), (541.5, 601))
    _wall(b, (552.5, 601), (571, 601), (571, 635), (555.25, 635), (555.25, 633.75))
    # 原墙线至两山外短折收头，不让院墙穿过九间楼门前。
    _wall(b, (538.75, 633.75), (538.75, 635), (535, 635), (535, 619))
    # 观戏殿与扮戏楼，夹两道二层看廊。西廊留穿市街的小门。
    for side in (-1, 1):
        u = 547 + 10 * side
        _hall(
            b, u, 620, 47, 9, 7, 'palace', 'e' if side < 0 else 'w', 'juan', levels=2, h=8, interior=False
        )
        # 东西廊止于楼外，端柱不埋入看楼的转角开间。
        _col(b, (547 + side * 8.75, 614), (547 + side * 4, 614))
        _col(b, (547 + side * 8.75, 626), (547 + side * 5, 626))
    _hall(b, 547, 610, 41, 17, 5, 'palace', levels=2, h=8, base=2, interior=False)
    _hall(b, 547, 603, 39, 11, 5, 'garden', roof='juan', levels=2)
    _tongle_water_terrace(b)
    _north_audience_annex(b)
    _actors_rear_house(b)
    _measured_playhouse(b,547,621.5)
    _actors_passage(b)
    _auditorium(b)
    _wall(b, (558.5, 601), (558.5, 635), color='red')
    _yongri_entry(b)
    _theatre_yards(b)
    _costume_east_lane(b)
    _tongle_east_partition(b)
    _tongle_annex_joints(b)
    _tongle_side_steps136(b)
    _tongle_east_doors156(b)
    _point(b, '同乐园', 547, 613.25)


def _sravasti_archways(b):
    """《日下旧闻考》前树坊楔三。水粉本门前三间分顶，左右转向参张宝成绘图。"""
    from timber import _Frame
    # 正坊和城门相对。侧坊不能据旧全图定点，参复原画分列来路两边。
    for a,c in ((1852,1871),(1881,1898)):
        b.fill(a,68,999,c,68,1003,'stone_bricks')
        b.fill(a,68,1000,c,68,1002,'andesite')
        b.fill(a,69,999,c,70,1003,'air')
    for d in (-1,0,1):
        f=_Frame(b,1876+16*d,1001 if d else 988,'e' if d else 's')
        a,i,low = (8,3,76) if d else (11,5,78)
        for j in (-a,-i,i,a):
            f.f(j,69,-1,j,70,1,'polished_andesite')
            f.f(j,71,0,j,low+2 if abs(j)==a else low+5,0,'stripped_mangrove_log')
            for v in (-1,1):
                f.s(j,71,v,'smooth_stone_slab')
                f.s(j,low+1,v,'dark_prismarine')
        for l,r,e in ((-a,-i,low),(-i,i,low+3),(i,a,low)):
            # 一明二次，各自起檐。枋间留白，不推读坊额。
            f.f(l+1,e-2,0,r-1,e-2,0,f.beam('dark_oak_log'))
            f.f(l+1,e-1,0,r-1,e-1,0,'dark_prismarine')
            f.f(l+1,e,0,r-1,e,0,f.beam('stripped_mangrove_log'))
            f.f(l-1,e+1,0,r+1,e+1,0,'warped_planks')
            if l<0<r:
                f.f(-1,e-1,0,1,e-1,0,'cut_sandstone')
                f.f(l+1,e-4,0,r-1,e-4,0,'dark_prismarine')
            for u in (l,r):
                f.f(u,e+1,-1,u,e+1,1,'dark_oak_planks')
                f.f(u-1,e+1,0,u+1,e+1,0,'dark_prismarine')
            # 次楼的内侧檐头止在明柱，不压进中楼的枋心。
            left = l if l>0 else l-2
            right = r if r<0 else r+2
            f.f(left,e+2,-1,right,e+2,1,'cut_sandstone')
            for v in (-2,2):
                f.f(left+1,e+2,v,right-1,e+2,v,'sandstone_slab')
                for u in (left,right):
                    f.s(u,e+2,v,'sandstone')
            f.f(left+1,e+3,0,right-1,e+3,0,'yellow_terracotta')
            for u in (left+1,right-1):
                f.s(u,e+4,0,'sandstone_slab')
            if l<0<r:
                for u in (l,r):
                    f.f(u,low+1,0,u,e+1,0,'stripped_mangrove_log')


def _sravasti_gatehouse(b):
    """绢本《坐石临流》城台上多宝阁。整理图两翼各有短道，不沿用北台长阶。"""
    from timber import _Frame, _roof, _brackets
    x = 1876
    f = _Frame(b,x,956,'s')
    brick, ash, base = 'stone_bricks','polished_andesite','smooth_stone'
    red = 'stripped_mangrove_log'
    # 图128南台伸入城内较多，城上雉堞折到门台外沿。脚面同左右马道。
    b.fill(1856,69,944,1896,79,964,brick)
    b.fill(1856,80,954,1896,81,958,'air')
    b.fill(1857,79,945,1895,79,963,ash)
    b.fill(1856,79,964,1896,79,964,'chiseled_stone_bricks')
    b.fill(1856,80,964,1896,80,964,brick)
    # 图咏见城台正面折垛。第152号文件157页旧影两端在内共十七垛。
    # 取中线左右各八。宽隙添半砖肩，细孔用凿纹暗示，不穿透墙身。
    b.set(x,81,964,'chiseled_stone_bricks')
    for d in (-1,1):
        for off in (2,5,7,10,12,15,17,20):
            b.set(x+d*off,81,964,'chiseled_stone_bricks')
        for off in (4,9,14,19):
            b.set(x+d*off,81,964,'stone_brick_slab')
        # 照片腰线下四处出挑。只示外形，未推演内部水路。
        for off in (7,14):
            b.set(x+d*off,79,965,'polished_andesite_stairs[facing=north,half=top]')
    for d in (-1,1):
        a=x+20*d
        b.fill(a,80,958,a,80,964,brick)
        for c in (959,962):
            b.fill(a,81,c,a,81,c+1,brick)
    # 三间外檐总宽约为台面的 0.56。券口约占台面的 0.16，留七格。
    # 见绢本门楣内弧与深色门扇。门扇向内收放，门带与钉位以深木色分层示意。
    for c in range(944,965):
        for r,h in ((3,74),(2,75),(1,76)):
            b.fill(x-r,69,c,x+r,h,c,'air')
        if c not in (944,945,963,964):
            continue
        for d in (-1,1):
            b.fill(x+d*4,69,c,x+d*4,76,c,ash)
            b.set(x+d*3,75,c,ash)
            b.set(x+d*2,76,c,ash)
        b.fill(x-4,77,c,x+4,77,c,base)
    for d in (-1,1):
        a=x+d*4
        b.fill(a,69,958,a,74,961,'dark_oak_planks')
        for h in (69,72,74):
            b.fill(a,h,958,a,h,961,'stripped_dark_oak_log[axis=z]')
            for c in (958,960):
                b.set(a-d,h,c,'dark_oak_trapdoor[open=true,facing='+('west' if d>0 else 'east')+']')
        for c in (947,955):
            b.set(x+3*d,74,c,'lantern[hanging=true]')
        # 图128的两段横条长约14、宽约5。踏高为两侧台面差，台边略低于楼身。
        previous=68
        side = 'east' if d<0 else 'west'
        for j in range(14):
            u=x+d*(34-j)
            h=69+(j*10+6)//13
            b.fill(u,69,947,u,h,953,brick)
            b.fill(u,h,948,u,h,952,'stone_brick_stairs[facing='+side+']' if h>previous else ash)
            for v in (947,953):
                b.set(u,h+1,v,'stone_brick_slab')
            previous=h
    # 画上四朱柱，中缝较宽，墙身从端柱后退，两侧脚下都见浅色窄台明。
    f.f(-12,80,-7,12,80,7,base)
    f.f(-9,80,-4,9,80,4,'spruce_planks')
    cols = (-11,-4,4,11)
    inner = (-9,-3,3,9)
    for d in (-1,1):
        v=6*d
        f.f(-11,88,v,11,88,v,'dark_oak_log[axis=x]')
        f.f(-11,87,v,11,87,v,'dark_prismarine')
        f.f(11*d,88,-6,11*d,88,6,'dark_oak_log[axis=z]')
        f.f(11*d,87,-6,11*d,87,6,'dark_prismarine')
        for u in cols:
            f.s(u,81,v,ash)
            f.f(u,82,v,u,87,v,red)
            f.f(u,88,-6,u,88,6,'dark_oak_log[axis=z]')
            f.s(u,87,v,'warped_planks')
        # 内槽红墙灰裙、门扇在中间。北面另设踏跺。关帝像、额与供灯位置沿旧。
        f.f(9*d,81,-4,9*d,82,4,ash)
        f.f(9*d,83,-4,9*d,87,4,'red_terracotta')
        f.f(9*d,88,-4,9*d,88,4,'dark_oak_log[axis=z]')
        c=4*d
        f.f(-9,88,c,9,88,c,'dark_oak_log[axis=x]')
        f.f(-9,87,c,9,87,c,'dark_prismarine')
        for u in inner:
            f.f(u,81,c,u,87,c,red)
        for r in (-1,1):
            f.f(4*r,81,c,8*r,82,c,ash)
            f.f(4*r,83,c,8*r,86,c,'red_terracotta')
            f.f(2*r,81,c,2*r,82,c,'mangrove_planks')
            f.f(2*r,83,c,2*r,86,c,'mangrove_fence')
        f.f(-1,86,c,1,86,c,'mangrove_fence')
        for k in range(-2,3):
            if d<0:
                f.s(k,80,-8,'stone_brick_stairs[facing=south]')
            f.s(d*13,80,k,'stone_brick_stairs[facing='+('west' if d>0 else 'east')+']')
        _brackets(f,cols,v,d,81,89,'temple',2)
        _brackets(_Frame(b,x,956,'e'),(-6,6),11*d,d,81,89,'temple',2)
    _roof(f,89,23,13,2,'xie','yellow','temple',cols)


def _sravasti_crosswalls(b):
    """图128中路每道横垣有左右小框。开口依图，门头、进退和开启尺度推配。"""
    # 新山门在中垣南端。一殿垣贴前檐后，二殿垣近北檐，避免墙帽压入侧阶。
    for z,half,dist in ((916,10,16),(878,12,27),(822,12,27)):
        for d in (-1,1):
            # 图128山门两翼各一小框。垣身穿过窄檐步抵山墙，两旁原门照留。
            end=9 if z==916 else half
            wall(b,1835 if d<0 else 1920,69,z,1876+d*end,z,5,'red','green')
            x=1876+dist*d
            b.fill(x-1,69,z-1,x+1,73,z+1,'air')
            b.fill(x-2,68,z-1,x+2,68,z+1,'polished_andesite')
            for k in (-2,2):
                b.fill(x+k,69,z-1,x+k,69,z,'smooth_stone')
                b.fill(x+k,70,z-1,x+k,73,z,'stripped_mangrove_log')
            b.fill(x-2,73,z-1,x+2,73,z,'dark_oak_log[axis=x]')
            b.fill(x-3,74,z-2,x+3,74,z+1,'dark_prismarine_slab')
            b.fill(x-3,74,z-1,x+3,74,z,'dark_prismarine')
            b.fill(x-2,75,z-1,x+2,75,z,'dark_prismarine_slab')


def _sravasti_inner_gate(b):
    """山门一明二次。门是第一进的南界，不能依图中挪位的字直接配殿名。"""
    from timber import _Frame, _roof, _brackets
    f=_Frame(b,1876,916,'s')
    red='stripped_mangrove_log'
    cols=(-10,-3,3,10)
    f.f(-11,69,-5,11,69,5,'smooth_stone')
    f.f(-10,69,-4,10,69,4,'stone_bricks')
    f.f(-2,69,-4,2,69,4,'polished_andesite')
    for d in (-1,1):
        for a in range(-2,3):
            f.s(a,69,6*d,f.stairs('stone_brick',2 if d>0 else 0))
        f.f(-10,76,4*d,10,76,4*d,f.beam('dark_oak_log'))
        f.f(-10,75,4*d,10,75,4*d,'warped_planks')
        for a in cols:
            f.s(a,70,4*d,'polished_andesite')
            f.f(a,71,4*d,a,75,4*d,red)
            f.f(a,76,-4,a,76,4,f.beam('dark_oak_log',1))
        # 窄山廊，侧间下灰上红。门扇推开贴两边，通道不布像。
        f.f(8*d,70,-4,8*d,71,4,'stone_bricks')
        f.f(8*d,72,-4,8*d,75,4,'red_terracotta')
        f.f(8*d,76,-4,8*d,76,4,f.beam('dark_oak_log',1))
        for c in (-2,4):
            f.f(3*d,70,c,8*d,71,c,'stone_bricks')
            f.f(3*d,72,c,8*d,74,c,'red_terracotta')
            for r in (3,8):
                f.f(r*d,70,c,r*d,75,c,red)
        f.f(3*d,70,-2,3*d,75,4,red)
        f.f(2*d,70,-1,2*d,74,1,'mangrove_planks')
        f.f(2*d,73,-1,2*d,73,1,f.beam('dark_oak_log',1))
        f.f(-10,76,2*d,10,76,2*d,f.beam('dark_oak_log'))
        f.s(0,75,2*d,'lantern[hanging=true]')
        _brackets(f,cols,4*d,d,70,77,'temple',2)
    _roof(f,77,21,9,2,'xie','yellow','temple',cols)


def _sravasti_inner_hall(b,z,half):
    """图128首、次两进均三大间，两山各有短格。形制、侧阶据图推拟。"""
    from timber import _Frame, _roof, _brackets, _facade
    f=_Frame(b,1876,z,'s')
    red='stripped_mangrove_log'
    cols=(-12,-4,4,12)
    inside=(-10,-3,3,10)
    f.f(-13,69,-half-1,13,70,half+1,'stone_bricks')
    f.f(-13,71,-half-1,13,71,half+1,'smooth_stone')
    f.f(-10,71,2-half,10,71,half-2,'spruce_planks')
    # 正面集中一阶，正殿外廊折向两山。两厢悬灯仍按原位就梁。
    for j in (1,2,3):
        c=half+1+j
        f.f(-5,69,c,5,72-j,c,'stone_bricks')
        f.f(-4,72-j,c,4,72-j,c,'stone_brick_stairs[facing=north]')
        for d in (-1,1):
            f.s(5*d,73-j,c,'smooth_stone_slab')
    for d in (-1,1):
        _facade(f,inside,d*(half-2),72,83,2 if d>0 else -1,'temple',False)
        if d<0:
            # 背面明间接成实槛。既有中央佛座靠北，游人由两侧下阶。
            f.f(-2,72,2-half,2,73,2-half,'mangrove_planks')
            f.f(-2,74,2-half,2,79,2-half,'white_stained_glass_pane')
            for a in (-2,0,2):
                f.f(a,74,2-half,a,80,2-half,'mangrove_fence')
        f.f(-12,81,d*half,12,81,d*half,'dark_prismarine')
        f.f(-12,82,d*half,12,82,d*half,f.beam('dark_oak_log'))
        for a in cols:
            f.s(a,72,d*half,'smooth_stone')
            f.f(a,73,d*half,a,80,d*half,red)
            f.f(a,82,-half,a,82,half,f.beam('dark_oak_log',1))
        # 每侧留一道门。侧阶净五格，横墙明确让到出入口之外。
        c=10*d
        f.f(c,72,2-half,c,73,half-2,'stone_bricks')
        f.f(c,74,2-half,c,80,half-2,'red_terracotta')
        f.f(c,81,2-half,c,81,half-2,'dark_prismarine')
        f.f(c,82,2-half,c,82,half-2,f.beam('dark_oak_log',1))
        f.f(c,72,-2,c,77,2,'air')
        f.f(c,78,-3,c,78,3,f.beam('dark_oak_log',1))
        for i in (-3,3):
            f.f(c,72,i,c,77,i,red)
        for k in (-3,3):
            f.s(12*d,72,k,'smooth_stone')
            f.f(12*d,73,k,12*d,80,k,red)
            f.f(-12,82,k,12,82,k,f.beam('dark_oak_log'))
        f.f(12*d,81,-half,12*d,81,half,'dark_prismarine')
        f.f(12*d,82,-half,12*d,82,half,f.beam('dark_oak_log',1))
        for j in (1,2,3):
            a=d*(13+j)
            f.f(a,69,-2,a,72-j,2,'stone_bricks')
            f.f(a,72-j,-2,a,72-j,2,'stone_brick_stairs[facing='+('west' if d>0 else 'east')+']')
        _brackets(f,cols,half*d,d,72,83,'temple',3)
        _brackets(_Frame(b,1876,z,'e'),(-half,-3,3,half),d*12,d,72,83,'temple',3)
    _roof(f,83,25,half*2+1,3,'xie','green','temple',cols)
    _altar(b,1876,z-half+4,72)


def _city_details(b):
    _sravasti_archways(b)
    x, z = P(533, 527)
    _tablet(b, x, 78, z + 8, '舍衛城')
    _tablet(b, x, 87, 743, '最勝閣', north=True)
    _tablet(b, x, 87, z + 6, '至神大勇')
    # 多宝阁供关帝，殿内作单身坐像、绿袍与木座，保留两侧走道。
    b.fill(x - 3, 81, z - 3, x + 3, 81, z - 1, 'red_sandstone')
    b.fill(x - 1, 82, z - 2, x + 1, 84, z - 2, 'green_terracotta')
    b.set(x, 85, z - 2, 'red_terracotta')
    b.set(x, 86, z - 2, 'dark_prismarine_slab')
    b.fill(x, 83, z - 1, x, 84, z - 1, 'black_wool')
    for s in (-1, 1):
        b.set(x + s * 3, 82, z - 1, 'lantern')
    for v, d, title in ((506, 10, '心月妙相'), (495, 8, '具足圓成'), (484, 9, '瑞應優曇')):
        x, z = P(533, v)
        _tablet(b, x, 81, z + d, title)
        # 内槽两侧供案、悬灯，正中留进深通道。
        for s in (-1, 1):
            a = x + s * 10
            b.fill(a, 72, z - 5, a, 81, z - 5, 'red_terracotta')
            b.fill(a, 72, z + 4, a, 81, z + 4, 'red_terracotta')
            b.fill(a, 81, z - 5, a, 81, z + 4, 'dark_oak_log[axis=z]')
            # 前两殿的侧门楣在灯正上方，第三进沿用原悬链。
            if v == 484:
                b.fill(a, 78, z, a, 80, z, 'chain')
            b.set(a, 77, z, 'lantern[hanging=true]')
            b.fill(x + s * 3, 72, z - 1, x + s * 8, 72, z - 1, 'mangrove_planks')
            b.set(x + s * 4, 73, z - 1, 'flower_pot')
            b.set(x + s * 7, 73, z - 1, 'lantern')
    # 东路读书小园由月洞门进入，门头不另题名。
    x, z = P(544, 504)
    for j, r in enumerate((1, 2, 3, 3, 2, 1)):
        b.fill(x, 69 + j, z - 3, x, 69 + j, z + 3, 'red_terracotta')
        b.fill(x, 69 + j, z - r, x, 69 + j, z + r, 'air')
    _path(b, (544, 504), (545, 504), (545, 508), (548.5, 508))


def _sravasti_even(b, x, z, n, facing, half):
    """图128中偶数格排房。按各列净长均分柱距，用原库硬山瓦面配逐缝自立的檩架。"""
    from timber import _Frame, _roof
    t = _Frame(b, x, z, facing)
    cols = tuple(round(2*half*i/n)-half for i in range(n+1))
    a, c = cols[0], cols[-1]
    t.f(a-1, 69, -4, c+1, 69, 4, 'andesite')
    t.f(a, 69, -3, c, 69, 3, 'stone_bricks')
    for u in (a, c):
        t.f(u, 70, -2, u, 70, 2, 'stone_bricks')
        t.f(u, 71, -2, u, 74, 2, 'white_terracotta')
    for v in (-3, 3):
        t.f(a, 73, v, c, 73, v, t.beam('dark_oak_log'))
        t.f(a, 74, v, c, 74, v, 'spruce_planks')
    for u in cols:
        for v in (-3, 3):
            t.f(u, 70, v, u, 73, v, 'stripped_spruce_log')
        t.f(u, 74, -3, u, 74, 3, t.beam('dark_oak_log', 1))
    _roof(t, 75, 2*half+1, 7, 1, 'gable', 'gray', 'service', cols)
    return tuple(x+u for u in cols) if facing == 's' else tuple(z-u for u in cols)


def _sravasti_south(b):
    # 图128西十四格。不把长屋的十四段解作十四户。隔扇与开门节奏属推排。
    cols = _sravasti_even(b, 1818, 966, 14, 's', 32)
    for k, (a, c) in enumerate(zip(cols, cols[1:])):
        x = (a+c)//2
        b.fill(a+1, 70, 963, c-1, 70, 963, 'stone_bricks')
        b.fill(a+1, 71, 963, c-1, 72, 963, 'white_terracotta')
        if k in (1, 4, 7, 10, 12):
            if c-a > 4:
                b.fill(c-1, 70, 969, c-1, 72, 969, 'spruce_planks')
            b.fill(x-1, 69, 971, x+1, 69, 971, 'stone_brick_stairs[facing=north]')
            b.set(x, 74, 965, 'spruce_planks')
            b.set(x, 73, 965, 'lantern[hanging=true]')
            if k <= 10:
                b.fill(c, 70, 964, c, 73, 966, 'spruce_planks')
                b.fill(c, 73, 967, c, 73, 968, 'dark_oak_log[axis=z]')
        else:
            b.fill(a+1, 70, 969, c-1, 70, 969, 'spruce_planks')
            b.fill(a+1, 71, 969, c-1, 72, 969, 'light_gray_stained_glass_pane')
            b.fill(x, 71, 969, x, 72, 969, 'spruce_fence')
            if k in (0, 5, 8, 13):
                b.fill(x-1, 70, 964, x+1, 70, 964, 'dark_oak_slab[type=top]')
                b.set(x, 71, 964, 'barrel[facing=south]')
            else:
                b.fill(x-1, 70, 964, x+1, 70, 964, 'spruce_stairs[facing=north]')
    # 两短房夹南门，留出甬路。东侧上下两排各五个大格，题注在二者之间。
    for x in (1856, 1896):
        _sravasti_south_short(b, x)
    _path(b, (521, 531), (527, 531), (527, 533), (533, 533), width=3)
    # 图128，南北排的外线相隔约十八格。南房前沿与东南三格横屋相齐。
    _sravasti_duty(b, 1928, 965, 5)
    _sravasti_duty(b, 1926, 994, 6)
    # 图128自南房东山接向三格短屋，张宝成画见粉墙灰脚。墙顶和高度按画意。
    b.fill(1943, 69, 1000, 1947, 69, 1000, 'stone_bricks')
    b.fill(1943, 70, 1000, 1948, 70, 1000, 'polished_deepslate')
    b.fill(1943, 71, 1000, 1948, 72, 1000, 'white_terracotta')
    b.fill(1943, 73, 1000, 1948, 73, 1000, 'deepslate_tile_slab')
    b.fill(1927, 68, 971, 1929, 68, 976, 'polished_andesite')
    b.fill(1925, 68, 975, 1927, 68, 987, 'polished_andesite')


def _sravasti_duty(b, x, z, r):
    """城南值房各五大格。前后窄带各二格，南排屋身比北排深二格。"""
    from timber import _Frame, _roof
    outer = (-14, -9, -3, 3, 9, 14)
    cols = [x+u for u in outer]
    north, south = z-r, z+r
    back, front = north+2, south-2
    through = r == 6
    b.fill(x-16, 69, north, x+16, 69, south, 'stone_bricks')
    b.fill(x-15, 69, back+1, x+15, 69, front-1, 'spruce_planks')
    b.fill(x-2, 69, south+int(through), x+2, 69, south+int(through), 'stone_brick_stairs[facing=north]')
    if through:
        b.fill(x-2, 69, north-1, x+2, 69, north-1, 'stone_brick_stairs[facing=south]')
    for u in (x-16, x+16):
        b.fill(u, 70, north, u, 70, south, 'stone_bricks')
        b.fill(u, 71, north, u, 74, south, 'white_terracotta')
        b.fill(u, 75, north, u, 75, south, 'dark_oak_log[axis=z]')
    # 粉山、灰瓦、朱柱参张宝成画。后廊用素木，北房背城一面封明间。
    for v, line in ((south, front), (north, back)):
        wood = 'stripped_mangrove_log' if v == south else 'stripped_spruce_log'
        panel = 'mangrove_planks' if v == south else 'spruce_planks'
        for k in (v, line):
            b.fill(x-15, 74, k, x+15, 74, k, 'dark_oak_log[axis=x]')
        b.fill(x-14, 75, v, x+14, 75, v, 'stripped_spruce_log[axis=x]')
        for u in cols:
            b.set(u, 70, v, 'smooth_stone')
            b.fill(u, 71, v, u, 73, v, wood)
            b.fill(u, 70, line, u, 73, line, wood)
            b.fill(u, 74, v, u, 74, line, 'dark_oak_log[axis=z]')
        for sign in (-1, 1):
            b.fill(x+15*sign, 70, line, x+15*sign, 73, line, panel)
        for a, c in zip(cols, cols[1:]):
            b.fill(a+1, 73, line, c-1, 73, line, 'dark_oak_log[axis=x]')
            if a < x < c:
                if v == north and not through:
                    b.fill(a+1, 70, line, c-1, 70, line, 'stone_bricks')
                    b.fill(a+1, 71, line, c-1, 72, line, 'white_terracotta')
                else:
                    for j in (a+1, c-1):
                        b.fill(j, 70, line, j, 72, line, panel)
            else:
                b.fill(a+1, 70, line, c-1, 70, line, 'polished_deepslate')
                b.fill(a+1, 71, line, c-1, 72, line, 'light_gray_stained_glass_pane')
                b.fill((a+c)//2, 71, line, (a+c)//2, 72, line, panel)
    for u in cols:
        b.fill(u, 75, north+1, u, 75, south-1, 'dark_oak_log[axis=z]')
    b.fill(x-15, 74, south-1, x+15, 74, south-1, 'stripped_spruce_log[axis=x]')
    b.fill(x, 74, back+1, x, 74, front-1, 'dark_oak_log[axis=z]')
    b.set(x, 73, south-1, 'lantern[hanging=true]')
    b.set(x, 73, z, 'lantern[hanging=true]')
    # 明间开口、次间隔板及案凳皆推拟。南穿前后廊，北排由明间横入。
    for sign in (-1, 1):
        a, u = x+3*sign, x+7*sign
        b.fill(a, 70, back+1, a, 73, front-1, 'spruce_planks')
        b.fill(a, 70, z-1, a, 72, z+1, 'air')
        for j in (z-2, z+2):
            b.fill(a, 70, j, a, 73, j, 'stripped_spruce_log')
        if through:
            b.fill(u-2, 70, z-3, u+2, 70, z-2, 'spruce_planks')
            b.fill(u-2, 71, z-3, u+2, 71, z-2, 'brown_carpet')
            b.fill(u, 74, z-3, u, 74, z+3, 'dark_oak_log[axis=z]')
            b.set(u, 73, z, 'lantern[hanging=true]')
            b.fill(x+12*sign, 70, z+1, x+12*sign, 70, z+3, 'dark_oak_slab')
            b.set(x+12*sign, 70, z-2, 'water_cauldron[level=3]')
        else:
            b.fill(u-2, 70, back+1, u+2, 70, back+1, 'dark_oak_slab[type=top]')
            b.set(u-sign, 71, back+1, 'white_carpet')
            b.set(u+2*sign, 71, back+1, 'lantern')
            b.set(u, 70, front-1, 'spruce_stairs[facing=south]')
            b.fill(x+12*sign, 70, back+1, x+12*sign, 70, front-1, 'spruce_slab')
    if not through:
        b.fill(x-2, 70, back+1, x+2, 70, back+1, 'spruce_planks')
        b.fill(x-2, 71, back+1, x+2, 71, back+1, 'spruce_slab[type=top]')
        b.set(x+2, 72, back+1, 'flower_pot')
    _roof(_Frame(b, x, z, 's'), 76, 33, 2*r+1, 1, 'gable', 'gray', 'service', outer)


def _sravasti_outer130(b):
    """图128城外两层房带。小格按净空合并取整，不把北轴无分格的短框当门楼。"""
    from timber import _Frame, _roof

    def room(x, z, cols, face, doors, d=2, porch=False):
        # 只在本房明间或次间开门。后墙通砌，前檐外有窄带者另落外柱。
        t = _Frame(b, x, z, face)
        a, c = cols[0], cols[-1]
        front = d + (2 if porch else 0)
        t.f(a-1,69,-d-1,c+1,69,front+1,'andesite')
        t.f(a,69,-d,c,69,front,'stone_bricks')
        t.f(a+1,69,1-d,c-1,69,d-1,'spruce_planks')
        for u in (a,c):
            t.f(u,70,1-d,u,70,d-1,'stone_bricks')
            t.f(u,71,1-d,u,74,d-1,'white_terracotta')
        t.f(a+1,70,-d,c-1,70,-d,'stone_bricks')
        t.f(a+1,71,-d,c-1,73,-d,'white_terracotta')
        for v in ((-d,d,front) if porch else (-d,d)):
            t.f(a,73,v,c,73,v,t.beam('dark_oak_log'))
            t.f(a,74,v,c,74,v,'spruce_planks')
            for u in cols:
                t.s(u,70,v,'smooth_stone')
                t.f(u,71,v,u,73,v,'stripped_spruce_log')
        for u in cols:
            t.f(u,74,-d,u,74,front,t.beam('dark_oak_log',1))
        for j,(l,r) in enumerate(zip(cols,cols[1:])):
            u = (l+r)//2
            if j in doors:
                t.f(l+1,69,d,r-1,69,d,t.beam('dark_oak_log'))
                t.f(l+1,69,front+2,r-1,69,front+2,t.stairs('stone_brick',2))
            else:
                t.f(l+1,70,d,r-1,70,d,'spruce_planks')
                t.f(l+1,71,d,r-1,72,d,'light_gray_stained_glass_pane')
                t.f(u,71,d,u,72,d,'spruce_fence')
                if r-l>=4:
                    t.f(l+1,70,1-d,r-1,70,1-d,'spruce_slab[type=top]')
        t.f(a,74,0,c,74,0,t.beam('dark_oak_log'))
        for u in ([-5,5] if c>=10 else [0]):
            t.s(u,73,0,'lantern[hanging=true]')
        _roof(_Frame(b,*t.pt(0,int(porch)),face),75,c-a+1,d+front+1,
              1,'gable','gray','service',cols)

    def wall(x,z,u,v):
        for h,mat in enumerate(('stone_bricks','polished_deepslate',
                                'white_terracotta','white_terracotta',
                                'deepslate_tile_slab'),69):
            b.fill(x,h,z,u,h,v,mat)

    three = (-6,-2,2,6)
    short = (-5,-2,2,5)
    two = (-4,0,4)
    # 北岸外排。西角两行小格相向，中央一带留见最胜阁。
    room(1777,711,short,'s',(1,))
    room(1777,721,short,'n',(1,))
    room(1812,723,(-8,-4,0,4,8),'s',(1,2))
    room(1852,723,three,'s',(1,))
    room(1902,719,(-12,-8,-4,0,4,8,12),'s',(1,4))
    room(1939,715,(-12,-7,-3,3,7,12),'s',(2,),4)
    # 从深房东山接单墙，贴濠两屋西向，后段东错。
    wall(1952,719,1975,719)
    wall(1975,720,1975,722)
    room(1975,726,two,'w',(0,))
    room(1979,739,three,'w',(1,))
    wall(1975,731,1979,731)
    wall(1979,732,1979,732)
    # 内层两折。西墙折回贴城短屋，东北拐房与外排之间留夹道。
    wall(1796,734,1819,734)
    wall(1796,735,1796,748)
    wall(1797,748,1799,748)
    wall(1847,734,1854,734)
    room(1955,734,(-4,-2,2,4),'n',(1,))
    wall(1957,737,1957,738)
    room(1957,744,short,'w',(1,))
    wall(1957,750,1957,753)
    # 图上东长房与折房之间一线。通道位置沿已验的往返脚印，只作短墙和过梁，不另加楼。
    for i,k in ((1929,1929),(1936,1938),(1942,1946),(1950,1950)):
        wall(i,736,k,736)
    for l,r in ((1929,1936),(1938,1942),(1946,1950)):
        for i in (l,r):
            b.fill(i,70,736,i,72,736,'stripped_spruce_log')
        b.fill(l,73,736,r,73,736,'dark_oak_log[axis=x]')
        b.fill(l,74,736,r,74,736,'deepslate_tile_slab')

    # 南岸三格短屋与两处折屋，止于三坊外，不横截出入夹道。
    room(1815,977,three,'n',(1,),2,True)
    room(1829,991,two,'e',(1,))
    room(1839,993,three,'n',(1,))
    room(1849,991,two,'w',(0,))
    wall(1832,991,1832,995)
    wall(1846,991,1846,995)
    room(1898,990,two,'w',(1,))
    wall(1901,990,1901,994)
    room(1905,992,(-3,0,3),'n',(1,))


def _sravasti_north(b):
    """图128最胜阁外。北长房西深东浅，另有两座三格房背靠北墙。"""
    from timber import _Frame, _roof
    from voxel import B
    for west in (True, False):
        # 以北楼台边为内界。西房两端各窄一格带，东房仅台旁见窄带。
        x, z, wid, dep = (1833,740,13,6) if west else (1914,741,14,5)
        core = (1822,1826,1830,1836,1840,1844) if west else (1902,1907,1912,1918,1923,1928)
        l, r = x-wid, x+wid
        a, c = z-dep, z+dep
        front, back = c-2, a+2 if west else a
        mid = (core[2]+core[3])//2
        b.fill(l,69,a-1,r,69,c+1,'andesite')
        b.fill(l,69,a,r,69,c,'stone_bricks')
        for i in (l,r):
            b.fill(i,70,a,i,70,c,'stone_bricks')
            b.fill(i,71,a,i,75,c,'white_terracotta')
            b.fill(i,75,a,i,75,c,'dark_oak_log[axis=z]')
        # 北房南檐朝向贴墙短屋。给东西两院都留南北门，开门位置未见题记。
        for v,outer,sign in ((front,c,1),(back,a,-1)):
            for i in (l, r):
                b.fill(i,70,v,i,74,v,'stripped_spruce_log')
            for i,u in ((l+1,core[0]), (r-1,core[-1])):
                if u in (l,r):
                    continue
                b.set(i,70,v,'stone_bricks')
                b.fill(i,71,v,i,74,v,'white_terracotta')
            b.fill(l+1,74,v,r-1,74,v,'dark_oak_log[axis=x]')
            b.fill(l+1,75,v,r-1,75,v,'spruce_planks')
            if outer!=v:
                b.fill(l+1,74,outer,r-1,74,outer,'stripped_mangrove_log[axis=x]')
                b.fill(l+1,75,outer,r-1,75,outer,'dark_oak_planks')
            for i in core:
                b.set(i,70,v,'smooth_stone')
                b.fill(i,71,v,i,73,v,'stripped_spruce_log')
                if outer!=v:
                    b.set(i,70,outer,'smooth_stone')
                    b.fill(i,71,outer,i,73,outer,'stripped_mangrove_log')
                    b.fill(i,74,outer,i,74,v,'dark_oak_log[axis=z]')
                b.fill(i,75,a,i,75,c,'dark_oak_log[axis=z]')
            for k,(p,q) in enumerate(zip(core,core[1:])):
                if k==2:
                    for i in (p+1,q-1):
                        b.fill(i,70,v,i,73,v,'spruce_planks')
                    b.fill(mid-1,69,outer+2*sign,mid+1,69,outer+2*sign,
                           'stone_brick_stairs[facing=' + ('north' if sign>0 else 'south') + ']')
                    continue
                b.fill(p+1,70,v,q-1,70,v,'stone_bricks')
                b.fill(p+1,71,v,q-1,72,v,'light_gray_stained_glass_pane')
                b.fill(p+1,73,v,q-1,73,v,'stripped_spruce_log[axis=x]')
                b.fill((p+q)//2,71,v,(p+q)//2,72,v,'spruce_fence')
        # 粉板分间，明间通两端。架与箱沿用收存意象，不指明所存物件。
        for side,p,i in ((-1,core[1],l+2),(1,core[4],r-2)):
            b.fill(p,70,back+1,p,73,front-1,'spruce_planks')
            b.fill(p,70,739,p,72,741,'air')
            b.fill(p,73,739,p,73,741,'dark_oak_log[axis=z]')
            for v in (737,743):
                b.fill(i,70,v,i,74,v,'stripped_spruce_log')
            for y in (70,72):
                b.fill(i,y,738,i,y,742,'dark_oak_slab[type=top]')
            for v in (738,739,742):
                b.set(i,71,v,'barrel[facing='+('west' if side>0 else 'east')+']')
            b.set(i,73,742,'spruce_planks')
            b.set(i,73,738,'lantern')
            b.fill(mid+4*side,70,737,mid+6*side,70,737,'spruce_slab[type=top]')
            b.set(mid+5*side,71,737,'lantern')
        b.fill(l+1,75,740,r-1,75,740,'dark_oak_log[axis=x]')
        b.set(mid,74,740,'lantern[hanging=true]')
        # 东山头近最胜阁外台。止瓦于台侧，不能让檐角剔去城台。
        roof=B()
        _roof(_Frame(roof,x,z,'s'),76,2*wid+1,2*dep+1,1,'gable','gray',
              'service',tuple(i-x for i in core))
        for (i,y,v),state in roof.blocks.items():
            if west or i>=l:
                b.set(i,y,v,state)
    for end in (1806,1940):
        _sravasti_north_short(b,end)
        for s in (-1,1):
            b.fill(end+s*4,70,749,end+s*4,70,751,'spruce_slab[type=top]')
            b.set(end+s*4,71,751,'barrel[facing=north]')


def _sravasti_moat(b):
    """样1203东岸、图128岸阶。只续两段濠沟之间的缺水处，宽与两端相接。"""
    # 小庙方台比南厢多探出四格。近庙以外保留土岸。
    for z0, z1, x in ((695, 796, 1992), (797, 807, 1996), (808, 825, 1992)):
        b.water(x, z0, x + 9, z1)
    for j in range(15):
        b.water(1992-j, 826+j*2, 2001-j, 827+j*2)
    for a, c, x in ((788, 796, 1991), (797, 807, 1995), (808, 825, 1991)):
        b.fill(x, 64, a, x, 67, c, 'stone_bricks')
        b.fill(x, 68, a, x, 68, c, 'polished_andesite')
    for z in (797, 807):
        b.fill(1991, 64, z, 1994, 67, z, 'stone_bricks')
        b.fill(1991, 68, z, 1994, 68, z, 'polished_andesite')
    # 图128外凸台与下水阶共一横轴。矩形内缩作门洞，券式与门扇未详。
    b.fill(1959, 69, 867, 1964, 78, 881, 'stone_bricks')
    b.fill(1959, 79, 867, 1964, 79, 881, 'smooth_stone')
    b.fill(1958, 80, 868, 1958, 81, 880, 'air')
    for z in (867, 871, 875, 879):
        b.fill(1964, 80, z, 1964, 81, z+1, 'stone_bricks')
    b.fill(1954, 69, 873, 1964, 72, 875, 'air')
    b.fill(1954, 73, 873, 1964, 73, 875, 'polished_andesite')
    for z in (872, 876):
        for x in (1955, 1962):
            b.fill(x, 69, z, x, 72, z, 'stripped_dark_oak_log')
            b.fill(x, 73, 872, x, 73, 876, 'dark_oak_log[axis=z]')
        b.fill(1956, 69, z, 1961, 72, z, 'mangrove_planks')
        b.fill(1963, 69, z, 1963, 72, z, 'air')
        b.fill(1964, 69, z, 1964, 72, z, 'polished_andesite')
    for x in (1954, 1963):
        b.set(x, 72, 874, 'lantern[hanging=true]')
    b.fill(1950, 68, 873, 1966, 68, 875, 'polished_andesite')
    # 图128岸阶宽约十格。压脚各留一格，九格并行落三阶，末级随原岸折收。
    # 不切水面，沿原有草地和土坡砌岸。空处用 cave_air 保持清沟。
    b.fill(1965, 68, 869, 1966, 68, 879, 'polished_andesite')
    for x in range(1967, 1972):
        y = max(65, 68 - (x-1967))
        b.fill(x, 63, 869, x, y, 879, 'stone_bricks')
        b.fill(x, y+1, 869, x, 69, 879, 'cave_air')
        b.fill(x, y, 870, x, y, 878, 'stone_brick_stairs[facing=west]' if x < 1970 else 'smooth_stone')
        for z in (869, 879):
            b.set(x, y, z, 'polished_andesite')
    for x, z0 in ((1972, 873), (1973, 878)):
        b.fill(x, 63, z0, x, 64, 879, 'stone_bricks')
        b.fill(x, 65, z0, x, 65, 878, 'smooth_stone')
        b.set(x, 65, 879, 'polished_andesite')
        b.fill(x, 66, z0, x, 69, 879, 'cave_air')


def _sravasti_shrine(b):
    """东濠内岸。图128上方双框，下方四格。复原画方台露石，未据双框另起一殿。"""
    _land(b, 555, 484, 563, 495)
    _path(b, (555, 481), (555, 503), (555, 529), (550, 533), width=3)
    b.fill(1965, 68, 801, 1981, 68, 803, 'stone_bricks')
    b.fill(1979, 68, 803, 1980, 68, 813, 'andesite')
    # 四开间的东面向濠。两个门洞、北间素案皆推拟，不能把题注当成门额或神名。
    _sravasti_even(b, 1986, 815, 4, 'e', 8)
    for z in range(807, 824, 4):
        b.fill(1989, 70, z, 1989, 73, z, 'stripped_mangrove_log')
        b.fill(1983, 74, z, 1989, 74, z, 'dark_oak_log[axis=x]')
    for z in (809, 813, 817, 821):
        for x in (1983, 1989):
            b.fill(x, 73, z-1, x, 73, z+1, 'dark_oak_log[axis=z]')
            b.fill(x, 74, z-1, x, 74, z+1, 'mangrove_planks')
            if (x, z) in ((1983, 813), (1989, 817)):
                i, d = (1981, 'east') if x == 1983 else (1991, 'west')
                b.fill(i, 69, z-1, i, 69, z+1, f'stone_brick_stairs[facing={d}]')
                b.fill(x, 74, z-1, x, 74, z+1, 'cyan_terracotta')
            elif x == 1983 and z == 809:
                b.fill(x, 70, z-1, x, 72, z+1, 'mangrove_planks')
            else:
                b.fill(x, 70, z-1, x, 70, z+1, 'polished_deepslate' if x == 1989 else 'stone_bricks')
                b.fill(x, 71, z-1, x, 72, z+1, 'light_gray_stained_glass_pane')
                b.fill(x, 71, z, x, 72, z, 'mangrove_planks' if x == 1989 else 'spruce_fence')
    b.fill(1984, 70, 808, 1984, 70, 810, 'dark_oak_slab[type=top]')
    b.set(1984, 71, 809, 'flower_pot')
    for z in (808, 810):
        b.set(1984, 71, z, 'lantern')
    b.fill(1984, 70, 822, 1988, 70, 822, 'spruce_slab[type=top]')
    b.set(1986, 71, 822, 'lantern')
    for z in (811, 819):
        for x in (1984, 1988):
            b.fill(x, 70, z, x, 73, z, 'stripped_spruce_log')
            b.fill(x, 73, z, 1986, 73, z, 'dark_oak_log[axis=x]')
    # 低方台内框只作收边。石形参张宝成复原图，不锚定具体物名。
    b.fill(1983, 69, 798, 1993, 69, 806, 'smooth_stone')
    b.fill(1985, 69, 800, 1991, 69, 804, 'polished_andesite')
    b.fill(1982, 69, 801, 1982, 69, 803, 'stone_brick_stairs[facing=east]')
    b.fill(1990, 69, 807, 1990, 69, 823, 'smooth_stone')
    for j, row in enumerate(('...2.1.', '.1.342.', '..2.1.1', '....2..')):
        for i, digit in enumerate(row):
            if digit == '.':
                continue
            x, z, h = 1985+i, 800+j, int(digit)
            if h >= 2:
                b.fill(x, 70, z, x, 68+h, z, 'tuff' if (i+j)%2 else 'andesite')
            cap = ('stone_slab', 'andesite_stairs[facing=north]',
                   'stone_stairs[facing=east]', 'tuff')[h-1]
            b.set(x, 69+h, z, cap)
    _sravasti_moat(b)


def _sravasti_east_rooms(b):
    """图128东路北段。两短屋前后都有窄带，与南城门的单面窄带分作两制。"""
    from timber import _Frame, _roof
    cols = (-10, -8, -3, 3, 8, 10)
    for z in (795, 819):
        t = _Frame(b, 1937, z, 's')
        t.f(-11, 69, -6, 11, 69, 6, 'andesite')
        t.f(-10, 69, -5, 10, 69, 5, 'polished_andesite')
        t.f(-7, 69, -2, 7, 69, 2, 'spruce_planks')
        for s in (-1, 1):
            u = s*10
            t.f(u, 70, -4, u, 70, 4, 'stone_bricks')
            t.f(u, 71, -4, u, 75, 4, 'white_terracotta')
            for v in (-3, 3):
                t.f(u, 70, v, 8*s, 74, v, 'mangrove_planks')
                t.f(8*s, 70, v, 8*s, 74, v, 'stripped_mangrove_log')
            t.f(8*s, 70, -2, 8*s, 70, 2, 'spruce_slab[type=top]')
            t.s(8*s, 71, -2 if z == 795 else 2, 'lantern')
            # 两面三间。次间槛窗，明间留门，窄格只分柱位。
            v = s*3
            t.f(-1, 69, 7*s, 1, 69, 7*s, t.stairs('stone_brick', 2 if s > 0 else 0))
            t.f(-10, 74, v, 10, 74, v, t.beam('dark_oak_log'))
            t.f(-10, 74, 5*s, 10, 74, 5*s, 'cyan_terracotta')
            for j in (-1, 1):
                t.f(4*j, 70, v, 7*j, 70, v, 'polished_deepslate')
                t.f(4*j, 71, v, 7*j, 73, v, 'light_gray_stained_glass_pane')
                t.f(6*j, 71, v, 6*j, 73, v, 'mangrove_planks')
                t.f(2*j, 70, v, 2*j, 73, v, 'mangrove_planks')
                t.f(3*j, 70, v, 3*j, 73, v, 'stripped_mangrove_log')
                t.f(2*j, 74, 5*s, 4*j, 74, 5*s, t.beam('dark_oak_log'))
            t.f(-1, 73, v, 1, 73, v, t.beam('dark_oak_log'))
            t.f(-1, 74, 5*s, 1, 74, 5*s, 'mangrove_planks')
            t.s(0, 73, 5*s, 'lantern[hanging=true]')
        for u in cols:
            for v in (-5, 5):
                t.f(u, 70, v, u, 73, v, 'stripped_mangrove_log')
            t.f(u, 75, -5, u, 75, 5, t.beam('dark_oak_log', 1))
        for v in (-5, -3, 0, 3, 5):
            t.f(-10, 75, v, 10, 75, v, t.beam('dark_oak_log'))
        _roof(t, 76, 21, 11, 1, 'gable', 'gray', 'service', cols)
    # 阶下另有一道横界。以矮垣表示，门位及墙色为推拟。
    wall(b, 1920, 69, 780, 1954, 780, height=4, color='red', tile='green')
    b.fill(1947, 69, 780, 1949, 71, 780, 'air')
    b.fill(1946, 72, 780, 1950, 72, 780, 'dark_oak_log[axis=x]')
    for x in (1946, 1950):
        b.fill(x, 69, 780, x, 71, 780, 'stripped_mangrove_log')
    # 既有西侧小门收至三格。图西壁三处小框，未逐一断作门。
    for v in (802, 806):
        b.fill(1920, 69, v, 1920, 73, v, 'stripped_mangrove_log')
    b.fill(1920, 73, 802, 1920, 73, 806, 'dark_oak_log[axis=z]')
    b.fill(1911, 69, 804, 1911, 69, 806, 'stone_brick_stairs[facing=west]')


def _sravasti_south_short(b, x):
    """图128门前两短屋。三大格。两屋朝甬路各出一格，九格进深，檐后退二格下槛。"""
    from timber import _Frame, _roof
    t = _Frame(b, x, 973, 'e' if x < 1876 else 'w')
    cols = (-7, -5, -2, 2, 5, 7)
    t.f(-8, 69, -5, 8, 69, 6, 'andesite')
    t.f(-7, 69, -4, 7, 69, 5, 'stone_bricks')
    t.f(-6, 69, -3, 6, 69, 2, 'spruce_planks')
    t.f(-6, 70, -4, 6, 70, -4, 'stone_bricks')
    t.f(-6, 71, -4, 6, 74, -4, 'white_terracotta')
    for u in cols:
        for v in (5, -4, 3):
            t.f(u, 70, v, u, 74, v, 'stripped_spruce_log')
        t.f(u, 75, -4, u, 75, 5, t.beam('dark_oak_log', 1))
    for s in (-1, 1):
        u = s*7
        t.f(u, 70, -3, u, 70, 4, 'stone_bricks')
        t.f(u, 71, -3, u, 75, 4, 'white_terracotta')
        t.f(6*s, 70, 3, 6*s, 73, 3, 'spruce_planks')
        t.f(3*s, 70, 3, 4*s, 70, 3, 'spruce_planks')
        t.f(3*s, 71, 3, 4*s, 73, 3, 'light_gray_stained_glass_pane')
        t.f(3*s, 73, 3, 4*s, 73, 3, 'spruce_fence')
        t.f(3*s, 70, -3, 5*s, 70, -3, 'dark_oak_slab[type=top]')
        t.s(5*s, 71, -3, 'lantern')
    for v in (-4, 3, 5):
        t.f(-7, 74, v, 7, 74, v, t.beam('dark_oak_log'))
        t.f(-7, 75, v, 7, 75, v, 'spruce_planks')
    # 门槛取同脚面木枋，左右露门梃。窄带只定退进，开门与踏步系推拟。
    t.f(-1, 69, 3, 1, 69, 3, t.beam('dark_oak_log'))
    for u in (-2, 2):
        t.f(u, 70, 2, u, 72, 2, 'spruce_planks')
    t.f(-1, 73, 3, 1, 73, 3, t.beam('dark_oak_log'))
    t.s(0, 73, 5, 'lantern[hanging=true]')
    t.f(-1, 69, 7, 1, 69, 7, t.stairs('stone_brick', 2))
    _roof(t, 76, 15, 10, 1, 'gable', 'gray', 'service', cols)


def _sravasti_corner_rows(b):
    """图128值房外侧两排。靠东十一格，中六格有西出窄带。南横屋三格，屋名未识。"""
    from timber import _Frame, _roof
    # 北三、中六、南二。不据格数逐间隔断，门位与朝向由通行及张宝成图推取。
    zs = (966, 969, 972, 975, 978, 981, 985, 988, 991, 994, 997, 1000)
    b.fill(1969, 69, 965, 1977, 69, 1001, 'andesite')
    b.fill(1970, 69, 966, 1976, 69, 1000, 'stone_bricks')
    b.fill(1971, 69, 967, 1975, 69, 999, 'spruce_planks')
    for z in (966, 1000):
        b.fill(1971, 70, z, 1975, 70, z, 'stone_bricks')
        b.fill(1971, 71, z, 1975, 74, z, 'white_terracotta')
    for x in (1970, 1976):
        b.fill(x, 73, 966, x, 73, 1000, 'dark_oak_log[axis=z]')
        b.fill(x, 74, 966, x, 74, 1000, 'mangrove_planks')
    for z in zs:
        for x in (1970, 1976):
            b.set(x, 70, z, 'smooth_stone')
            b.fill(x, 71, z, x, 73, z, 'stripped_mangrove_log')
        b.fill(1970, 74, z, 1976, 74, z, 'dark_oak_log[axis=x]')
    # 濠一面连续低槛，西侧在窄带下进屋。檐下与室内分设落脚，不设神案。
    for j, (a, c) in enumerate(zip(zs, zs[1:])):
        for x in (1970, 1976):
            if x == 1970 and j in (1, 5, 9):
                b.fill(x, 69, a+1, x, 69, c-1, 'dark_oak_log[axis=z]')
                at = 1966 if j == 5 else 1968
                b.fill(at, 69, a+1, at, 69, c-1, 'stone_brick_stairs[facing=east]')
                continue
            if x == 1970 and j in (0, 2, 8, 10):
                b.fill(x, 70, a+1, x, 72, c-1, 'spruce_planks')
            else:
                b.fill(x, 70, a+1, x, 70, c-1, 'mangrove_planks')
                b.fill(x, 71, a+1, x, 72, c-1, 'light_gray_stained_glass_pane')
                if j == 5:
                    b.fill(x, 71, a+2, x, 72, a+2, 'mangrove_planks')
    for z in (975, 994):
        for x in (1971, 1975):
            b.fill(x, 70, z, x, 73, z, 'spruce_planks')
        b.fill(1972, 73, z, 1974, 73, z, 'stripped_spruce_log[axis=x]')
    for z in (969, 978, 988, 997):
        b.set(1973, 73, z, 'lantern[hanging=true]')
    for z in (967, 999):
        b.fill(1971, 70, z, 1975, 70, z, 'dark_oak_slab[type=top]')
    _roof(_Frame(b,1973,983,'w'), 75, 35, 7, 1, 'gable', 'gray', 'service',
          tuple(z-983 for z in zs))
    # 西出两格，遮廊仅盖六跨。中间一跨不封栏，留步檐和三格门。
    b.fill(1967, 69, 975, 1968, 69, 994, 'smooth_stone')
    b.fill(1968, 73, 975, 1968, 73, 994, 'dark_oak_log[axis=z]')
    b.fill(1968, 74, 974, 1969, 74, 995, 'deepslate_tiles')
    b.fill(1967, 74, 974, 1967, 74, 995, 'deepslate_tile_slab')
    for z in zs[3:10]:
        b.set(1968, 70, z, 'smooth_stone')
        b.fill(1968, 71, z, 1968, 72, z, 'stripped_spruce_log')
        b.fill(1968, 73, z, 1970, 73, z, 'dark_oak_log[axis=x]')
    # 东南角另一短屋，图上与纵屋间有一段平线，参卷首南沿黑线，与西段同作矮墙。
    t = _Frame(b,1956,997,'n')
    cols = (-7,-2,2,7)
    t.f(-8,69,-4,8,69,4,'andesite')
    t.f(-7,69,-3,7,69,3,'stone_bricks')
    t.f(-6,69,-2,6,69,2,'spruce_planks')
    for u in (-7,7):
        t.f(u,70,-2,u,70,2,'stone_bricks')
        t.f(u,71,-2,u,74,2,'white_terracotta')
        t.f(6*(u//7),70,-2,6*(u//7),70,2,'spruce_slab')
    for v in (-3,3):
        t.f(-7,73,v,7,73,v,t.beam('dark_oak_log'))
        t.f(-7,74,v,7,74,v,'spruce_planks')
    for u in cols:
        for v in (-3,3):
            t.s(u,70,v,'smooth_stone')
            t.f(u,71,v,u,73,v,'stripped_spruce_log')
        t.f(u,74,-3,u,74,3,t.beam('dark_oak_log',1))
    for a,c in zip(cols,cols[1:]):
        t.f(a+1,70,-3,c-1,70,-3,'stone_bricks')
        t.f(a+1,71,-3,c-1,72,-3,'white_terracotta')
        if a < 0 < c:
            t.f(-1,69,3,1,69,3,t.beam('dark_oak_log'))
            t.f(-1,69,5,1,69,5,t.stairs('stone_brick',2))
        else:
            t.f(a+1,70,3,c-1,70,3,'spruce_planks')
            t.f(a+1,71,3,c-1,72,3,'light_gray_stained_glass_pane')
            t.f((a+c)//2,71,3,(a+c)//2,72,3,'spruce_fence')
    for u in (-2,2):
        t.s(u,73,0,'lantern[hanging=true]')
    _roof(t,75,15,7,1,'gable','gray','service',cols)
    b.fill(1964,69,1000,1969,69,1000,'stone_bricks')
    b.fill(1964,70,1000,1969,70,1000,'polished_deepslate')
    b.fill(1964,71,1000,1969,72,1000,'white_terracotta')
    b.fill(1964,73,1000,1969,73,1000,'deepslate_tile_slab')


def _sravasti_north_short(b, x):
    """北墙外两小房各见三格，未见前廊。背面封砌，不向城脚开门。"""
    from timber import _Frame, _roof
    t = _Frame(b, x, 750, 'n')
    t.f(-7, 69, -3, 7, 69, 3, 'andesite')
    t.f(-6, 69, -2, 6, 69, 2, 'stone_bricks')
    t.f(-6, 70, -2, 6, 74, -2, 'white_terracotta')
    cols = (-6, -2, 2, 6)
    for s in (-1, 1):
        t.f(6*s, 70, -1, 6*s, 74, 1, 'white_terracotta')
        t.f(3*s, 70, 2, 5*s, 70, 2, 'stone_bricks')
        t.f(3*s, 71, 2, 5*s, 72, 2, 'light_gray_stained_glass_pane')
        t.f(4*s, 71, 2, 4*s, 72, 2, 'spruce_fence')
        t.f(-6, 73, 2*s, 6, 73, 2*s, t.beam('dark_oak_log'))
        t.f(-6, 74, 2*s, 6, 74, 2*s, 'spruce_planks')
    for u in cols:
        for v in (-2, 2):
            t.f(u, 70, v, u, 73, v, 'stripped_spruce_log')
        t.f(u, 74, -2, u, 74, 2, t.beam('dark_oak_log', 1))
    t.f(-2, 74, 0, 2, 74, 0, t.beam('dark_oak_log'))
    t.s(0, 73, 0, 'lantern[hanging=true]')
    t.f(-1, 69, 4, 1, 69, 4, t.stairs('stone_brick', 2))
    _roof(t, 75, 13, 5, 1, 'gable', 'gray', 'service', cols)


def _sravasti_wing_frame(b, x):
    """普福宫两配殿。图128内三格，两端各一窄带。末进的门同向南，山口接短廊。"""
    from timber import _Frame, _steps, _brackets, _roof
    t = _Frame(b,x,784,'s')
    # 踏跺及殿廊的落地标高沿用。两翼柱列和檩条同轴，不用通用三间的均分法。
    t.f(-9,69,-6,9,69,6,'stone_bricks')
    t.f(-9,70,-6,9,70,6,'smooth_sandstone')
    t.f(-8,70,-5,8,70,5,'polished_andesite')
    _steps(t,-8,8,-5,5,71,2,2)
    for u in (-1,0,1):
        for v in range(3,7):
            t.protect(u,v,70,73)
    cols = (-8,-6,-2,2,6,8)
    for u in (-8,8):
        t.f(u,71,-4,u,71,2,'stone_bricks')
        t.f(u,72,-4,u,78,2,'white_terracotta')
        for v in (-3,0):
            t.f(u,72,v,u,78,v,'red_terracotta')
    for v in (-5,3,5):
        t.f(-8,78,v,8,78,v,'dark_prismarine')
        t.f(-8,79,v,8,79,v,t.beam('stripped_mangrove_log'))
        for u in cols:
            t.s(u,71,v,'smooth_sandstone')
            t.f(u,72,v,u,77,v,'red_terracotta')
        if v!=3:
            _brackets(t,cols,v,-1 if v<0 else 1,71,80,'temple',2)
    # 南槛后退两格。北沿留素背屏，进深向内第二道线作横枋，侧案上方不另塑像。
    for u in cols:
        t.f(u,79,-5,u,79,5,t.beam('stripped_mangrove_log',1))
    t.f(-8,78,-3,8,78,-3,t.beam('dark_oak_log'))
    for s in (-1,1):
        for v in (-5,3):
            t.f(7*s,71,v,7*s,77,v,'red_terracotta')
            t.f(3*s,71,v,5*s,71,v,'stone_bricks')
            t.f(3*s,72,v,5*s,72,v,'mangrove_planks')
            t.f(3*s,73,v,5*s,76,v,'light_gray_stained_glass_pane')
            t.f(3*s,77,v,5*s,77,v,'spruce_fence')
            t.f(4*s,73,v,4*s,77,v,'mangrove_planks')
        for u in (2*s,6*s):
            t.f(u,78,3,u,78,5,t.beam('dark_oak_log',1))
        t.f(6*s,77,-3,6*s,77,2,t.beam('dark_oak_log',1))
        t.f(6*s,77,-3,8*s,77,-3,t.beam('dark_oak_log'))
        t.f(3*s,77,5,5*s,77,5,'cyan_terracotta')
        t.s(4*s,76,5,'lantern[hanging=true]')
    t.f(-1,76,3,1,76,3,t.beam('dark_oak_log'))
    t.f(-1,77,3,1,77,3,'mangrove_planks')
    _roof(t,80,17,11,2,'xie','green','temple',cols)


def _sravasti_links(b):
    # 图128横垣在殿后。旧横垣误落在配殿内，连同瓦檐截断两面侧门。
    for x, d in ((1844, 1), (1908, -1)):
        wall(b, 1835 if d>0 else 1920, 69, 771, x+22*d, 771, color='red', tile='green', height=5)
        b.fill(x-1, 69, 771, x+1, 72, 771, 'air')
        if d<0:
            wall(b, 1920, 69, 771, 1920, 776, color='red', tile='green', height=5)
        # 南向三间，存原转廊与正殿侧门。山墙间的短廊按现有高差折一级。
        a, c = x+8*d, x+13*d
        b.fill(a, 71, 783, a, 74, 785, 'air')
        b.fill(a, 75, 783, a, 75, 785, 'dark_oak_log[axis=z]')
        b.fill(a+d, 69, 782, c, 69, 786, 'stone_bricks')
        b.fill(a+d, 70, 782, c, 70, 786, 'polished_andesite')
        b.fill(a+d, 71, 783, c, 75, 785, 'air')
        b.fill(a+d, 76, 782, c, 76, 786, 'dark_oak_planks')
        for j in (-1, 1):
            z = 784+2*j
            for u in (a+d, c):
                b.fill(u, 71, z, u, 75, z, 'stripped_mangrove_log')
                b.fill(u, 75, 783, u, 75, 785, 'dark_oak_log[axis=z]')
            b.fill(a+d, 75, z, c, 75, z, 'stripped_mangrove_log[axis=x]')
            b.fill(a+d, 76, z+j, c, 76, z+j, 'dark_prismarine_slab')
            b.fill(a+d, 77, z, c, 77, z, 'dark_prismarine_slab')
            b.fill(a+d, 77, z-j, c, 77, z-j, 'dark_prismarine')
            f = 'north' if j == 1 else 'south'
            b.fill(a+2*d, 69, z+j, c-d, 69, z+j, 'stone_bricks')
            b.fill(a+2*d, 70, z+j, c-d, 70, z+j, f'stone_brick_stairs[facing={f}]')
            b.fill(a+2*d, 69, z+2*j, c-d, 69, z+2*j, f'stone_brick_stairs[facing={f}]')
        b.fill(a+d, 77, 784, c, 77, 784, 'prismarine_bricks')
        b.fill(a+d, 78, 784, c, 78, 784, 'dark_prismarine_slab')
        b.set(a+3*d, 75, 784, 'lantern[hanging=true]')
        # 北侧不把背屏后的空隙当穿殿门。设素背屏，绕行走侧阶。
        b.fill(x-2, 71, 779, x+2, 78, 779, 'red_terracotta')
        b.fill(x-2, 78, 780, x+2, 78, 780, 'dark_oak_log[axis=x]')
        for sign in (-1, 1):
            b.fill(x+2*sign, 71, 780, x+2*sign, 77, 780, 'stripped_mangrove_log')
        # 北侧只留素案，不定像位。两壁设护板与素案，内侧留穿行宽度。
        for s in (-1, 1):
            v = x+s*5
            b.fill(v-1, 71, 780, v+1, 74, 780, 'mangrove_planks')
            b.fill(v-1, 75, 780, v+1, 75, 780, 'dark_oak_log[axis=x]')
            b.fill(v-1, 71, 781, v+1, 71, 781, 'dark_oak_slab[type=top]')
            b.set(v+s, 72, 781, 'lantern')
            b.set(v, 72, 781, 'flower_pot')


def _most_victorious(b):
    """舍卫城北台。图128，楼身近方、三大间，两侧各有一道长踏跺。"""
    from timber import _Frame, _roof, _brackets, _facade
    x,z = 1876,753
    # 墙心仍在 Z756。台面跨南北墙面，外宽 47，内侧让出普福宫背后的夹道。
    b.fill(x-23,69,735,x+23,79,767,'stone_bricks')
    b.fill(x-23,80,754,x+23,81,758,'air')
    b.fill(x-22,79,736,x+22,79,766,'polished_andesite')
    for d in (-1,1):
        for t in (735,767):
            b.fill(x+6*d,69,t,x+23*d,69,t,'polished_andesite')
            b.fill(x+6*d,78,t,x+23*d,78,t,'polished_andesite')
            for j in (7,21):
                b.fill(x+d*j,70,t,x+d*j,77,t,'cracked_stone_bricks')
        b.fill(x+23*d,78,735,x+23*d,78,767,'polished_andesite')
        b.fill(x+6*d,69,735,x+6*d,74,767,'polished_andesite')
    for r,h in ((5,74),(4,75),(3,76),(1,77)):
        b.fill(x-r,69,735,x+r,h,767,'air')
        for t in (735,767):
            for d in (-1,1):
                b.set(x+d*(r+1),h,t,'polished_andesite')
    for t in (740,751,762):
        for d in (-1,1):
            b.set(x+4*d,75,t,'lantern[hanging=true]')
    # 旧稿从东侧十一级直上。两阶各投影 33 格，11 组缓踏步，向门台升。
    # 沿墙根留连续石面，梯道南沿不超出台南边。踏步数和两侧压边均推配。
    for d in (-1,1):
        face = 'east' if d<0 else 'west'
        for k in range(33):
            u,h = x+d*(56-k),69+k//3
            b.fill(u,69,759,u,h,766,'stone_bricks')
            b.fill(u,h,759,u,h,766,'polished_andesite')
            if k%3==0:
                b.fill(u,h,760,u,h,765,'stone_brick_stairs[facing='+face+']')
            for t in (759,766):
                b.set(u,h+1,t,'stone_brick_slab')
    # 三间见方的内槽，四周短格以檐步处理。内外各一层柱依图的细分线。
    f = _Frame(b,x,z,'s')
    f.f(-12,80,-11,12,80,11,'polished_andesite')
    f.f(-11,80,-10,11,80,10,'spruce_planks')
    cols = (-9,-3,3,9)
    ends = (-8,-3,3,8)
    for sign in (-1,1):
        _facade(f,cols,8*sign,81,89,2,'temple',False)
        g = _Frame(b,x,z,'e')
        _facade(g,ends,9*sign,81,89,1,'temple',False)
        for j in range(-2,3):
            f.s(j,80,sign*12,'stone_brick_stairs[facing='+('north' if sign>0 else 'south')+']')
        for j in range(-1,2):
            f.s(sign*13,80,j,'stone_brick_stairs[facing='+('west' if sign>0 else 'east')+']')
        for i in cols:
            f.f(i,81,10*sign,i,87,10*sign,'stripped_mangrove_log')
            f.s(i,81,10*sign,'polished_andesite')
            f.s(i,87,10*sign,'dark_prismarine')
            f.f(i,88,-10,i,88,10,'dark_oak_log[axis=z]')
        for j in (-10,*ends,10):
            f.f(11*sign,81,j,11*sign,87,j,'stripped_mangrove_log')
            f.s(11*sign,81,j,'polished_andesite')
            f.s(11*sign,87,j,'dark_prismarine')
            f.f(-11,88,j,11,88,j,'dark_oak_log[axis=x]')
        f.f(11*sign,88,-10,11*sign,88,10,'dark_oak_log[axis=z]')
        _brackets(f,(-11,*cols,11),10*sign,sign,81,89,'temple',2)
        _brackets(g,(-10,*ends,10),11*sign,sign,81,89,'temple',2)
        # 图上三分与进深横枋。阁内不按殿名另增佛像。
        for j in (-3,3):
            f.f(3*sign,81,j,3*sign,87,j,'stripped_mangrove_log')
            f.s(3*sign,81,j,'polished_andesite')
            f.s(3*sign,87,j,'dark_prismarine')
            for r in (-1,1):
                f.s(3*sign+r,87,j,'dark_oak_stairs[half=top,facing='+('west' if r>0 else 'east')+']')
            f.f(6*sign,87,j,6*sign,87,j,'chiseled_sandstone')
            f.s(6*sign,86,j,'lantern[hanging=true]')
    _roof(f,89,23,21,2,'xie','gray','temple',cols)


def _three_ages(b):
    """西墙折入处的三世佛殿。图128平面，立面仅参考张宝成复原图。"""
    # 原城墙宽五格，西沿和墙下濠沟不变。内侧伸台至 X1822，沿城顶来往。
    b.fill(1799,69,835,1822,79,867,'stone_bricks')
    b.fill(1799,69,835,1822,69,867,'polished_andesite')
    b.fill(1799,78,835,1822,78,867,'polished_andesite')
    b.fill(1799,79,835,1822,79,867,'stone_bricks')
    for u in range(1798,1823,4):
        for v in (835,867):
            b.fill(u,80,v,u+1 if u<1822 else u,81,v,'stone_bricks')
    for v in range(839,866,4):
        b.fill(1822,80,v,1822,81,v+1,'stone_bricks')
    # 三间东向小殿，白山、檐前凸台及浅色护栏。无背门，封通用后踏跺。
    hall(b,1803,80,851,17,11,bays=3,base=2,style='temple',facing='e',
         roof='gable',tile='gray',h=9,overhang=2,interior=False)
    b.fill(1795,80,847,1796,81,855,'air')
    b.fill(1798,82,843,1798,88,859,'red_terracotta')
    b.fill(1798,82,843,1798,82,859,'stone_bricks')
    b.fill(1798,89,843,1798,89,859,'dark_oak_log[axis=z]')
    for v in (843,848,854,859):
        b.fill(1798,83,v,1798,88,v,'stripped_mangrove_log')
    b.fill(1809,80,846,1813,80,856,'stone_bricks')
    b.fill(1809,81,846,1813,81,856,'polished_andesite')
    for v in (846,856):
        for i in range(1810,1814):
            b.set(i,82,v,'smooth_quartz_slab' if i in (1811,1812) else 'quartz_pillar')
        b.fill(1813,82,v,1813,82,v+(2 if v==846 else -2),'smooth_quartz_slab')
        b.set(1813,82,v,'quartz_pillar')
    b.fill(1814,80,849,1814,80,853,'stone_bricks')
    b.fill(1814,81,849,1814,81,853,'stone_brick_stairs[facing=west]')
    b.fill(1815,80,849,1815,80,853,'stone_brick_stairs[facing=west]')
    # 原有三座示意像随殿移上台，间距随柱网收束。龛背和供案不作实录。
    b.fill(1799,82,844,1801,82,858,'red_sandstone')
    b.fill(1799,88,844,1799,88,858,'dark_oak_log[axis=z]')
    b.fill(1800,88,844,1800,88,858,'dark_oak_slab[type=top]')
    for v in (844,848,854,858):
        b.fill(1799,83,v,1799,87,v,'mangrove_planks')
        b.set(1800,87,v,'dark_oak_stairs[half=top,facing=west]')
    for v in (846,851,856):
        b.fill(1799,83,v-1,1801,83,v+1,'cut_sandstone')
        b.fill(1800,84,v-1,1800,85,v+1,'gold_block')
        b.set(1800,86,v,'raw_gold_block')
        b.set(1800,87,v,'polished_blackstone_slab')
        b.set(1801,84,v,'yellow_terracotta')
        b.fill(1802,82,v-1,1802,82,v+1,'dark_oak_slab[type=top]')
        for h in (v-1,v+1):
            b.set(1802,82,h,'dark_oak_planks')
    for v in (845,857):
        b.set(1802,83,v,'lantern')


def _sravasti_enclosures140(b):
    """图128与故宫书00005462。中院自有西垣，外侧另有附房界墙。"""
    # 夹道净二格。中院横墙止于内垣，普福宫西配殿台明仍保留在墙下。
    # 避开原台基、山面和背阶，近台一段只出西侧滴水。
    for z in range(771,917):
        seat = 778<=z<=790
        if not seat:
            b.set(1835,69,z,'stone_bricks')
        b.fill(1835,71 if seat else 70,z,1835,72,z,'red_terracotta')
        b.set(1835,73,z,'dark_prismarine')
        b.set(1835,74,z,'dark_prismarine_slab')
        b.set(1834,73,z,'dark_prismarine_slab')
        if not seat and z not in (771,822,878,916):
            b.set(1836,73,z,'dark_prismarine_slab')

    # 西路北抵长阶胁，南抵城内墙根。五个小框推作便门，开扇与瓦色从简。
    wall(b,1832,69,767,1832,953,7,'red','green')
    for z,half in ((775,1),(804,1),(830,1),(887,1),(928,2)):
        r=half+1
        b.fill(1832,69,z-half,1832,73,z+half,'air')
        for s in (-1,1):
            v=z+r*s
            b.fill(1831,69,v,1832,69,v,'smooth_stone')
            b.fill(1831,70,v,1832,73,v,'stripped_mangrove_log')
            b.fill(1830,73,v,1833,73,v,'dark_oak_log[axis=x]')
            b.fill(1830,72,v,1831,72,v,'dark_oak_slab[type=top]')
            # 门扇退在柱外侧，夹道不设碰头的门槛。
            if v+s not in (778,833):
                b.fill(1831,70,v+s,1831,72,v+s,'mangrove_planks')
        b.fill(1831,73,z-r,1831,73,z+r,'dark_oak_log[axis=z]')
        b.fill(1832,73,z-r,1832,73,z+r,'dark_oak_log[axis=z]')
        b.fill(1830,74,z-r-1,1833,74,z+r+1,'dark_prismarine_slab')
        b.fill(1831,74,z-r,1832,74,z+r,'dark_prismarine')
        # 山尖处实瓦收口，墙心上不能由下半片瓦托起整条脊。
        for end in (z-r-1,z+r+1):
            b.set(1832,74,end,'dark_prismarine')
        b.fill(1831,75,z-r,1831,75,z+r,'dark_prismarine_slab')
        b.set(1830,74,z,'dark_prismarine')
        b.set(1830,73,z,'lantern[hanging=true]')

    # 旧铺面在两院界下穿过，南门保留五格（连镶边），北、中两段在夹道内折向近门。
    # 只为便门、转折及西后门外的两级踏步接石，顶面仍是原地坪。
    for z in (804,830,887):
        b.fill(1830,68,z-1,1833,68,z+1,'andesite')
        b.fill(1832,68,z-1,1832,68,z+1,'polished_andesite')
    for lo,hi in ((770,773),(830,833)):
        b.fill(1833,68,lo,1834,68,hi,'andesite')
    b.fill(1843,68,770,1845,68,773,'polished_andesite')

    # 普福宫后垣左右各一小框。沿旧开间抱住门边，门心脚高、檐底及两侧阶不动。
    for x in (1844,1908):
        for a in (x-2,x+2):
            b.fill(a,69,770,a,69,771,'smooth_stone')
            b.fill(a,70,770,a,72,771,'stripped_mangrove_log')
            b.fill(a,73,769,a,73,772,'dark_oak_log[axis=z]')
            b.fill(a,74,769,a,74,772,'dark_prismarine_slab')
            b.set(a,74,771,'dark_prismarine')
            b.set(a,75,771,'dark_prismarine_slab')
        for dx in (-1,1):
            b.set(x+dx,73,770,'dark_oak_log[axis=x]')
            b.set(x+dx,74,770,'dark_prismarine_slab')


def sravasti_west189(A, low, ox=0, oz=0, book=None):
    """图128西路。单线按短界，南折让开广场原铺面，屋后通道不砌实。"""
    from blockstates import sid, string
    edits = {}

    def put(x, y, z, before, new):
        p = x, y, z
        old = int(A[z-oz, y-low, x-ox])
        if old == sid(new):
            return
        if old != sid(before) or p in edits:
            raise ValueError(('舍卫城西夹道原格已变', p, string(old)))
        edits[p] = old, int(sid(new))

    brick = 'stone_bricks'
    wood = 'stripped_spruce_log'
    stone = 'polished_andesite'
    bx = 'dark_oak_log[axis=x]'
    bz = 'dark_oak_log[axis=z]'
    green = 'dark_prismarine'
    gray = 'deepslate_tiles'
    cap = 'deepslate_tile_slab'
    grass = 'grass_block[snowy=false]'

    # 五处纵门。外柱原来顶端缺半格，角瓦下两片下半板也隔半格。
    # 一、三门的南梢已压横墙，不加第二层挑瓦，不立门扇。
    for z in (775, 804, 830, 887, 928):
        r = 3 if z == 928 else 2
        for s in (-1, 1):
            v = z + s*r
            put(1831, 72, v, 'dark_oak_slab[type=top]', 'stripped_mangrove_log')
            if v+s not in (778, 833):
                put(1831, 73, v+s, 'air', bz)
                put(1831, 74, v+s, 'dark_prismarine_slab', green)

    # 横界与五个框分属两列。保留北口原砖和中段横甬道，仅在门下接脚。
    for z in (778, 809, 833, 871, 903):
        for x in (1825, 1829):
            put(x, 69, z, 'stripped_dark_oak_log', stone)
        for x in range(1825, 1830):
            put(x, 73, z, gray, bx)
        for x in range(1826, 1829):
            for t in range(z-1, z+2):
                if t in (777, 778, 834):
                    continue
                put(x, 68, t, grass, stone if t == z else 'andesite')

    # 南端小框外一短横向西再折南。拟作贴门北的短墙，不把大段纵墙挪弯。
    def screen(x, z, use_plinth=False):
        if not use_plinth:
            put(x, 69, z, 'air', brick)
        put(x, 70, z, 'air', 'light_gray_terracotta')
        for y in (71, 72):
            put(x, y, z, 'air', 'white_terracotta')
        put(x, 73, z, 'air', gray)
        put(x, 74, z, 'air', gray if x == 1831 else cap)

    for x in range(1827, 1832):
        screen(x, 923)
    for z in (924, 925):
        screen(1827, z)
    for x in (1828, 1829, 1830):
        for z in (924, 925):
            put(x, 68, z, grass, 'andesite')

    # 叠石以南，南横房西北山角和城脚间的小方界。
    # 只取横笔与一段垂直短边。余两格朝东与房后相通，不作新屋。
    for x in range(1799, 1804):
        screen(x, 907, use_plinth=(x == 1803))
    for x in range(1799, 1803):
        put(x, 68, 906, grass, 'andesite')
    for z in (904, 905):
        put(1804, 68, z, grass, stone)
    put(1804, 70, 906, 'air', stone)
    for y in (71, 72):
        put(1804, y, 906, 'air', wood)

    # 北二南一，三间每面四柱。柱头承原挑木，保留檐前后阶、退窗与后廊。
    for z in (795, 819, 912):
        for side in (-1, 1):
            for x in (1804, 1810, 1816, 1822):
                put(x, 73, z+5*side, 'spruce_planks', wood)
                put(x, 74, z+6*side, 'spruce_planks', bz)

    # 曲尺房东山投影抵纵界。用檐下短梁接墙，不在两格屋背路里竖门槛。
    for z in (945, 951):
        for x in (1830, 1831):
            put(x, 74, z, 'air', bx)
    for z in range(945, 952):
        if z not in (945, 951):
            put(1830, 74, z, 'air', bz)
        put(1830, 75, z, 'air', gray if z in (945, 951) else cap)

    for (x, y, z), (old, new) in edits.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(edits)


def _west_compartments(b):
    """图128西路，北二座，南一座，西南有曲尺列格，间以横墙。"""
    for z in (795,819,912):
        hall(b,1813,69,z,19,11,bays=3,style='service',roof='gable',
             base=1,overhang=2,interior=False)
        # 三大格四周窄格。作退进一排的槛窗，沿柱底留步，户向及木色拟。
        for sign in (-1,1):
            a = z+5*sign
            for i in range(-8,9):
                if i in (-3,3):
                    continue
                b.fill(1813+i,70,a,1813+i,73,a,'air')
                if abs(i)>1:
                    b.fill(1813+i,70,a-2*sign,1813+i,73,a-2*sign,'spruce_planks')
                    if abs(i)>3 and abs(i)!=6:
                        b.fill(1813+i,71,a-2*sign,1813+i,72,a-2*sign,'white_stained_glass_pane')
                    if abs(i)>3:
                        b.set(1813+i,73,a-2*sign,'spruce_fence')
            for i in (-3,3):
                b.fill(1813+i,70,a-2*sign,1813+i,74,a-2*sign,'stripped_spruce_log')
            b.fill(1805,74,a-2*sign,1821,74,a-2*sign,'dark_oak_log[axis=x]')
            b.fill(1813+7*sign,70,z-2,1813+7*sign,70,z+2,'spruce_slab[type=top]')
            b.set(1813+7*sign,70,z,'spruce_planks')
            b.set(1813+7*sign,71,z,'lantern')
    # 城墙西南角两列短房。用四间接一段三间，交接处不设虚构的佛台。
    hall(b,1805,69,942,19,9,bays=3,style='service',facing='e',
         base=1,roof='gable',overhang=1,interior=False)
    from timber import _Frame, _roof
    t = _Frame(b,1819,948,'n')
    t.f(-10,69,-3,10,69,3,'spruce_planks')
    t.f(-10,70,-3,10,74,-3,'white_terracotta')
    t.f(-10,70,-3,-10,74,3,'white_terracotta')
    t.f(10,70,-3,10,74,3,'white_terracotta')
    for x in (-10,-5,0,5,10):
        for v in (-3,3):
            t.f(x,70,v,x,74,v,'stripped_spruce_log')
        t.f(x,75,-3,x,75,3,'spruce_log[axis=z]')
    for x in (-8,-7,-3,-2,2,3,7,8):
        if x in (-3,-2,2,3):
            t.s(x,69,4,'stone_brick_stairs[facing=south]')
        else:
            t.s(x,70,3,'dark_oak_planks')
            t.f(x,71,3,x,73,3,'white_stained_glass_pane')
    for x in (-9,-6,-4,-1,1,4,6,9):
        t.f(x,70,3,x,73,3,'spruce_planks')
    t.f(-10,74,3,10,74,3,'dark_oak_log[axis=x]')
    t.f(-10,75,3,10,75,3,'spruce_log[axis=x]')
    t.f(-10,75,-3,10,75,-3,'spruce_log[axis=x]')
    _roof(t,75,21,7,1,'gable','gray','service',(-10,-5,0,5,10))
    # 横墙和端门据留空关系推配。西墙折台下不穿洞。
    for z in (778,809,833,871,903):
        wall(b,1799,69,z,1831,z,color='white',height=5)
        b.fill(1826,69,z,1828,72,z,'air')
        for u in (1825,1829):
            b.fill(u,69,z,u,72,z,'stripped_dark_oak_log')
    # 南院西边连笔的石带，不侵占东侧直路。
    for j,row in enumerate(('......1232221..234321.122','...123453211.233456422331',
                            '..23465433..1334567543321','..1233432112344433332121',
                            '....1221...123321..12....')):
        for n,c in enumerate(row):
            if c=='.':
                continue
            x,z,h = 1799+j,873+n,int(c)
            if h>1:
                b.fill(x,69,z,x,67+h,z,'tuff' if n%3 else 'stone')
            b.set(x,68+h,z,'andesite' if (n+j)%3 else 'andesite_slab')


def _yueji_turn166(b):
    """舍卫城东路。图128南界、西山与转廊，沿原小门接台，不改亭额和水界。"""
    # 东路西界至南城脚，接旧墙 Z928。横屋歇山在墙脊以上，不切翘角。
    b.fill(1920,69,929,1920,69,953,'stone_bricks')
    b.fill(1920,70,929,1920,74,953,'red_terracotta')
    b.fill(1920,75,929,1920,75,953,'dark_prismarine')
    b.fill(1920,76,929,1920,76,953,'dark_prismarine_slab')
    for x in (1919,1921):
        b.fill(x,75,929,x,75,953,'dark_prismarine_slab')

    # 院内外高差一格。旧口北半对准廊端柱间，旧横道在墙前转北。
    # 开口沿用旧稿，框、槛石与西踏的细部为推拟，不增穿墙口。
    for z in (917,923):
        b.fill(1920,70,z,1920,72,z,'stripped_spruce_log')
    b.fill(1920,73,917,1920,73,923,'dark_oak_log[axis=z]')
    b.fill(1918,68,919,1919,68,926,'andesite')
    b.fill(1918,68,918,1925,68,919,'andesite')
    b.fill(1920,68,918,1920,68,922,'polished_andesite')
    b.set(1925,69,918,'stone_brick_slab')
    # 湛然室南小门两侧，墙梢向北搭到厢房角柱，既有台明通道下净两格。
    for x in (1928,1945):
        b.set(x,72,864,'dark_oak_log[axis=z]')
        b.set(x,73,864,'deepslate_tile_slab')

    # 回廊之西两段石影在图128、故宫书00005462中均可辨。顺既有两级岸脚
    # 置石，墙内留两格，亭西观额位前留出视口。组数以外的石形和高度均推拟。
    for z0, rows in (
        (886, ('21','331','4521','343','2431',' 221',' 341','3542','2431','132',' 1')),
        (908, (' 12','1331','2542','3453','2331','241','12')),
    ):
        for j,row in enumerate(rows):
            z = z0+j
            for k,ch in enumerate(row):
                if ch == ' ':
                    continue
                x = 1923+k
                low = 67 if k >= 2 and z <= 912 else 68
                top = 68+int(ch)
                b.fill(x,low,z,x,top-1,z,('andesite','tuff','stone')[(j//2+k//2)%3])
                b.set(x,top,z,'andesite_slab' if (k+j)%4 == 1 else 'stone')
                if (z+2*k)%5 == 0:
                    b.set(x,top-1,z,'mossy_cobblestone')


def _zhanran_court(b):
    """图128东路。北二房，南院北屋、相向双翼及南垣。室名随原东路书室。"""
    _sravasti_east_rooms(b)
    # 小院三面。北屋长条内分三格，南向。湛然额、左供右读沿用旧稿。
    hall(b,1936,69,843,21,9,bays=3,style='study',roof='gable',
         base=1,h=8,overhang=2,interior=False)
    _tablet(b,1936,75,847,'湛然')
    b.fill(1934,70,839,1938,75,839,'white_terracotta')
    b.fill(1934,69,837,1938,69,837,'air')
    _altar(b,1931,841,70,1)
    b.fill(1939,70,840,1944,73,840,'bookshelf')
    b.fill(1939,74,840,1944,74,840,'spruce_slab')
    b.fill(1939,70,844,1943,70,844,'spruce_planks')
    b.set(1940,71,844,'white_carpet')
    b.set(1943,71,844,'flower_pot')
    b.set(1941,70,842,'spruce_stairs[facing=north]')
    # 东西屋各作三间，前檐向院，后檐闭合。各南端在穿堂两旁收墙。
    for x,s in ((1925,1),(1948,-1)):
        hall(b,x,69,856,15,9,bays=3,style='study',facing='e' if s>0 else 'w',
             roof='gable',base=1,h=7,overhang=2,interior=False)
        b.fill(x-s*4,70,854,x-s*4,74,858,'white_terracotta')
        b.fill(x-s*4,70,854,x-s*4,70,858,'stone_bricks')
        b.fill(x-s*6,69,854,x-s*6,69,858,'air' if s==1 else 'stone_bricks')
        for v in (852,860):
            b.fill(x-s*3,70,v-1,x-s*3,70,v+1,'dark_oak_slab[type=top]')
            b.set(x-s*3,70,v,'spruce_planks')
            b.set(x-s*3,71,v,'lantern')
        b.fill(x+s*4,69,848,x+s*4,74,848,'stripped_spruce_log')
        b.fill(x+s*4,74,847,x+s*4,74,849,'dark_oak_log[axis=z]')
    # 留明间出入，南门不题额。图上线脚只足以定门位。
    for u,v in ((1928,1933),(1939,1945)):
        wall(b,u,69,865,v,865,height=4)
    b.fill(1933,68,863,1939,68,867,'polished_andesite')
    for u in (1933,1939):
        b.fill(u,69,865,u,73,865,'stripped_mangrove_log')
    b.fill(1933,73,865,1939,73,865,'dark_oak_log[axis=x]')
    b.fill(1932,74,864,1940,74,866,'deepslate_tile_slab')
    b.fill(1932,74,865,1940,74,865,'polished_deepslate')
    # 图上西南有斜折，横接后沿亭边转南。借原木桥承廊，不向水下添基础。
    gallery(b,1923,68,866,1928,873,width=3,tile='gray')
    gallery(b,1928,68,873,1938,873,width=3,tile='gray')
    gallery(b,1938,68,873,1938,879,width=3,tile='gray')
    b.fill(1931,68,849,1942,68,863,'stone_bricks')
    b.fill(1935,68,849,1937,68,864,'polished_andesite')
    for z in range(880,897):
        b.fill(1936,74,z,1940,74,z,'deepslate_tiles')
        b.set(1938,75,z,'polished_deepslate_slab')
        for x in (1936,1940):
            b.set(x,73,z,'dark_oak_log[axis=z]')
            b.set(x+(-1 if x==1936 else 1),74,z,'deepslate_tile_slab')
            if z%8==0:
                b.fill(x,69,z,x,72,z,'stripped_mangrove_log')
        if z%8==0:
            b.fill(1936,73,z,1940,73,z,'dark_oak_log[axis=x]')
            b.set(1938,72,z,'lantern[hanging=true]')
    # 小园南端另有三宽格横屋，见图128及张宝成复原图。未题名。
    # 旧石群保留水下石脚，台下空隙仍通水，南面越过石带入院。
    b.fill(1922,69,924,1936,79,932,'air')
    b.fill(1921,68,920,1939,68,932,'dark_oak_planks')
    b.fill(1921,68,932,1939,68,932,'stone_bricks')
    b.fill(1921,68,920,1921,68,932,'stone_bricks')
    b.fill(1926,68,933,1934,68,934,'stone_bricks')
    hall(b,1930,69,926,17,11,bays=3,style='garden',roof='xie',
         base=1,h=8,tile='gray',overhang=2,interior=False)
    # 南转廊在屋北檐前，保留平接。两侧靠窗槛处不设像龛。
    b.fill(1928,69,919,1932,69,920,'polished_andesite')
    for x in (1925,1935):
        b.fill(x,77,922,x,77,930,'stripped_dark_oak_log[axis=z]')
        b.set(x,76,926,'lantern[hanging=true]')
    # 图上横屋南，两侧石带向内勾回，中间留空。峰高和咬接拟意。
    for x,z,dx,dz,rows in (
        (1922,937,0,1,('112321..1234','122442.13222','.12321133211')),
        (1945,933,0,1,('.1212221.1232114','1243322.12553222','..1211..14321121')),
        (1934,947,1,0,('.112221..12333','12234321122342','...12323211221'))):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=='.':
                    continue
                u,v=x+i*dx+j*dz,z+i*dz+j*dx
                h=int(c)
                if h>1:
                    b.fill(u,69,v,u,67+h,v,'andesite' if i%3 else 'tuff')
                b.set(u,68+h,v,'stone_slab' if (i+2*j)%3==0 else 'stone')


def _city_precinct(b):
    _sravasti_shrine(b)
    _sravasti_south(b)
    _sravasti_corner_rows(b)
    _sravasti_north(b)
    _sravasti_outer130(b)
    _sravasti_links(b)
    # 东路北段以横墙收成小院，为南北通行在墙端开便门。
    # 图128北院双横界直抵城垣。东城墙心553，向内两格到X1954。
    # 只接原墙末端X1953，保留西侧三格便门和全段雉堞。
    west, east, door = 544, 552.25, 545.25
    for v in (480.75, 496):
        _wall(b, (west, v), (east, v), color='red', tile='green')
        a, c = P(door, v)
        b.fill(a - 1, 69, c, a + 1, 72, c, 'air')


def _sravasti_north_water134(b):
    """北濠在最胜阁前收腰。图128、故宫书00005462和朱强总图合定，桥身作概括。"""
    # 西口接上下两条错位的旧汊。只补两水头间的缺段，不改原水线外的河身。
    banks = ((1724,674,688),(1733,673,690),(1746,673,690),
             (1755,673,694),(1766,674,693),(1774,675,690),
             (1801,676,691),(1806,676,694),(1823,676,694),
             (1828,676,691),(1840,676,691),(1846,676,693),
             (1876,676,693),(1915,676,693),(1921,676,690),
             (1955,675,690),(1960,675,694),(1985,674,694),(1997,673,698))
    for (a,n,s),(c,u,v) in zip(banks,banks[1:]):
        for x in range(a,c):
            f = (x-a)/(c-a)
            b.water(x,round(n+f*(u-n)),x,round(s+f*(v-s)))

    # 西北四间房西山至内院折墙。保留西角对屋之间的巷口和城边回路。
    for y,mat in enumerate(('stone_bricks','polished_deepslate','white_terracotta',
                            'white_terracotta','deepslate_tile_slab'),69):
        b.fill(1796,y,723,1802 if y==69 else 1803,y,723,mat)
        b.fill(1796,y,724,1796,y,733,mat)

    # 台沿原为安山岩，单独试装时也托住墙端。
    if not b.get(1803,69,723):
        b.set(1803,69,723,'andesite')

    # 岸口外宽、中收，木梁下留通水孔；两端各三次起步，不垫长堤。
    x = 1876
    for bank,d,face in ((675,-1,'south'),(694,1,'north')):
        for j,w in enumerate((4,5,6,7,7,7,7)):
            z = bank+d*j
            y = 71-j//2
            b.fill(x-w,63 if not j else 67,z,x+w,68,z,'stone_bricks')
            if y>68:
                b.fill(x-w,68,z,x+w,y-1,z,'stone_bricks')
            mat = 'polished_andesite' if j%2==0 else 'stone_brick_stairs[facing='+face+']'
            b.fill(x-w+1,y,z,x+w-1,y,z,mat)
            for k in (-1,1):
                a = x+k*w
                b.set(a,y,z,'smooth_stone')
                if j==6:
                    continue
                b.set(a,y+1,z,'stone_brick_wall')
                if j in (0,2,4):
                    b.set(a,y+2,z,'smooth_stone_slab')
                if j<=3:
                    b.set(a-k,y,z,'smooth_stone')
                    b.set(a-k,y+1,z,'stone_brick_wall')

    for z in range(676,694):
        b.fill(x-3,71,z,x+3,71,z,'spruce_planks')
        for u in (-3,0,3):
            b.set(x+u,70,z,'dark_oak_log[axis=z]')
        for k in (-1,1):
            a = x+3*k
            b.set(a,71,z,'dark_oak_log[axis=z]')
            b.set(a,72,z,'spruce_fence')
            if z in (676,681,688,693):
                b.set(a,72,z,'stripped_spruce_log')
                b.set(a,73,z,'dark_oak_slab')
    for z in (681,688):
        b.fill(x-3,69,z,x+3,69,z,'dark_oak_log[axis=x]')
        for a in (x-3,x+3):
            b.fill(a,62,z,a,68,z,'spruce_log')

    # 北桥头对着含韵斋东侧的横道。沿山肩小径抬一级，俯身向北落回横道。
    for z in range(640,669):
        for i in range(1875,1878):
            m='coarse_dirt'if (z+i)%4==0 else'gravel'
            b.set(i,68,z,'dirt'if 646<=z<=665 else m)
            if 646<=z<=665:
                b.set(i,69,z,'andesite_slab'if z in (646,665)else m)
    # 角屋夹巷接四间房背水一侧。坡脚作两段略高的砂土路，留出原登记脚位。
    for i in range(1783,1875):
        step = {1788:'east', 1807:'west', 1825:'east', 1841:'west'}.get(i)
        raised = 1788<=i<=1807 or 1825<=i<=1841
        for z in range(715,718):
            paving = 'coarse_dirt' if (i*13+z*5+i//4)%7<2 else 'gravel'
            b.set(i,68,z,'dirt' if raised else paving)
            if raised:
                b.set(i,69,z,'andesite_stairs[facing='+step+']' if step else paving)
    # 南桥头通向北门。阁前独立扁框不辨高度，仅作与路面齐平的石边。
    b.fill(1875,68,701,1877,68,715,'gravel')
    b.fill(1773,68,716,1782,68,716,'coarse_dirt')
    # 由背街高处下到西墙脚。南向明间仍从四间房东头绕入。
    b.fill(1793,69,718,1795,69,718,'andesite_stairs[facing=north]')
    # 墙外散水与屋东土径各沿墙根收口，不向城垣或院墙开门。
    b.fill(1795,68,723,1795,68,747,'andesite')
    b.fill(1822,68,718,1822,68,732,'coarse_dirt')
    b.fill(1798,68,732,1821,68,732,'coarse_dirt')
    b.fill(1798,68,724,1798,68,731,'coarse_dirt')
    b.set(1875,68,716,'coarse_dirt')
    b.set(1877,68,716,'coarse_dirt')
    b.fill(1875,68,717,1877,68,731,'gravel')
    b.fill(1869,68,727,1883,68,729,'stone_bricks')
    b.fill(1870,68,728,1882,68,728,'polished_andesite')


def _sravasti_east_lane159(b):
    """样1704与书00005462的东双界。内垣收三院横墙，外垣仍属东路。"""
    tile, cap = 'dark_prismarine', 'dark_prismarine_slab'
    # 只退掉旧横墙伸入夹道的两格及其滴水，东路北院横墙不改。
    for z in (771,822,878,916):
        b.fill(1918,69,z,1919,74,z,'air')
        for k in (z-1,z+1):
            b.fill(1918,73,k,1919,73,k,'air')
        if z != 771:
            b.fill(1920,73,z,1920,74,z,'red_terracotta')
            b.set(1919,75,z,cap)
    b.fill(1919,73,771,1919,73,772,cap)
    # 贴东配殿山脚的十三格保留台明，西滴水让出山墙。旧横口与东路门同轴。
    for z in range(771,917):
        seat = 778 <= z <= 790
        if 803 <= z <= 805:
            continue
        if not seat:
            b.set(1917,69,z,'stone_bricks')
        b.fill(1917,71 if seat else 70,z,1917,72,z,'red_terracotta')
        b.set(1917,73,z,tile)
        b.set(1917,74,z,cap)
        # 除贴山及横墙收头外，滴水只向院内，夹道上留一线露天。
        if seat or z in (771,822,878,916):
            b.set(1918,73,z,cap)
        else:
            b.set(1916,73,z,cap)
    # 两路间原有通道在 Z804。内垣只留直口，不加扇或另起门楼。
    for z in (802,806):
        b.set(1917,69,z,'smooth_stone')
        b.fill(1917,70,z,1917,72,z,'stripped_mangrove_log')
    b.fill(1917,73,802,1917,73,806,'dark_oak_log[axis=z]')
    b.fill(1917,74,802,1917,74,806,tile)
    b.fill(1917,75,802,1917,75,806,cap)
    for x in (1916,1918):
        b.fill(x,74,802,x,74,806,cap)
    for z in (801,807):
        b.set(1917,74,z,tile)
    # 湛然室西翼南台明高出月洞外地坪一格，两头各削半踏。不开后墙。
    b.set(1920,69,864,'stone_stairs[facing=east]')
    b.set(1930,69,864,'stone_stairs[facing=west]')
    # 只在转角、门下和踏道口收石，过旧横路保留原铺。
    for a,c in ((768,773),(802,806),(819,825),(875,881),(914,918)):
        b.fill(1918,68,a,1919,68,c,'andesite')
    b.fill(1912,68,803,1922,68,805,'andesite')
    for x in (1917,1920):
        b.fill(x,68,803,x,68,805,'polished_andesite')


def _sravasti_step_ends159(b):
    """只给已有东出小月台与北阁上层的踏步收边。垂带的材料及尺寸拟。"""
    # 由三世佛殿月台原栏末向东下两级，两带间仍净五格。
    for z in (848,854):
        b.set(1814,80,z,'stone_bricks')
        b.set(1814,81,z,'smooth_stone')
        b.set(1814,82,z,'smooth_quartz_slab')
        b.set(1815,80,z,'smooth_stone')
        b.set(1815,81,z,'smooth_quartz_slab')
    # 最胜阁明间对南北两面短阶，东西各一窄阶。均在城台顶面上。
    for s in (-1,1):
        for k in (-1,1):
            for x,z in ((1876+3*k,753+12*s),(1876+13*s,753+2*k)):
                b.set(x,80,z,'smooth_stone')
                b.set(x,81,z,'smooth_stone_slab')


def _city(b):
    """舍卫城，图128中、东、西三路。以图7·43城垣为尺度。"""
    _land(b, 510.5, 475, 544, 529)
    _land(b, 544, 475, 554, 508)
    _land(b, 544, 522, 554, 529)
    _path(b, (533, 472), (533, 535), width=9, paving='polished_andesite')
    for v in (482, 497, 520):
        _path(b, (515, v), (550, v))
    # 墙身带雉堞，门洞逐层内收。北台两侧长阶，南门两侧短阶。
    xa, za = P(513, 477)
    xb, zb = P(553, 527)
    for x in (xa, xb):
        b.fill(x - 2, 69, za, x + 2, 79, zb, 'stone_bricks')
        for z in range(za, zb + 1):
            if (z - za) % 4 < 2:
                b.fill(
                    x + (2 if x == xb else -2), 80, z, x + (2 if x == xb else -2), 81, z, 'stone_bricks'
                )
    for z, side in ((za, 1), (zb, -1)):
        b.fill(xa - 2, 69, z - 2, xb + 2, 79, z + 2, 'stone_bricks')
        for x in range(xa, xb + 1, 4):
            b.fill(x, 80, z - side * 2, x + 1, 81, z - side * 2, 'stone_bricks')
        if side > 0:
            _most_victorious(b)
            continue
        _sravasti_gatehouse(b)
    # 东城外沿垛脚在两角回转，凸台留原来通道。两条朱墙的端头由总装保留。
    for start,end in ((754,866),(882,958)):
        b.fill(1958,80,start,1958,80,end,'stone_bricks')
    for z in (867,881):
        b.fill(1958,80,z,1964,80,z,'stone_bricks')
    b.fill(1964,80,868,1964,80,880,'stone_bricks')
    for z in (754,958):
        b.fill(1900 if z==754 else 1897,80,z,1958,80,z,'stone_bricks')
        b.set(1958,81,z,'stone_bricks')
    b.fill(1794,80,958,1855,80,958,'stone_bricks')
    # 东路沿旧，西路两重界墙见 _sravasti_enclosures140。
    _wall(b, (544, 482), (544, 520), color='red', height=7, tile='green')
    for v in (489, 504, 518):
        x,z = P(544,v)
        b.fill(x,69,z-2,x,73,z+2,'air')
    _sravasti_crosswalls(b)
    _sravasti_inner_gate(b)
    _sravasti_inner_hall(b,872,10)
    _sravasti_inner_hall(b,828,8)
    # 《圆明园景物记略》记城中用斗栱，仅安佑宫正殿庑顶。中路改取歇山。
    v, w, d = 484, 33, 19
    _hall(b, 533, v, w, d, 5, 'temple', roof='xie', tile='green', base=3, h=12, o=3, interior=False)
    x, z = P(533, v)
    # 后檐外可绕道进入下一院，侧门位于东西山墙。
    _altar(b, x, z - d // 2 + 4, 72)
    for sign in (-1, 1):
        a = x + sign * (w // 2)
        b.fill(a, 72, z - 2, a, 76, z + 2, 'air')
        for step in range(1, 4):
            i = a + sign * (step + 1)
            b.fill(i, 69, z - 2, i, 72 - step, z + 2, 'stone_bricks')
            b.fill(
                i,
                72 - step,
                z - 2,
                i,
                72 - step,
                z + 2,
                'stone_brick_stairs[facing=' + ('east' if sign < 0 else 'west') + ']',
            )
    for u in (525, 541):
        for v, w in ((512, 29), (500, 19)):
            _hall(b, u, v, w, 11, 5 if w > 21 else 3, 'temple', 'e' if u < 533 else 'w', tile='green')
        # 图128，普福宫两旁配殿朝南，转廊南折，在主殿侧阶旁留路。
        j = 529 if u < 533 else 537
        _col(b, (u, 485.5), (u, 492), (j, 492), tile='green')
        x, z = P(u, 484)
        _sravasti_wing_frame(b, x)
        # 全城收存佛像的记述未定两翼所奉。背屏前留无题素案，原两盏灯不移。
        for v in (z-3, z-2):
            b.fill(x-2, 71, v, x+2, 71, v, 'dark_oak_slab[type=top]')
        for s in (-1, 1):
            b.set(x+2*s, 71, z-3, 'stripped_spruce_log')
            b.set(x+2*s, 71, z-1, 'stripped_spruce_log')
            b.set(x+2*s, 72, z-1, 'lantern')
    # 西路三世佛殿、附房，东路湛然室、悦霁亭和叠石。
    _west_compartments(b)
    _three_ages(b)
    _water(b, 546, 510, 551, 521)
    _piles(b, 546.5, 512, 550.5, 516)
    _ting(b, 548.5, 514, 13, 6, 'green')
    _bridge(b, 548.5, 508, 548.5, 512, width=5, rise=0, quay=False)
    x, z = P(548.5, 514)
    b.fill(x + 3, 70, z - 2, x + 3, 70, z + 2, 'spruce_stairs[facing=east]')
    # 亭西单柱直抵枋下。黑额落在柱头这一列，给五格题面让出整行。
    b.fill(x - 6, 74, z - 2, x - 6, 74, z + 2, 'dark_oak_log[axis=z]')
    b.fill(x - 7, 74, z - 2, x - 7, 74, z + 2, 'polished_blackstone')
    b.plaque(x - 8, 74, z, '悅霽亭', facing='west')
    _piles(b, 547.75, 516, 549, 518)
    _piles(b, 546, 517, 547.75, 518)
    _col(b, (548.5, 516.25), (548.5, 517.5), (545.5, 517.5), width=3, tile='green')
    _rock(b, 546, 520, 4, 710)
    _rock(b, 550, 518, 3, 711)
    _city_precinct(b)
    _city_details(b)
    _zhanran_court(b)
    _sravasti_enclosures140(b)
    _sravasti_east_lane159(b)
    _yueji_turn166(b)
    _sravasti_step_ends159(b)
    _sravasti_north_water134(b)
    _point(b, '舍卫城', 533, 522)


def _market_fittings(pt, box, back, r, kind, upper, face):
    """店内留出顾客、掌柜与背街运货的路线。货位、器具和各铺分配为推演。"""
    # 此处只处理穿堂以北的两开间小铺。街尾两座另见 _end_pair。
    if r <= 5:
        box(1,70,-r+1,back-1,70,-r+1,'dark_oak_planks')
        if kind == 'utensil':
            for i in (1, 3, back-1):
                pt(i,71,-r+1,'flower_pot')
            pt(1,71,-1,'blue_glazed_terracotta[facing=south]')
            pt(1,70,-1,'stripped_spruce_log')
        elif kind == 'account':
            pt(2,71,-r+1,'lectern[facing=south]')
            box(back-1,70,-r+2,back-1,72,-1,'bookshelf')
            pt(2,70,-1,'spruce_stairs[facing=south]')
        else:
            box(1,71,-r+1,3,71,-r+1,'barrel[facing=up]')
            pt(back-1,70,-1,'cauldron')
        return

    # 纵深较大的房屋设独立后间。入口两边留透格，把成捆货物放在靠墙处。
    cut = back - 4 if back >= 12 else back
    if cut < back:
        box(cut,70,-r+1,cut,75,r-1,'spruce_planks')
        box(cut,70,-1,cut,73,1,'air')
        for k in (-r+2,-3,3,r-2):
            box(cut,72,k,cut,73,k,'dark_oak_fence')
        box(back-1,70,-r+1,back-1,71,-3,'barrel[facing=' + face + ']')
        if not upper:
            box(cut+1,70,r-1,back-1,70,r-1,'spruce_planks')
            pt(cut+2,71,r-1,'flower_pot')
        pt(cut,73,0,'lantern[hanging=true]')

    # 《名家眼中的圆明园》文件248页载荤素铺。炉、案、贮水缸、食座属表现性配置。
    if kind in ('kitchen','food','tea','refresh'):
        if kind in ('kitchen','food'):
            box(1,70,-r+1,cut-1,70,-r+1,'bricks')
            box(1,70,-3,cut-3,70,-3,'stripped_spruce_log[axis=x]')
            for i in (2,cut-3):
                pt(i,70,-r+1,'smoker[facing=south]' if i == 2 else 'furnace[facing=south]')
                pt(i,71,-r+1,'cauldron')
            pt(cut-1,70,-r+2,'water_cauldron[level=3]')
            pt(2,71,-3,'flower_pot')
            pt(4,71,-3,'pumpkin')
            box(2,74,-r+2,cut-3,74,-r+2,'spruce_log[axis=x]')
            for i in (2,cut-3):
                pt(i,74,-r+1,'spruce_planks')
                pt(i,73,-r+2,'iron_bars')
            if kind == 'kitchen':
                box(2,70,4,cut-2,70,4,'dark_oak_planks')
                for i in range(2,cut-1,3):
                    pt(i,71,4,'flower_pot')
                    for j,f in ((3,'north'),(5,'south')):
                        pt(i,70,j,'spruce_stairs[facing=' + f + ']')
            else:
                box(1,70,3,1,70,6,'spruce_slab')
                box(cut-1,70,4,cut-1,71,6,'barrel[facing=' + face + ']')
        else:
            # 饮铺有两种进深，靠桥者供候客，沿北街者在阁下备饮。
            box(1,70,-r+1,1,70,-3,'dark_oak_planks')
            pt(1,71,-4,'flower_pot')
            pt(3,70,-r+1,'water_cauldron[level=3]')
            pt(4,70,-r+1,'furnace[facing=south]')
            box(cut-2,70,-r+1,cut-2,70,-3,'spruce_planks')
            pt(cut-2,71,-3,'flower_pot')
            for i in range(2,cut-2,4):
                box(i,70,3,i,70,4,'spruce_planks')
                pt(i,71,3,'flower_pot')
                pt(i-1,70,3,'spruce_stairs[facing=' + face + ']')
                pt(i+1,70,3,'spruce_stairs[facing=' + ('west' if face == 'east' else 'east') + ']')
            if kind == 'tea':
                box(1,70,6,cut-1,70,6,'dark_oak_slab')
    elif kind in ('cloth','length','rolls'):
        bolts = ('white','light_blue','green','yellow','pink','cyan','red')
        for i in range(1,cut):
            if i in (1,cut-1) or i % 4 == 0:
                box(i,70,-r+1,i,74,-r+1,'stripped_spruce_log')
            else:
                pt(i,70,-r+1,'spruce_planks')
                pt(i,71,-r+1,bolts[i % 7] + '_wool')
                pt(i,72,-r+1,'spruce_slab[type=top]')
                pt(i,73,-r+1,bolts[(i+3) % 7] + '_wool')
                pt(i,74,-r+1,'spruce_slab')
        if kind == 'cloth':
            box(1,70,-3,cut-2,70,-3,'stripped_spruce_log[axis=x]')
            box(1,71,-3,cut-3,71,-3,'cyan_carpet')
            box(2,74,-4,5,74,-4,'dark_oak_log[axis=x]')
            for i in (2,5):
                box(i,74,-r+1,i,74,-5,'dark_oak_log[axis=z]')
            box(3,72,-4,3,73,-4,'white_wool')
            pt(4,73,-4,'red_wool')
            pt(3,70,3,'loom')
        elif kind == 'length':
            box(2,70,3,cut-1,70,4,'spruce_planks')
            box(2,71,3,cut-2,71,4,'red_carpet')
            box(cut-1,71,3,cut-1,71,4,'red_wool')
            box(1,70,-5,1,72,-4,'white_wool')
        else:
            for i,c in enumerate(('pink','green','blue'),2):
                box(i,70,4,i,70,6,c + '_wool')
            box(2,71,5,3,71,6,'white_wool')
    elif kind in ('book','desk','ledger'):
        # 书架、展卷案及点收货物的簿案。未据此命名商号。
        box(1,70,-r+1,cut-1,73,-r+1,'bookshelf')
        box(2,70,-3,cut-2,70,-3,'spruce_planks')
        pt(3,71,-3,'lectern[facing=south]')
        if kind == 'book':
            box(2,70,r-1,cut-1,73,r-1,'bookshelf')
            box(3,70,4,cut-1,70,4,'dark_oak_planks')
            pt(4,71,4,'lectern[facing=north]')
        elif kind == 'ledger':
            box(1,70,4,cut-3,71,5,'barrel[facing=up]')
            pt(cut-2,70,-4,'spruce_stairs[facing=north]')
        else:
            box(1,70,3,1,72,4,'bookshelf')
            pt(cut-2,70,3,'lectern[facing=north]')
    elif kind in ('ware','china','collect'):
        # 高低错落的木格、背板和卸下的空匣。
        j = -r + 2
        for i in range(1,cut):
            if i in (1,cut-1) or i % 4 == 0:
                box(i,70,j,i,74,j,'stripped_dark_oak_log')
            else:
                box(i,70,j-1,i,74,j-1,'white_terracotta' if i % 2 else 'spruce_planks')
                pt(i,70,j,'dark_oak_planks')
                pt(i,71,j,'flower_pot' if i % 2 else 'blue_glazed_terracotta[facing=south]')
                pt(i,73,j,'spruce_slab[type=top]')
                pt(i,74,j,'flower_pot')
        if kind == 'collect':
            box(cut-2,70,3,cut-1,71,5,'barrel[facing=up]')
            box(2,70,4,3,70,4,'spruce_slab')
        elif kind == 'china':
            box(1,70,3,2,70,r-1,'spruce_planks')
            for j in range(3,r,2):
                pt(2,71,j,'white_glazed_terracotta[facing=north]')
                pt(1,71,j,'flower_pot')
        else:
            box(2,70,3,cut-2,70,3,'dark_oak_planks')
            for i in range(2,cut-1,3):
                pt(i,71,3,'flower_pot')
    elif kind in ('fruit','fresh'):
        if kind == 'fruit':
            for i in range(1,cut-1):
                pt(i,70,4,'barrel[facing=up]')
                box(i,70,5,i,71,5,'spruce_planks')
                pt(i,71,4,'melon' if i % 3 else 'pumpkin')
                pt(i,72,5,'pumpkin' if i % 3 else 'melon')
            box(1,70,-r+1,cut-2,70,-r+1,'barrel[facing=up]')
        else:
            box(1,70,-r+1,3,70,-3,'spruce_planks')
            box(1,71,-r+1,2,71,-4,'melon')
            pt(2,71,-3,'pumpkin')
            pt(4,70,4,'cauldron')
    else:
        # 闭摊后拆下的柜板、货匣和空架，仍可由敞开的单间查验。
        box(1,70,-r+1,cut-1,71,-r+2,'barrel[facing=south]')
        if kind == 'boards':
            box(2,70,4,3,70,r-1,'dark_oak_planks')
            box(2,71,4,3,71,r-1,'spruce_slab')
        else:
            box(cut-1,70,3,cut-1,73,r-1,'stripped_spruce_log')
            box(1,70,3,1,70,r-1,'spruce_slab')
    # 正月条分可撤的摊子和荤素铺。临街便案可以卸下，砖灶留在进深内。
    if kind=='kitchen':
        box(1,71,-r+1,1,73,-r+1,'bricks')
        box(cut-2,71,-r+1,cut-2,73,-r+1,'bricks')
        box(1,74,-r+1,cut-2,74,-r+1,'brick_slab')
        box(2,73,-r+2,cut-3,73,-r+2,'iron_bars')
        for i in (3,6):
            pt(i,72,-r+2,'iron_bars')
        box(cut-1,70,3,cut-1,70,6,'spruce_planks')
        box(cut-1,71,5,cut-1,72,6,'barrel[facing=east]')
        pt(cut-1,71,3,'flower_pot')
        box(-3,70,4,-1,70,6,'dark_oak_slab[type=top]')
        for i in (-3,-1):
            pt(i,70,4,'stripped_spruce_log')
            pt(i,70,6,'stripped_spruce_log')
        pt(-2,71,5,'cauldron')
        pt(-3,71,4,'flower_pot')
        pt(-1,71,6,'flower_pot')
    elif kind=='food':
        # 桥南靠穿堂处收起南半的坐案，北半仅余灶台和备食窄案。
        box(2,70,3,4,70,6,'spruce_slab')
        for i in (2,4):
            box(i,70,3,i,70,6,'stripped_spruce_log[axis=z]')
            box(i,71,3,i,71,6,'spruce_slab')
        box(5,70,8,back-1,72,11,'barrel[facing=north]')
        box(1,70,10,4,70,11,'dark_oak_planks')
        box(1,71,10,4,71,11,'spruce_slab')
    elif kind=='china':
        # 两面长架之间用低案分出验货位。仅借釉色表示器类。
        box(3,70,-4,7,70,-4,'stripped_dark_oak_log[axis=x]')
        box(3,71,-4,4,71,-4,'white_carpet')
        pt(5,71,-4,'light_blue_glazed_terracotta[facing=east]')
        pt(7,71,-4,'flower_pot')
        for i in (4,8):
            box(i,72,-6,i,72,-5,'dark_oak_log[axis=z]')
        box(4,72,-5,8,72,-5,'dark_oak_slab[type=top]')
        pt(6,73,-5,'flower_pot')
        pt(7,73,-5,'flower_pot')
        # 小件打包，留一只敞匣，前柜与后间都能绕行。
        box(6,70,4,8,70,6,'spruce_planks')
        for j in (4,6):
            box(6,71,j,8,71,j,'spruce_slab')
        pt(6,71,5,'spruce_slab')
        pt(7,71,5,'flower_pot')
        pt(8,71,5,'spruce_slab')
    elif kind=='boards':
        # 搬离铺面后的斜插木板。门边留给出入收货。
        for i in (2,5,8):
            box(i,70,-5,i,73,-5,'stripped_spruce_log')
            box(i,70,-4,i,72,-4,'spruce_planks')
            box(i,70,-3,i,70,-3,'dark_oak_log[axis=z]')
        box(2,71,-4,8,71,-4,'dark_oak_log[axis=x]')


def _trading_front(pt, box, z, s, r, kind, shade, upper, columns, door):
    """檐下看得见的挂样与退扇。仅借货类辨识门面，无字、无商号。"""
    # 临街伸出短挑木。织物搭在木上，另用双层小架陈器，不把器物吊离承板。
    # 屋前出挑的最下缘在 Y72。正间与收货门始终留空。
    if kind=='length':
        # 街口货样收到棚柱内，用低横杆，沿街留出空隙。
        box(-3,73,-5,0,73,-5,'stripped_spruce_log[axis=x]')
        pt(-2,72,-5,'white_wool')
        pt(-2,71,-5,'red_wool')
        pt(-3,72,-5,'yellow_wool')
    if kind in ('cloth','rolls'):
        j=4 if kind=='cloth' else -5
        box(-7,75,j,0,75,j,'stripped_dark_oak_log[axis=x]')
        box(-5,74,j,-3,74,j,'spruce_fence')
        pt(-3,74,j,'dark_oak_log[axis=z]')
        left,right={'cloth':('cyan','white'),
                    'rolls':('white','light_blue')}[kind]
        for i,c in ((-7,left),(-6,right)):
            box(i,72+(i==-6),j,i,74,j,c+'_wool')
        pt(-7,72,j,'blue_wool' if kind=='cloth' else 'red_wool')
    if kind=='china':
        j=-4
        box(-5,74,j,0,74,j,'spruce_log[axis=x]')
        for i in (-5,-2):
            box(i,70,j,i,73,j,'dark_oak_fence')
        pt(-5,69,j,'stone_bricks')
        box(-5,70,j,-2,70,j,'dark_oak_planks')
        box(-4,72,j,-3,72,j,'spruce_slab[type=top]')
        pt(-4,71,j,'blue_glazed_terracotta[facing=south]')
        pt(-3,71,j,'flower_pot')
        pt(-4,73,j,'flower_pot')
    # 绢本沿街二层楼有成排亮窗，下有长腰檐。进深一格的外挑窗台衔接柱间。
    if upper:
        finish='spruce' if kind=='desk' else 'mangrove'
        box(-1,77,-r+1,-1,77,r-1,finish+'_planks')
        box(-1,81,-r+1,-1,81,r-1,'dark_oak_log[axis=z]')
        spans=columns
        for j in spans:
            box(-1,77,j,-1,81,j,'stripped_'+finish+'_log')
            pt(-1,76,j,'dark_oak_planks')
        for lo,hi in zip(spans,spans[1:]):
            box(0,78,lo+1,0,80,hi-1,'light_gray_stained_glass_pane')
            box(-1,78,lo+1,-1,78,hi-1,finish+'_fence')
            if hi-lo>4:
                box(-1,79,lo+2,-1,80,lo+2,'dark_oak_fence')
            box(-1,80,lo+1,-1,80,hi-1,finish+'_slab[type=top]')
            if kind=='refresh' and r==8 and lo<0:
                # 北街楼铺半掩木窗，近横巷的上层只留亮子。
                box(-1,78,lo+1,-1,79,hi-1,'spruce_planks')
                box(-1,79,lo+1,-1,79,lo+1,'dark_oak_fence')
    # 对照北街远近两层棚檐。前架深浅不一，横楣上留窄亮，柱外露白山墙。
    if z<1200 and r==8:
        for j in (-3,3):
            box(0,70,j,0,74,j,'stripped_dark_oak_log')
            box(-1,73,j,-1,74,j,'stripped_spruce_log')
        if kind!='boards':
            for d in (-1,1):
                box(0,74,d*4,0,74,d*7,'dark_oak_fence')
                pt(0,74,d*5,'stripped_spruce_log')
            box(0,74,-2,0,74,2,'spruce_fence')
            box(0,74,-1,0,74,1,'dark_oak_log[axis=z]')
        if shade in ('awning','cinnabar'):
            box(-4,75,-7,-1,75,7,'acacia_slab')
            box(-2,75,-7,-1,75,7,'acacia_planks')
            for j in (-7,7):
                box(-4,74,j,-4,75,j,'stripped_dark_oak_log')
                box(-4,70,j,-4,73,j,'dark_oak_fence')
                pt(-4,70,j,'smooth_stone')
            if kind=='rolls':
                box(-5,74,-7,-5,74,7,'acacia_slab[type=top]')
                pt(-5,74,-5,'spruce_planks')
        if kind=='boards':
            # 节后铺板从一扇薄木退到前檐，余下明间可入。
            for j in (-4,-3,3,4):
                box(-1,70,j,-1,73,j,'stripped_spruce_log')
                pt(-1,72,j,'dark_oak_planks')
        if kind=='book':
            # 摊开的前柜与后架之间留站人的空当。
            box(-1,74,-7,-1,74,-4,'stripped_spruce_log[axis=z]')
            box(-1,71,-7,-1,73,-7,'spruce_fence')
            box(-1,71,-4,-1,73,-4,'spruce_fence')
    # 道光准样开间后退，次间改用支摘的扇面。上下槛着绿，扇心露红棂。
    if s<0 and z>1248:
        for l,h in zip(columns,columns[1:]):
            if l<door<h:
                box(0,74,l+1,0,74,h-1,'mangrove_fence')
                continue
            box(0,70,l+1,0,70,h-1,'dark_prismarine')
            if kind=='account' or (len(columns)>4 and (l==columns[0] or h==columns[-1])):
                continue
            box(-2,73,l+1,-2,73,h-1,'mangrove_slab[type=top]')
            pt(-1,73,l+1,'stripped_mangrove_log[axis=x]')
            pt(-1,73,h-1,'stripped_mangrove_log[axis=x]')


def _north_counter(pt, box, kind):
    """北街两端取绢本长棚、起落的明窗。货别来自文献，具体配铺与开收先后推演。"""
    if kind == 'fruit':
        # 街口横巷边，短棚下的折角果案。柜面开槽，箩筐由后面补货。
        box(-4,75,-7,-1,75,1,'spruce_slab')
        box(-5,74,-7,-5,74,-2,'acacia_slab[type=top]')
        for j in (-7,-3):
            box(-4,70,j,-4,74,j,'dark_oak_fence')
            pt(-4,70,j,'stripped_spruce_log')
            box(-5,74,j,-1,74,j,'spruce_log[axis=x]')
        box(-3,70,-6,-1,70,-3,'spruce_slab[type=top]')
        box(-2,70,-6,-2,70,-3,'barrel[facing=up]')
        for j in (-6,-3):
            pt(-3,71,j,'spruce_slab')
            pt(-1,71,j,'spruce_slab')
        for j in (-5,-4):
            pt(-3,71,j,'melon' if j==-5 else 'pumpkin')
        pt(-2,71,-6,'pumpkin')
        pt(-2,71,-5,'melon')
        pt(-2,72,-5,'melon')
        # 侧山墙的卸板口，隔巷能看见里间的叠架。
        box(2,72,8,5,73,8,'air')
        box(2,71,8,5,71,8,'dark_oak_log[axis=x]')
        box(2,74,8,5,74,8,'spruce_log[axis=x]')
        for i in (2,5):
            box(i,72,8,i,73,8,'spruce_fence')
    elif kind == 'cloth':
        # 西列二层连窗下暖色腰檐。一个窗间卸去扇心，能从街心看见搭样。
        box(-4,75,-7,-3,75,7,'acacia_slab')
        box(-2,75,-7,-1,75,7,'acacia_planks')
        box(-1,76,-7,-1,76,7,'yellow_terracotta')
        box(0,78,-2,0,80,2,'air')
        box(-1,79,-2,-1,79,2,'air')
        box(-2,80,-2,-1,80,2,'spruce_slab[type=top]')
        box(-1,78,-2,-1,78,2,'mangrove_fence')
        for j in (-2,2):
            pt(-1,79,j,'stripped_mangrove_log')
        # 柜上展一幅薄样，两匹布在里侧的桁下待取。
        box(-1,70,-7,-1,70,-4,'stripped_dark_oak_log[axis=z]')
        box(-1,71,-7,-1,71,-4,'light_blue_carpet')
        box(0,71,-7,0,71,-6,'light_blue_wool')
        box(-2,70,-7,-2,70,-6,'light_blue_wool')
        box(-2,71,-7,-2,71,-6,'light_blue_carpet')
    elif kind == 'rolls':
        # 街中另一排把绸卷往里收，临街只留两幅长短不同的样片。
        box(2,70,4,4,71,6,'air')
        for j in (4,6):
            box(2,70,j,2,74,j,'stripped_dark_oak_log')
            box(2,70,j,4,70,j,'dark_oak_log[axis=x]')
        box(2,74,4,2,74,6,'stripped_spruce_log[axis=z]')
        box(2,71,5,2,73,5,'white_wool')
        box(4,70,4,8,70,6,'spruce_planks')
        box(4,71,4,7,71,4,'pink_carpet')
        pt(8,71,4,'pink_wool')
        for i in (4,6):
            box(i,71,6,i+1,71,6,'cyan_wool' if i==4 else 'light_blue_wool')
        box(-1,70,4,-1,70,6,'spruce_planks')
        box(-1,71,4,-1,71,5,'white_carpet')
        pt(-1,71,6,'white_wool')
    elif kind == 'refresh':
        # 过街门旁半收的饮铺。图有楼窗与低棚，闭市收盏、折叠便案取意嘉庆九年正月条。
        box(0,71,-7,0,73,-4,'spruce_planks')
        box(0,72,-7,0,72,-4,'dark_oak_log[axis=z]')
        box(0,71,4,0,73,5,'spruce_fence')
        box(-2,73,4,-1,73,7,'spruce_trapdoor[half=top,facing=west]')
        for j in (4,7):
            box(-1,70,j,-1,72,j,'stripped_spruce_log')
        box(-1,70,5,-1,70,6,'dark_oak_planks')
        pt(-1,71,6,'flower_pot')
        # 内檐侧面分出一道收摊的窄架。架下相叠的可卸桌板不占正间。
        for j in (-6,-3):
            box(-2,70,j,-2,73,j,'stripped_dark_oak_log')
        box(-2,73,-6,-2,73,-3,'dark_oak_log[axis=z]')
        box(-2,70,-5,-1,70,-4,'stripped_spruce_log[axis=x]')
        box(-2,71,-5,-1,71,-4,'spruce_slab')
        box(2,77,-7,12,78,-6,'air')
        # 楼上原来成排的货桶改为带空格的双层盏架、收匣处及卸下的板扇。
        for i in (2,5,9):
            box(i,77,-7,i,81,-6,'stripped_dark_oak_log')
        for i in (3,4,6,7,8):
            box(i,77,-7,i,77,-6,'spruce_planks')
            box(i,79,-7,i,79,-6,'spruce_slab[type=top]')
            box(i,81,-7,i,81,-6,'spruce_slab')
            if i in (4,7):
                pt(i,80,-6,'flower_pot')
            if i in (3,4,8):
                pt(i,78,-6,'flower_pot')
        box(10,77,-7,12,78,-6,'barrel[facing=south]')
        box(6,77,-3,9,77,-2,'dark_oak_planks')
        for i in (6,9):
            box(i,78,-3,i,78,-2,'spruce_slab')
        box(7,78,-3,8,78,-3,'spruce_slab')
        pt(7,78,-2,'flower_pot')
        pt(8,78,-2,'white_carpet')
        for j in (-4,-3,2):
            box(12,77,j,12,80,j,'spruce_planks')
            for y in (77,80):
                pt(11,y,j,'dark_oak_log[axis=x]')
        box(11,82,-6,11,82,0,'spruce_log[axis=z]')
        pt(11,81,-2,'lantern[hanging=true]')


def _west_bridge_shop(b):
    """样021-1-2桥西二层折楼。桥南东列另有道光准样，本列只取早图可辨的四段和北折。"""
    # 图102同图下台定标。桥西北折约5.1、5.5、9.1，西端近图边，只取可见柱线。
    # 东向临街进深约7.0加廊2.4。留原门阶与南山，纵向仍按街段压缩。
    east = (1248, 1256, 1263, 1268, 1274)
    north = (1827, 1832, 1838, 1847)
    col = 'stripped_mangrove_log'
    beam = 'stripped_dark_oak_log'
    plank = 'dark_oak_planks'
    slab = 'dark_oak_slab[type=top]'
    for x,z,X,Z in ((1838,1248,1847,1274), (1827,1248,1837,1256)):
        b.fill(x,69,z,X,69,Z,'stone_bricks')
        b.fill(x,76,z,X,76,Z,'spruce_planks')
    # 背巷绕出西山。图中廊前黑笔作三处铺口位置，不据此定原阶高或级数。
    b.fill(1848,68,1247,1850,68,1275,'andesite')
    b.fill(1825,68,1244,1852,68,1247,'andesite')
    b.fill(1825,68,1248,1828,68,1261,'andesite')
    b.fill(1827,68,1257,1838,68,1261,'andesite')
    for z in (1260,1265,1271):
        b.fill(1848,69,z-1,1848,69,z+1,'stone_bricks')
        b.fill(1849,69,z-1,1849,69,z+1,'stone_brick_stairs[facing=west]')
    b.fill(1834,69,1247,1837,69,1247,'stone_bricks')
    b.fill(1834,69,1246,1837,69,1246,'stone_brick_stairs[facing=south]')
    b.fill(1837,69,1259,1837,69,1261,'stone_brick_stairs[facing=east]')
    # 后墙、山面。西列后巷开口仅为通行推拟，不接戏楼。
    for x,z,X,Z in ((1827,1248,1827,1256),(1827,1256,1838,1256),
                    (1838,1256,1838,1274),(1838,1274,1847,1274)):
        b.fill(x,70,z,X,81,Z,'white_terracotta')
    b.fill(1838,70,1259,1838,73,1261,'air')
    for z in (1258,1262):
        b.fill(1838,70,z,1838,74,z,beam)
    b.fill(1838,74,1258,1838,74,1262,beam+'[axis=z]')
    for h in (71,78):
        for x in (1829,1835):
            b.fill(x,h,1256,x+1,h+2,1256,'spruce_fence')
        b.fill(1827,h,1252,1827,h+2,1254,'spruce_fence')
        b.fill(1843,h,1274,1844,h+2,1274,'spruce_fence')
        b.fill(1838,h+1,1264,1838,h+2,1266,'spruce_fence')
    for z in east:
        b.fill(1847,70,z,1847,81,z,col)
        b.fill(1838,70,z,1838,81,z,beam)
        for h in (75,81):
            b.fill(1838,h,z,1847,h,z,beam+'[axis=x]')
    for x in north:
        b.fill(x,70,1248,x,81,1248,col)
        if x<=1838:
            b.fill(x,70,1256,x,81,1256,beam)
        for h in (75,81):
            b.fill(x,h,1248,x,h,1256,beam+'[axis=z]')
    # 廊步退扇，北面中段与东面三段可入，转角两向见槛窗。上层一圈亮窗。
    for front,spans in ((True,east),(False,north)):
        def piece(i,h,j,H,u,v,state):
            if front:
                b.fill(1847-v,h,i,1847-u,H,j,state)
            else:
                b.fill(i,h,1248+u,j,H,1248+v,state)
        axis='[axis=z]' if front else '[axis=x]'
        lo,hi=spans[0],spans[-1]
        for h in (75,81):
            piece(lo,h,hi,h,0,0,beam+axis)
        piece(lo,76,hi,76,0,0,'yellow_terracotta')
        piece(lo,75,hi,75,-2,-1,'acacia_planks')
        piece(lo,75,hi,75,-3,-3,'acacia_slab')
        piece(lo,74,hi,74,-3,-3,slab)
        for k in spans:
            piece(k,74,k,74,-2,-1,beam+('[axis=x]' if front else '[axis=z]'))
        for i,j in zip(spans,spans[1:]):
            a=i+2 if i==1248 else i
            c=j-2 if j==1847 else j
            piece(a,70,a,74,2,2,col)
            piece(c,70,c,74,2,2,col)
            piece(a+1,74,c-1,74,2,2,beam+axis)
            if i in (1248,1827,1838):
                piece(a+1,70,c-1,70,2,2,plank)
                piece(a+1,71,c-1,73,2,2,'mangrove_fence')
            else:
                piece(a+1,73,c-1,73,2,2,slab)
            if not front and i==1832:
                # 中框扣除边扇约四格，收边偏西，北阶对准可通的四格。
                piece(1833,70,1833,73,2,2,'spruce_planks')
            piece(i+1,77,j-1,77,0,0,beam+axis)
            if i not in (1256,1268,1838):
                piece(i+1,78,j-1,80,0,0,'light_gray_stained_glass_pane')
                piece(i+1,78,j-1,78,-1,-1,'mangrove_fence')
                piece((i+j)//2,79,(i+j)//2,80,-1,-1,'mangrove_fence')
            else:
                piece(i+1,78,i+1,80,0,0,'birch_planks')
                # 上层开窗保留视线，外置一带矮栏与两端立枋。
                piece(i+2,80,j-1,80,-1,0,'spruce_slab[type=top]')
                piece(i+2,77,j-1,77,-1,-1,slab)
                piece(i+2,78,j-1,78,-1,-1,'mangrove_fence')
                piece(j-1,78,j-1,79,0,0,col)
            piece(i+1,81,j-1,81,-1,-1,beam+axis)
    b.fill(1848,75,1246,1849,75,1247,'acacia_planks')
    b.fill(1848,75,1245,1850,75,1245,'acacia_slab')
    b.fill(1850,75,1246,1850,75,1247,'acacia_slab')
    # 檐下挑棚的两条边枋在角上相接，街下不落墙。
    b.fill(1848,74,1245,1850,74,1245,slab)
    b.fill(1850,74,1246,1850,74,1247,slab)
    b.fill(1847,74,1247,1848,74,1248,beam+'[axis=x]')
    b.set(1847,74,1248,col)
    b.set(1849,74,1246,slab)
    # 旧灯仍在原位，挂于新梁间短枋。
    for y in (75,81):
        b.fill(1833,y,1253,1837,y,1253,beam+'[axis=x]')
        b.fill(1839,y,1252,1846,y,1252,beam+'[axis=x]')
    b.fill(1834,74,1246,1834,74,1247,beam+'[axis=z]')
    # 北折单脊，临街九格柱距以中间两列分担脊瓦。内角随折坡收瓦，山墙封至檩下。
    for x in range(1826,1849):
        for z in range(1247,1276):
            u,v=1842-x if x<=1842 else 1843-x,z-1252
            if min(u,v)>5:
                continue
            d=max(-u,-v,min(u,v))
            y=83+(5-d)//2
            if (x==1827 or z==1274) and d<5:
                b.fill(x,82,z,x,y-1,z,'white_terracotta')
            if d<5:
                b.set(x,y-1,z,'spruce_planks')
            else:
                b.set(x,y-1,z,beam+('[axis=x]' if v in (-5,5) else '[axis=z]'))
            if d==0 or u==v<0:
                b.set(x,y,z,'polished_deepslate')
                b.set(x,y+1,z,'polished_deepslate_slab')
            else:
                b.set(x,y,z,'deepslate_tile_slab' if d%2 else 'deepslate_tiles')
    for x,z in ((1826,1252),(1842,1275),(1843,1275)):
        b.set(x,86,z,'polished_deepslate')
    # 梯位无题签，取南段内侧。上下均有整幅落脚处，梯下作木板壁。
    b.fill(1840,75,1268,1841,76,1271,'air')
    b.fill(1842,75,1267,1842,75,1272,beam+'[axis=z]')
    for n in range(7):
        if n:
            b.fill(1840,70,1265+n,1841,69+n,1265+n,'spruce_planks')
        b.fill(1840,70+n,1265+n,1841,70+n,1265+n,'spruce_stairs[facing=south]')
    b.fill(1840,77,1267,1842,77,1267,'dark_oak_fence')
    b.fill(1842,77,1268,1842,77,1271,'dark_oak_fence')
    # 后柱西移，梯洞西沿多出一格。补栏防止由侧面踏空。
    b.fill(1839,77,1267,1839,77,1271,'dark_oak_fence')
    # 北折的案柜与靠街收盏架借用记载中的饮料，位置、器形和楼上席面均属游赏设想。
    b.fill(1830,70,1251,1830,70,1255,plank)
    for z in (1251,1253,1255):
        b.fill(1830,71,z,1830,74,z,beam)
    for z in (1252,1254):
        b.set(1830,72,z,slab)
        b.set(1830,73,z,'flower_pot')
        b.set(1830,71,z,'flower_pot')
    b.fill(1832,70,1252,1832,70,1255,'spruce_planks')
    b.set(1832,71,1253,'cauldron')
    b.set(1832,71,1255,'white_carpet')
    b.fill(1841,70,1254,1844,70,1254,plank)
    for x in (1841,1844):
        b.fill(x,71,1254,x,73,1254,beam)
    b.fill(1841,73,1254,1844,73,1254,beam+'[axis=x]')
    b.fill(1842,72,1254,1843,72,1254,slab)
    b.set(1843,71,1254,'flower_pot')
    b.set(1842,74,1254,'flower_pot')
    b.fill(1841,70,1263,1842,70,1263,'spruce_planks')
    b.set(1841,71,1263,'flower_pot')
    b.fill(1834,80,1251,1834,80,1255,'spruce_fence')
    for x,z in ((1836,1251),(1842,1251),(1844,1259),(1844,1270)):
        b.fill(x,77,z,x+1,77,z,slab)
        b.set(x,78,z,'flower_pot')
        for a in (x,x+1):
            b.set(a,77,z+1,'spruce_stairs[facing=south]')
    for h in (74,80):
        for x,z in ((1834,1253),(1839,1252),(1843,1256),(1844,1263),(1843,1268)):
            b.set(x,h,z,'lantern[hanging=true]')
    for x,z in ((1834,1247),(1848,1256),(1848,1268)):
        b.set(x,73,z,'lantern[hanging=true]')


def _south_threes(b):
    """样021-2西缘五间和两组二间之间。两屋朱线近齐，南屋檐柱在外。"""
    from timber import _Frame, _roof
    from voxel import B
    face, rear = 1873, 1881
    # 纵向限于五间的南山与二间的北山之间。街上只见一层短出，不叠设铺棚。
    for front, cols in ((1873,(1335,1340,1346,1351)), (1871,(1352,1357,1362,1366))):
        n,l,r,s = cols
        z = (n+s)//2
        north = front == face
        b.fill(front-3,68,n,rear+1,68,s,'andesite')
        b.fill(front-1,69,n,rear,69,s,'stone_bricks')
        b.fill(front,69,n+1,rear-1,69,s-1,'spruce_planks')
        b.fill(face,69,l+1,face,69,r-1,'stripped_dark_oak_log[axis=z]')
        # 明间前的短出转译为石级，南座内退的槅扇前留整条踏廊。
        b.fill(front-2,69,l+2,front-2,69,r-2,'stone_brick_stairs[facing=east]')
        for v in (l+1,r-1):
            b.set(front-2,69,v,'stone_brick_slab')
        for v in (n,s):
            b.fill(front-1,70,v,rear,70,v,'stone_bricks')
            b.fill(front-1,71,v,rear,74,v,'white_terracotta')
            b.fill(front-1,75,v,rear,75,v,'stone_bricks')
        b.fill(rear,70,n+1,rear,70,s-1,'stone_bricks')
        b.fill(rear,71,n+1,rear,74,s-1,'white_terracotta')
        b.fill(front,75,n,rear,75,s,'spruce_planks')
        for x in ((face,rear) if north else (front,face,rear)):
            for v in cols:
                b.set(x,70,v,'smooth_stone')
                b.fill(x,71,v,x,74,v,'stripped_spruce_log' if x==rear else 'stripped_dark_oak_log')
            b.fill(x,74,n,x,74,s,'dark_oak_log[axis=z]')
        for v in cols:
            b.fill(front-1,75,v,rear,75,v,'spruce_log[axis=x]')
        for v in (l,r):
            b.set(front-1,74,v,'stripped_mangrove_log[axis=x]')
        # 两图均见逐间横线。落在梁架上，沿间界折入半隔，不断言是封到后墙的板壁。
        for v in (l,r):
            b.fill(face+1,70,v,face+3,70,v,'dark_oak_planks')
            b.fill(face+1,71,v,face+3,73,v,'spruce_fence')
            b.fill(face+3,70,v,face+3,74,v,'stripped_dark_oak_log')
            b.fill(face+1,74,v,face+2,74,v,'dark_oak_log[axis=x]')
        # 朱线中三刻。明间外两扇收向内侧，槛窗一支一闭。棂数、启闭与用色酌拟。
        b.fill(face,74,n+1,face,74,s-1,'dark_prismarine')
        for v in cols:
            b.set(face,74,v,'stripped_dark_oak_log')
        for a,c in ((n,l),(r,s)):
            b.fill(face,70,a+1,face,70,c-1,'dark_prismarine')
            b.fill(face,71,a+1,face,73,c-1,'mangrove_fence')
            for v in (a+1,c-1):
                b.fill(face,71,v,face,73,v,'stripped_mangrove_log')
            if (a==n)==north:
                b.fill(face,71,a+2,face,72,c-2,'air')
                b.fill(face-1,73,a+1,face-1,73,c-1,'mangrove_slab[type=top]')
                if north:
                    for v in (a+1,c-1):
                        b.fill(face-1,71,v,face-1,72,v,'spruce_fence')
                        b.set(face-1,70,v,'dark_oak_planks')
                else:
                    # 南窗临廊，扇端上吊，不落撑木截断廊心。
                    for v in (a+1,c-1):
                        b.set(face-1,74,v,'spruce_fence')
        for v in (l+1,r-1):
            b.fill(face,70,v,face,73,v,'dark_prismarine')
            b.fill(face+1,70,v,face+2,70,v,'mangrove_planks')
            b.fill(face+1,71,v,face+2,73,v,'mangrove_fence')
            b.fill(face+2,71,v,face+2,73,v,'stripped_mangrove_log')
            b.fill(face+1,74,v,face+2,74,v,'dark_prismarine')
        transom = 74 if north else 73
        b.fill(face,transom,l+2,face,transom,r-2,'mangrove_fence')
        b.fill(face+2,75,n,face+2,75,s,'dark_oak_log[axis=z]')
        b.set(face+2,74,z,'lantern[hanging=true]')
        # 北座背面短框留小门。南座背墙无同样记号，出入收在临街一面。
        if north:
            b.fill(rear,70,z-1,rear,73,z,'air')
            b.fill(rear+1,69,z-1,rear+1,69,z,'stone_brick_stairs[facing=west]')
        else:
            b.fill(front+1,75,n,front+1,75,s,'dark_oak_log[axis=z]')
            b.set(front+1,74,z,'lantern[hanging=true]')
        # 两山与邻屋紧靠，保留前后挑檐，山面瓦口不压邻屋。
        cover = B()
        _roof(_Frame(cover,(front+rear)//2,z,'w'),76,s-n+1,rear-front+1,1,
              'juan' if north else 'gable','gray','service',tuple(v-z for v in cols))
        for (i,h,j), state in cover.blocks.items():
            if n <= j <= s:
                b.set(i,h,j,state)
        # 沿用旧稿的瓜果和器物作临时散陈，移到槛内。无号匾。
        b.fill(face+1,70,n+1,face+1,70,l-1,'dark_oak_planks')
        b.fill(face+1,70,r+1,face+1,70,s-1,'dark_oak_planks')
        if north:
            b.set(face+1,71,n+2,'melon')
            b.set(face+1,71,n+3,'pumpkin')
            b.set(face+1,71,r+2,'flower_pot')
            b.fill(face+3,70,s-1,rear-1,70,s-1,'barrel[facing=up]')
            b.fill(face+4,71,s-1,face+5,71,s-1,'spruce_slab')
        else:
            b.set(face+1,71,r+2,'flower_pot')
            for v in (n+1,n+4):
                b.fill(face+1,71,v,face+1,73,v,'stripped_spruce_log')
            b.fill(face+1,72,n+2,face+1,72,n+3,'dark_oak_slab[type=top]')
            b.set(face+1,71,n+2,'light_blue_glazed_terracotta[facing=west]')
            b.set(face+1,73,n+3,'flower_pot')
        for v in (n+2,s-2):
            b.set(rear-2,74,v,'lantern[hanging=true]')


def _end_pair(b, north):
    """样021-2图104。两屋各二间，门扇退在檐内，短出在相邻两间。"""
    from timber import _Frame, _roof
    a, c, z, s = (1871,1880,1373,1) if north else (1868,1878,1387,-1)
    first, last = (1367,1379) if north else (1381,1394)
    # 两组分成 6+6 及 6+7 格，柱线至扇面两格。第二座向街凸三格。
    t = _Frame(b, (a+c+1)//2, z, 'w')
    inside = a+2
    n = 6 if north else 7
    beam, post = 'dark_oak_log[axis=z]', 'stripped_spruce_log'
    b.fill(a-3,68,first,c+2,68,last,'andesite')
    b.fill(a-1,69,first,c+1,69,last,'andesite')
    b.fill(a,69,first,c,69,last,'stone_bricks')
    for j in (first,last):
        b.fill(a,70,j,c,70,j,'stone_bricks')
        b.fill(a,71,j,c,74,j,'white_terracotta')
    # 两山之间以实砌收缝，不将后巷通入院墙。
    if north:
        b.fill(1870,68,1380,1880,75,1380,'stone_bricks')
        b.fill(1865,68,1380,1869,68,1380,'andesite')
    b.fill(c,70,first+1,c,70,last-1,'stone_bricks')
    b.fill(c,71,first+1,c,74,last-1,'white_terracotta')
    b.fill(a,75,first,c,75,last,'spruce_planks')
    for i in (a,inside,c):
        for j in (first,z,last):
            b.set(i,70,j,'smooth_stone')
            b.fill(i,71,j,i,74,j,post if i==c else 'stripped_mangrove_log')
            b.fill(a,75,j,c,75,j,'dark_oak_log[axis=x]')
        b.fill(i,74,first,i,74,last,beam)
    # 在红线所示的一间开扇。外檐前短出作踏步，背门只为收送推排。
    for d in (1,5):
        j = z+d*s
        b.fill(inside,70,j,inside,73,j,post)
        b.fill(inside+1,70,j,inside+1,71,j,'dark_prismarine')
        b.fill(inside+1,72,j,inside+1,73,j,'mangrove_fence')
        b.set(a-2,69,j,'stone_brick_slab')
    b.fill(a-2,69,z+2*s,a-2,69,z+4*s,'stone_brick_stairs[facing=east]')
    b.fill(inside,73,z+2*s,inside,73,z+4*s,'mangrove_fence')
    b.fill(inside,74,z+s,inside,74,z+5*s,'dark_prismarine')
    b.fill(c,70,z+2*s,c,73,z+4*s,'air')
    b.fill(c+2,69,z+2*s,c+2,69,z+4*s,'stone_brick_stairs[facing=west]')
    b.fill(c,72,z-2*s,c,73,z-4*s,'spruce_fence')
    b.fill(inside+1,70,z,inside+2,74,z,'spruce_planks')
    b.fill(inside+1,72,z,inside+2,73,z,'spruce_fence')
    b.fill(inside,70,z-s,inside,70,z-(n-1)*s,'dark_oak_planks')
    b.fill(inside,71,z-s,inside,73,z-(n-1)*s,'spruce_fence')
    b.fill(inside,71,z-3*s,inside,73,z-3*s,post)
    b.fill(inside+2,75,first,inside+2,75,last,beam)
    b.set(inside+2,74,z+3*s,'lantern[hanging=true]')
    for d in (1,n-1):
        b.fill(a,74,z-d*s,inside,74,z-d*s,'stripped_spruce_log[axis=x]')
    b.set(a+1,73,z-3*s,'lantern[hanging=true]')
    # 保留旧稿中匣、包和簿桌的区别。室内如何分用未见分屋清单。
    if north:
        b.fill(inside,71,z-2,inside,73,z-1,'spruce_planks')
        b.fill(inside+1,70,z-5,c-1,70,z-5,'dark_oak_planks')
        b.fill(inside+1,71,z-5,inside+2,72,z-5,'barrel[facing=south]')
        b.fill(inside+3,72,z-5,c-1,72,z-5,'spruce_slab[type=top]')
        b.set(c-2,73,z-5,'white_wool')
        b.set(c-2,74,z-5,'white_carpet')
        b.set(c-3,71,z-5,'flower_pot')
        b.fill(inside+1,70,z-3,inside+1,70,z-1,'barrel[facing=up]')
        b.set(inside+1,71,z-3,'white_wool')
        b.set(inside+1,71,z-2,'white_carpet')
        b.fill(c-2,70,z+5,c-1,71,z+5,'barrel[facing=west]')
        b.fill(c-1,70,z-4,c-1,73,z-4,'stripped_dark_oak_log')
    else:
        b.fill(c-1,70,z+1,c-1,73,z+5,'bookshelf')
        for d in (1,5):
            b.fill(c-2,70,z+d,c-2,73,z+d,'stripped_dark_oak_log')
        b.fill(inside+2,70,z+3,inside+4,70,z+3,'stripped_spruce_log[axis=x]')
        b.set(inside+2,71,z+3,'lectern[facing=north]')
        b.set(inside+3,71,z+3,'white_carpet')
        b.set(inside+4,71,z+3,'flower_pot')
        b.set(inside+3,70,z+4,'spruce_stairs[facing=south]')
        b.fill(inside+1,70,z+6,c-2,70,z+6,'dark_oak_planks')
        b.set(inside+2,71,z+6,'white_carpet')
        b.set(inside+4,71,z+6,'bookshelf')
        b.fill(inside+1,73,z-5,inside+5,73,z-5,'dark_oak_log[axis=x]')
        for i in (inside+1,inside+5):
            b.fill(i,70,z-5,i,72,z-5,'stripped_dark_oak_log')
        b.fill(inside+2,70,z-5,inside+4,70,z-5,'dark_oak_planks')
        b.set(inside+3,72,z-5,'lantern[hanging=true]')
        b.set(inside+2,71,z-5,'flower_pot')
        b.set(inside+4,71,z-5,'lectern[facing=west]')
    _roof(t,76,last-first+1,c-a+1,1,'juan' if north else 'gable','gray','service',
          (first-z,0,last-z))


def _street_duty(b, *, tea):
    """样021-1-2角门旁两组三间。司房退槛有窄廊，茶房东面仅取一线。"""
    from timber import _Frame, _roof
    rear, sash, front = (1839,1847,1847) if tea else (1838,1846,1848)
    bays = (1312,1318,1325,1331) if tea else (1286,1292,1298,1304)
    north, p, q, south = bays
    z = (north+south+1)//2
    t = _Frame(b,1843,z,'e')
    beams = tuple(z-j for j in bays[::-1])
    post = 'stripped_spruce_log'
    across = 'dark_oak_log[axis=x]'
    lintel = 'dark_oak_log[axis=z]'
    b.fill(1836,68,north,1850,68,south,'andesite')
    b.fill(rear,68,north,front,68,south,'stone_bricks')
    b.fill(rear-1,69,north,front+1,69,south,'andesite')
    b.fill(rear,69,north,front,69,south,'stone_bricks')
    b.fill(rear-1,69,north,rear-1,69,south,'polished_andesite')
    # 山墙露白，下砌青砖。门在东面明间，后巷的窄门为游览推拟。
    for j in (north,south):
        b.fill(rear,70,j,front,70,j,'stone_bricks')
        b.fill(rear,71,j,front,74,j,'white_terracotta')
        b.fill(rear,71,j,front,71,j,'polished_andesite')
    b.fill(rear,70,north+1,rear,70,south-1,'stone_bricks')
    b.fill(rear,71,north+1,rear,74,south-1,'white_terracotta')
    b.fill(rear,70,z-1,rear,73,z+1,'air')
    b.fill(rear-2,69,z-1,rear-2,69,z+1,'stone_brick_stairs[facing=east]')
    for x in sorted({rear,sash,front}):
        for j in bays:
            b.set(x,70,j,'smooth_stone')
            b.fill(x,71,j,x,74,j,post)
        b.fill(x,74,north,x,74,south,lintel)
    b.fill(rear,75,north,front,75,south,'spruce_planks')
    for j in bays:
        b.fill(rear,75,j,front,75,j,across)
    b.fill(1843,75,north,1843,75,south,lintel)
    # 两次间前槛各见三短画，明间有相连窄框。只取分格，扇数及开启方向未详。
    for a,c in ((north,p),(q,south)):
        b.fill(sash,70,a+1,sash,70,c-1,'stone_bricks')
        b.fill(sash,71,a+1,sash,73,c-1,'light_gray_stained_glass_pane')
        for j in (a+1,a+3,a+5):
            b.fill(sash,71,j,sash,73,j,'spruce_fence')
        b.fill(sash,73,a+1,sash,73,c-1,'stripped_spruce_log[axis=z]')
    for j in (p+1,q-1):
        b.fill(sash,70,j,sash,73,j,'spruce_planks')
        b.fill(sash,71,j,sash,72,j,'mangrove_fence')
        b.fill(sash-1,70,j,sash-1,73,j,post)
        b.fill(rear,70,j,rear,73,j,post)
    b.fill(sash,73,p+2,sash,73,q-2,'spruce_fence')
    b.fill(front+2,69,p+2,front+2,69,q-2,'stone_brick_stairs[facing=west]')
    # 两间内隔作可通木槅。门留三格，错开炉台及案边，明间仍可直通背巷。
    for j in (p,q):
        for a,c in ((rear+1,1842),(1846,sash-1)):
            if c<a:
                continue
            b.fill(a,70,j,c,70,j,'spruce_planks')
            b.fill(a,71,j,c,73,j,'spruce_fence')
        b.fill(1842,70,j,1842,73,j,post)
        b.fill(1846,70,j,1846,73,j,post)
        b.fill(rear+1,74,j,sash-1,74,j,across)
        b.fill(1843,73,j,1845,73,j,across)
    b.set(1843,74,z,'lantern[hanging=true]')
    if tea:
        _street_tea_room(b)
        # 井侧窗口两端短挑，南头添一盏引光。位置随夜间游览推排。
        for j in (1313,1317):
            b.fill(1847,74,j,1848,74,j,across)
        b.set(1848,73,1317,'lantern[hanging=true]')
    else:
        for j in (p,q):
            b.fill(sash,74,j,front,74,j,across)
            b.set(front+1,74,j,'dark_oak_stairs[facing=west,half=top]')
        for j in (1289,1301):
            b.set(1847,74,j,'lantern[hanging=true]')
        # 司房不作售货柜。按管收册籍的通例保留北面架格，不定为总管处。
        for x in (1839,1842,1845):
            b.fill(x,70,1287,x,74,1287,'stripped_dark_oak_log')
        for x in (1840,1841,1843,1844):
            b.set(x,70,1287,'barrel[facing=south]')
            b.set(x,71,1287,'bookshelf' if x!=1841 else 'spruce_slab')
            b.set(x,72,1287,'spruce_slab[type=top]')
            if x in (1840,1844):
                b.set(x,73,1287,'bookshelf')
        b.fill(1839,74,1287,1845,74,1287,across)
        b.fill(1839,70,1291,1841,70,1291,'stripped_dark_oak_log[axis=x]')
        b.set(1840,71,1291,'lectern[facing=south]')
        b.set(1841,71,1291,'white_carpet')
        b.set(1843,74,1289,'lantern[hanging=true]')
        b.fill(1841,70,1301,1844,70,1301,'dark_oak_planks')
        b.set(1841,71,1301,'candle[lit=true]')
        b.set(1842,71,1301,'lectern[facing=south]')
        b.set(1844,71,1301,'white_carpet')
        b.set(1842,70,1302,'spruce_stairs[facing=south]')
        b.fill(1839,70,1299,1839,71,1302,'barrel[facing=east]')
        b.fill(1839,72,1299,1839,72,1302,'spruce_slab')
    _roof(t,76,south-north+1,front-rear+1,1,'gable' if tea else 'juan','gray','service',beams)


def _street_tea_room(b):
    """茶房紧邻井。井侧备水、南间坐案是推排，未见逐间器用簿。"""
    # 窗内为备水窄案，取掉最靠井的两扇上半，内侧留挂起的支板。
    b.fill(1847,71,1314,1847,72,1316,'air')
    b.fill(1847,71,1315,1847,72,1315,'spruce_fence')
    b.fill(1847,73,1313,1847,73,1317,'stripped_spruce_log[axis=z]')
    b.fill(1848,73,1314,1848,73,1316,'spruce_trapdoor[half=top,facing=east]')
    b.fill(1846,70,1314,1846,70,1317,'stripped_spruce_log[axis=z]')
    for z in (1314,1316):
        b.set(1846,71,z,'flower_pot')
    # 不接管、井下不掏洞。炉釜置北山内，砖砌处与木架之间留出取水位。
    b.fill(1840,70,1313,1846,70,1313,'bricks')
    b.set(1845,70,1313,'water_cauldron[level=3]')
    b.set(1844,70,1313,'furnace[facing=south]')
    b.set(1844,71,1313,'cauldron')
    for x in (1842,1846):
        b.fill(x,71,1313,x,73,1313,'stripped_spruce_log')
    b.fill(1842,74,1313,1846,74,1313,'spruce_log[axis=x]')
    b.fill(1843,73,1313,1845,73,1313,'spruce_slab[type=top]')
    for x in (1840,1841,1843):
        b.set(x,71,1313,'flower_pot')
    for z in (1314,1317):
        b.fill(1840,70,z,1840,73,z,'stripped_dark_oak_log')
    for y in (70,72):
        b.fill(1840,y,1315,1840,y,1316,'spruce_slab[type=top]')
        b.set(1840,y+1,1315,'flower_pot')
    b.fill(1840,74,1314,1840,74,1317,'dark_oak_log[axis=z]')
    b.set(1843,74,1316,'lantern[hanging=true]')
    b.fill(1840,70,1324,1842,70,1324,'stripped_spruce_log[axis=x]')
    b.set(1840,71,1324,'flower_pot')
    b.set(1841,71,1324,'white_carpet')
    for x in (1841,1845):
        b.fill(x,70,1327,x,70,1329,'stripped_dark_oak_log[axis=z]')
        b.set(x,71,1328,'flower_pot')
        for z in (1327,1329):
            b.set(x-1,70,z,'spruce_stairs[facing=west]')
            b.set(x+1,70,z,'spruce_stairs[facing=east]')
    b.fill(1842,70,1330,1844,70,1330,'spruce_slab')
    b.set(1843,74,1328,'lantern[hanging=true]')


def _street_house(b, a, z, s, r, back, kind, shade, *, roof='gable', upper=False):
    """a 为前檐 X，s 指向街心。r 为半面阔，back 为前后檐柱距。"""
    small = r <= 5
    columns = (-r,0,r) if small else (-r,-3,3,r)
    door = 2 if small else 0
    rear = 5 if r == 8 and back >= 12 and not upper and kind in ('length','fruit','tea','china','ware') else door
    face = 'east' if s > 0 else 'west'
    into = 'west' if s > 0 else 'east'
    hall(b,a-s*(back//2),69,z,2*r+1,back+1,bays=len(columns)-1,levels=2 if upper else 1,
         roof=roof,style='service',facing=face[0],base=1,h=7,overhang=1,interior=False)

    def pt(i,y,j,state):
        b.set(a-i*s,y,z+j,state)

    def box(i,y,j,I,Y,J,state):
        b.fill(a-i*s,y,z+j,a-I*s,Y,z+J,state)

    # 重排临街与后檐，不沿用殿屋的正中对开门。两间小屋明间偏南。
    box(0,70,1-r,back,74,r-1,'air')
    box(-4,69,-r,0,69,r,'spruce_planks')
    box(-6,68,-r,-5,68,r,'andesite')
    box(-5,68,-r,-5,68,r,'stone_bricks')
    box(-5,69,door-1,-5,69,door+1,'stone_brick_stairs[facing=' + into + ']')
    box(back+2,69,-3,back+2,69,3,'air')
    box(back+2,69,rear-1,back+2,69,rear+1,'stone_brick_stairs[facing=' + face + ']')
    box(back,70,1-r,back,74,r-1,'white_terracotta')
    box(back,70,1-r,back,70,r-1,'stone_bricks')
    box(back,70,rear-1,back,73,rear+1,'air')
    if rear != door:
        # 货从次间背门入，绕过柜后隔扇。只接到相邻的收货巷。
        end = 19 if s > 0 else 17
        box(back+2,68,rear-1,end,68,rear+1,'andesite')
    for j in columns:
        box(0,70,j,0,75,j,'stripped_spruce_log')
        box(back,70,j,back,75,j,'stripped_spruce_log')
        box(0,75,j,back,75,j,'spruce_log[axis=x]')
    for k in (-r, r):
        box(-2,70,k,0,74,k,'white_terracotta')
        box(-2,70,k,0,70,k,'stone_bricks')
    for l,h in zip(columns,columns[1:]):
        if l < rear < h:
            continue
        box(back,72,l+2,back,73,h-2,'spruce_fence')

    # 檐下挑棚按街段做高低和进退。二层用连续灰瓦腰檐，单层有露檐、支棚和收棚。
    if upper or shade in ('tile','screen'):
        board='deepslate_tile_slab'
    elif shade in ('cinnabar','awning'):
        board='acacia_slab'
    else:
        board='spruce_slab'
    reach = 1 if shade=='bare' else 4 if shade in ('awning','cinnabar') or upper else 3
    box(-reach,75,-r,0,75,r,board)
    if upper:
        box(-2,76,-r,-1,76,r,'deepslate_tiles')
        box(1,76,1-r,back-1,76,r-1,'spruce_planks')
        for j in (-r+2,0,r-2):
            box(0,78,j-1,0,80,j+1,'gray_stained_glass_pane')
            box(0,77,j-1,0,77,j+1,'mangrove_planks')
    if reach >= 3:
        box(-3,74,1-r,-3,74,r-1,'dark_oak_log[axis=z]')
        for j in (-r+1,r-1):
            box(-3,70,j,-3,74,j,'stripped_dark_oak_log')
            box(-2,74,j,-1,74,j,'spruce_log[axis=x]')
        if shade in ('awning','cinnabar') and not upper:
            box(-4,74,1-r,-4,74,r-1,'acacia_slab[type=top]')
        for j in ((-r+2,r-2) if r>=8 else (-r+2,)):
            pt(-3,73,j,'lantern[hanging=true]')

    # 样021-2西边注“槅扇支窗”。红棂、绿色边框为色彩近似。临街只开一部分。
    if a >= 1870 and z > 1248:
        _raised_sashes(pt,box,columns,door,kind)
    else:
        for lo,hi in zip(columns,columns[1:]):
            if lo < door < hi:
                continue
            out = kind in ('cloth','book','fresh','china') and not small
            i = -1 if out else 0
            box(i,70,lo+1,0,70,hi-1,'dark_oak_planks')
            if kind in ('boards','collect') or (kind == 'ledger' and lo > 0):
                box(0,71,lo+1,0,74,hi-1,'spruce_planks')
                box(0,72,lo+1,0,72,hi-1,'dark_oak_log[axis=z]')
                if kind == 'collect' and lo < 0:
                    box(0,71,hi-2,0,73,hi-1,'spruce_fence')
            elif kind == 'cloth' and lo > 0:
                box(-1,74,lo+1,-1,74,hi-1,'dark_oak_log[axis=z]')
                for j,c in zip(range(lo+1,hi),('cyan','white','red','pink')):
                    box(-1,72+j%2,j,-1,73,j,c + '_wool')
                    pt(-1,71,j,c + '_carpet')
            elif kind in ('book','desk'):
                box(i,70,lo+1,i,70,hi-1,'bookshelf')
                if lo < 0:
                    pt(i,71,(lo+hi)//2,'lectern[facing=' + face + ']')
            elif kind in ('kitchen','food','tea','refresh'):
                pt(i,71,lo+1,'flower_pot')
                if kind == 'kitchen' and lo > 0:
                    pt(i,71,hi-1,'pumpkin')
            elif kind in ('length','rolls'):
                box(0,71,lo+1,0,71,hi-1,'red_carpet' if lo < 0 else 'white_carpet')
            elif kind in ('fruit','fresh'):
                box(i,70,lo+1,i,70,hi-1,'barrel[facing=up]')
                pt(i,71,lo+1,'melon')
                pt(i,71,hi-1,'pumpkin')
            else:
                pt(i,71,lo+1,'flower_pot')
                pt(i,71,hi-1,'blue_glazed_terracotta[facing=north]')

    _trading_front(pt,box,z,s,r,kind,shade,upper,columns,door)
    _market_fittings(pt,box,back,r,kind,upper,face)
    if not small:
        box(2,75,-3,2,75,3,'dark_oak_log[axis=z]')
        pt(2,74,0,'lantern[hanging=true]')
    if upper:
        # 侧梯从货间内向前檐登楼。梯洞两侧设护条，前方留完整落脚与横道。
        for j in (5,6):
            for k in range(7):
                i = back-2-k
                box(i,70,j,i,73+k,j,'air')
                pt(i,70+k,j,'spruce_stairs[facing=' + face + ']')
                if k:
                    pt(i,69+k,j,'dark_oak_planks')
        box(back-1,70,3,back-1,73,6,'air')
        box(back-8,77,4,back-5,77,4,'dark_oak_fence')
        box(back-8,77,7,back-5,77,7,'dark_oak_fence')
        box(3,82,-2,3,82,2,'spruce_log[axis=z]')
        pt(3,81,0,'lantern[hanging=true]')
        if kind == 'cloth':
            # 楼上收布按叠、卷、展样三种状态，北墙双层架，架前留净道。
            for i in (1,5,9,back-1):
                box(i,77,-7,i,81,-6,'stripped_spruce_log')
            for i,c in ((2,'white'),(3,'light_blue'),(4,'cyan'),(6,'yellow'),
                        (7,'white'),(8,'red'),(10,'green'),(11,'light_blue'),(12,'white')):
                box(i,77,-7,i,77,-6,'dark_oak_planks')
                box(i,79,-7,i,79,-6,'spruce_slab[type=top]')
                box(i,81,-7,i,81,-6,'spruce_slab')
                box(i,78,-7,i,78,-6,c+'_wool')
                if i!=8:
                    pt(i,80,-7,('blue' if i>9 else 'white')+'_wool')
                    pt(i,80,-6,c+'_carpet')
            # 双足木架上搭两幅长样，临案拆一卷。登楼后能从南面沿案边看。
            for i in (4,9):
                box(i,77,-2,i,81,-2,'stripped_dark_oak_log')
                # 搭样架中段换作细直杆，两端低足让出回看隔架的视线。
                box(i,78,-2,i,80,-2,'dark_oak_fence')
                for j in (-3,-1):
                    pt(i,77,j,'dark_oak_stairs[facing=' + ('south' if j==-3 else 'north') + ']')
            box(4,81,-2,9,81,-2,'spruce_log[axis=x]')
            box(5,78,-2,6,80,-2,'light_blue_wool')
            box(8,79,-2,8,80,-2,'white_wool')
            box(3,77,1,7,77,2,'stripped_dark_oak_log[axis=x]')
            box(3,78,1,6,78,2,'pink_carpet')
            box(7,78,1,7,78,2,'pink_wool')
            pt(7,77,3,'loom')
            pt(4,77,3,'spruce_stairs[facing=south]')
        elif kind == 'desk':
            box(1,77,-7,back-2,80,-7,'bookshelf')
            box(3,77,-4,6,77,-3,'dark_oak_planks')
            pt(4,78,-3,'lectern[facing=south]')
            pt(4,77,-1,'spruce_stairs[facing=south]')
        else:
            box(2,77,-7,back-2,78,-6,'barrel[facing=south]')
            box(2,77,-3,4,77,-3,'spruce_planks')
            pt(3,78,-3,'flower_pot')

    if z < 1200:
        _north_counter(pt, box, kind)


def _raised_sashes(pt, box, cols, door, kind):
    """戏院西缘外檐，门上留亮，次间支窗半启，尽间见木格。"""
    for l,r in zip(cols,cols[1:]):
        box(0,74,l+1,0,74,r-1,'dark_prismarine')
        if l < door < r:
            continue
        box(0,70,l+1,0,70,r-1,'mangrove_planks')
        if kind in ('boards','account') or (len(cols)>4 and (l==cols[0] or r==cols[-1])):
            box(0,71,l+1,0,73,r-1,'mangrove_fence')
            for j in (l+1,r-1):
                box(0,71,j,0,73,j,'stripped_mangrove_log')
        else:
            box(-1,73,l+1,-1,73,r-1,'mangrove_slab[type=top]')
            for j in (l+1,r-1):
                pt(-1,72,j,'spruce_fence')
                pt(-1,71,j,'spruce_fence')
                pt(-1,70,j,'dark_oak_planks')
            if kind in ('ware','china','utensil','food','tea','refresh'):
                pt(0,71,(l+r)//2,'flower_pot')
            elif kind == 'fresh':
                pt(0,71,(l+r)//2,'melon')


def _south_five(b, u, v):
    """样021-2，西穿堂南五间。明间加宽，梢间从内线，次间前出支窗。"""
    x, z = P(u, v - 1.25)
    a = x - 5
    # 同图清音阁下层折算约25.9 × 10.5格。南山仍在第三组屋之前，不推挤南巷。
    _hall(b, u, v - 1.25, 27, 11, 5, 'service', 'w', 'gable', o=1, h=7, interior=False)
    b.fill(a - 5, 68, z - 13, a - 2, 68, z + 13, 'andesite')
    b.fill(a - 1, 69, z - 13, a - 1, 69, z + 13, 'stone_bricks')
    b.fill(a, 70, z - 12, a + 9, 75, z + 12, 'air')
    b.fill(a, 75, z - 13, a, 75, z + 13, 'dark_oak_log[axis=z]')
    b.fill(a + 2, 75, z - 13, a + 2, 75, z + 13, 'spruce_log[axis=z]')
    for j in (-13, -8, -3, 3, 8, 13):
        b.fill(a, 70, z+j, a, 74, z+j, 'stripped_dark_oak_log')
        b.fill(a + 1, 75, z+j, a + 9, 75, z+j, 'dark_oak_log[axis=x]')
        b.set(a - 1, 75, z+j, 'dark_oak_stairs[half=top,facing=east]')
        b.fill(a + 2, 70, z+j, a + 2, 74, z+j, 'stripped_spruce_log')
    # 前沿三处短出，中阔侧窄。按浅踏步处理，不把每处都解作门。
    for off, width in ((-6,3),(0,5),(6,3)):
        b.fill(a-2,69,z+off-width//2,a-2,69,z+off+width//2,'stone_brick_stairs[facing=east]')
    b.fill(a,74,z-2,a,74,z+2,'dark_prismarine')
    b.fill(a,73,z-1,a,73,z+1,'mangrove_fence')
    for s in (-1,1):
        # 廊外小巷不延台基，保留背巷原有接阶。
        b.fill(a-1,69,z+14*s,a+10,69,z+14*s,'air')
        b.set(a+11,69,z+14*s,'stone_brick_stairs[facing=' + ('north' if s>0 else 'south') + ']')
        # 中三间朱线同进退。明间折扇收于两边，露三格通道，向后正对门。
        j = z + 3*s
        b.fill(a,70,j-s,a+1,73,j-s,'mangrove_fence')
        for h in (70,73):
            b.fill(a,h,j-s,a+1,h,j-s,'stripped_mangrove_log[axis=x]')
        # 两道沿进深分隔，沿用偏后过门以照顾内间。内门宽和透棂高度系拟。
        b.fill(a+1,70,j,a+9,74,j,'spruce_planks')
        b.fill(a+1,74,j,a+9,74,j,'dark_oak_log[axis=x]')
        b.fill(a+3,72,j,a+5,73,j,'spruce_fence')
        b.fill(a+7,70,j,a+8,73,j,'air')
        b.set(a+5,74,z+2*s,'spruce_log[axis=z]')
        b.set(a+5,73,z+2*s,'lantern[hanging=true]')
        # 支窗下实、上挑。绘本只参色带，透光、框扇开度及案高酌拟。
        b.fill(a,70,z+4*s,a,70,z+7*s,'dark_prismarine')
        b.fill(a,74,z+4*s,a,74,z+7*s,'dark_prismarine')
        b.fill(a,71,z+5*s,a,71,z+6*s,'mangrove_slab')
        for i in (4,7):
            b.fill(a,71,z+i*s,a,73,z+i*s,'stripped_mangrove_log')
            b.set(a-1,73,z+i*s,'mangrove_stairs[half=top,facing=east]')
        b.fill(a,73,z+4*s,a,73,z+7*s,'mangrove_slab[type=top]')
        b.fill(a-1,73,z+5*s,a-1,73,z+6*s,'mangrove_slab[type=top]')
        b.fill(a+1,70,z+4*s,a+1,70,z+7*s,'dark_oak_planks')
        b.set(a+1,71,z+7*s,'flower_pot')
        b.set(a+1,71,z+5*s,'white_carpet')
        b.fill(a+3,75,z+4*s,a+3,75,z+7*s,'spruce_log[axis=z]')
        b.set(a+3,74,z+5*s,'lantern[hanging=true]')
        # 次、梢间隔墙。梢间留两格深内廊，门扇收在内线，出入不借看楼。
        j = z+8*s
        b.fill(a+1,70,j,a+9,74,j,'spruce_planks')
        b.fill(a+1,74,j,a+9,74,j,'dark_oak_log[axis=x]')
        b.fill(a+3,70,j,a+4,73,j,'air')
        b.fill(a+7,70,j,a+8,73,j,'air')
        b.fill(a+2,74,j+s,a+2,74,j+4*s,'dark_oak_log[axis=z]')
        b.fill(a+2,70,j+s,a+2,73,j+4*s,'spruce_planks')
        b.fill(a+2,71,j+2*s,a+2,73,j+3*s,'spruce_fence')
        b.fill(a+2,70,j+s,a+2,73,j+s,'air')
        b.set(a,74,j+2*s,'lantern[hanging=true]')
        b.fill(a+7,70,z+4*s,a+7,74,z+7*s,'spruce_planks')
        b.fill(a+7,72,z+4*s,a+7,73,z+6*s,'spruce_fence')
        b.fill(a+5,75,j+s,a+5,75,j+4*s,'spruce_log[axis=z]')
        b.set(a+5,74,j+2*s,'lantern[hanging=true]')
        b.fill(a+9,70,j+s,a+9,71,j+4*s,'barrel[facing=west]')
    # 图上北次间有两隔和靠后墙的小回折，南次间仅一隔。凹处不拟用途。
    b.fill(a+5,70,z-7,a+5,74,z-4,'spruce_planks')
    b.fill(a+5,72,z-7,a+5,73,z-5,'dark_oak_fence')
    b.fill(a+5,70,z-6,a+5,73,z-6,'air')
    for j in (-7,-4):
        b.fill(a+9,70,z+j,a+9,73,z+j,'stripped_spruce_log')
    b.fill(a+9,74,z-7,a+9,74,z-4,'dark_oak_log[axis=z]')
    b.fill(a+9,70,z-6,a+9,70,z-5,'spruce_slab[type=top]')
    b.fill(a+9,73,z-6,a+9,73,z-5,'spruce_fence')
    # 南梢间折角、北梢间短隔按图。搁板、收纳和点收案沿用市罢还货的情境，不挂牌。
    b.fill(a+8,70,z-12,a+8,74,z-9,'spruce_planks')
    b.fill(a+8,70,z-10,a+9,73,z-10,'air')
    b.set(a+9,73,z-10,'spruce_slab[type=top]')
    b.fill(a+3,70,z-12,a+4,71,z-11,'barrel[facing=south]')
    b.fill(a+5,70,z-12,a+7,70,z-12,'barrel[facing=south]')
    b.fill(a+5,71,z-12,a+7,71,z-12,'spruce_slab[type=top]')
    b.fill(a+6,72,z-12,a+7,72,z-12,'spruce_slab')
    b.fill(a+6,70,z+11,a+9,70,z+11,'spruce_planks')
    b.fill(a+6,70,z+11,a+6,70,z+12,'spruce_planks')
    b.set(a+7,71,z+11,'lectern[facing=north]')
    b.set(a+6,71,z+11,'white_carpet')
    b.set(a+7,70,z+10,'spruce_stairs[facing=north]')
    b.fill(a+5,70,z+4,a+6,70,z+4,'barrel[facing=up]')


def _street_paving(b, lo, hi):
    """绢本的浅色中路，两旁土色较深，横巷口仍保留整段石路。"""
    for z in range(lo,hi+1):
        if abs(z-1072) <= 2 or abs(z-1306) <= 3:
            continue
        for x in (1856,1862):
            b.fill(x,68,z,x+2,68,z,'packed_mud')
        b.fill(1859,68,z,1861,68,z,'smooth_stone')


def _north_unloading(b):
    """门北退下的便案。正月有撤铺与买卖摊子的记载，位置、棚架和余物按情境拟设。"""
    # 绢本中浅色路不断。延到两端门阶下，中途不增槛。草地只在近屋处借作收摊。
    _street_paving(b,1155,1175)
    _street_paving(b,1185,1195)
    for side in (-1,1):
        a=1860+5*side
        b.fill(a,68,1155,a,68,1169,'andesite')
        b.fill(a+side,68,1156,a+4*side,68,1169,'packed_mud')
    # 饮铺楼下向南，短棚尚留一幅旧篷，南半已卸。进出在案后与两端。
    x,z=1866,1159
    for i in (0,4):
        for j in (0,6):
            b.fill(x+i,69,z+j,x+i,72,z+j,'spruce_fence')
            b.set(x+i,73,z+j,'stripped_spruce_log[axis=z]')
        b.fill(x+i,73,z+1,x+i,73,z+5,'spruce_fence')
    b.fill(x+1,73,z+6,x+3,73,z+6,'spruce_fence')
    for j in (0,3):
        b.fill(x+1,73,z+j,x+3,73,z+j,'stripped_spruce_log[axis=x]')
    for i in range(5):
        b.fill(x+i,74,z,x+i,74,z+3,'birch_slab' if i else 'spruce_slab')
    b.fill(x,69,z+1,x,69,z+4,'dark_oak_slab[type=top]')
    for j in (1,4):
        b.set(x,69,z+j,'stripped_spruce_log')
    b.set(x,70,z+1,'flower_pot')
    b.set(x,70,z+2,'white_carpet')
    b.set(x,70,z+4,'flower_pot')
    b.set(x+3,69,z+1,'barrel[facing=up]')
    b.set(x+3,69,z+2,'cauldron')
    b.fill(x+4,69,z+3,x+4,69,z+5,'spruce_slab')
    # 西侧板铺的小案与木匣，长板已落架，端头显出高低差。
    x,z=1854,1162
    for i in (0,-3):
        for j in (1,5):
            b.set(x+i,69,z+j,'stripped_spruce_log')
        # 背街的一侧留两格，板架里外可以往来。
        b.fill(x+i,69,z+2,x+i,69,z+(4 if i==0 else 2),'dark_oak_slab[type=top]')
    b.fill(x-3,70,z+1,x,70,z+2,'stripped_spruce_log[axis=x]')
    b.fill(x-2,71,z+1,x,71,z+2,'spruce_slab')
    b.fill(x-3,70,z+5,x,70,z+5,'spruce_slab')
    b.fill(x-4,69,z-1,x-3,69,z,'barrel[facing=up]')
    b.set(x-4,70,z,'barrel[facing=east]')


def _street_bridge_eaves(b,a,c):
    """绢本两楼向南落坡。保持本段进深，压短端坡，脊长与北面做法推拟。"""
    x0,x1=a-1,c+1
    for x in range(x0,x1+1):
        for z in range(1137,1156):
            for h in range(83,90):
                if b.get(x,h,z) is not None:
                    b.set(x,h,z,'air')
    for z in (1141,1146,1151):
        b.fill(a,82,z,c,82,z,'spruce_log[axis=x]')
    for x in range(x0,x1+1):
        dx=min(x-x0,x1-x)
        for z in range(1137,1156):
            dz=min(z-1137,1155-z)
            d=min(dx*2,dz)
            h=83+d//2
            if d>=2:
                b.set(x,h-1,z,'spruce_planks')
            if z==1146 and dx>=5:
                b.set(x,h,z,'polished_deepslate')
                b.set(x,h+1,z,'polished_deepslate_slab')
            elif dz//2==dx:
                b.set(x,h,z,'polished_deepslate')
                b.set(x,h+1,z,'deepslate_tile_slab')
            else:
                b.set(x,h,z,'deepslate_tiles' if dx*2<dz or d%2 else 'deepslate_tile_slab')


def _street_south_windows(b):
    """《坐石临流》绢本北街南头两楼，向桥各见三组浅色窗。晚期扇式及屋内用途未详。"""
    # 原幅三组宽窗靠街端另夹窄扇。窄扇对街相望，不把它多算一间。
    for axes in ((1833,1838,1843,1847,1849),(1871,1873,1877,1881,1885)):
        a,c=axes[0],axes[-1]
        _street_bridge_eaves(b,a,c)
        b.fill(a,77,1154,c,77,1154,'mangrove_planks')
        b.fill(a,78,1154,c,80,1154,'white_stained_glass_pane')
        b.fill(a,81,1154,c,81,1154,'stripped_spruce_log[axis=x]')
        for x in axes:
            b.fill(x,77,1154,x,81,1154,'stripped_dark_oak_log')
        for u,v in zip(axes,axes[1:]):
            if v-u==2:
                continue
            # 四扇的细棂在格内合并。中间一线朱色，扇心暖白，窄扇透光。
            i=(u+v)//2
            b.fill(i,78,1154,i,80,1154,'stripped_mangrove_log')
            for p in (u+1,v-1):
                b.fill(p,78,1154,p,80,1154,'white_terracotta')
        b.fill(a,82,1155,c,82,1155,'dark_prismarine_slab[type=top]')
        # 下承短檐，靠扇内的挑梁不越过南侧梯洞。
        b.fill(a-1,76,1155,c+1,76,1155,'deepslate_tile_slab')
        for x in axes:
            b.set(x,75,1155,'spruce_slab[type=top]')
        for x in (a+2,c-2):
            b.fill(x,82,1152,x,82,1154,'spruce_log[axis=z]')
            b.set(x,81,1153,'lantern[hanging=true]')
    # 戏后撤摊只作情境提示。西楼上不用成排货桶，改为收起的长板，东楼保留旧陈设。
    b.fill(1835,77,1139,1847,78,1140,'air')
    b.fill(1845,77,1143,1847,78,1143,'air')
    for x in (1835,1841):
        b.fill(x,77,1139,x,80,1140,'stripped_spruce_log')
        b.set(x,77,1141,'spruce_stairs[facing=north]')
    b.fill(1836,77,1139,1840,77,1140,'stripped_dark_oak_log[axis=x]')
    b.fill(1836,79,1139,1840,79,1140,'stripped_spruce_log[axis=x]')
    b.fill(1837,80,1139,1840,80,1139,'spruce_slab')
    b.fill(1843,77,1139,1846,77,1139,'dark_oak_planks')
    b.fill(1844,78,1139,1846,78,1139,'spruce_slab')


def _north_rows(b):
    """北段留两处横巷，屋脊近街成行，侧面宽窄及进深随背后院落。"""
    # 横街两边留下收货小路。房背接窄巷，前檐退让处以条石补齐街面。
    b.fill(1888,68,1034,1889,68,1148,'andesite')
    b.fill(1829,68,1034,1830,68,1065,'andesite')
    b.fill(1829,68,1065,1835,68,1066,'andesite')
    b.fill(1834,68,1066,1835,68,1070,'andesite')
    b.fill(1829,68,1071,1830,68,1152,'andesite')
    for z in (1036,1054,1092,1110,1128,1146):
        b.fill(1830,68,z-1,1838,68,z+1,'andesite')
        b.fill(1883,68,z-1,1888,68,z+1,'andesite')
    for l,h in ((1028,1062),(1084,1154)):
        b.fill(1854,68,l,1866,68,h,'andesite')
    _street_paving(b,1028,1154)
    # 西列，纵深、腰檐和卷棚仍以绢本街景与本区旧柱网为参照。
    _street_house(b,1849,1036,1,8,16,'length','awning',roof='juan')
    _street_house(b,1849,1054,1,8,12,'fruit','open')
    _street_house(b,1849,1092,1,8,16,'kitchen','awning',roof='juan')
    _street_house(b,1849,1110,1,8,12,'ware','bare')
    _street_house(b,1849,1128,1,8,14,'cloth','tile',upper=True)
    _street_house(b,1849,1146,1,8,16,'boards','open',roof='juan',upper=True)
    # 东列，北端书案、南端备饮，正对西排绸布的一间仍保留旧导览的书架。
    _street_house(b,1871,1036,-1,8,12,'tea','open')
    _street_house(b,1871,1054,-1,8,14,'desk','tile',upper=True)
    _street_house(b,1871,1092,-1,8,14,'china','bare')
    _street_house(b,1871,1110,-1,8,14,'rolls','cinnabar',roof='juan')
    _street_house(b,1871,1128,-1,8,12,'book','open')
    _street_house(b,1871,1146,-1,8,14,'refresh','tile',upper=True)

    _north_unloading(b)
    _street_south_windows(b)
    # 乾隆绢本北街两旁树形、疏密不同。算作节期景象，避开后门、横街和桥门视廊。
    _bank_tree(b,1855,68,1045,[
        [(0,4,0), (1,7,-2), (2,10,-3), (3,2,3)],
        [(0,4,0), (1,6,2), (0,9,3), (2,2,3)],
        [(0,4,0), (1,8,1), (2,13,1), (3,2,3)]])
    _bank_tree(b,1865,68,1085,[
        [(0,4,0), (-1,7,0), (-1,9,2), (2,2,3)],
        [(0,4,0), (0,6,-2), (0,7,-4), (2,1,3)]],flower=True)
    _bank_tree(b,1855,68,1101,[
        [(0,5,0), (1,8,-1), (1,12,-2), (3,3,3)],
        [(0,5,0), (1,8,-1), (3,9,0), (2,2,3)],
        [(0,5,0), (0,7,2), (0,9,4), (2,2,3)]])
    _bank_tree(b,1865,68,1138,[
        [(0,4,0), (-1,6,-2), (-1,8,-2), (2,1,3)],
        [(0,4,0), (-1,9,1), (-2,11,3), (3,2,3)]],flower=True)


def _street_side_gate(b):
    """样021-1-2。角门收在司房内槛线附近，井与较大的北框处在门外街侧。"""
    x, z = 1846, 1308
    b.fill(1836,68,z-3,1850,68,z+3,'andesite')
    b.fill(1836,68,z-1,1858,68,z+1,'andesite')
    b.fill(x,68,z-1,x,68,z+1,'smooth_stone')
    for s in (-1,1):
        a = z+2*s
        c = z+3*s
        b.set(x,69,c,'stone_bricks')
        b.fill(x,70,c,x,72,c,'white_terracotta')
        b.set(x,73,c,'deepslate_tile_slab')
        # 两山之间只作短墙，开扇收向里侧。墨线不能定槛高、顶式和开合。
        b.set(x,69,a,'polished_andesite')
        b.fill(x,70,a,x,73,a,'stripped_dark_oak_log')
        b.fill(x-2,69,a,x-1,72,a,'spruce_planks')
        for h in (69,72):
            b.fill(x-2,h,a,x-1,h,a,'stripped_dark_oak_log[axis=x]')
        b.set(x+1,72,a,'dark_oak_stairs[half=top,facing=west]')
        b.fill(x-1,73,a,x+1,73,a,'dark_oak_log[axis=x]')
        b.fill(x+s,74,z-3,x+s,74,z+3,'deepslate_tile_stairs[facing='
               + ('west' if s>0 else 'east') + ']')
    b.fill(x,73,z-1,x,73,z+1,'stripped_spruce_log[axis=z]')
    b.fill(x,74,z-3,x,74,z+3,'deepslate_tiles')
    b.fill(x,75,z-3,x,75,z+3,'deepslate_tile_slab')
    # 井旁双框比井口约宽一倍。以三格见方的铺地保留内外线，不定是池或祠。
    # 井口约一格余。用盛水坩埚的暗圈和内水面示意，不造井亭或凭空接通水路。
    u, v = 1852, 1316
    b.fill(u-1,68,v-4,u+1,68,v-2,'stone_bricks')
    b.set(u,68,v-3,'chiseled_stone_bricks')
    b.fill(u-1,68,v-1,u+1,68,v+1,'polished_andesite')
    b.set(u,68,v,'smooth_stone')
    b.set(u,69,v,'water_cauldron[level=3]')
    # 四围薄板只补口外窄边，不把整个三格地坪都砌成井圈。
    for dx,dz,face in ((-1,0,'west'),(1,0,'east'),(0,-1,'north'),(0,1,'south')):
        b.set(u+dx,69,v+dz,'dark_oak_trapdoor[open=true,facing='+face+']')


def _market_return_roof(b):
    """桥东楼顶。按转角平面接两条脊，西北角出斜脊，东南角收谷。坡度为推拟。"""
    for x in range(1867,1884):
        u=x-1873
        for z in range(1248,1276):
            v=z-1254
            if u>5 and v>5:
                continue
            if u<=0 and v<=0:
                d=max(-u,-v)
            elif u>0 and v>0:
                d=min(u,v)
            else:
                d=-u if u<=0 else -v
            # 东山和南山露白。端墙只上抵各自坡面，下檐不堵廊步。
            y=83+max(0,(5-d)//2)
            if x==1882 and -5<=v<=4 or z==1274 and -5<=u<=4:
                b.fill(x,82,z,x,y-1,z,'white_terracotta')
            if d<=5:
                b.set(x,y-1,z,'spruce_planks' if d>=2 else 'deepslate_tiles')
            if d==6 and v==-6 and u==-6:
                b.set(x,y,z,'polished_deepslate')
                b.set(x,y+1,z,'deepslate_tile_slab')
            elif d==0 or (u==v and u<0):
                b.set(x,y,z,'polished_deepslate')
                b.set(x,y+1,z,'polished_deepslate_slab')
            elif d%2 or d==6:
                b.set(x,y,z,'deepslate_tile_slab')
            else:
                b.set(x,y,z,'deepslate_tiles')
    for x,z in ((1873,1275),(1883,1254)):
        b.set(x,86,z,'polished_deepslate')


def _market_corner(b):
    """东列转角楼。样021-18、021-2按戏台同页比量。底层收廊，楼上槛扇另退一格。"""
    # 控制东山，X1883 留通戏院墙下。北折间前、西面第二间前两道短凸线各约四格。
    b.fill(1866,68,1250,1866,68,1274,'stone_bricks')
    b.fill(1878,68,1259,1882,68,1275,'andesite')
    b.fill(1882,68,1249,1883,68,1259,'andesite')
    b.fill(1867,68,1248,1882,68,1249,'andesite')
    b.fill(1867,69,1249,1877,69,1274,'spruce_planks')
    b.fill(1878,69,1249,1882,69,1258,'spruce_planks')
    b.fill(1878,69,1260,1880,69,1264,'spruce_planks')
    b.fill(1866,69,1260,1866,69,1263,'stone_brick_stairs[facing=east]')
    b.fill(1878,69,1248,1881,69,1248,'stone_brick_stairs[facing=south]')
    b.fill(1881,69,1261,1881,69,1263,'stone_brick_stairs[facing=west]')
    b.fill(1868,76,1249,1877,76,1274,'spruce_planks')
    b.fill(1878,76,1249,1882,76,1258,'spruce_planks')
    # 下槛线分别离西、北檐二格，内进深各七格。上层无单独平面，借穿梁承楼层槛窗。
    for f,wx,nz in ((70,1870,1251),(77,1871,1252)):
        bays=(nz,1258,1264,1269,1274)
        b.fill(1877,f,1258,1877,f+4,1274,'white_terracotta')
        b.fill(1877,f,1258,1882,f+4,1258,'white_terracotta')
        b.fill(1882,f,nz,1882,f+4,1258,'white_terracotta')
        b.fill(wx,f,1274,1877,f+4,1274,'white_terracotta')
        for z in (1249,*bays):
            b.fill(1868,f+5,z,1882 if z<=1258 else 1877,f+5,z,'spruce_log[axis=x]')
        for x,end in ((1868,1274),(wx,1274),(1877,1274),(1882,1258)):
            b.fill(x,f+5,1249,x,f+5,end,'dark_oak_log[axis=z]')
            for z in (1249,*bays):
                if z>end or x==1868 and z==nz:
                    continue
                b.set(x,f,z,'polished_andesite' if f==70 else 'spruce_planks')
                b.fill(x,f+1,z,x,f+4,z,'stripped_dark_oak_log')
        # 折角间的两面密线与隔间长框分作。底层每面三组，上层留支窗，开度及色取意。
        for i in range(1,1877-wx):
            for x,z in ((wx+i,nz),(wx,nz+i)):
                b.set(x,f,z,'mangrove_planks')
                b.set(x,f+4,z,'dark_oak_fence')
                if f==70:
                    # 图104两横刻分三组，扇心用透光竖片，间隔以短木落在窗裙上。
                    b.fill(x,f+1,z,x,f+3,z,'white_stained_glass_pane')
                    if i in ((2,4) if x==wx else (2,5)):
                        b.fill(x,f+1,z,x,f+3,z,'mangrove_fence')
                    elif x==wx:
                        b.fill(x,f+1,z,x,f+2,z,'air')
                        b.fill(x-1,f+3,z,x,f+3,z,'spruce_slab[type=top]')
                elif i in (2,4):
                    b.fill(x,f+1,z,x,f+3,z,'mangrove_fence')
                elif x==wx:
                    b.fill(x-1,f+3,z,x,f+3,z,'spruce_slab[type=top]')
                else:
                    b.fill(x,f+1,z,x,f+3,z,'white_stained_glass_pane')
        # 北折间向河开口，东西各收一扇。西面第二间外通，后二间依过程图各四格编排。
        for x in (1878,1881):
            b.set(x,f,nz,'mangrove_planks')
            b.fill(x,f+1,nz,x,f+3,nz,'spruce_fence')
        b.fill(1878,f+4,nz,1881,f+4,nz,'dark_oak_fence')
        b.fill(1879,f+3,nz-1,1880,f+3,nz,'spruce_slab[type=top]')
        for z in (1259,1263):
            b.set(wx,f,z,'mangrove_planks')
            b.fill(wx,f+1,z,wx,f+3,z,'spruce_fence')
        b.fill(wx,f+4,1259,wx,f+4,1263,'dark_oak_fence')
        for lo in (1264,1269):
            b.fill(wx,f,lo+1,wx,f,lo+4,'mangrove_planks')
            b.fill(wx,f+4,lo+1,wx,f+4,lo+4,'dark_oak_fence')
            for i in range(1,5):
                if lo==1264 and f==77 and i in (2,3):
                    b.fill(wx-1,f+3,lo+i,wx,f+3,lo+i,'spruce_slab[type=top]')
                else:
                    b.fill(wx,f+1,lo+i,wx,f+3,lo+i,'spruce_fence' if i in (1,4) else 'white_stained_glass_pane')
        for z in (1258,1269):
            b.set(wx-1,f+4,z,'lantern[hanging=true]')
        b.set(1877,f+4,nz-1,'lantern[hanging=true]')
        b.set(1874,f+4,1264,'lantern[hanging=true]')
    # 回廊和出挑腰檐。南端与东端各封二格宽的廊口。
    b.fill(1867,76,1249,1867,76,1274,'deepslate_tile_slab')
    b.fill(1867,76,1248,1882,76,1248,'deepslate_tile_slab')
    b.fill(1868,77,1250,1868,77,1273,'dark_oak_fence')
    b.fill(1869,77,1249,1881,77,1249,'dark_oak_fence')
    b.fill(1869,77,1274,1870,77,1274,'dark_oak_fence')
    b.fill(1882,77,1250,1882,77,1251,'dark_oak_fence')
    for z in bays[1:-1]:
        b.set(1868,77,z,'spruce_planks')
    for x in (1871,1877):
        b.set(x,77,1249,'spruce_planks')
    b.fill(1877,70,1261,1877,73,1263,'air')
    b.fill(1877,74,1261,1877,74,1263,'spruce_log[axis=z]')
    b.fill(1877,78,1260,1877,79,1262,'spruce_fence')
    # 无确证营业货类。上下楼各留空格，临水置窄案，南端楼梯的位置及形式为游览处理。
    b.fill(1878,70,1257,1880,72,1257,'spruce_planks')
    b.fill(1878,71,1257,1879,71,1257,'air')
    b.fill(1873,70,1253,1875,70,1253,'dark_oak_planks')
    b.set(1874,70,1255,'spruce_slab')
    b.fill(1872,70,1266,1872,70,1268,'spruce_planks')
    b.fill(1872,77,1253,1872,77,1256,'spruce_slab')
    b.fill(1879,77,1256,1880,77,1257,'dark_oak_planks')
    b.set(1880,78,1257,'lantern')
    b.fill(1874,77,1267,1874,77,1271,'dark_oak_fence')
    for n in range(7):
        z=1265+n
        b.fill(1875,70,z,1876,70+n,z,'spruce_planks')
        b.fill(1875,70+n,z,1876,70+n,z,'spruce_stairs[facing=south]')
        b.fill(1875,71+n,z,1876,74+n,z,'air')
    b.fill(1875,77,1266,1876,77,1266,'dark_oak_fence')
    _market_return_roof(b)


def _bridge_street_frames(b):
    """原幅《坐石临流》桥南两侧的窄白幅。一侧低朱架，一侧小覆檐，均不题字。"""
    # 只见形色。离桥距离、形制和存续推拟。两杆错开，留通街的九格路。
    b.fill(1854,69,1250,1854,78,1250,'white_wool')
    b.fill(1855,69,1250,1855,79,1250,'mangrove_fence')
    b.set(1854,79,1250,'stripped_mangrove_log[axis=x]')
    for z in (1249,1251):
        b.fill(1854,69,z,1855,69,z,'mangrove_fence')
    b.fill(1866,69,1273,1866,78,1273,'mangrove_fence')
    b.fill(1865,70,1273,1865,77,1273,'white_wool')
    b.fill(1865,78,1273,1866,78,1273,'stripped_birch_log[axis=x]')
    b.fill(1864,79,1272,1867,79,1274,'deepslate_tile_slab')
    b.fill(1865,79,1273,1866,79,1273,'polished_deepslate')
    b.fill(1865,80,1273,1866,80,1273,'polished_deepslate_slab')


def _market_south_edge148(b):
    """桥南两幅与街尾临篱一角。地盘定外框，坐石临流图取低檐、折墙和疏篱。"""
    # 绢本西幅下端朱架横档、东幅檐下黄边与翘角。保留原错位，不填字。
    for c in (1249, 1251):
        b.fill(1854,70,c,1855,70,c,'mangrove_fence')
    b.set(1865,77,1273,'yellow_terracotta')
    for x in (1864, 1867):
        for z in (1272, 1274):
            b.set(x,79,z,'deepslate_tiles')
            b.set(x,80,z,'deepslate_tile_slab')

    # 图102尽端双框。南侧短出，按绢本树后小檐与居中套框作低构。
    # 不凿井，不定神龛、牌楼或铺名。南面留退进，内框不接背巷。
    post = 'stripped_spruce_log'
    cross = 'dark_oak_log[axis=x]'
    tie = 'dark_oak_log[axis=z]'
    for x in (1837, 1841):
        b.fill(x,69,1371,x,69,1374,'stone_bricks')
        b.fill(x,70,1371,x,72,1374,'white_terracotta')
        for z in (1371, 1374):
            b.fill(x,69,z,x,72,z,post)
        b.fill(x,73,1371,x,73,1375,tie)
    b.fill(1838,69,1371,1840,72,1371,'white_terracotta')
    b.fill(1838,69,1372,1840,69,1372,'polished_andesite')
    for x in (1838, 1840):
        b.fill(x,70,1372,x,72,1372,'stripped_dark_oak_log')
    b.fill(1839,70,1372,1839,71,1372,'oak_trapdoor[open=true,facing=south]')
    b.set(1839,72,1372,cross)
    for z in (1371, 1373, 1375):
        b.fill(1837,73,z,1841,73,z,cross)
    b.fill(1838,69,1376,1840,69,1376,'stone_brick_slab')
    for i in range(-3,4):
        for j in range(-3,4):
            r = max(abs(i),abs(j))
            a, c = 1839+i, 1373+j
            if r == 3:
                b.set(a,73,c,'deepslate_tile_slab[type=top]')
                if abs(i)==abs(j):
                    b.set(a,74,c,'polished_deepslate_slab')
            else:
                b.set(a,74,c,'deepslate_tile_slab' if r==2 and abs(i)!=abs(j) else 'deepslate_tiles')
                if r==1:
                    b.set(a,75,c,'deepslate_tile_slab')
    b.set(1839,75,1373,'polished_deepslate')

    # 西列末屋的西南角接单线，至短屋东北角。折退量受北侧既有排房限制。
    # 后巷在墙内收，外缘沿街与南口走，不在墙中另穿门。
    for x,z,u,v,cap in ((1831,1368,1838,1368,cross),(1831,1369,1831,1376,tie),
                        (1830,1376,1830,1376,cross)):
        b.fill(x,69,z,u,69,v,'stone_bricks')
        b.fill(x,70,z,u,72,v,'white_terracotta')
        b.fill(x,73,z,u,73,v,cap)
        b.fill(x,74,z,u,74,v,'deepslate_tile_slab')
    # 折墙压在原山墙石脚之上，仍用铺房抹角挑木收头。
    b.set(1838,69,1368,'andesite')
    b.set(1838,74,1368,'dark_oak_stairs[facing=east,half=top]')

    # 图版一及河图在西列后墙西侧另见小屋南凸，离抱朴草堂南排尚有一院。
    # 绢本、刻本均为中门两窗。贴样分格有异，取绢本面阔三间，进深与梁架推拟。
    b.fill(1816,69,1375,1829,69,1381,'stone_bricks')
    b.fill(1817,69,1376,1828,69,1380,'spruce_planks')
    b.fill(1816,70,1375,1829,74,1375,'white_terracotta')
    for x in (1816,1820,1825,1829):
        if x in (1816,1829):
            b.fill(x,70,1376,x,74,1380,'white_terracotta')
            b.fill(x,75,1376,x,75,1380,'spruce_planks')
            b.set(x,76,1378,'spruce_planks')
        for z in (1375,1381):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,post)
        b.fill(x,74,1375,x,74,1381,tie)
    for x in (1817,1826):
        b.fill(x,70,1381,x+2,70,1381,'polished_andesite')
        b.fill(x,71,1381,x+2,72,1381,'white_stained_glass_pane')
        b.fill(x,73,1381,x+2,73,1381,'spruce_fence')
        b.fill(x,70,1380,x+2,70,1380,'spruce_slab')
    for z in (1375,1381):
        b.fill(1816,74,z,1829,74,z,cross)
    for x in (1821,1824):
        b.fill(x,70,1381,x,73,1381,'stripped_dark_oak_log')
        b.fill(x,70,1380,x,72,1380,'spruce_trapdoor[open=true,facing=north]')
    b.fill(1822,73,1381,1823,73,1381,'spruce_planks')
    b.fill(1821,69,1382,1824,69,1382,'stone_brick_stairs[facing=north]')
    for j in range(-4,5):
        h = 77-(abs(j)+1)//2
        z = 1378+j
        b.fill(1815,h,z,1830,h,z,'deepslate_tiles' if j%2 else 'deepslate_tile_slab')
        for x in (1815,1830):
            b.set(x,h,z,'polished_deepslate' if j%2 else 'polished_deepslate_slab')
    b.fill(1816,76,1378,1829,76,1378,cross)
    for x in (1818,1827):
        b.set(x,75,1378,'lantern[hanging=true]')

    # 南面篱呈弧形，西绕屋山，中部有缺。只作疏篱，留三格，不加门楼。
    for x,z,u,v in ((1814,1378,1815,1378),(1814,1379,1814,1383),
                    (1814,1383,1815,1383),(1815,1384,1815,1385),
                    (1816,1385,1817,1385),(1817,1386,1819,1386),
                    (1819,1387,1829,1387),(1833,1387,1843,1387),
                    (1843,1386,1845,1386),(1845,1385,1847,1385),
                    (1847,1382,1847,1384),(1847,1381,1848,1381),
                    (1848,1377,1848,1380)):
        b.fill(x,69,z,u,69,v,'oak_fence')
    for x,z in ((1814,1380),(1815,1384),(1819,1386),(1822,1387),
                (1826,1387),(1835,1387),(1839,1387),(1843,1386),(1847,1383),(1848,1379)):
        b.set(x,70,z,'flowering_azalea_leaves[persistent=true]' if x%2 else 'oak_leaves[persistent=true]')


def _south_rows(b):
    """图160两侧进退和样021-2穿堂以南的五、三、三、二、二开间。"""
    b.fill(1851,68,1250,1869,68,1388,'andesite')
    _street_paving(b,1249,1388)
    # 样021-1-2南街中线题方砖，穿过横巷。三列用见缝的整方砖，不推及北街。
    b.fill(1859,68,1249,1861,68,1388,'polished_andesite')
    # 西列，过桥先见折楼四段与窄两间。横巷口错开，正对戏场西穿堂。
    _west_bridge_shop(b)
    _street_house(b,1848,1280,1,4,8,'account','bare')
    _street_duty(b, tea=False)
    _street_duty(b, tea=True)
    _street_house(b,1849,1342,1,8,10,'collect','open')
    _street_house(b,1849,1360,1,8,10,'ledger','bare',roof='juan')
    # 东列，背后紧贴看楼和库房。留夹道，不另凿通看楼的门。
    _market_corner(b)
    _street_house(b,1873,1281,-1,5,6,'utensil','bare',roof='juan')
    _south_five(b,533,619.5)
    _south_threes(b)
    _end_pair(b, True)
    _end_pair(b, False)
    # 贴院墙的窄路由临街横巷转入。五间后门仍在原处，石阶接短巷。
    b.fill(1881,68,1250,1882,68,1296,'andesite')
    b.fill(1881,68,1336,1883,68,1388,'andesite')
    b.fill(1882,68,1308,1883,68,1335,'andesite')
    b.fill(1836,68,1250,1837,68,1372,'andesite')
    # 桥首楼铺、司房和茶房的后阶伸进窄巷，路边随台基外绕。
    b.fill(1834,68,1250,1835,68,1276,'andesite')
    b.fill(1835,68,1285,1835,68,1334,'andesite')
    b.fill(1837,68,1305,1849,68,1311,'andesite')
    b.fill(1865,68,1306,1882,68,1309,'andesite')
    for z in (1262,1282,1295,1322,1342,1360):
        b.fill(1836,68,z-1,1839,68,z+1,'andesite')
    b.fill(1866,68,1298,1869,68,1304,'stone_bricks')
    # 样021-1-2西列末组三间之南仅见双框、南侧短出。先按地盘落地面轮廓，小檐在 _market_south_edge148 另依画本推补。
    b.fill(1837,68,1371,1841,68,1375,'stone_bricks')
    b.fill(1838,68,1372,1840,68,1374,'polished_andesite')
    b.fill(1838,68,1376,1840,68,1376,'stone_bricks')
    _street_side_gate(b)
    _bridge_street_frames(b)


def _market_bridges(b):
    """图160街心并桥，桥身约两倍于总宽，两排通长横木分作三跨。"""
    x, z = P(529, 593.5)
    # 原桥两端的长方形水槽已伸入两岸。改用石岸和引道接街，不截两侧河心。
    b.water(x - 9, z - 15, x + 9, z + 15)
    # 两道桥枕的西端，水口多留一格，避免地形放宽桥基时把断开的土脊留在河中。
    b.water(x - 10, z - 6, x - 10, z + 7)
    # 总装会在两根横枕西端外两格各生一道窄土脊。图102西口通水，不移动桥枕与木桩。
    b.water(x - 11, z - 6, x - 11, z - 5)
    b.water(x - 11, z + 5, x - 11, z + 7)
    for s in (-1, 1):
        a, c = z + 16*s, z + 26*s
        b.land(x - 9, a, x + 9, c)
        b.fill(x - 9, 61, a, x + 9, 67, c, 'stone')
        b.fill(x - 9, 68, a, x + 9, 68, c, 'andesite')
        b.fill(x - 9, 64, a, x + 9, 68, a, 'stone_bricks')
        for j in range(11):
            k = c - s*j
            h = 68 + min(2, j//3)
            b.fill(x - 7, 68, k, x + 7, h, k, 'stone_bricks')
            top = 'stone_brick_stairs[facing=' + ('north' if s > 0 else 'south') + ']' if j in (3,6) else 'smooth_stone'
            b.fill(x - 6, h, k, x + 6, h, k, top)
            if j >= 3:
                for i in (-7, 7):
                    b.set(x + i, h + 1, k, 'stone_brick_wall')
        # 两条横枕按图102外挑约三分之一单桥宽。下托、柱脚及榫卯酌拟。
        m = z + 6*s
        b.fill(x - 9, 68, m, x + 9, 68, m, 'dark_oak_log[axis=x]')
        for i in (-7, -1, 1, 7):
            b.fill(x + i, 61, m, x + i, 67, m, 'stripped_dark_oak_log')
            for j in (-1, 1):
                b.set(x + i, 67, m + j, 'dark_oak_stairs[half=top,facing='
                      + ('north' if j == 1 else 'south') + ']')
    # 绢本《坐石临流》外侧朱栏、深色柱头及浅横带。并桥从图160。
    # 中栏配色及浅带对准横枕皆系推拟。合街处的两条灰石引路不另起槛。
    # 图160上部的木桥两道，按纵线投影取六、三、六。柱脚共托横枕，
    # 内侧桩头比纵梁偏入一格，穿船中跨仍在两道横枕之间。
    for s in (-1, 1):
        outer, inner = x + 7*s, x + 2*s
        for i in (2,4,5,7):
            b.fill(x+i*s,69,z-15,x+i*s,69,z+15,'stripped_spruce_log[axis=z]')
        # 图102与图160。外框内四长带，以两色木板示意，浅横带仍对应两道共枕。
        # 墨线不足以断定单块木料长宽，桥下短撑不再重复露出桥面。
        for i in (3,4,5,6):
            plank = 'spruce_planks' if i in (3,6) else 'oak_planks'
            b.fill(x+i*s,70,z-15,x+i*s,70,z+15,plank)
        for q in (-6, 6):
            b.fill(x+3*s,70,z+q,x+6*s,70,z+q,'stripped_birch_log[axis=x]')
        for j in (-1, 1):
            for k in (17,18,19):
                b.fill(x+3*s,70,z+j*k,x+6*s,70,z+j*k,'polished_andesite')
        # 侧沿木枋，下有小横撑。收木不垂入船孔。
        for edge in (inner,outer):
            b.fill(edge,70,z-15,edge,70,z+15,'dark_oak_log[axis=z]')
            b.fill(edge,71,z-16,edge,71,z+16,'mangrove_fence')
            for j in (-16,-6,6,16):
                b.fill(edge,69,z+j,edge,70,z+j,'stripped_dark_oak_log')
                b.set(edge,71,z+j,'stripped_mangrove_log')
                b.set(edge,72,z+j,'dark_oak_slab')
            for j in (-11,0,11):
                b.set(edge,71,z+j,'stripped_mangrove_log')
                b.set(edge,72,z+j,'dark_oak_slab')
        for j in (-12,-3,3,12):
            b.fill(inner,69,z+j,outer,69,z+j,'stripped_spruce_log[axis=x]')
        # 桥端合街处以短石栏护住缝口。坡外两翼仿图面斜收，保持岸线和水口。
        a=z+16*s
        b.fill(x-1,71,a,x+1,71,a,'stone_brick_wall')
        for turn in (-1,1):
            # 同底两印，东南翼先触岸，西南翼更长。靠岸的一头下收一级。
            widths = (8,8,9,9) if s<0 else ((8,9,10,11) if turn>0 else (8,8,9,10,10,11))
            for j,width in enumerate(widths):
                h=69 if s>0 and j>=len(widths)-2 else 70
                for i in range(8,width+1):
                    u=x+i*turn
                    b.fill(u,68,a+j*s,u,h-1,a+j*s,'stone_bricks')
                    b.set(u,h,a+j*s,'stone_brick_slab' if i==width else 'stone_bricks')
            u=x+8*turn
            b.set(u,71,a,'stone_brick_wall')
            b.set(u,70,a,'stone_bricks')
    # 东南斜翼收短两格，回接原有土岸，保持桥头引道不变。
    b.set(x+10,68,z+20,'grass_block')
    b.fill(x+10,68,z+21,x+11,68,z+21,'grass_block')


def _west_market_span(b):
    """买卖街西口。样1081点路绕过山嘴而东，绢本《坐石临流》街西红栏木跨。
    今依绢本前后四架，起坡后中段平。水粉本架数和颜色有别，晚年做法未能确定。
    """
    # 原来街面五格将十余米水口逼窄。石面退到墙外，按桥前未受路基影响的逐行岸线还水。
    for z,(a,c) in enumerate(((1781,1802),(1782,1802),(1782,1802),(1783,1803),
                             (1783,1803),(1783,1803),(1784,1803),(1784,1804),
                             (1784,1804),(1784,1804),(1785,1804)),1067):
        b.water(a,z,c,z)
    for i in range(1774,1810):
        d=min(i-1780,1807-i)
        east=i<1794
        if d<0:
            b.fill(i,68,1071,i,68,1073,'andesite')
            continue
        face='east' if east else 'west'
        if d<=2:
            b.fill(i,65,1070,i,67,1074,'stone_bricks')
        deck=69 if d<8 else 70
        # 两路边顺木，中路一根脊枋。排架之间稍抬高，过水净空留出两格。
        for z in (1070,1072,1074):
            b.set(i,deck-1,z,'stripped_spruce_log[axis=x]')
        for z in (1071,1072,1073):
            b.set(i,deck,z,'oak_stairs[facing='+face+']' if d==0 else 'spruce_planks' if d in (5,9) else 'oak_planks')
            if d==7:b.set(i,70,z,'oak_stairs[facing='+face+']')
        for z in (1070,1074):
            b.set(i,deck,z,'stripped_dark_oak_log[axis=x]')
            post=d in (0,4,8,13) and i!=1794
            b.set(i,deck+1,z,'stripped_mangrove_log' if post else 'mangrove_fence')
            if post:b.set(i,deck+2,z,'birch_slab')
            if d==7:b.set(i,71,z,'mangrove_fence')
    for i,step in ((1785,1),(1789,-1),(1798,1),(1802,-1)):
        y=67 if i in (1785,1802) else 68
        for z in (1070,1074):
            b.fill(i,62,z,i,y-1,z,'spruce_log')
            # 斜木在两排桩间朝高处承托，背水的正中一孔留净。
            if step>0:
                b.set(i+1,y-1,z,'spruce_stairs[half=top,facing=west]')
            else:
                b.set(i-1,y-1,z,'spruce_stairs[half=top,facing=east]')
        b.fill(i,y,1070,i,y,1074,'stripped_spruce_log[axis=z]')
    for i in (1782,1805):
        b.fill(i,68,1070,i,68,1074,'polished_andesite')


def _market_back128(b):
    """北街东院。卷首两图同底，横排的出入和错山再核样1704、1203。"""
    def row(x,z,w,d,n,facing,h=6):
        hall(b,x,69,z,w,d,bays=n,style='service',facing=facing,roof='gable',
             base=1,h=h,overhang=2,interior=False)

    # 两列之间原横巷不动。东边纵屋自北排南檐向南收，巷上留过道。
    row(1933,1044,51,11,9,'w')   # 1019..1069
    row(1933,1101,31,11,5,'w')   # 1086..1116
    # 廊下接横巷旧砖。跨巷一段的露柱、檩条与板壁分合按两头檐线推拟。
    for z in range(1070,1086):
        for x in (1928,1938):
            b.set(x,74,z,'dark_oak_log[axis=z]')
            b.set(x,73,z,'spruce_planks')
            if z in (1071,1085):
                b.set(x,69,z,'smooth_stone')
                b.fill(x,70,z,x,72,z,'stripped_spruce_log')
        # 取同屋纵坡，去掉山尖。脊下两道穿枋只落柱位。
        for x in range(1926,1941):
            for y in range(75,84):
                mat=b.get(x,y,1067)
                if mat:
                    b.set(x,y,z,mat)
    for z in (1071,1085):
        b.fill(1928,74,z,1938,74,z,'dark_oak_log[axis=x]')
    for x in (1928,1938):
        b.fill(x,70,1018,x,73,1018,'white_terracotta')
        b.fill(x,69,1018,x,69,1018,'stone_bricks')
        b.fill(x,74,1018,x,74,1018,'dark_oak_log[axis=z]')

    # 七间楼北，沿东山齐出五小格。坡脚和楼后阶间保留露天夹道。
    row(1962,1104,31,11,5,'s')
    for z in (1097,1111):
        b.fill(1959,68,z,1965,68,z,'andesite')
    # 西段直至街口。原先西半是一堵大墙，东半一直连到岸角，遮住院口。
    row(1919,1180,73,11,13,'n')
    wall(b,1872,69,1180,1882,1180,height=5)
    # 西段两端各留一进深内的素隔和短架，明间不添铺号。
    for x in (1899,1939):
        b.fill(x,70,1176,x,73,1184,'spruce_planks')
        b.fill(x,70,1179,x,72,1181,'air')
        for z in (1178,1182):
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
        for z in (1177,1183):
            b.fill(x-3,70,z,x-1,70,z,'dark_oak_slab[type=top]')
    # 岸口至东角，三段共山，中央进深较大，最东短排北边另有狭院。
    row(1969,1180,17,11,3,'n')
    row(2010,1180,23,9,3,'n')
    row(1988,1176,23,15,3,'n',7)
    # 夹院北面低墙与东山折回，西头收在深屋山墙。
    wall(b,2000,69,1169,2021,1169,height=4)
    wall(b,2021,69,1169,2021,1175,height=4)
    # 单线自楼东山直落南屋西山，近平面上的长短比例，不另凿横门。
    wall(b,1977,69,1139,1977,1168,height=5)
    # 南列间一白隙，两山之间只安过木与短檐，不加门楼。
    for x in (1956,1960):
        b.fill(x,69,1180,x,73,1180,'stripped_spruce_log')
        b.set(x,69,1180,'smooth_stone')
    b.fill(1956,73,1180,1960,73,1180,'dark_oak_log[axis=x]')
    for z in range(1179,1182):
        b.fill(1956,74,z,1960,74,z,'deepslate_tiles' if z==1180 else 'deepslate_tile_slab')
    b.fill(1956,75,1180,1960,75,1180,'polished_deepslate_slab')
    b.fill(1957,68,1160,1959,68,1192,'andesite')
    b.fill(1955,68,1159,1959,68,1161,'andesite')
    for z in (1174,1180,1186):
        b.fill(1957,68,z,1959,68,z,'smooth_stone')
    # 墙下的旧斜路止于南排两侧。散水贴檐转至原有明间，不切出额外穿口。
    for x in range(1893,1921):
        for z in (1171,1172,1188,1189):
            b.set(x,68,z,'stone' if (x+z)%5==0 else 'andesite')
    for z in (1173,1187):
        b.fill(1916,68,z,1922,68,z,'andesite')

    # 斜路经过原来两座横屋的位置，改纵屋后接回两段。旧横巷穿檐下至坡脚。
    for lo,hi,x0,x1 in ((1045,1069,1912,1907),(1095,1120,1902,1898)):
        for z in range(lo,hi+1):
            x=round(x0+(x1-x0)*(z-lo)/(hi-lo))
            for i in range(x-2,x+3):
                b.set(i,68,z,('andesite','stone','polished_andesite','stone_bricks')[(i*3+z*z)%4])
    for x in range(1925,1941):
        for z in range(1074,1084):
            b.set(x,68,z,'smooth_stone' if z in (1074,1083) else 'andesite')
    for z in range(1081,1097):
        b.fill(1941,68,z,1942,68,z,'andesite')
    b.fill(1941,68,1095,1963,68,1096,'andesite')
    b.fill(1951,68,1113,1963,68,1114,'andesite')

    # 内檐不分店号，通道两旁只设木隔、矮架和疏棂。檐灯为游览照明。
    for z in (1033,1055,1093,1109):
        for x in (1929,1937):
            b.fill(x,70,z,x,73,z,'stripped_spruce_log')
            u=1931 if x<1933 else 1935
            b.fill(x,70,z,u,70,z,'spruce_planks')
            b.fill(x,71,z,u,72,z,'spruce_fence')
            b.fill(x,73,z,u,73,z,'dark_oak_log[axis=x]')
    for x,z in ((1919,1174),(1919,1186),(1958,1180),(2010,1185),(1969,1174),
                (1988,1184),(1962,1110),(1962,1098)):
        for i in (x-2,x+2) if x!=1958 else (x-1,x+1):
            if x==1958:
                b.set(i,72,z,'lantern[hanging=true]')
            else:
                b.set(i,74,z,'dark_oak_log[axis=z]')
                b.set(i,73,z,'lantern[hanging=true]')
    for x in (1928,1938):
        for z in (1073,1083):
            b.set(x,72,z,'lantern[hanging=true]')
    for x,z in ((1950,1104),(1974,1104),(1980,1176),(1996,1176),(2002,1180),(2018,1180)):
        b.fill(x,70,z-2,x,70,z+2,'dark_oak_slab[type=top]')
        for j in (z-2,z+2):
            b.set(x,70,j,'spruce_planks')


def _bridge_north_court158(b):
    """样1704街西南端围院，书00005462复见南排。按一层连檐概括，开口推拟。"""
    # 原楼留作北靠。横排与楼之间留横巷，南排借现成的横墙，东边让过摊架和过街门。
    timber='stripped_spruce_log'
    beam='dark_oak_log'
    def deck(x,z,u,v):
        b.fill(x,69,z,u,69,v,'spruce_planks')
        b.fill(x,74,z,u,74,v,'spruce_planks')
    deck(1828,1158,1846,1163)
    deck(1828,1164,1832,1172)
    deck(1842,1164,1846,1172)
    deck(1824,1173,1846,1179)
    deck(1824,1172,1832,1172)

    # 东侧向街。北侧向楼后巷，两头各一短阶。门间取敞开状态，不穿开南横墙。
    def face(x,z,dx,dz,marks,doors,solid=()):
        for j in range(marks[-1]+1):
            u,v=x+dx*j,z+dz*j
            if j in marks:
                b.set(u,69,v,'polished_andesite')
                b.fill(u,70,v,u,73,v,timber)
            elif j not in doors:
                b.set(u,70,v,'spruce_planks')
                b.fill(u,71,v,u,72,v,'white_terracotta' if j in solid else 'white_stained_glass_pane')
                b.set(u,73,v,'spruce_fence' if j not in solid else 'spruce_planks')
            b.set(u,74,v,beam+('[axis=x]' if dx else '[axis=z]'))
    face(1828,1158,1,0,(0,4,7,11,14,18),(8,9,10),(1,2,3,15,16,17))
    face(1832,1163,1,0,(0,3,7,10),(4,5,6))
    face(1828,1158,0,1,(0,5,9,14),(),(1,2,3,4,10,11,12,13))
    face(1832,1163,0,1,(0,3,7,9),(4,5,6))
    face(1842,1163,0,1,(0,3,7,10),(4,5,6))
    face(1846,1158,0,1,(0,5,8,12,15,21),(9,10,11),(16,17,18,19,20))
    # 南面五格，西二格错开一格。西头短出一间，西墙与山脚之间仍可绕行。
    face(1824,1172,1,0,(0,4,8),(1,2,3,5,6,7))
    face(1832,1173,1,0,(0,4,10,14),(5,6,7,8,9,11,12,13))
    face(1824,1172,0,1,(0,7),(),range(1,7))
    for x in (1824,1828,1832,1836,1842,1846):
        b.fill(x,70,1179,x,72,1179,timber)
        b.fill(x,74,1174,x,74,1179,beam+'[axis=z]')
    for x in (1828,1832,1835,1839,1842,1846):
        b.fill(x,74,1159,x,74,1162,beam+'[axis=z]')
    for z in (1166,1170):
        for x in (1828,1842):
            b.fill(x,74,z,x+4,74,z,beam+'[axis=x]')
    for x in (1828,1842):
        for z in (1163,1173):
            for t in (x,x+4):
                b.fill(t,70,z,t,73,z,timber)
    for z in (1160,1176):
        for x in (1832,1842):
            b.set(x,73,z,'lantern[hanging=true]')
    # 只作短隔与临窗板凳，不断成五家商号。西山内自成一格，留三格相通。
    for z in (1173,1174,1178):
        b.fill(1828,70,z,1828,73,z,'spruce_planks')
    for x in (1829,1845):
        for z in (1164,1171):
            b.fill(x,70,z,x,70,z+1,'dark_oak_slab[type=top]')
    b.fill(1834,70,1178,1840,70,1178,'spruce_slab')
    b.fill(1825,70,1178,1827,70,1178,'spruce_slab')
    for x in (1836,1837,1838):
        for z,d in ((1157,'south'),(1164,'north')):
            b.set(x,69,z,'stone_brick_stairs[facing='+d+']')
    b.fill(1837,69,1172,1841,69,1172,'stone_brick_stairs[facing=south]')
    b.fill(1825,69,1171,1827,69,1171,'stone_brick_stairs[facing=south]')
    for z in (1167,1168,1169):
        for x,d in ((1833,'west'),(1841,'east'),(1847,'west')):
            b.set(x,69,z,'stone_brick_stairs[facing='+d+']')
    for x in range(1833,1842):
        for z in range(1164,1173):
            b.set(x,68,z,'smooth_stone' if x==1837 or z==1168 else 'andesite')
    b.fill(1847,68,1167,1850,68,1169,'andesite')
    b.fill(1835,68,1156,1855,68,1156,'andesite')
    b.fill(1836,68,1157,1838,68,1157,'andesite')
    # 山墙灰瓦，侧翼各自挂落。瓦面压低于旧街楼，保留横墙外缘和门楼翼角。
    for x in (1830,1844):
        for a in range(-3,4):
            b.fill(x+a,75,1161,x+a,75,1176,'deepslate_tiles' if abs(a)<3 else 'deepslate_tile_slab')
            if abs(a)<=1:
                b.fill(x+a,76,1161,x+a,76,1176,
                       'polished_deepslate' if not a else 'deepslate_tile_slab')
    for l,z,r in ((1827,1160,1847),(1823,1176,1846)):
        for x in range(l,r+1):
            a=1157 if z==1160 else (1171 if x<=1832 else 1172)
            c=1164 if z==1160 else 1180
            for k in range(a,c+1):
                if k in (1164,1171,1172) and (1828<=x<=1832 or 1842<=x<=1846):
                    continue
                b.set(x,75,k,'deepslate_tile_slab' if k in (a,c) else 'deepslate_tiles')
                if abs(k-z)<=2:
                    b.set(x,76,k,'deepslate_tiles' if abs(k-z)<2 else 'deepslate_tile_slab')
            b.set(x,77,z,'polished_deepslate_slab')


def _bridge_rail_tails158(b):
    """绢本《坐石临流》西外栏，朱柱深青头，两级短收。另一端及东侧依对称推拟。"""
    # 只换原有柱帽的色和外栏坡段上部，石岸、桥板、枕木和木桩均沿旧。
    for x in (1853,1858,1862,1867):
        for z in (1206,1211,1216,1222,1228,1233,1238):
            b.set(x,72,z,'dark_prismarine_slab')
    for x in (1853,1867):
        for z,d,f in ((1206,-1,'south'),(1238,1,'north')):
            b.fill(x,71,z+d,x,71,z+2*d,'mangrove_fence')
            b.set(x,71,z+3*d,'stripped_mangrove_log')
            b.set(x,72,z+3*d,'dark_prismarine_slab')
            b.set(x,71,z+4*d,'mangrove_stairs[facing='+f+']')
            b.set(x,70,z+5*d,'stripped_mangrove_log')
            b.set(x,71,z+5*d,'dark_prismarine_slab')


def _market_south_abutment182(b):
    """图102木板桥南堍。保持木面与桩位，只在既有翼岸上收级。"""
    # 两条街线向北抵桥头。沿用街心三格砖带，止于上段踏步前。
    b.fill(1859,68,1246,1861,68,1248,'polished_andesite')
    b.fill(1859,69,1245,1861,69,1245,'polished_andesite_stairs[facing=north]')
    b.fill(1859,69,1243,1861,69,1244,'polished_andesite')
    # 西翼长，外缘斜收，内缘循坡落地。踏石做法为取整，未另凿下河口。
    b.set(1850,69,1242,'stone_bricks')
    b.set(1851,69,1239,'stone_bricks')
    b.set(1851,70,1239,'stone_brick_slab')
    b.set(1852,70,1242,'stone_brick_slab')
    b.set(1852,69,1243,'stone_brick_stairs[facing=north]')
    b.set(1868,70,1240,'stone_brick_slab')
    b.set(1868,69,1241,'stone_brick_stairs[facing=north]')
    # 图102两道横枕分别跨过两桥。枕端出栏两格，承梁处加短木肩，留明水。
    for z in (1216,1228):
        for x,d in ((1852,'east'),(1859,'west'),(1861,'east'),(1868,'west')):
            b.set(x,69,z,'dark_oak_stairs[facing='+d+']')
        for x in (1851,1869):
            b.set(x,68,z,'stripped_dark_oak_log[axis=x]')
    # 绢本西侧长栏可数八个深色柱头。桥心改成一档，收坡短柱不计。
    # 另外三列从此对齐是推拟，不据水粉画的白栏定色。
    for x in (1853,1858,1862,1867):
        b.set(x,71,1222,'mangrove_fence')
        b.set(x,72,1222,'air')
        for z in (1220,1224):
            b.set(x,71,z,'stripped_mangrove_log')
            b.set(x,72,z,'dark_prismarine_slab')


def _market_awning182(b):
    # 嘉庆九年正月条记撤摊铺。沿北街原半棚的横木表现收起的一边。
    # 只借浅色半块和木色束带示意，撤法、收在哪一边以及所在铺位均为推拟。
    for x in range(1866,1871):
        b.set(x,73,1162,'stripped_spruce_log[axis=x]')
        b.set(x,74,1162,'spruce_slab' if x in (1867,1869) else 'smooth_quartz_slab')
        if 1866 < x < 1870:
            b.set(x,73,1163,'spruce_slab[type=top]' if x in (1867,1869) else 'smooth_quartz_slab[type=top]')


def _market_frames185(b):
    """坐石临流绢本。近桥两幅外，西列树旁还见一幅，白面均留素。"""
    edge = 'mangrove_trapdoor[open=true,facing=east]'
    # 原朱栅贴白面，会沿杆全高生出梯状横档。只保留西脚朱架下部。
    b.fill(1855,71,1250,1855,79,1250,edge)
    b.fill(1866,69,1273,1866,77,1273,edge)
    for x in (1853,1855):
        b.set(x,69,1250,'stripped_mangrove_log[axis=z]')
        for z,f in ((1249,'south'),(1251,'north')):
            b.set(x,69,z,'mangrove_stairs[facing='+f+']')
    for z in (1249,1251):
        b.fill(1853,70,z,1855,70,z,'mangrove_fence')
        b.set(1854,69,z,'air')
    # 西列第二架在树下、长屋北头。低足深色，前后两道面档，细朱边夹素面。
    # 依茶房南间外留空落脚，与北间井、角门及正门台阶相离。
    b.fill(1853,69,1328,1853,77,1328,'white_wool')
    b.fill(1854,71,1328,1854,78,1328,edge)
    for x in (1852,1854):
        b.set(x,69,1328,'dark_oak_log[axis=z]')
        b.set(x,70,1328,'dark_oak_fence')
        for z,f in ((1327,'south'),(1329,'north')):
            b.set(x,69,z,'dark_oak_stairs[facing='+f+']')
    for z in (1327,1329):
        b.fill(1852,70,z,1854,70,z,'dark_oak_fence')
    # 低檐翘角，黄边下不题字。外缘半瓦与檐心同层相接。
    b.set(1853,78,1328,'yellow_terracotta')
    b.fill(1852,79,1327,1854,79,1329,'deepslate_tile_slab')
    for x in (1852,1854):
        for z in (1327,1329):
            b.set(x,79,z,'deepslate_tiles')
            b.set(x,80,z,'deepslate_tile_slab')
    b.set(1853,79,1328,'polished_deepslate')
    b.set(1853,80,1328,'polished_deepslate_slab')

    # 尽端小檐下，树后浅壁套深边，内有木格。前柱间留人脚，仍不作井或门。
    for x in (1838,1840):
        b.fill(x,70,1372,x,71,1372,'stripped_oak_log')
        b.set(x,72,1372,'stripped_oak_log[axis=x]')
    b.set(1839,72,1372,'stripped_oak_log[axis=x]')
    b.fill(1839,70,1372,1839,71,1372,'oak_fence')
    b.fill(1838,72,1374,1840,72,1374,'stripped_spruce_log[axis=x]')
    b.fill(1838,72,1375,1840,72,1375,'oak_slab[type=top]')


def market_end185(A,low,ox=0,oz=0):
    """图102方砖线南接岸路。末段用既有旱地，不向地形生成层增加岸点。"""
    from blockstates import sid, NAME
    n = 0
    for z in range(1389,1401):
        r = 4 if z<1394 else 3 if z<1398 else 2
        for x in range(1860-r,1861+r):
            i = z-oz,68-low,x-ox
            j = z-oz,69-low,x-ox
            mat = 'polished_andesite' if abs(x-1860)<2 else 'packed_mud'
            if NAME[A[i]]==mat:
                continue
            assert NAME[A[i]]=='grass_block' and NAME[A[j]] in ('grass','short_grass','air'),(x,z)
            if NAME[A[j]]!='air':
                A[j]=sid('air')
                n += 1
            A[i]=sid(mat)
            n += 1
    return n


def _market(b):
    # 《昔日的夏宫》页104，双桥分南北街。桥下不延铺街石。
    _land(b, 521, 539, 541, 584)
    _land(b, 524, 600, 535, 632)
    _path(b, (533, 532), (533, 539.5), (529, 544.75), (529, 570), (529, 587), width=9)
    _path(b, (529, 631), (529, 600), width=9)
    _path(b, (516.5, 556), (541, 556), (548, 559))
    _west_market_span(b)
    _path(b, (518, 615), (536, 615))
    _north_rows(b)
    _south_rows(b)
    _market_south_edge148(b)
    _market_frames185(b)
    _market_bridges(b)
    _gate(b, 529, 583, w=23)
    _hall(b, 522, 541, 29, 11, 5, 'service', roof='gable')
    _hall(b, 545, 541, 49, 11, 7, 'service', roof='gable')
    _hall(b, 552, 570, 51, 21, 7, 'garden', roof='xie', levels=2)
    _market_back128(b)
    _bridge_north_court158(b)
    _bridge_rail_tails158(b)
    _market_south_abutment182(b)
    _market_awning182(b)
    _wall(b, (516, 547), (516, 555), (522, 555))
    _wall(b, (516, 557), (516, 583), (526, 583))
    _path(b, (534, 578), (552, 578), (552, 573))
    _point(b, '买卖街', 529, 568)


def _winding_channel(b, x, z):
    """样1081。上游由山洞入，双折后沿南缘出亭。全槽同高，分离低溪。"""
    # 依八方轮廓定轴，亭内按水线中点落格。角部展宽，石舌留出可立足的内湾。
    bends = ((2, -24), (-2, -24), (-2, -23), (-4, -23), (-4, -20),
             (-3, -20), (-3, -19), (-2, -19), (-2, -17), (-3, -17),
             (-3, -14), (-2, -14), (-2, -12), (0, -12), (0, -11),
             (3, -11), (3, -10), (5, -10), (5, -8))
    bed = set()
    for (a, c), (A, C) in zip(bends, bends[1:]):
        for i in range(min(a, A), max(a, A) + 1):
            for k in range(min(c, C), max(c, C) + 1):
                bed.add((i, k))
    bed.update({(-3, -22), (-3, -21), (-2, -15), (2, -10)})
    # 图39八方亭外框比例归一到十六格。暗线中心西回较旧版北移一格，
    # 南边平行两股之间只留一格石舌，不取其他园亭的方槽、篆字槽。
    courses = (
        ((5, 5),), ((4, 5),), ((3, 4),), ((-3, -2), (3, 4)),
        ((-5, -1), (3, 3)), ((-6, -4), (-2, 0), (3, 4)),
        ((-6, -5), (-1, 0), (3, 5)), ((-6, -5), (-1, 0), (4, 6)),
        ((-7, -6), (-1, 0), (5, 6)),
        ((-7, -6), (-2, -1), (5, 6)), ((-7, -6), (-2, -1), (5, 6)),
        ((-6, -5), (-2, 0), (4, 6)), ((-6, -5), (-1, 5)),
        ((-5, -4),), ((-4, -2), (2, 5)), ((-3, 6),),
        ((5, 6),), ((6, 7),), ((6, 8),), ((7, 9),))
    for k, cuts in enumerate(courses, -8):
        for lo, hi in cuts:
            bed.update((i, k) for i in range(lo, hi + 1))
    # 从样1081八方外框复核水线，东北入水与东舌南端各放宽一格。
    bed.update({(4,-8),(3,3)})
    # 四面及底均用整石。踏板改在水面上一层，留完整水格。
    rim = {(i + u, k + v) for i, k in bed for u, v in
           ((1, 0), (-1, 0), (0, 1), (0, -1))} - bed
    for i, k in sorted(rim | bed):
        a, c = x + i, z + k
        inside = max(abs(i), abs(k), (abs(i) + abs(k)) / sqrt(2)) <= 9
        b.fill(a, 66, c, a, 67, c, 'stone_bricks' if inside else 'tuff')
        # 白石只收水口一圈，青灰石舌略深，底石另作深色以辨槽线。
        if inside:
            b.set(a, 68, c, 'polished_deepslate' if (i, k) in bed else 'andesite')
            b.set(a, 69, c, 'water' if (i, k) in bed else 'smooth_quartz')
        else:
            b.set(a, 68, c, 'mossy_cobblestone')
            b.set(a, 69, c, 'water' if (i, k) in bed else
                  'andesite' if (i + k) % 3 else 'tuff')
    # 两石舌与甬道共用整座实心台基，南口护坡随出槽收窄。
    for i in range(-7, 8):
        for k in range(-8, 10):
            if abs(i) + abs(k) > 13 or (i, k) in rim or (i, k) in bed:
                continue
            if abs(i) + abs(k) > 11 and k != 9:
                continue
            b.fill(x + i, 66, z + k, x + i, 67, z + k, 'stone_bricks')
            if not b.get(x + i, 68, z + k):
                b.set(x + i, 68, z + k, 'andesite')
            if -5 <= i <= 5 and -4 <= k <= 5:
                b.set(x + i, 69, z + k, 'polished_andesite')
    for i in (0, 1):
        for k in (6, 8):
            b.set(x + i, 69, z + k, 'smooth_stone')

    # 以两岸错开的叠石收山，留西边沿水穿洞的步位，北端在石下起槽。
    def bank(i, k, h, foot=68):
        for y in range(foot, h + 1):
            stone = ('tuff', 'andesite', 'mossy_cobblestone')[(i + k + y // 3) % 3]
            if y == h and (2 * i + k) % 5 == 0:
                stone = 'moss_block'
            b.set(x + i, y, z + k, stone)

    for i, k, h in ((-4,-24,70), (-3,-25,71), (-2,-26,71), (-1,-26,70),
                    (0,-26,71), (1,-26,73), (2,-26,74), (3,-26,73),
                    (4,-26,71), (4,-25,73), (4,-24,72), (4,-23,71),
                    (3,-22,70), (2,-22,72), (1,-22,71), (0,-22,70)):
        bank(i, k, h)
    bank(2, -25, 73, 70)
    bank(3, -25, 73, 69)
    bank(2, -24, 73, 72)
    bank(2, -23, 72, 70)
    for k, left, right, h in ((-19,-7,1,70), (-18,-7,0,71), (-17,-7,0,73),
                              (-16,-7,0,75), (-15,-7,0,77), (-14,-6,1,76),
                              (-13,-6,1,74), (-12,-6,2,72), (-11,-6,5,70)):
        for side, i in ((-1, left), (1, right)):
            for n in range(1 + (h - 69) // 3):
                if side > 0 and i + n >= 3 and k <= -13:
                    continue  # 留廊西口
                bank(i + side * n, k, h - n * 2 - ((k + side * n) % 2))
        if -17 <= k <= -13:
            cap = 74 + (2 if k == -15 else 1 if k in (-16, -14) else 0)
            for i in range(left + 1, right):
                pier = min(i - left, right - i)
                bank(i, k, cap + int(i == -3 and k <= -15), min(73, 70 + pier))
    # 样1081穿洞段。西侧仍可走。用错开的矶石和短垂萝藏住原先直立的槽壁。
    for i, k, h in ((-6,-20,69), (-6,-19,70), (-5,-19,69), (-5,-18,69),
                    (-6,-17,70), (-6,-16,69), (-5,-16,69), (-6,-15,69),
                    (-5,-14,69), (-5,-13,70), (-5,-12,69), (-4,-12,68),
                    (-3,-12,69), (-3,-11,69), (-2,-11,69),
                    (0,-20,69), (-1,-18,69), (-1,-16,69), (-1,-15,69),
                    (-1,-14,69), (0,-13,70)):
        if (i, k) not in rim or h > 69:
            bank(i, k, h)
    for i, k, h in ((-6,-19,71), (-5,-19,70), (-5,-13,71),
                    (-3,-11,70), (-1,-18,70), (0,-13,71)):
        b.set(x + i, h, z + k, 'andesite_slab')
    for i, k, h, n in ((-6,-17,73,2), (-1,-17,73,1), (-5,-13,73,1),
                       (-1,-13,73,2)):
        b.set(x + i, h, z + k, 'moss_block')
        for j in range(1, n + 1):
            b.set(x + i, h-j, z + k, 'oak_leaves[persistent=true]')
    # 原端廊西口不再依靠旧假山承垫，柱下改作石脚。
    b.fill(x + 4, 67, z - 18, x + 4, 68, z - 14, 'stone_bricks')
    # 西阶至石舌、南阶至座前均可干脚走。三处薄踏板只为游览。
    # 水格完整，槽面与木板底之间留出 1/9 格；浮杯演示据此限制上缘。
    for i,k,d in ((-7,0,'east'),(-6,0,'west'),(1,4,'north'),(0,7,'south'),(1,7,'south')):
        assert b.get(x+i,69,z+k)=='water'
        b.set(x+i,70,z+k,'spruce_trapdoor[half=bottom,facing='+d+']')
    # 出亭向东南张开，两折汇入下溪。石罅上下三段，分水坎藏在压顶石下。
    # 在上池用相邻实块截水，绝不把 Y69 源块挂到 Y65 水面上方。
    toe = {
        8: (5,6), 9: (6,7), 10: (6,8), 11: (7,9),
        13: (8,10), 14: (9,11)}
    lower = {(i,k)for k,(a,c) in toe.items()for i in range(a,c+1)}
    curb = {(i+di,k+dk)for i,k in lower for di,dk in ((0,1),(0,-1),(-1,0),(1,0))} - lower
    for i,k in sorted(curb):
        if k <= 7 or k >= 16:
            continue
        bank(i,k,69 if k <= 12 or i <= 7 else 68,65)
    for i,k in sorted(lower):
        h = 69 if k < 12 else 67
        b.fill(x+i,64,z+k,x+i,h-1,z+k,'tuff')
        b.set(x+i,h,z+k,'water')
        if h < 69:
            b.fill(x+i,h+1,z+k,x+i,69,z+k,'cave_air')
    for i,k,h in ((7,8,70),(9,10,70),(10,11,71),(6,11,70),
                  (7,12,71),(8,12,71),(9,12,70),(10,12,70),(7,13,70),
                  (11,13,69),(12,14,69)):
        bank(i,k,h,68 if k == 12 else 65)
    b.fill(x+7,71,z+11,x+9,71,z+11,'tuff')
    b.fill(x+8,70,z+13,x+10,70,z+13,'mossy_cobblestone')
    # 尾水在南溪北缘的矶石下止住，露出小湾南半部。
    for i in range(6,12):
        b.fill(x+i,65,z+15,x+i,67,z+15,'andesite')
        b.set(x+i,68,z+15,'mossy_cobblestone')


def _lan_north_bank(b):
    """样1081上游东折，山口横路两旁分置土肩和露石，不起整条山脉。"""
    # 图只定宽窄和折向。南坡留出上槽和穿洞位置，Z1271..1273 作为过山口。
    # 土石只落在本景原台地上，山脊东南收坡至旧廊前。
    for z,x,section in (
        (1260,1721,'11121'),
        (1261,1720,'112232211'),
        (1262,1719,'112334332211'),
        (1263,1719,'1223445433211'),
        (1264,1719,'123445655432211'),
        (1265,1720,'1234567655443321'),
        (1266,1721,'12345566655443321'),
        (1267,1721,'112344455566554321'),
        (1268,1722,'112233344566765321'),
        (1269,1725,'111222345554321'),
        (1270,1728,'111122333211'),
        (1274,1730,'11221233321'),
        (1275,1733,'11234432'),
        (1276,1735,'1234321'),
        (1277,1736,'1233321'),
        (1278,1738,'12211'),
        (1279,1738,'1121'),
    ):
        for i,n in enumerate(section,x):
            h=68+int(n)
            if any(b.get(i,y,z) for y in range(69,h+1)):
                continue
            face=(i+2*z)%7
            rocky=(z>=1274 and (z<=1275 or i<=1738)) or (z in (1267,1268,1269,1270) and face<3)
            if h>69:
                b.fill(i,69,z,i,h-1,z,'tuff' if rocky else 'dirt')
            b.set(i,h,z, ('mossy_cobblestone','andesite','tuff')[i%3] if rocky else
                  'moss_block' if face in (2,5) else 'grass_block')
    # 保持已登记的山口路。土径示意，路肩接东西原草地。
    for x in range(1717,1745):
        b.set(x,68,1272,'coarse_dirt' if x%5 else 'packed_mud')
        z=1271 if x<1725 or 1734<=x<1740 else 1273
        if not b.get(x,69,z):
            b.set(x,68,z,'coarse_dirt' if x%3 else 'dirt')
    for z in range(1273,1281):
        b.set(1744,68,z,'coarse_dirt')
        b.set(1743 if z<1277 else 1745,68,z,'coarse_dirt' if z%3 else 'dirt')
    b.fill(1743,68,1280,1745,68,1280,'andesite')


def _lan_inlet_edges(b):
    """北过廊、南过甬道。顺图收放两处水口，只修水线上可见的干岸和台面。"""
    # 贴岸砖脚 Y64..65 留原位。四侧端头上部以矶石叠垫，孔中不加脚。
    for z,west,east in ((1280,1735,1739),(1281,1735,1739),
                        (1286,1735,1740),(1301,1737,1742),(1307,1737,1743)):
        for x in (west,east):
            b.set(x,66,z,'tuff')
            b.set(x,67,z,'mossy_cobblestone' if x%2 else 'andesite')
    # 上口由窄放宽，东岸先凹后突，近廊西端收成小矶。
    for x,z,y,m in (
        (1741,1287,67,'andesite'),(1742,1288,68,'mossy_cobblestone_slab'),
        (1743,1289,68,'andesite_slab'),(1744,1290,68,'mossy_cobblestone_slab'),
        (1745,1291,70,'andesite_slab'),(1746,1292,68,'andesite_slab'),
        (1747,1293,68,'andesite'),(1747,1294,68,'mossy_cobblestone'),
        (1746,1295,67,'andesite_slab'),(1743,1297,68,'andesite_slab'),
        (1742,1298,68,'mossy_cobblestone_slab'),(1742,1299,68,'andesite_slab'),
        (1735,1288,67,'andesite_slab'),(1735,1289,66,'tuff'),
        (1734,1290,68,'andesite_slab'),(1734,1297,68,'mossy_cobblestone_slab'),
        (1736,1298,67,'andesite_slab'),(1737,1299,66,'tuff'),
        (1737,1300,67,'mossy_cobblestone_slab')):
        b.set(x,y,z,m)
    # 东岸石磴两边压住外露土端，沿墙旧路 X1747 不截断。
    # 廊下北端土断面和东磴南侧退石处。下限 Y66，水格、水底与旧结构脚不动。
    b.fill(1736,66,1279,1738,66,1279,'tuff')
    b.set(1737,67,1279,'andesite')
    b.set(1738,67,1279,'mossy_cobblestone')
    b.set(1746,66,1295,'andesite')
    b.fill(1744,66,1297,1744,67,1297,'tuff')
    b.set(1744,68,1297,'mossy_cobblestone')
    b.fill(1741,66,1286,1741,68,1286,'andesite')
    for x,z in ((1735,1288),(1736,1298),(1737,1300)):
        b.set(x,66,z,'tuff')
    for x,z in ((1747,1295),(1747,1296),(1747,1297),(1746,1297),(1745,1297)):
        b.fill(x,66,z,x,67,z,'tuff')
        b.set(x,68,z,'andesite' if z!=1295 else 'mossy_cobblestone')
    for z in range(1288,1302):
        if z in (1293,1294,1295,1296,1297):
            continue
        b.set(1747,68,z,'coarse_dirt' if z%3 else 'andesite')
    b.fill(1746,68,1301,1748,68,1301,'andesite')


def _lan_east_fork(b):
    """样1704贴样与1081。西支过洞入亭，东支在亭旁放宽，南面会水。"""
    # 原有洞西岸的步位高低相差一整格。接平三处断步，保留石洞轮廓与东侧原槽。
    for z in (1282,1287,1288):
        b.set(1720,69,z,'andesite')
    for z in (1286,1287):
        b.set(1720,72,z,'air')
    b.set(1720,69,1289,'andesite_stairs[facing=north]')
    b.set(1718,69,1280,'andesite_stairs[facing=east]')
    # 水头在分汊前后藏于山下。旧台地和低溪相差四格，中间以石罅分段，不设暗管。
    for z, a, c in ((1276,1727,1732), (1277,1731,1734), (1278,1733,1735), (1279,1735,1736)):
        for x in range(a, c+1):
            b.fill(x, 67, z, x, 68, z, 'mossy_cobblestone')
            b.set(x, 69, z, 'water')
            b.fill(x, 70, z, x, 71, z, 'air')
            for i, j in ((x-1,z), (x+1,z), (x,z-1), (x,z+1)):
                if b.get(i,69,j) in (None, 'air'):
                    b.set(i,69,j, 'andesite' if (i+j)%3 else 'tuff')
    for x, z, h in ((1729,1275,71), (1730,1275,70), (1732,1275,70), (1733,1276,71),
                    (1734,1276,70), (1729,1277,70), (1731,1278,71), (1732,1278,70),
                    (1733,1279,71), (1734,1279,72), (1737,1278,71), (1737,1279,72)):
        b.fill(x, 69, z, x, h-1, z, 'tuff')
        b.set(x, h, z, 'moss_block' if x%3 == 0 else 'andesite')
    b.fill(1734, 72, 1279, 1737, 72, 1279, 'tuff')
    b.fill(1734, 69, 1280, 1738, 71, 1280, 'andesite')
    b.fill(1735, 72, 1280, 1736, 72, 1280, 'mossy_cobblestone')
    # 东汊先收再放。用既有南溪标高做水面，经过廊下、贴亭东的池面和甬道脚下。
    rows = (
        (1736,1738), (1736,1738), (1736,1739), (1736,1739),  # z1280
        (1736,1739), (1736,1739), (1736,1739), (1736,1740),
        (1735,1741), (1735,1742), (1735,1743), (1734,1744),
        (1734,1745), (1734,1746), (1734,1746), (1734,1745),
        (1734,1743), (1735,1742), (1735,1741), (1736,1741),
        (1737,1741), (1738,1741), (1738,1741), (1738,1741),
        (1738,1741), (1738,1741), (1738,1741), (1738,1742),
        (1739,1743), (1740,1743), (1740,1744), (1741,1744),
        (1740,1744), (1739,1743), (1738,1742), (1736,1742))
    channel = set()
    for z, (west, east) in enumerate(rows, 1280):
        b.water(west, z, east, z)
        channel.update((x,z) for x in range(west,east+1))
    # 近亭石矶、远岸回折。临岸矶石退落一至两级，水边的厚石一直砌到溪床。
    shore = {(x+dx,z+dz) for x,z in channel for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))}
    for x,z in sorted(shore-channel):
        if z >= 1316 or z < 1280:
            continue
        if 1281 <= z <= 1286 or 1301 <= z <= 1307 or z == 1280:
            b.fill(x,64,z,x,67,z,'stone_bricks')
            if not b.get(x,68,z):
                b.set(x,68,z,'andesite')
            continue
        h = 68 if x <= 1734 or (x,z) == (1736,1314) or z in (1287,1290,1297,1299,1300) else 67
        if (x,z) in ((1746,1295), (1745,1296), (1743,1313), (1740,1311)):
            h = 66
        b.fill(x,64,z,x,h-1,z,'tuff')
        b.set(x,h,z,'mossy_cobblestone' if (x+z)%3 else 'andesite')
        if h < 68:
            b.fill(x,h+1,z,x,68,z,'cave_air')
    b.fill(1736,68,1280,1738,68,1280,'tuff')
    # 东廊仍走原标高。原路面中央保留三格，沿两侧以石柱和矮栏提示水口。
    for z in (1281,1287):
        b.fill(1736,68,z,1739,68,z,'andesite_slab[type=top]')
    b.fill(1736,68,1282,1739,68,1286,'stone_bricks')
    for z in (1302,1306):
        b.fill(1737,69,z,1742,69,z,'dark_oak_fence')
        for x in (1736,1743):
            b.set(x,69,z,'stone_bricks')
            b.set(x,70,z,'stone_brick_slab')
    # 沿廊两侧可以俯视下水口。南北两段均无船路，保持步道而不另造游船码头。
    for z in (1302,1306):
        for x,face in ((1738,'west'), (1741,'east')):
            b.set(x,67,z,'stone_brick_stairs[facing='+face+',half=top]')
    # 在图示偏东一侧叠两组错落矶石，余岸留通道，不补图中未定名的小屋。
    for (x,z,h) in ((1744,1289,69),(1745,1290,70),(1746,1291,69),(1745,1291,69),
                    (1744,1298,69),(1745,1299,70),(1746,1299,71),(1746,1300,70),
                    (1736,1309,69),(1737,1310,70),(1737,1311,69)):
        b.fill(x,68,z,x,h-1,z,'andesite')
        b.set(x,h,z,'tuff' if z%2 else 'moss_block')
    # 水面恢复后利用旧廊过水，东西各一处踏步。东檐石沿外侧的高差也以短阶过渡。
    # 属近观游线，不解作图载桥梁。
    b.fill(1743,69,1281,1745,69,1281,'stone_brick_stairs[facing=south]')
    b.fill(1730,69,1287,1732,69,1287,'stone_brick_stairs[facing=north]')
    b.set(1733,69,1295,'stone_brick_stairs[facing=south]')
    b.fill(1734,69,1303,1734,69,1304,'stone_brick_stairs[facing=west]')
    # 贴样东汊局部放宽，岸脚参照1081外缘不齐的石岸。下面只取矶石轮廓。
    # 伸出部分依托相邻岸石，水下不立柱。东侧借两级岩面近水，非专用下船口。
    for x,z,h,stone in ((1734,1291,66,'andesite'), (1734,1292,67,'mossy_cobblestone'),
                        (1734,1293,66,'tuff'), (1734,1296,66,'andesite'),
                        (1735,1298,67,'tuff'), (1736,1299,66,'mossy_cobblestone'),
                        (1742,1289,66,'tuff'), (1743,1290,67,'mossy_cobblestone'),
                        (1746,1294,66,'andesite'), (1743,1296,66,'tuff')):
        b.fill(x,66,z,x,h,z,stone)
    for x,z,y,stone in ((1734,1291,67,'andesite_slab'), (1734,1296,67,'cobblestone_slab'),
                        (1735,1298,68,'andesite_slab'), (1736,1299,67,'andesite_slab'),
                        (1742,1289,67,'andesite_slab'), (1746,1294,67,'mossy_cobblestone_slab')):
        b.set(x,y,z,stone)
    for x,y in ((1746,68), (1745,67), (1744,66)):
        b.fill(x,64,1296,x,y-1,1296,'tuff')
        if y < 68:
            b.fill(x,y+1,1296,x,68,1296,'cave_air')
        b.set(x,y,1296, {1746:'andesite_stairs[facing=east]',
                        1745:'mossy_cobblestone_stairs[facing=east]', 1744:'andesite'}[x])


def _lan_screen(b, x, z):
    """南面修禊图，北面四诗共框。只按照片示刻面、下枋和题头，不摹图字。"""
    screen = z - 7
    # 屏座侧面各出半级。床前两侧的白石槽岸让空，东旁可由洞前绕至座侧。
    b.fill(x-1, 70, screen, x+1, 70, screen, 'chiseled_stone_bricks')
    b.fill(x-1, 70, screen-1, x+1, 70, screen-1, 'polished_andesite_slab')
    for a in (x-2, x+2):
        b.set(a, 70, screen, 'smooth_stone_slab')
    b.fill(x-1, 70, screen+1, x+1, 70, screen+1, 'smooth_quartz_slab')

    # 上三格为通幅刻面，下一格留浅石地。小石钮分别点出屏背如意纹和屏前题头。
    b.fill(x-1, 71, screen, x+1, 71, screen, 'polished_diorite')
    b.fill(x-1, 72, screen, x+1, 74, screen, 'smooth_stone')
    b.fill(x-1, 71, screen-1, x+1, 71, screen-1, 'stone_button[face=wall,facing=north]')
    b.set(x, 74, screen+1, 'stone_button[face=wall,facing=south]')


def _lan_pavilion(b, x, z):
    """改建后的八方重檐亭，兰亭八柱及屏前青白石宝座床。"""
    pavilion(b, x, 69, z, size=17, sides=8, tile='green', h=8)
    _lan_crown(b, x, z)
    for di, dk in ((8, 3), (3, 8)):
        for i in (-di, di):
            for k in (-dk, dk):
                a, c = x + i, z + k
                b.set(a, 70, c, 'chiseled_stone_bricks')
                # 石柱一柱一帖，以纵纹仅示书刻方向。柱序、帖文均不摹补。
                b.fill(a, 71, c, a, 74, c, 'quartz_pillar[axis=y]')
                b.set(a, 75, c, 'chiseled_stone_bricks')
    # 南阶顺溪西岸转上。另开西阶，供绕看柱、屏，留东侧原栏。
    b.fill(x - 5, 67, z + 9, x + 3, 68, z + 9, 'stone_bricks')
    b.fill(x - 4, 69, z + 9, x + 3, 69, z + 9, 'smooth_stone')
    b.fill(x - 5, 69, z + 8, x - 5, 69, z + 9, 'stone_brick_stairs[facing=east]')
    b.fill(x - 2, 70, z + 9, x + 2, 70, z + 9, 'smooth_stone_slab')
    b.fill(x - 1, 69, z + 10, x + 1, 69, z + 10, 'air')
    b.fill(x - 9, 69, z - 1, x - 9, 69, z + 1, 'stone_brick_stairs[facing=east]')
    b.fill(x - 8, 70, z - 1, x - 7, 70, z + 1, 'air')
    # 保持进、出槽上方开敞，撤去横断水道的两段斜栏及贴水的坐板。
    for i in range(-8, 9):
        for k in range(-8, 9):
            s = b.get(x + i, 70, z + k)
            if s == 'spruce_slab' or (s == 'dark_oak_fence' and i > 0 and abs(k) >= 6):
                b.set(x + i, 70, z + k, 'air')
    # 资料571第42、43页。须弥座约一尺半，屏身高六阔五厚一尺。
    # 亭额原位不动，两旁不再砌到额下。床后左右露出屏座折角。
    _lan_screen(b, x, z)
    # 两盏补光仅为夜游，灯芯在石屏左右外侧，正面让出额面。
    for side in (-1, 1):
        b.set(x+4*side, 75, z-7, 'chain')
        b.set(x+4*side, 74, z-7, 'lantern[hanging=true]')
    b.fill(x - 4, 76, z - 7, x + 4, 76, z - 7, 'dark_oak_log[axis=x]')
    _tablet(b, x, 75, z - 7, '坐石臨流')


def _lan_crown(b, x, z):
    """八角下檐增宽后，重起上檐，檐间露出一圈枋柱。"""
    for i in range(-6, 7):
        for k in range(-6, 7):
            r, s = max(abs(i), abs(k)), min(abs(i), abs(k))
            d = max(r, (r + s) / sqrt(2))
            if d > 6.4:
                continue
            a, c = x + i, z + k
            if d <= 4.4:
                b.fill(a, 78, c, a, 87, c, 'air')
                if d >= 3.5:
                    b.fill(a, 78, c, a, 82, c, 'stripped_mangrove_log' if s == 2 else 'dark_oak_planks')
                    b.set(a, 83, c, 'dark_prismarine')
            seam = abs(s - .414 * r) < .48
            h = round(1.4 * (6 - d)) + int(seam and d > 4)
            y = 84 + max(0, h // 2)
            b.set(a, y - 1, c, 'dark_prismarine')
            b.set(a, y, c, 'prismarine_bricks' if seam else
                  'dark_prismarine' if h % 2 else 'dark_prismarine_slab')
    b.set(x, 89, z, 'gold_block')
    b.set(x, 90, z, 'lightning_rod[facing=up]')





def _baopu_wing(b, x, z):
    """样1196、样1203北侧曲尺状房。以西向三间、中央出小轩作一解。"""
    # 草屋只取热河草房的朴素意象。板壁、苫草色、轩廊与内置坐具均无专样。
    p, beam = 'stripped_spruce_log', 'dark_oak_log'
    b.fill(x-7,69,z-9,x+7,69,z+9,'andesite')
    b.fill(x-6,69,z-8,x+6,69,z+8,'spruce_planks')
    b.fill(x-12,69,z-4,x-7,69,z+4,'stone_bricks')
    b.fill(x-11,69,z-3,x-6,69,z+3,'oak_planks')
    b.fill(x-13,69,z-2,x-13,69,z+2,'stone_brick_stairs[facing=east]')
    b.fill(x+8,69,z-1,x+8,69,z+1,'stone_brick_stairs[facing=west]')
    for s in (-1,1):
        # 山墙下碱，夹木粉壁。中间隔缝留门，不堵住南北两头。
        j=z+8*s
        b.fill(x-6,70,j,x+6,70,j,'stone_bricks')
        b.fill(x-6,71,j,x+6,74,j,'white_terracotta')
        for u in (-6,-4,0,4,6):
            b.fill(x+u,70,j,x+u,74,j,p)
            if abs(u)==6:
                b.set(x+u,70,j,'andesite')
        b.fill(x-2,72,j,x+2,73,j,'light_gray_stained_glass_pane')
        b.fill(x,71,j,x,74,j,p)
        b.fill(x-6,74,j,x+6,74,j,beam+'[axis=x]')
        i=x+6*s
        for v in (-8,-3,3,8):
            b.set(i,70,z+v,'andesite')
            b.fill(i,71,z+v,i,74,z+v,p)
        for t in (-1,1):
            for v in range(4,8):
                k=z+t*v
                b.set(i,70,k,'spruce_planks')
                b.fill(i,71,k,i,72,k,'yellow_stained_glass_pane')
                b.set(i,73,k,'spruce_fence')
        b.fill(i,74,z-8,i,74,z+8,beam+'[axis=z]')
        b.fill(i,73,z-2,i,73,z+2,'spruce_fence')
        if s>0:
            for j in (z-2,z+2):
                b.fill(i,70,j,i,73,j,'dark_oak_planks')
        j=z+3*s
        b.fill(x-7,74,j,x+7,74,j,beam+'[axis=x]')
        for u in (-4,4):
            b.fill(x+u,70,j,x+u,73,j,p)
            b.set(x+u,70,j,'andesite')
            b.fill(x+u,73,j,x+u+(-1 if u<0 else 1),73,j,'spruce_fence')
        # 两端次间各留低槛，明间可直通前后。轩内坐槛避开登阶中线。
        b.fill(x-3,70,z+7*s,x+3,70,z+7*s,'spruce_slab')
        # 端窗下略展坐席，离柱一格，两次间均只在东侧置小几。
        b.fill(x-3,70,z+6*s,x-1,70,z+6*s,'spruce_slab')
        k=z+5*s
        b.fill(x+3,70,k-1,x+3,70,k+1,'oak_slab[type=top]')
        b.set(x+4,70,k,'spruce_stairs[facing=east]')
        b.fill(x-11,70,j,x-11,74,j,p)
        b.set(x-11,70,j,'andesite')
        b.fill(x-11,74,j,x-6,74,j,beam+'[axis=x]')
        b.fill(x-10,70,j,x-7,70,j,'dark_oak_slab[type=top]')
        b.fill(x-10,71,j,x-7,71,j,'spruce_fence')
    b.fill(x-11,74,z-3,x-11,74,z+3,beam+'[axis=z]')
    for i in (x-11,x-6):
        b.set(i,73,z,'lantern[hanging=true]')
    # 由板檐收至低脊。外侧用浅色半阶取苫层，端部露出压边木。
    for u in range(-8,9):
        i=x+u
        a=abs(u)
        h=75+(8-a)//2
        if a<=6:
            for v in (-8,8):
                b.fill(i,75,z+v,i,h,z+v,'white_terracotta')
            for v in (-3,3):
                b.fill(i,75,z+v,i,h,z+v,'spruce_log[axis=x]')
        mat='bamboo_mosaic_slab' if a%2==0 else 'bamboo_mosaic'
        if not a:
            mat='stripped_spruce_log[axis=z]'
        b.fill(i,h-1,z-9,i,h-1,z+9,'stripped_oak_log[axis=z]')
        b.fill(i,h,z-9,i,h,z+9,mat)
        for j in (z-9,z+9):
            b.set(i,h,j,'spruce_slab' if a%2==0 else 'spruce_planks')
    # 小轩脊向转九十度，搭入主屋西坡。
    for v in range(-4,5):
        j=z+v
        h=75+(4-abs(v))//2
        if abs(v)<=3:
            b.fill(x-11,75,j,x-11,h,j,'spruce_planks')
        end=x-8+(h-75)*2
        b.fill(x-12,h-1,j,end,h-1,j,'spruce_log[axis=x]')
        b.fill(x-12,h,j,end,h,j,'bamboo_mosaic_slab' if v%2==0 else 'bamboo_mosaic')
        b.set(x-12,h,j,'spruce_slab' if v%2==0 else 'spruce_planks')
    b.fill(x-12,77,z,x-4,77,z,'stripped_spruce_log[axis=x]')


def _baopu_west_entry(b):
    """样1704、1203。西墙穿入两格短屋，图未指明哪格可通。"""
    from timber import _Frame, _roof
    # 两端山墙抵院墙。取八格进深、面阔两段各五格。北格沿原路，南格自院内入。
    west,east = 1756,1764
    north,mid,south = 1329,1334,1339
    b.fill(west,69,north,east,69,south,'stone_bricks')
    b.fill(west,70,north,east,74,south,'air')
    for z in (north,mid,south):
        b.fill(west,70,z,east,70,z,'stone_bricks')
        b.fill(west,71,z,east,73,z,'spruce_planks' if z==mid else 'white_terracotta')
        b.fill(west,74,z,east,74,z,'dark_oak_log[axis=x]')
        for x in (west,east):
            b.set(x,70,z,'andesite')
            b.fill(x,71,z,x,73,z,'stripped_spruce_log')
    for x in (west,east):
        b.fill(x,74,north,x,74,south,'spruce_log[axis=z]')
        b.fill(x,70,1330,x,73,1330,'dark_oak_planks')
        b.fill(x,73,1331,x,73,1333,'dark_oak_log[axis=z]')
        b.fill(x,70,1338,x,73,1338,'dark_oak_planks')
    # 西侧槛窗、南壁低榻及灯作游览示意。门宽、安装高低不作原样。
    b.fill(west,70,1335,west,70,1337,'spruce_planks')
    b.fill(west,71,1335,west,72,1337,'white_stained_glass_pane')
    b.fill(west,71,1336,west,72,1336,'spruce_fence')
    for x in (west,east):
        b.fill(x,73,1335,x,73,1337,'dark_oak_log[axis=z]')
    b.fill(1758,70,1338,1762,70,1338,'spruce_slab')
    b.fill(west,74,1332,east,74,1332,'dark_oak_log[axis=x]')
    b.fill(1760,74,north,1760,74,south,'spruce_log[axis=z]')
    b.set(1760,73,1331,'lantern[hanging=true]')
    # 踏跺卧于门柱之间，台外不添纵墙。西侧沿岸曲径及东侧 G286 站位均原高。
    b.fill(west,69,1331,west,69,1333,'stone_brick_stairs[facing=east]')
    b.fill(east,69,1331,east,69,1333,'stone_brick_stairs[facing=west]')
    b.fill(east,69,1335,east,69,1337,'stone_brick_stairs[facing=west]')
    _roof(_Frame(b,1760,1334,'w'),75,11,9,1,'gable','gray','service',(-5,0,5))


def _baopu_south_row(b):
    """样1704、1203南排西短东深。按分格示两段，东端近书缝，间数不作定论。"""
    from timber import _Frame, _roof
    from voxel import B

    # 保留东尽端，西收在岸上。两段南背齐平，前沿分进退。门窗、隔断、照明均推拟。
    joint, back = 1794, 1372
    beam, tie = 'dark_oak_log[axis=x]', 'spruce_log[axis=z]'
    post = 'stripped_spruce_log'
    for cols,front,doors in (((1777,1782,1788,joint),1364,(1785,)),
                             ((joint,1800,1807,1815,1822,1828),1360,(1803,1811,1819))):
        west = cols[0] < joint
        a,c = cols[0],cols[-1]
        mid,z = (a+c+1)//2,(front+back)//2
        b.fill(a-1,69,front-1,c+1,69,back+1,'andesite')
        b.fill(a,69,front,c,69,back,'stone_bricks')
        b.fill(a+1,69,front+1,c-1,69,back-1,'spruce_planks')
        for i in doors:
            b.fill(i-1,69,front-2,i+1,69,front-2,'stone_brick_stairs[facing=south]')
            b.fill(i-1,69,front,i+1,69,front+1,'polished_andesite')
        for j in (front,back):
            b.fill(a,74,j,c,74,j,beam)
            for x,r in zip(cols,cols[1:]):
                m = next((v for v in doors if x<v<r),None) if j==front else None
                b.fill(x+1,73,j,r-1,73,j,'spruce_planks')
                if m is not None:
                    for i in (m-2,m+2):
                        b.fill(i,70,j,i,72,j,post)
                    b.fill(m-1,73,j,m+1,73,j,beam)
                    for i in range(x+1,r):
                        if abs(i-m)>2:
                            b.fill(i,70,j,i,72,j,'stripped_dark_oak_log')
                else:
                    # 后壁高窗与向院长窗分开，檐下留通长横枋。
                    low = 71 if j==front else 72
                    b.fill(x+1,70,j,r-1,low-1,j,'spruce_planks' if j==front else 'white_terracotta')
                    b.fill(x+1,low,j,r-1,72,j,'spruce_fence')
                    for i in (x+1,r-1):
                        b.fill(i,low,j,i,72,j,'stripped_dark_oak_log')
        for i in (a,c):
            b.fill(i,70,front+1,i,73,back-1,'white_terracotta')
        for i in cols:
            for j in (front,back):
                b.set(i,70,j,'andesite')
                b.fill(i,71,j,i,73,j,post)
            b.fill(i,74,front-1,i,74,back+1,tie)
        # 南排中路可以横穿。两侧有低座，不套用西南所添殿的陈设。
        b.fill(a,74,z,c,74,z,beam)
        for i in doors:
            b.set(i,73,z,'lantern[hanging=true]')
        for x,r in zip(cols,cols[1:]):
            b.fill(x+2,70,back-1,r-2,70,back-1,'spruce_slab')
        for i in (a+1,c-1):
            b.fill(i,70,front+1,i,70,front+3,'dark_oak_slab')
        # 两屋共用一山，西坡在共山前收住，不让深屋西端的瓦压进小屋梁下。
        roof = B()
        _roof(_Frame(roof,mid,z,'n'),75,c-a+1,back-front+1,1,'gable','gray',
              'service',tuple(mid-i for i in reversed(cols)))
        for (x,y,j),state in roof.blocks.items():
            if (x<joint)==west or (not west and j<1363):
                b.set(x,y,j,state)
    # 共山与两段内隔的穿行口错开，可从矮屋看到深屋后檐。
    for i,h,j in ((1782,1364,1368),(1788,1364,1368),(joint,1364,1368),
                  (1807,1360,1366),(1815,1360,1366)):
        if i!=joint:
            for u,v in ((h+1,j-2),(j+2,back-1)):
                b.fill(i,70,u,i,71,v,'spruce_planks')
                b.fill(i,72,u,i,72,v,'dark_oak_fence')
                b.fill(i,73,u,i,73,v,tie)
        b.fill(i,70,j-1,i,72,j+1,'air')
        for k in (j-2,j+2):
            b.fill(i,70,k,i,72,k,post)
        b.fill(i,73,j-2,i,73,j+2,tie)
    # 延续原有南门，随南背外移。后门仅示游览出入，不据地盘墨格断为门。
    b.fill(1811,70,1371,1813,72,1372,'air')
    b.fill(1811,73,1372,1813,73,1372,beam)
    for i in (1810,1814):
        b.fill(i,70,1372,i,72,1372,post)
    b.fill(1811,69,1374,1813,69,1374,'stone_brick_stairs[facing=north]')
    b.fill(1811,69,1371,1813,69,1372,'polished_andesite')
    # 安排两段进院小路，避开西南殿及南河岸。
    b.fill(1784,68,1352,1786,68,1361,'coarse_dirt')
    b.fill(1787,68,1355,1800,68,1357,'coarse_dirt')


def _baopu_east_return(b):
    """图版一及三园地盘图。三间东接短格，两座错进横屋之间收单墙。"""
    from timber import _Frame, _roof
    from voxel import B

    # 东端两格仍按附屋，不越南街背巷。原东山留作共山，不另穿室门。
    # 三格和两格的读法、北开口、支窗、连脊等均为推拟，不定匾名。
    tie = 'dark_oak_log[axis=z]'
    beam = 'dark_oak_log[axis=x]'
    post = 'stripped_spruce_log'
    # 东山齐台明收头，把 X1835 让给巷道，避开对侧台阶。
    b.fill(1826,69,1335,1834,69,1345,'andesite')
    b.fill(1826,69,1336,1834,69,1344,'stone_bricks')
    b.fill(1826,69,1337,1833,69,1343,'spruce_planks')
    b.fill(1826,69,1334,1828,69,1334,'stone_brick_stairs[facing=south]')
    b.fill(1826,69,1336,1828,69,1336,'polished_andesite')
    b.fill(1834,70,1337,1834,70,1343,'stone_bricks')
    b.fill(1834,71,1337,1834,73,1343,'white_terracotta')
    for z in (1336,1344):
        b.fill(1826,74,z,1834,74,z,beam)
        for x in (1829,1834):
            b.set(x,70,z,'andesite')
            b.fill(x,71,z,x,73,z,post)
        for a,c in ((1826,1828),(1830,1833)):
            b.fill(a,73,z,c,73,z,'spruce_planks')
            if z==1336 and a==1826:
                b.fill(a,73,z,c,73,z,beam)
                continue
            b.fill(a,70,z,c,70,z,'spruce_planks')
            b.fill(a,71,z,c,72,z,'light_gray_stained_glass_pane')
            b.fill(a+1,71,z,a+1,72,z,'spruce_planks')
    for x in (1829,1834):
        b.fill(x,74,1335,x,74,1345,tie)
        for z in (1335,1345):
            face = 'south' if z==1335 else 'north'
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+face+']')
    # 檐枋齐旧排。只取东边新跨的坡面及山尖，不重铺原屋面。
    for x0,x1 in ((1826,1828),(1830,1833)):
        b.fill(x0,74,1340,x1,74,1340,beam)
    for z0,face in ((1337,'north'),(1343,'south')):
        b.set(1829,73,z0,'dark_oak_stairs[half=top,facing='+face+']')
    b.set(1827,73,1340,'lantern[hanging=true]')
    roof = B()
    _roof(_Frame(roof,1829,1340,'n'),75,11,9,1,'gable','gray','service',(-5,0,4))
    for (x,y,z),state in roof.blocks.items():
        if x>=1826:
            b.set(x,y,z,state)

    # 两山错开四格。在其重叠段接单墙，留原三格院路。等高过梁，
    # 不依贴纸下方影线再排复墙，也不将行走口称作有档门座。
    for a,c in ((1795,1800),(1804,1808)):
        b.fill(a,69,1342,c,69,1342,'stone_bricks')
        b.fill(a,70,1342,c,72,1342,'white_terracotta')
    for x in (1800,1804):
        b.fill(x,70,1342,x,71,1342,post)
    b.fill(1800,72,1342,1804,72,1342,beam)
    b.fill(1795,73,1342,1808,73,1342,'deepslate_tile_slab')


def _baopu_pieces178(b):
    """样1704南排西端独立小轮廓。按小亭推作单檐，门、柱与坐槛不定旧制。"""
    x, z = 1768, 1362
    tie = 'dark_oak_log[axis=z]'
    beam = 'dark_oak_log[axis=x]'
    post = 'stripped_spruce_log'
    # 绢本见浅色攒尖、素柱与花篱。西南斜面随坡落脚，不填低岸与水格。
    for i in range(-5,6):
        for j in range(-5,6):
            u,v = abs(i),abs(j)
            if u+2*v > 12:
                continue
            if j >= 3:
                b.set(x+i,67,z+j,'andesite')
            edge = u==5 or u+2*v>=11 or v==5
            b.set(x+i,68,z+j,'polished_andesite' if edge else 'spruce_planks')
    b.set(1767,69,1358,'air')
    # 六柱。北面尖柱左右均可入，东面开三格。斜枋每处回折都包住柱头。
    for s in (-1,1):
        for i,j in ((0,5*s),(4*s,-2),(4*s,2)):
            b.set(x+i,69,z+j,'smooth_stone')
            b.fill(x+i,70,z+j,x+i,73,z+j,'stripped_oak_log')
        b.fill(x+4*s,73,z-2,x+4*s,73,z+2,tie)
        b.fill(x-3,74,z+2*s,x+3,74,z+2*s,beam)
        b.fill(x+2*s,74,z-3,x+2*s,74,z+3,tie)
        for a in (-1,1):
            b.fill(x+min(0,2*a),73,z+4*s,x+max(0,2*a),73,z+4*s,beam)
            b.fill(x+3*a-1,73,z+3*s,x+3*a+1,73,z+3*s,beam)
            b.set(x+4*a,73,z+2*s,'stripped_oak_log')
        b.set(x,73,z+5*s,tie)
    # 西、南低边以花篱掩脚，贴篱留坐板。
    hedge = [(-5,j) for j in range(-3,3)]
    for s in (-1,1):
        hedge.extend((s*i,j) for i,j in ((5,3),(4,3),(4,4),(3,4),(2,4),(2,5),(1,5)))
    for i,j in sorted(set(hedge)):
        b.set(x+i,69,z+j,'bamboo_fence')
    for i,j in ((-5,-3),(-5,-2),(-5,2),(-4,4),(-3,4),(-2,5),(2,5),(4,4),(5,3)):
        leaf='flowering_azalea_leaves' if (i+j)%3 else 'azalea_leaves'
        b.set(x+i,70,z+j,leaf+'[persistent=true]')
    for j in (-1,0,1):
        b.set(x-4,69,z+j,'spruce_slab')
    # 六面攒尖。外圈半板出檐，抬起六角。整圈枋托承屋面，内井层层收口。
    for i in range(-5,6):
        for j in range(-6,7):
            u,v = abs(i),abs(j)
            if u+2*v > 13:
                continue
            r = max((u*6+4)//5,(u+2*v+1)//2)
            eave = u==5 or v==6 or u+2*v>=12
            h = 75 if r>=4 else 79-r
            if eave:
                b.set(x+i,74,z+j,'spruce_slab[type=top]')
            elif r>=4:
                b.set(x+i,74,z+j,beam if v>=u else tie)
            elif r:
                b.set(x+i,h-1,z+j,'spruce_planks')
            corner = (u,v) in ((5,4),(0,6))
            ridge = u==0 or (u,v) in ((1,1),(2,2),(3,2),(4,3))
            cap = 'bamboo_mosaic_slab' if eave else 'bamboo_mosaic'
            if corner or ridge:
                cap='polished_deepslate'
            b.set(x+i,h,z+j,cap)
            if corner:
                b.set(x+i,h+1,z+j,'polished_deepslate_slab')
    b.fill(x,75,z,x,78,z,post)
    b.set(x,74,z,'lantern[hanging=true]')
    b.set(x,80,z,'stone_brick_wall')

    # 东短格后沿和西段齐，前缘略深。深浅差落在原踏步上方，不穿共山。
    b.fill(1825,74,1334,1834,74,1334,beam)
    for i in range(1825,1835):
        end = i in (1825,1834)
        b.set(i,75,1334,'polished_deepslate' if end else 'deepslate_tile_slab')
        b.set(i,75,1335,'polished_deepslate' if end else 'deepslate_tiles')
        if i not in (1825,1829,1834):
            b.set(i,74,1335,tie)
            continue
        b.set(i,70,1335,'andesite')
        b.fill(i,71,1335,i,73,1335,post)
        b.set(i,74,1335,tie)
    # 后围小口原有通枋仅跨虚口。两端入柱，仍按通行推拟，无新增门洞。
    for i in (1772,1776):
        b.set(i,69,1320,'smooth_stone')
        b.fill(i,70,1320,i,71,1320,post)
        b.set(i,72,1320,beam)


def baopu178(A,low,book=None,ox=0,oz=0):
    """在终态土坡上局部施作，避免台下触发补岸。"""
    from voxel import B
    from blockstates import sid, NAME
    b = B()
    _baopu_pieces178(b)
    import numpy as np
    from connections import repair
    updates = []
    for (x,y,z),material in b.blocks.items():
        old = int(A[z-oz,y-low,x-ox])
        new = sid(material)
        if old == new:
            continue
        if NAME[old] == 'water' or 'sign' in NAME[old]:
            raise ValueError(('抱朴草堂原格待核',x,y,z,NAME[old]))
        updates.append([x,y,z,old,int(new)])
    for x,y,z,_,value in updates:
        A[z-oz,y-low,x-ox] = value
    x,y,z=(np.array([row[:3] for row in updates],dtype='i4')-(ox,low,oz)).T
    repair(A,x,y,z)
    for row,after in zip(updates,A[z,y,x]):
        row[4]=int(after)
    updates=[row for row in updates if row[3]!=row[4]]
    if book is not None:
        book.extend(updates)
    return len(updates)


def baopu_joint190(A, low, ox=0, oz=0, book=None):
    """样1704与样1203。错列两房间单垣，横屋共山分室，东端不作过街门。"""
    from blockstates import sid, string
    edits = {}

    def put(x, y, z, before, new):
        p = x, y, z
        old = int(A[z-oz, y-low, x-ox])
        if old == sid(new):
            return
        if old != sid(before) or p in edits:
            raise ValueError(('抱朴草堂房垣原格已变', p, string(old)))
        edits[p] = old, int(sid(new))

    wood = 'stripped_spruce_log'
    stone = 'polished_andesite'
    bx = 'dark_oak_log[axis=x]'
    bz = 'dark_oak_log[axis=z]'
    gray = 'deepslate_tiles'
    cap = 'deepslate_tile_slab'
    grass = 'grass_block[snowy=false]'

    # 后墙与北屋小轩相接。半片瓦和草色半板原在压木下各缺半格。
    put(1780, 73, 1318, cap, gray)
    put(1784, 75, 1321, 'bamboo_mosaic_slab', 'bamboo_mosaic')

    # 西南三间东山和横屋西山夹一短界。两头收山，
    # 中段只给原有三格通口做石脚、小出瓦和过门石，仅向北挑，保留南侧观测净空。
    for x in (1795, 1808):
        put(x, 69, 1342, 'stone_bricks', 'andesite')
        put(x, 73, 1342, cap, gray)
    for x in (1800, 1804):
        put(x, 69, 1342, 'stone_bricks', 'smooth_stone')
        put(x, 72, 1341, 'air', bz)
    for x in range(1800, 1805):
        put(x, 73, 1342, cap, gray)
        put(x, 73, 1341, 'air', cap)
        if 1800 < x < 1804:
            put(x, 72, 1341, 'air', bx)
    for x in range(1801, 1804):
        for z in (1341, 1342):
            put(x, 68, z, 'coarse_dirt', stone if z == 1342 else 'andesite')

    # 冻结稿北面已出浅檐。短格南檐沿三格横屋取齐，补通枋和露头。
    # X1825 是共山，仍封至梁下。深浅两段各落各的踏步。
    for z in (1336, 1344):
        for x in (1809, 1814, 1820, 1825):
            put(x, 73, z, 'spruce_planks', wood)
        for x in range(1815, 1820):
            put(x, 73, z, 'spruce_planks', bx)
        v = 1335 if z == 1336 else 1345
        for x in (1809, 1814, 1820, 1825):
            if x != 1825 or v != 1335:
                put(x, 74, v, 'spruce_planks', bz)
        for x in (1811, 1812, 1816, 1817, 1818, 1822, 1823):
            put(x, 74, v, 'air', bx)
    for x in (1826, 1827, 1828, 1830, 1831, 1832, 1833):
        put(x, 74, 1345, 'air', bx)

    # 补两处台脚。只在北侧原土路断开的六格上接地，
    # 西东绕山不穿室，院中、南街背巷与水岸一律留原状。
    for z in (1332, 1333):
        for x in range(1820, 1826):
            put(x, 68, z, grass, 'coarse_dirt')
        for x in (1826, 1827, 1828):
            put(x, 68, z, grass, stone if z == 1333 else 'andesite')
    for x in range(1815, 1820):
        put(x, 68, 1347, 'coarse_dirt' if 1816 <= x <= 1818 else grass, 'andesite')

    for (x, y, z), (old, new) in edits.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(edits)


def _west_cottages(b):
    """样1196、043-2定位街西两水间，样1203取折墙、错列短屋及南排。"""
    # 草堂是区域题签。北屋、西南三间与南房在此不另立匾。隔水南院不在本组。
    _baopu_wing(b,1792,1321)
    # 乾隆六十年西南添殿三间，取三间面北，东端横屋退进四格，原三格以东续接短格。
    hall(b,1784,69,1344,21,9,bays=3,style='study',roof='juan',facing='n',
         base=1,h=7,overhang=2,interior=False)
    hall(b,1817,69,1340,17,9,bays=3,style='service',roof='gable',facing='n',
         base=1,h=6,overhang=1,interior=False)
    _baopu_south_row(b)
    _baopu_east_return(b)
    for x,z,d,cut in ((1784,1344,10,4),(1817,1340,8,3)):
        for s in (-1,1):
            # 内部用途不详，只示隔扇和两侧低座，中间保留通道。
            i=x+s*cut
            b.fill(i,70,z-3,i,73,z-2,'stripped_spruce_log')
            b.fill(i,70,z+2,i,73,z+3,'stripped_spruce_log')
            b.fill(i,73,z-1,i,73,z+1,'spruce_fence')
            b.fill(i,74,z-3,i,74,z+3,'dark_oak_log[axis=z]')
            a=x+(d-1)*s
            if z==1344:
                b.fill(a,70,z-2,a,70,z+2,'spruce_slab')
                b.fill(a-s,70,z-1,a-s,70,z+1,'brown_carpet')
                b.fill(a-s*2,70,z-1,a-s*2,70,z+1,'dark_oak_slab[type=top]')
            else:
                b.fill(a,70,z-2,a,70,z+2,'oak_planks')
                b.fill(a,71,z-2,a,71,z+2,'spruce_slab')
        b.fill(x-cut,74,z,x+cut,74,z,'dark_oak_log[axis=x]')
        b.set(x,73,z,'lantern[hanging=true]')
    # 西墙辟门，南折贴三间新屋山墙。院路只在两院交界和踏步前铺小径。
    _wall(b,(507,618),(504,618),(504,624),(507.25,624),height=4)
    _baopu_west_entry(b)
    for i in (1784,1817,1812):
        h={1784:1336,1817:1332,1812:1356}[i]
        b.fill(i-2,68,h-1,i+2,68,h+1,'andesite')
    for x,z,u,v in ((1765,1331,1783,1333),(1773,1309,1775,1332),(1776,1320,1778,1322),
                    (1783,1333,1785,1335),(1785,1333,1817,1334),(1801,1311,1803,1356),
                    (1803,1355,1821,1357),(1816,1347,1818,1355)):
        b.fill(x,68,z,u,68,v,'coarse_dirt')


def _lan_bank_turn(b):
    """两座旧桥之间的土脊。矮阶和便道是游览处理，不据河图定作清代路面。"""
    # 贴现有陆地绕弯，桥北端朝南上、南端朝北上。保留旧桥端与沿岸水面。
    for x,z,u,v in ((1687,1341,1692,1342),(1691,1342,1694,1343),
                    (1693,1343,1697,1344),(1696,1344,1708,1345),
                    (1707,1345,1712,1346),(1711,1346,1717,1347)):
        # 综合地形会将占用列抬至 68，明确便道低一格，免去阶下再生土坎。
        b.land(x,z,u,v,y=67)
        b.fill(x,67,z,u,67,v,'coarse_dirt')
    for x,z,f in ((1688,1342,'south'),(1716,1346,'north')):
        b.fill(x-1,68,z,x+1,68,z,'andesite_stairs[facing='+f+']')
        j=z+(1 if f=='south' else -1)
        b.fill(x-1,68,j,x+1,68,j,'andesite')


def _lan_village145(b):
    """样1203西小院，故宫三园地盘图东附屋。村庄房作地签，不作匾。"""
    from timber import _Frame, _roof

    def row(x, z, front, cols):
        # 贴墙横屋只向院内开。两格小屋单偏门，三格小屋开明间。
        t = _Frame(b, x, z, front)
        a, c = cols[0], cols[-1]
        door = 0 if len(cols) == 4 else -3
        t.f(a-1, 69, -3, c+1, 69, 3, 'stone_bricks')
        t.f(a, 69, -2, c, 69, 2, 'spruce_planks')
        t.f(a, 70, -2, c, 70, -2, 'stone_bricks')
        t.f(a, 71, -2, c, 73, -2, 'white_terracotta')
        for u in (a, c):
            t.f(u, 70, -1, u, 70, 1, 'stone_bricks')
            t.f(u, 71, -1, u, 73, 1, 'white_terracotta')
        for v in (-2, 2):
            t.f(a, 74, v, c, 74, v, 'dark_oak_log[axis=x]')
            for u in cols:
                t.s(u, 70, v, 'smooth_stone')
                t.f(u, 71, v, u, 73, v, 'stripped_spruce_log')
        for u in cols:
            t.f(u, 74, -1, u, 74, 1, 'dark_oak_log[axis=z]')
        for l, r in zip(cols, cols[1:]):
            t.f(l+1, 73, 2, r-1, 73, 2, 'spruce_planks')
            if l < door < r:
                t.f(door-1, 70, 2, door+1, 72, 2, 'air')
                for u in range(l+1, r):
                    if abs(u-door) > 1:
                        t.f(u, 70, 2, u, 72, 2, 'stripped_spruce_log')
            else:
                t.f(l+1, 70, 2, r-1, 70, 2, 'spruce_planks')
                t.f(l+1, 71, 2, r-1, 72, 2, 'spruce_fence')
                t.f(l+1, 70, -1, r-1, 70, -1, 'spruce_slab')
        t.f(door-1, 69, 4, door+1, 69, 4, t.stairs('stone_brick', 2))
        _roof(t, 74, c-a+1, 5, 1, 'gable', 'gray', 'service', cols)

    # 样1203的三间、对厢。沿用西厢及两面旧踏步，东厢对穿借道。
    row(1679, 1389, 's', (-6, -2, 2, 6))
    hall(b, 1689, 69, 1404, 13, 5, bays=3, style='service', facing='w',
         roof='gable', base=1, h=6, overhang=1, interior=False)
    # 东北两格、东南短排。只循图上相对位置，退让前后两座旧屋的屋檐。
    row(1746, 1390, 's', (-6, 0, 6))
    row(1744, 1435, 'n', (-8, -3, 3, 8))
    # 西北转折与西南斜收。贴旧屋两角分收，山路尽端保留明间出入。
    for run in (((1668, 1384), (1668, 1396), (1670, 1396)),
                ((1670, 1412), (1668, 1412), (1668, 1416),
                 (1684, 1416), (1696, 1428))):
        for (x, z), (u, v) in zip(run, run[1:]):
            wall(b, x, 69, z, u, v, height=5)
    # 墙头借西房原台沿、挑檐收住，不切掉旧托木。
    for z in (1396, 1412):
        b.fill(1671, 70, z, 1671, 72, z, 'white_terracotta')
    # 故宫地盘图东厢南端出横线，北岸旧贴样的西折墙抵廊角。
    # 两处皆沿原土径留出三格净口。只见界线，不作有名门楼或门扇。
    wall(b, 1742, 69, 1424, 1743, 1424, height=4)
    wall(b, 1747, 69, 1424, 1755, 1424, height=4)
    b.fill(1741, 70, 1424, 1741, 72, 1424, 'white_terracotta')
    wall(b, 1776, 69, 1320, 1776, 1318, height=4)
    wall(b, 1776, 69, 1318, 1779, 1318, height=4)
    b.fill(1780, 70, 1318, 1780, 72, 1318, 'white_terracotta')
    b.set(1780, 73, 1318, 'deepslate_tile_slab')
    for x, z in ((1745, 1424), (1774, 1320)):
        b.fill(x-1, 72, z, x+1, 72, z, 'dark_oak_log[axis=x]')
        b.fill(x-1, 73, z, x+1, 73, z, 'deepslate_tile_slab')
    # 只接踏步，沿既有标高。土路、门向、格眼与低座皆为推拟。
    for x, z, u, v in ((1668, 1403, 1669, 1405), (1683, 1403, 1684, 1405),
                        (1683, 1394, 1684, 1402), (1679, 1394, 1682, 1394),
                        (1742, 1395, 1744, 1395), (1744, 1396, 1745, 1415),
                        (1744, 1423, 1745, 1430)):
        b.fill(x, 68, z, u, 68, v, 'coarse_dirt')


def _lan_village_divide154(b):
    """河图村庄房作地签。三园图、样1203西院东界抵主院西厢，厢南收向斜墙。"""
    # 借北门东端柱、厢房北山收头。原横路中三格可穿，入口位置及宽度为推排。
    post = 'stripped_spruce_log'
    beam = 'dark_oak_log[axis=z]'
    for z in range(1388,1408):
        if not 1395 <= z <= 1397:
            if z not in (1388,1407):
                b.set(1703,69,z,'stone_bricks')
            b.fill(1703,70,z,1703,72,z,'white_terracotta')
        b.set(1703,73,z,'deepslate_tile_slab')
    for z in (1394,1398):
        b.fill(1703,70,z,1703,71,z,post)
    b.fill(1703,72,1394,1703,72,1398,beam)
    # 西厢南端借外墙已有折角。只做单墙，保留台明和角上旧瓦。
    for x,z in ((1700,1425),(1700,1426),(1700,1427),(1700,1428),
                (1699,1428),(1698,1428),(1697,1428)):
        if z != 1425:
            b.set(x,69,z,'stone_bricks')
        b.fill(x,70,z,x,72,z,'white_terracotta')
        b.set(x,73,z,'deepslate_tile_slab')

    # 横铺地在西山台明前戛止。沿原地坪向北折，绕到北檐原阶。
    # 只接脚下土路，不动岸和北墙，不据此给地盘墨线判铺装。
    b.fill(1706,68,1390,1708,68,1393,'coarse_dirt')
    b.fill(1709,68,1390,1721,68,1392,'coarse_dirt')
    b.fill(1706,68,1394,1708,68,1394,'andesite')
    b.fill(1707,68,1391,1707,68,1393,'packed_mud')
    b.fill(1708,68,1391,1720,68,1391,'packed_mud')
    b.set(1720,68,1392,'packed_mud')

    # 北房三格循既有柱梁。画册只借明间开、次间下板上棂的虚实，不改屋面。
    # 门边收扇，五格中路通两檐。后檐沿用旧开口，不放门槛和新匾。
    for z in (1395,1405):
        for x in (1711,1712,1713,1714,1715,1725,1726,1727,1728,1729):
            b.set(x,70,z,'spruce_planks')
            b.set(x,72,z,post if x in (1713,1727) else 'spruce_fence')
        for x in (1717,1723):
            b.set(x,70,z,'dark_oak_planks')
            b.fill(x,71,z,x,72,z,'spruce_fence')
        b.fill(1717,73,z,1723,73,z,'dark_oak_log[axis=x]')
    # 四片短隔沿进深梁落地。中间空三格，保留两盏旧灯和原有互动方块。
    for x in (1716,1724):
        for start,step in ((1396,1),(1404,-1)):
            for z in (start,start+step):
                b.set(x,70,z,'spruce_planks')
                b.fill(x,71,z,x,72,z,'spruce_fence')
                b.set(x,73,z,beam)
            z=start+step*2
            b.fill(x,70,z,x,73,z,post)
    # 仅在东次间两檐窗下示木坐板，不按村庄房签给房间定用途。
    for z in (1396,1404):
        b.fill(1726,70,z,1729,70,z,'spruce_slab')


def _stream(b):
    """坐石临流。曲水、临流亭与旧址之西浮石，位置按总图。"""
    _land(b, 477, 602, 521, 608)
    _land(b, 482, 608, 521, 615)
    _land(b, 503, 616, 521, 622)
    _path(b, (480, 614), (505, 614), (510, 615), (522, 615))
    _path(b, (489, 605), (489, 613))
    _hall(b, 489, 603, 33, 15, 5, 'study', roof='juan')
    _hall(b, 501, 603, 21, 13, 3, 'garden', 'w', levels=2)
    _hall(b, 515, 603, 33, 11, 5, 'study', roof='gable')
    _hall(b, 508, 609, 19, 11, 3, 'garden', 'e')
    _hall(b, 519, 610, 19, 11, 3, 'study', 'w')
    _col(b, (501, 605.75), (501, 609), (496, 609))
    _col(b, (509, 607), (519, 607))
    _col(b, (513, 611), (518, 611))
    _lan_pavilion(b, *P(495, 613))
    _west_cottages(b)
    # 原折墙西端给图载东汊让出九格，保留院东墙及北端。
    _wall(b, (503, 602), (503, 611), (501.25, 611), (501.25, 613))
    _rock(b, 484, 609, 6, 25)
    _lan_north_bank(b)
    # 水道用水面约束，曲折处以天然石收边，不直接放流体。
    for a, c, A, C in [
        (479, 609, 481, 619),
        (481, 617, 490, 619),
        (488, 617, 490, 622),
        (488, 621, 499, 623),
        (497, 617, 499, 621),
        (499, 617, 502, 618),
    ]:
        _water(b, a, c, A, C)
    _bridge(b, 493, 620, 493, 624, 5, 1)
    _path(b, (493, 615), (493, 620))
    _rock(b, 485, 620.5, 4, 27)
    # 样1081记水穿假山入亭，改八角后保留曲水。亭内浅槽与外部水面分层。
    x, z = P(495, 613)
    _water(b, 494, 615.5, 495, 617)
    _water(b, 494, 617, 498, 617.5)
    _winding_channel(b, x, z)
    _lan_east_fork(b)
    _lan_inlet_edges(b)
    # 南岸无号小院，按总图折墙与黑迹补入，归名未定。
    _land(b, 480, 634, 501, 647)
    _hall(b, 494, 638, 21, 11, 3, 'service', roof='gable')
    _hall(b, 494, 646, 21, 9, 3, 'garden', roof='juan')
    # 隔水南院。样1704、1203上三间北房两旁的短纵房内收，仍不定屋名。
    # 保留外院与南北房轴线。门扇位置、进深和夜游照明为推排。
    for side in (-1, 1):
        a = 1720 + side * 16
        hall(b, a, 69, 1416, 17, 9, bays=3, style='service',
             facing='w' if side>0 else 'e', roof='gable', base=1, h=6,
             overhang=1, interior=False)
        for j in (1413, 1419):
            # 明间前后贯通，梁下两端留短隔扇，中部可入次间。
            b.set(a, 73, j, 'lantern[hanging=true]')
            for end in (-1, 1):
                x = a + end * 3
                b.fill(x, 70, j, x, 73, j, 'stripped_spruce_log')
                b.fill(x-end, 70, j, x-end, 70, j, 'spruce_planks')
                b.fill(x-end, 71, j, x-end, 72, j, 'spruce_fence')
                b.set(x-end, 73, j, 'spruce_planks')
    # 院中用素土路接四处跺脚。由西厢明间入，清去内收后断在墙脚的自动铺路碎段。
    b.fill(1711, 68, 1408, 1729, 68, 1425, 'grass_block')
    for dx in (-1, 0, 1):
        soil = 'packed_mud' if dx == 0 else 'coarse_dirt'
        b.fill(1695+dx, 68, 1399, 1695+dx, 68, 1417, soil)
        b.fill(1695, 68, 1416+dx, 1697, 68, 1416+dx, soil)
        b.fill(1711, 68, 1416+dx, 1729, 68, 1416+dx, soil)
        b.fill(1720+dx, 68, 1408, 1720+dx, 68, 1425, soil)
    _hall(b, 483, 639, 17, 9, 3, 'service', 'e', roof='gable')
    # 两河图均见东墙中段向外退，内无确证门扇，不穿墙。
    _wall(b, (481, 634), (503, 634), (503, 637.75), (505, 637.75),
          (505, 642), (503, 642), (503, 648), (488, 648), (488, 645))
    _gate(b, 488, 634)
    _water(b, 478, 626, 491, 628)
    _water(b, 489, 627, 496, 630)
    _water(b, 495, 629, 502, 631)
    _water(b, 501, 630, 506, 633)
    _bridge(b, 486, 624, 486, 630, 5, 1)
    _path(b, (486, 630), (486, 632))
    _path(b, (486, 632), (488, 632), (488, 637), (494, 637))
    _point(b, '坐石临流', 490, 614)
    _lan_bank_turn(b)
    _lan_village145(b)
    _lan_village_divide154(b)
    _lan_gate_frame177(b)


def lan_west192(A, low, ox=0, oz=0, book=None):
    """兰亭隔水南院。西界与厢分离，沿旧踏步留口，不动水系。"""
    from blockstates import sid, string
    edits = {}

    def put(x, y, z, before, new):
        p = x, y, z
        old = int(A[z-oz, y-low, x-ox])
        if old == sid(new):
            return
        if old != sid(before) or p in edits:
            raise ValueError(('隔水南院西侧原格已变', p, string(old)))
        edits[p] = old, int(sid(new))

    slab = 'deepslate_tile_slab'
    tile = 'deepslate_tiles'
    brick = 'stone_bricks'
    white = 'white_terracotta'
    wood = 'dark_oak_log[axis=z]'
    grass = 'grass_block[snowy=false]'

    # 样1203、书00005462：西界在厢外另成一直线。去掉原模型折抵两山的横截，
    # 留出墙与台基间的地面；不切山墙、挑檐、柱头。东侧一列滴水瓦仍贴墙顶。
    for z in (1396, 1412):
        for x in (1669, 1670):
            put(x, 69, z, brick, 'air')
            for y in (70, 71, 72):
                put(x, y, z, white, 'air')
            put(x, 73, z, tile, slab if x == 1669 else 'air')
            put(x, 74, z, slab, 'air')
        for y in (70, 71, 72):
            put(1671, y, z, white, 'air')
        for j in (z-1, z+1):
            put(1670, 73, j, slab, 'air')

    # 中口借用现有西阶的五格。门向、通枋及阶沿石仅为推拟。
    for z in range(1397, 1412):
        jamb = z in (1401, 1407)
        if abs(z-1404) >= 3:
            put(1668, 68, z, 'coarse_dirt' if z in (1397, 1407) else grass, 'dirt')
            put(1668, 69, z, 'air', 'smooth_stone' if jamb else brick)
            for y in (70, 71):
                put(1668, y, z, 'air', 'stripped_spruce_log' if jamb else white)
        put(1668, 72, z, 'air', wood if abs(z-1404) <= 3 else white)
        put(1668, 73, z, slab if z in (1397, 1411) else 'air', tile)
        put(1668, 74, z, 'air', slab)
        put(1667, 73, z, 'air', slab)
        if z not in (1397, 1411):
            put(1669, 73, z, 'air', slab)

    # 西阶与土路同高交接。只在阶下铺一行散水，外沿仍为土，旧路脚高不变。
    for z in range(1402, 1407):
        old = grass if z in (1402, 1406) else 'coarse_dirt'
        put(1669, 68, z, old, 'andesite')
        put(1670, 68, z, grass, brick)
        if old == grass:
            put(1668, 68, z, grass, 'coarse_dirt')
    for z in range(1394, 1416):
        if not (1402 <= z <= 1406 or z == 1408):
            put(1669, 68, z, grass, 'coarse_dirt')

    # 对面短厢：两缝横梁原低于脊下瓦一格。补一线纵檩，端抵山面，借横梁承托。
    for z in range(1399, 1410):
        put(1689, 75, z, 'air', wood)

    for (x, y, z), (old, new) in edits.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(edits)


def _lan_gate_frame177(b):
    """兰亭隔水南院。沿既有屋界收北墙，补五道柱间梁。门架细部推拟。"""
    post = 'stripped_spruce_log'
    # 屋内收掉误穿三间的墙瓦。保留山墙与两次间的横隔，明间五格不设槛。
    for z in (1383, 1385):
        b.fill(1690, 73, z, 1702, 73, z, 'air')
    b.fill(1690, 73, 1384, 1702, 73, 1384, 'white_terracotta')
    b.fill(1694, 73, 1384, 1698, 73, 1384, 'air')
    b.fill(1690, 74, 1384, 1702, 74, 1384, 'dark_oak_log[axis=x]')
    for x in (1693, 1699):
        b.set(x, 70, 1384, 'smooth_stone')
        b.fill(x, 71, 1384, x, 73, 1384, post)

    # 分院墙的西口原有通枋，东小院横墙的枋原只跨虚口。两处净宽仍为三格。
    for z in (1394, 1398):
        b.set(1703, 69, z, 'smooth_stone')
    for x in (1743, 1747):
        b.set(x, 69, 1424, 'smooth_stone')
        b.fill(x, 70, 1424, x, 71, 1424, post)
    b.fill(1743, 72, 1424, 1747, 72, 1424, 'dark_oak_log[axis=x]')

    # 西小院北横房、主院东北及东南短排。原屋坡覆盖梁端，脊下仅余一格木。
    # 沿柱头平接，两头与原柱共面，梁心托住旧脊下木，不抬檐。
    for x, z in ((1677, 1389), (1681, 1389), (1746, 1390), (1741, 1435), (1747, 1435)):
        b.fill(x, 73, z-1, x, 73, z+1, 'dark_oak_log[axis=z]')


def _lotus_paifang(b,a,z,feet,s):
    """第三十九景桥头坊。四通柱出头，三间各收瓦顶。"""
    r='stripped_mangrove_log'
    for i in (-9,-4,4,9):
        y=feet+(12 if abs(i)==4 else 10)
        b.set(a,feet,z+i,'smooth_stone')
        b.fill(a,feet+1,z+i,a,y,z+i,r)
        b.set(a,y+1,z+i,'dark_prismarine_slab')
        for u in ((-2,2) if s>0 and abs(i)==9 else (-4,4)):
            # 外伸斜戗，下端按所在桥坡收住。内侧留七格通道。
            j=a+u
            h=feet
            if s>0 and u<0 and abs(i)==4:h+=1
            if s<0 and u>0 and abs(i)==4:h+=1
            b.fill(j,68 if s<0 else 72,z+i,j,h,z+i,'smooth_stone')
            b.branch(j,h+1,z+i,a,feet+6,z+i,r)
    for l,h,top in ((-9,-4,feet+8),(-4,4,feet+10),(4,9,feet+8)):
        b.fill(a,top-3,z+l+1,a,top-3,z+h-1,'warped_planks')
        b.fill(a,top-2,z+l+1,a,top-2,z+h-1,'yellow_terracotta')
        b.fill(a,top-1,z+l+1,a,top-1,z+h-1,'dark_prismarine')
        b.fill(a-2,top,z+l,a+2,top,z+h,'dark_prismarine_slab')
        b.fill(a-1,top,z+l,a+1,top,z+h,'dark_prismarine')
        b.fill(a,top+1,z+l,a,top+1,z+h,'prismarine_brick_slab')
        for c in (l,h):
            b.fill(a,top,z+c,a,top+1,z+c,r)
            for v in (-1,1):
                b.set(a+v,top-1,z+c,'cut_sandstone')
                b.set(a+2*v,top,z+c,'dark_prismarine')
    b.fill(a,feet+8,z-2,a,feet+8,z+2,'polished_blackstone')
    b.plaque(a+s,feet+8,z,'金鰲' if s<0 else '玉蝀',facing='west' if s<0 else 'east')


def _nine_arch(b):
    """桥下九道水口不移。按绢本另放券顶、内筒、两道券石和水面台脚。"""
    x,z=P(549,757)
    b.water(x-76,z-6,x+75,z+6)
    # 两翼岸线在东桥肩外渐收，防止铺面边缘的地形回填把水侧联成土台。
    b.water(x+71,z-12,x+78,z-9)
    b.water(x+71,z-8,x+77,z-6)
    for j,end in ((6,76),(9,75),(11,74)):
        b.water(x+71,z+j,x+end,z+(8 if j==6 else j+1))
    spans=(8,10,12,16,20,16,12,10,8)
    # 已有墩位之间作对称椭圆券，中央比两翼高。半格收分只用于旧线以上。
    tone={8:6,10:7.5,12:9.5,16:12,20:15}
    holes={}
    i=-72
    for d in spans:
        for j in range(d):
            t=(2*j+1)/d-1
            curve=sqrt(1-t*t)
            minimum=1+round((d//2+(1 if d<=10 else 2))*curve)
            rise=max(minimum,round(2*tone[d]*curve)/2)
            holes[i+j]=66+rise
        i+=d+4
    def grade(i):
        # 中段起坡至桥顶。东端在外券之外展宽，先过坊，再落向方亭。
        if i>=73:return 72
        return 68+round(15*((87-abs(i))/87)**.71)
    for i in range(-87,73):
        a=x+i
        h=grade(i)
        soffit=holes.get(i,61)
        bottom=int(soffit)
        assert soffit+1<=h
        b.fill(a,bottom,z-5,a,h-1,z+5,'sandstone')
        b.fill(a,h,z-5,a,h,z+5,'smooth_stone')
        uphill=grade(i-1) if -87<i<0 else grade(i+1) if i>0 else h
        if h>uphill:
            b.fill(a,h,z-4,a,h,z+4,'polished_diorite_stairs[facing='+('east' if i<0 else 'west')+']')
        if i in holes:
            b.fill(a,bottom,z-5,a,min(bottom+1,h-1),z+5,'smooth_sandstone')
            if bottom!=soffit:
                b.fill(a,bottom,z-5,a,bottom,z+5,'smooth_sandstone_slab[type=top]')
        for k in (-1,1):
            c=z+5*k
            # 券脸白边，桥腹留出黄石。拱脚从相邻两孔的较高处下翻包住墩侧。
            crown=max(holes.get(i-1,0),holes.get(i+1,0))
            small=min(max(bottom+2,int(crown)+1),h)
            for y in range(max(bottom,66),h):
                edge=(i in holes and y<small) or (i not in holes and y<crown+1)
                if edge:
                    block='smooth_quartz_slab[type=top]' if bottom!=soffit and y==bottom else (
                        'calcite' if y<=bottom or (i+2*y)%5==1 else 'smooth_quartz')
                else:
                    flag=((i+y//3)//2*31+y*17+i*y)%13
                    block='sandstone' if flag<5 else 'cut_sandstone' if flag<9 else 'smooth_sandstone' if flag<12 else 'yellow_terracotta'
                b.set(a,y,c,block)
            if i not in holes and -72<i<72:
                b.set(a,65,c,'polished_andesite')
                b.set(a,66,c,'polished_diorite')
                b.set(a,67,c,'smooth_stone')
            b.set(a,h,c,'smooth_quartz')
            if i%5==0:
                b.fill(a,h+1,c,a,h+2,c,'smooth_quartz')
                b.set(a,h+3,c,'quartz_slab')
            else:
                b.set(a,h+1,c,'diorite_wall')
                # 一跨中间留两格透景，玩家站在桥面上也能看过石栏。
                if i%5 in (1,4):b.set(a,h+2,c,'smooth_quartz_slab')
    # 两端只在实肩上出坊。陆地标记沿旧，不侵改桥口横水。
    for d in (-1,1):
        u=x+89*d
        b.land(u-4,z-10,u+4,z+10)
    # 东喇叭口两边渐展。外挑处只从桥面承托，不落新水墩。
    b.fill(2022,61,z-5,2027,67,z+5,'sandstone')
    for u in range(2013,2022):
        r=min(10,8+u-2013)
        b.fill(u,61,z-5,u,68,z+5,'sandstone')
        if u<=2018:
            b.fill(u,69,z-r,u,71,z+r,'cut_sandstone')
            b.fill(u,72,z-r,u,72,z+r,'smooth_stone')
            for d in (-1,1):
                v=z+r*d
                b.fill(u,73,v,u,74,v,'smooth_quartz' if u==2018 else 'diorite_wall')
                b.set(u,75,v,'quartz_slab')
        else:
            y=72-(u-2019)
            b.fill(u,69,z-r,u,y,z+r,'sandstone')
            b.fill(u,y,z-r+2,u,y,z+r-2,'polished_diorite_stairs[facing=west]')
            for d in (-1,1):
                b.fill(u,y,z+9*d,u,72,z+10*d,'smooth_stone')
    _lotus_paifang(b,1851,z,69,-1)
    _lotus_paifang(b,2016,z,73,1)


def _lotus_rainbow(b):
    """样1704、样1203东坊外小方框。绢本的上圆下方、虚棂和四角出翘。"""
    x,z=2027,1876
    # 与东桥肩共用西上台处。南出口接沿堤旧路，东汊不填土。
    b.fill(x-6,68,z-6,x+6,68,z+6,'stone_bricks')
    b.fill(x-6,69,z-6,x+6,69,z+6,'smooth_stone')
    b.fill(x-4,69,z-4,x+4,69,z+4,'polished_andesite')
    b.fill(x-3,69,z-3,x+3,69,z+3,'spruce_planks')
    for d in (-1,1):
        b.fill(x-2,69,z+7*d,x+2,69,z+7*d,
               'stone_brick_stairs[facing='+('north' if d>0 else 'south')+']')
    for u in (-1,1):
        for v in (-1,1):
            a=x+u*5
            c=z+v*5
            b.set(a,70,c,'polished_diorite')
            b.fill(a,71,c,a,76,c,'stripped_oak_log')
            b.fill(a,75,c-v,a,75,c+v,'cut_sandstone')
            b.fill(a-u,75,c,a+u,75,c,'cut_sandstone')
            b.set(a-u,74,c-v,'lantern[hanging=true]')
            b.fill(a,70,c-v,a,70,c-2*v,'spruce_slab')
            b.fill(a-u,70,c,a-2*u,70,c,'spruce_slab')
            b.fill(a,71,c-v,a,71,c-2*v,'oak_fence')
            b.fill(a-u,71,c,a-2*u,71,c,'oak_fence')
            b.set(a,70,c-3*v,'stripped_oak_log')
            b.set(a-3*u,70,c,'stripped_oak_log')
            b.set(a,71,c-3*v,'oak_fence')
            b.set(a-3*u,71,c,'oak_fence')
        a=x+5*u
        c=z+5*u
        b.fill(a,76,z-5,a,76,z+5,'stripped_spruce_log[axis=z]')
        b.fill(x-5,76,c,x+5,76,c,'stripped_spruce_log[axis=x]')
        b.fill(a,75,z-3,a,75,z+3,'warped_planks')
        b.fill(x-3,75,c,x+3,75,c,'warped_planks')
        b.fill(x+4*u,75,z-5,x+4*u,75,z+5,'stripped_oak_log[axis=z]')
        b.fill(x-5,75,z+4*u,x+5,75,z+4*u,'stripped_oak_log[axis=x]')
    # 额在亭内，北南通路不设屏。西读方向取桥与亭的关系，图无匾背。
    b.fill(x+4,75,z-2,x+4,75,z+2,'polished_blackstone')
    b.plaque(x+3,75,z,'飲練長虹',facing='west')
    # 下檐四边齐出，八面明窗围成上圆鼓座。宝顶以下收拢，亭中可仰见。
    for i in range(-7,8):
        for j in range(-7,8):
            u,v=sorted((abs(i),abs(j)))
            a,c=x+i,z+j
            r=sqrt(i*i+j*j)
            if r>=3.5:
                y=77+max(0,(6-v)//2)+(u==v and v>=6)
                b.fill(a,76 if v<=6 else 77 if u<5 else y-1,c,a,y,c,'deepslate_tiles')
                if u==v:
                    b.set(a,y,c,'polished_deepslate')
                    b.set(a,y+1,c,'polished_deepslate_slab')
                elif v in (5,7): b.set(a,y,c,'deepslate_tile_slab')
            if v<=4 and u+v<=6 and (v==4 or u+v==6):
                b.fill(a,77,c,a,78,c,'stripped_oak_log')
                b.fill(a,79,c,a,80,c,'stripped_spruce_log' if u==2 else 'white_stained_glass')
                b.set(a,81,c,'stripped_oak_log')
            if r<=6.2:
                k=max(0,round(max(0,6-r)**1.6*.51))
                h=82+k//2
                b.fill(a,max(81,h-1),c,a,h,c,'deepslate_tiles')
                if k%2==0:b.set(a,h,c,'deepslate_tile_slab')
                if (i==0 or j==0 or i*i==j*j) and v>0:
                    b.set(a,h,c,'polished_deepslate')
    b.fill(x,86,z,x,87,z,'polished_deepslate')
    b.set(x,88,z,'gilded_blackstone')
    b.set(x,89,z,'polished_blackstone_slab')


def _lotus(b, u, v, U, V, seed):
    """水上只留睡莲，粉白花瓣随 Java 版导出，水层不放玻璃柱。"""
    x, z = P(u, v)
    X, Z = P(U, V)
    b.water(x, z, X, Z)
    rng = Random(seed)
    for _ in range((X - x) * (Z - z) // 55):
        a, c = rng.randint(x + 2, X - 2), rng.randint(z + 2, Z - 2)
        for i in range(rng.randrange(2, 7)):
            dx, dz = rng.randrange(-2, 3), rng.randrange(-2, 3)
            # 叶片只能浮在水上，后画的叶不得覆盖已有花托上的花。
            if b.get(a + dx, 65, c + dz) is None:
                b.set(a + dx, 66, c + dz, 'lily_pad')
        if rng.random() < 0.26:
            rng.choice(('pink', 'white'))  # 保持后续叶簇的取样顺序。
            b.set(a, 66, c, 'lily_pad')


def _south_boathouse(b):
    """曲院风荷湖南船坞。图7·43约 u=528–552，v=835，东端开向出水口。"""
    x, z = P(540.5, 834.5)
    # 高石基抱住单一水道，东端净开十三格，西端横贯木步道。
    b.water(x - 35, z - 6, x + 51, z + 6)
    b.fill(x - 43, 61, z - 10, x - 36, 68, z + 10, 'stone_bricks')
    b.fill(x - 42, 69, z - 10, x - 36, 69, z + 10, 'spruce_planks')
    for s in (-1, 1):
        b.fill(x - 43, 61, z + 7 * s, x + 43, 68, z + 10 * s, 'stone_bricks')
        b.fill(x - 42, 69, z + 7 * s, x + 42, 69, z + 10 * s, 'spruce_planks')
        b.fill(x - 43, 68, z + 11 * s, x + 43, 68, z + 11 * s, 'smooth_stone')
        b.fill(x + 41, 61, z + 7 * s, x + 45, 69, z + 11 * s, 'polished_diorite')
        for a in range(x - 42, x + 43):
            c = z + s * 10
            if (a - x) % 7 == 0:
                b.fill(a, 70, c, a, 79, c, 'stripped_spruce_log')
                b.set(a, 70, c, 'polished_andesite')
                b.fill(a, 78, z, a, 78, c, 'dark_oak_log[axis=z]')
                b.fill(a, 79, z, a, 83, z, 'spruce_log')
                if (a - x) % 14 == 0:
                    b.set(a, 77, z + 8 * s, 'lantern[hanging=true]')
                    b.set(a, 70, z + 7 * s, 'dark_oak_fence')
            else:
                b.fill(a, 70, c, a, 72, c, 'spruce_planks')
                b.fill(a, 73, c, a, 77, c,
                       'spruce_fence' if (a - x) % 7 in (2, 5) else 'white_stained_glass_pane')
                b.set(a, 78, c, 'stripped_dark_oak_log[axis=x]')
                b.set(a, 79, c, 'spruce_planks')
        # 入口留在两侧步道，横梁下的水面无柱也无门槛。
        # 绢本南檐东端四明跨与相邻一跨连续。南侧推定入口退到画外第六跨。
        for d in (-32, 24 if s<0 else 3):
            a = x + d
            b.fill(a - 1, 70, z + 10 * s, a + 1, 74, z + 10 * s, 'air')
            b.fill(a - 1, 69, z + 11 * s, a + 1, 69, z + 11 * s,
                   'stone_brick_stairs[facing=' + ('north' if s > 0 else 'south') + ']')
    # 绢本可辨硬山轮廓、浅色墀头和外侧窗排。举架、排架和灯具推定。
    b.fill(x - 42, 70, z - 9, x - 42, 77, z + 9, 'spruce_planks')
    for k in range(-12, 13):
        c = z + k
        y = 79 + (12 - abs(k)) // 2
        b.fill(x - 43, y, c, x + 43, y, c, 'deepslate_tile_slab' if abs(k) % 2 else 'deepslate_tiles')
        if abs(k) <= 10:
            b.fill(x - 42, 78, c, x - 42, y - 1, c, 'spruce_planks')
            b.fill(x + 42, 78, c, x + 42, y - 1, c, 'stripped_spruce_log[axis=z]')
            for d in (-1, 1):
                b.set(x + d * 43, y, c, 'polished_diorite')
        for j in range(-42, 43, 7):
            b.fill(x + j, 79 if abs(k) < 11 else 78, c, x + j, y - 1, c, 'spruce_log[axis=z]')
    for k in range(-11, 12, 2):
        c = z + k
        h = 79 + (12 - abs(k)) // 2
        b.fill(x - 42, h - 1, c, x + 42, h - 1, c, 'spruce_log[axis=x]')
    b.fill(x - 43, 86, z, x + 43, 86, z, 'polished_deepslate_slab')
    # 尽端设登舟踏跺，收在西横道内，不改变进坞水面宽度。
    for k in range(4):
        a = x - 39 + k
        b.fill(a, 65, z - 2, a, 68 - k, z + 2, 'polished_andesite')
        b.fill(a, 69 - k, z - 2, a, 69 - k, z + 2, 'stone_brick_stairs[facing=west]')
        for f in range(70 - k, 71):
            b.fill(a, f, z - 2, a, f, z + 2, 'cave_air' if f <= 68 else 'air')
    _path(b, (532.5, 831.5), (532.5, 828), (529, 822), width=3)


def _lotus_north(b):
    """绢本中梯登亭，两旁另见低栏。棕只示铺面，顶衣与阶数取画意。"""
    x,z=P(552,691)
    # 亭下溪面在低道两边连成一片。南头沿现岸收窄，避开放船石阶。
    b.water(x-8,z-18,x+8,z+11)
    b.water(x-6,z+12,x+8,z+12)
    b.water(x-5,z+13,x+8,z+18)
    green='stripped_warped_stem'
    b.fill(x-3,70,z-16,x+3,72,z+16,'air')
    b.fill(x-6,69,z-16,x+6,69,z+16,'spruce_planks')
    b.fill(x-5,73,z-6,x+5,73,z+6,'smooth_stone')
    b.fill(x-4,73,z-5,x+4,73,z+5,'oak_planks')
    b.fill(x-4,74,z-5,x+4,74,z+5,'brown_carpet')
    for s in (-1,1):
        # 底桥在两端收窄，侧道在亭下连通。抬起的亭面不封成实墙。
        for j in range(-16,17):
            a=x+6*s
            b.set(a,69,z+j,'polished_diorite')
            b.set(a,70,z+j,'warped_fence' if j%4 else 'stripped_mangrove_log')
            if not j%4:b.set(a,71,z+j,'warped_slab')

        for t in (-1,1):
            b.fill(x+3*s,70,z+16*t,x+6*s,70,z+16*t,'warped_fence')
            a,c=x+5*s,z+5*t
            b.fill(a,70,c,a,79,c,green)
            b.set(a,73,c,'smooth_stone')
            b.fill(a-s,79,c,a+s,79,c,'warped_planks')
            b.fill(a,79,c-t,a,79,c+t,'warped_planks')
            b.set(a-s,78,c-t,'lantern[hanging=true]')
            b.set(a-s,79,c-t,'stripped_oak_log')
            b.fill(x+2*s,74,z+6*t,a,74,z+6*t,'warped_fence')
        b.fill(x+5*s,74,z-4,x+5*s,74,z+4,'warped_fence')
        for j in (-3,0,3):
            b.set(x+5*s,74,z+j,'stripped_mangrove_log')
            b.set(x+5*s,75,z+j,'warped_slab')
        b.fill(x-5,72,z+5*s,x+5,72,z+5*s,'dark_oak_log[axis=x]')
        b.fill(x-5,80,z+5*s,x+5,80,z+5*s,'stripped_oak_log[axis=x]')
        b.fill(x+5*s,80,z-5,x+5*s,80,z+5,'stripped_oak_log[axis=z]')
        for j in range(7,15):
            c=z+j*s
            y=70+(14-j)//2
            b.fill(x-2,70,c,x+2,y,c,'oak_planks')
            if j in (8,10,12,14):
                b.fill(x-1,y,c,x+1,y,c,'oak_stairs[facing='+('north' if s>0 else 'south')+']')
            for t in (-1,1):
                b.set(x+2*t,y,c,'polished_diorite')
                b.set(x+2*t,y+1,c,'warped_fence' if j%3 else 'stripped_mangrove_log')
    # 曲院风荷绢本近岸，中梯两侧的低道到堤。以原南端两桩为界，
    # 将横栏收至外一格，桩顶齐板。栏脚止于溪沿，原堤路仍可东西穿过。
    for s in (-1, 1):
        lane, edge = x+3*s, x+4*s
        b.set(lane,70,1628,'air')
        b.set(lane,70,1629,'air')
        b.fill(lane,69,1630,lane,69,1632,'air')
        b.set(lane,70,1632,'air')
        b.set(x+6*s,70,1628,'stripped_mangrove_log')
        b.fill(lane,68,1630,lane,68,1631,'spruce_planks')
        b.set(lane,68,1632,'stripped_dark_oak_log')
        b.set(edge,69,1629,'polished_diorite')
        b.set(edge,70,1629,'stripped_mangrove_log')
        b.set(edge,71,1629,'warped_slab')
        b.set(edge,68,1630,'spruce_planks')
        b.set(edge,69,1630,'warped_fence')
        # 中梯近岸朱柱跨过每级青栏高差。踏面、亭口和两侧原柱脚均不移。
        for j in range(7,15):
            top = 71+(14-j)//2
            if j%2:
                b.set(x+2*s,top,z+j,'warped_fence')
            else:
                b.fill(x+2*s,top-1,z+j,x+2*s,top,z+j,'stripped_mangrove_log')
                b.set(x+2*s,top+1,z+j,'warped_slab')
    # 桥肩外伸后，保护第53版已有的东岸水角免受两格自动回填。
    b.water(x+6,1631,x+6,1631)
    # 从南台向北，木板通至第一排升阶，石路在桩后接住桥面。
    b.fill(x-2,68,1630,x+2,68,1632,'spruce_planks')
    # 现有放船位回到桥肩有一级整格落差。在岸上嵌一步，位置为游览推定。
    b.set(x+2,68,1634,'andesite_stairs[facing=north]')
    # 灰脊上折，四面用近棕色覆面收顶。
    for i in range(-7,8):
        for j in range(-7,8):
            r=max(abs(i),abs(j))
            diag=abs(i)==abs(j)
            y=81+(7-r)**2//8+(diag and r>=6)
            b.fill(x+i,85 if not r else 81 if r==5 else y-1,z+j,x+i,y,z+j,'spruce_planks')
            b.set(x+i,y,z+j,'polished_deepslate' if diag else 'stripped_spruce_wood')
            if diag:b.set(x+i,y+1,z+j,'polished_deepslate_slab')
            elif r in (4,6):b.set(x+i,y+1,z+j,'spruce_slab')
    b.fill(x,88,z,x,89,z,'polished_deepslate')
    b.set(x,90,z,'polished_deepslate_slab')


def _lotus_dock_spur(b):
    """南船坞东南。样式雷043-2与样1196的南岗东梢向北回折，止在坞墙之外。"""
    # 只取回头处，留出北面檐下平地、东岸和南河边的低路。土岗高度随岸宽估配。
    for y, first, spans in (
        (69, 2204, ((1930,1932),(1929,1933),(1928,1934),(1928,1934),
                    (1929,1935),(1929,1935),(1929,1936),(1929,1936),
                    (1929,1935),(1929,1934),(1930,1933))),
        (70, 2206, ((1930,1932),(1929,1933),(1930,1934),(1930,1934),
                    (1930,1934),(1930,1933),(1930,1932),(1930,1931))),
        (71, 2208, ((1931,1932),(1931,1933),(1931,1932))),
    ):
        for z,(a,c) in enumerate(spans,first):
            b.land(a,z,c,z,y)
    # 露石只过渡相邻草坡的半级，不设门、砌道或跨水踏石。
    for x,y,z,rock in (
        (1930,69,2204,'andesite'), (1931,69,2204,'stone'),
        (1930,70,2206,'mossy_cobblestone'), (1931,70,2206,'andesite'),
        (1931,71,2208,'stone'), (1932,71,2210,'andesite'),
        (1930,70,2212,'andesite'), (1932,70,2212,'stone'), (1932,69,2214,'mossy_cobblestone'),
        (1933,69,2214,'andesite'),
    ):
        b.set(x,y,z,rock+'_slab')

    # 既有干岸斜向坞嘴收窄。两处露石落在原来的岸肩和低滩之间。
    # 约束相邻土层，避免高处的石面使低岸整体垫到檐前标高。
    for z,(a,c,e) in enumerate((
        (1937,1942,1942), (1936,1941,1943), (1936,1939,1944),
        (1936,1940,1945), (1936,1941,1946), (1937,1942,1946),
        (1938,1947,1947),
    ),2200):
        b.land(a,z,c,z,67)
        if c<e:
            b.land(c+1,z,e,z,66)
    b.set(1936,68,2203,'andesite_slab')
    b.set(1940,67,2203,'mossy_cobblestone_slab')
    # 露石下根随坡埋入原土，夹少量苔斑。将岗面尚有土层的原草花随坡提起。
    for x,y,z,stone in (
        (1930,68,2204,'tuff'), (1931,70,2208,'andesite'),
        (1932,70,2210,'tuff'), (1935,68,2203,'tuff'),
        (1936,67,2203,'andesite'), (1937,67,2203,'moss_block'),
        (1940,66,2203,'tuff'), (1941,66,2203,'moss_block'),
        (1939,67,2202,'andesite'), (1942,67,2205,'tuff'),
        (1943,67,2206,'moss_block'), (1944,67,2206,'andesite'),
    ):
        b.set(x,y,z,stone)
    for x,y,z,plant in (
        (1929,71,2207,'grass'), (1932,71,2207,'white_tulip'),
        (1933,72,2209,'grass'), (1935,70,2209,'fern'),
        (1933,71,2210,'blue_orchid'), (1936,70,2210,'grass'),
        (1930,71,2213,'dandelion'), (1942,67,2202,'fern'),
    ):
        b.set(x,y,z,plant)


def _lotus_dock(b):
    """第三十九景船坞。两山卷脊，窗下板壁，东口两短壁隔水相对。"""
    x,z=P(540.5,834.5)
    for d in (-1,1):
        c=z+10*d
        for i in range(-41,42):
            if i%7==0:continue
            a=x+i
            # 南檐东端下为板裙，以上至横披为一整窗，竖棂分扇。水面与内排架不变。
            if d>0 and i>7:
                b.fill(a,70,c,a,71,c,'stripped_oak_log')
                b.fill(a,72,c,a,76,c,'oak_fence' if i%7 in (3,4) else 'white_stained_glass_pane')
                b.set(a,77,c,'stripped_oak_log[axis=x]')
                continue
            # 其余分段沿原横披，侧口留三格。
            if min(abs(i+32),abs(i-(24 if d<0 else 3)))>1:
                b.fill(a,70,c,a,71,c,'stripped_oak_log')
                b.set(a,72,c,'stripped_spruce_log[axis=x]')
                b.fill(a,73,c,a,74,c,'oak_fence' if i%7 in (3,4) else 'white_stained_glass_pane')
            b.set(a,75,c,'stripped_oak_log[axis=x]')
            b.fill(a,76,c,a,77,c,'oak_fence' if i%7 in (3,4) else 'white_stained_glass_pane')
        b.fill(x-42,69,c,x+41,69,c,'polished_diorite')
        # 两片低墙留在白石墀头上，内齐原口外缘，绝不挑入十三格坞口。
        for j in range(7,12):
            u=z+j*d
            y=74+(2-abs(j-9))//2
            b.fill(x+44,70,u,x+44,y-1,u,'stone_bricks')
            b.fill(x+43,y,u,x+45,y,u,'deepslate_tiles' if j%2 else 'deepslate_tile_slab[type=top]')
            if j==9:b.fill(x+43,y+1,u,x+45,y+1,u,'polished_deepslate_slab')
        b.fill(x+43,70,z+7*d,x+43,77,z+7*d,'stripped_oak_log')
        b.fill(x+42,77,z+7*d,x+43,77,c,'stripped_oak_log[axis=z]')
        for j in (10,11,12):
            u=z+j*d
            b.set(x+43,79,u,'polished_diorite')
            b.set(x+43,80,u,'smooth_stone_slab' if j==11 else 'smooth_stone')
        b.fill(x+42,78,z+6*d,x+42,78,z,'stripped_oak_log[axis=z]')
        b.fill(x+42,79,z,x+42,84,z,'stripped_oak_log')
        b.branch(x+42,79,z+7*d,x+42,83,z,'stripped_spruce_log[axis=z]')


def _lotus_west_turn(b):
    """曲院五楹西折。白壁圆窗，向院一面透栏，南端回至楼前步檐。"""
    # 绢本与图7·43同见转折，二层楼采用记述。靠山止步会堵在梯下，绕山接前檐。
    _col(b, (546.5, 665.75), (546.5, 673.25))
    # 接长一跨后等分柱距改变，原三盏灯维持旧位，第三盏另架一根横木。
    b.set(1930,73,1529,'air')
    b.set(1930,73,1535,'air')
    b.fill(1929,74,1530,1931,74,1530,'dark_oak_log[axis=x]')
    b.set(1930,73,1530,'lantern[hanging=true]')
    for z in (1514, 1520, 1526, 1532):
        b.fill(1928,70,z-2,1928,70,z+2,'polished_andesite')
        for d,face in ((-1,'north'),(1,'south')):
            b.fill(1928,71,z+2*d,1928,73,z+2*d,'smooth_quartz')
            b.set(1928,71,z+d,'smooth_quartz_stairs[facing='+face+']')
            b.set(1928,73,z+d,'smooth_quartz_stairs[half=top,facing='+face+']')
        # 退半砖作上下窗口，避免与出入口相混。
        b.set(1928,71,z,'smooth_quartz_slab')
        b.set(1928,73,z,'smooth_quartz_slab[type=top]')
    # 檐柱连低栏。转角尽端退开两格，由楼东南角折西入步檐，原楼梯不动。
    for z in (1514,1520,1526,1532,1538):
        b.fill(1932,70,z-2,1932,70,z+2,'spruce_slab[type=top]')
        for d in (-2,0,2):
            b.set(1932,70,z+d,'stripped_spruce_log')
    b.fill(1928,70,1536,1928,70,1538,'polished_andesite')
    b.fill(1928,71,1536,1928,73,1538,'smooth_quartz')
    b.fill(1928,70,1541,1928,73,1541,'air')
    b.fill(1927,69,1539,1927,69,1542,'smooth_stone')
    b.fill(1928,69,1542,1932,69,1542,'smooth_stone')
    # 末跨柱心南移一格与横向檐柱共用，避免拐角两柱并生。
    b.set(1932,70,1541,'spruce_slab[type=top]')
    b.fill(1932,71,1541,1932,73,1541,'air')
    for x in (1928,1932):
        b.set(x,70,1542,'smooth_stone')
        b.fill(x,71,1542,x,72,1542,'stripped_mangrove_log')
        b.set(x,73,1542,'dark_prismarine')
    b.set(1927,70,1542,'spruce_slab[type=top]')
    b.fill(1929,70,1542,1931,70,1542,'spruce_slab[type=top]')
    b.set(1930,70,1542,'stripped_spruce_log')
    b.fill(1927,74,1542,1932,74,1542,'dark_oak_log[axis=x]')
    b.fill(1927,74,1539,1927,74,1542,'dark_oak_log[axis=z]')
    # 廊脊低于楼槛，尾部收山，保持楼板和上层外沿连续。
    for x in range(1927,1934):
        d=abs(x-1930)
        b.fill(x,75,1542,x,75,1543,'deepslate_tile_slab' if d==3 else 'deepslate_tiles')
        if d<2:
            b.fill(x,76,1542,x,76,1543,'polished_deepslate' if not d else 'deepslate_tile_slab')
    b.fill(1927,75,1539,1927,75,1542,'deepslate_tiles')
    # 梯洞的防坠边为模型补配，不据此判古梯位或增设供像。
    for x in (1923,1925):
        b.fill(x,78,1532,x,78,1535,'spruce_fence')
    b.set(1924,78,1531,'spruce_fence')
    b.set(1925,78,1531,'stripped_spruce_log')
    b.set(1923,78,1531,'stripped_spruce_log')


def _lotus_jinao_bank(b):
    """曲院金鳌坊北石岸。坊南接船坞堤，后湖船线北绕长冈，过棕亭桥及中券。"""
    # 坊北低石岸接上堤路。限定石片下的地面，免铺石引起的自动拢土埋住脚位。
    # 堤下的两条等高线沿用 study，北端至桥头原高不变。逐段指定，
    # 避免模型在新增的石片外围又抬出一圈整级。每行是段末、坡肩、坡脚、水边。
    b.land(1870,1711,1870,1711,67)
    first=1712
    shelves=(
        (1714,1870,1871,1871),(1715,1869,1871,1870),(1718,1869,1870,1870),(1722,1868,1870,1870),(1726,1867,1869,1870),
        (1727,1866,1869,1870),(1728,1866,1868,1870),(1732,1866,1868,1869),
        (1736,1865,1867,1869),(1737,1864,1867,1869),(1745,1864,1866,1869),
        (1749,1863,1866,1869),(1758,1862,1865,1868),(1768,1861,1865,1868),
        (1769,1860,1865,1868),(1771,1860,1864,1867),(1788,1860,1865,1867),
        (1790,1860,1864,1867),(1808,1860,1863,1866),(1811,1859,1863,1866),
        (1831,1859,1862,1865),(1845,1859,1861,1864),(1846,1859,1862,1864),
        (1851,1860,1862,1864),(1856,1860,1862,1863),(1861,1861,1863,1863),
    )
    # 用试装原表层包回定高后会自动变成草地的石面，不把坡脚砌成一线整墙。
    # 与等高段逐项对应。沿 z 递增，每行从坡肩向水边读，点和短横留原地色。
    veneer=(
        'a .t t',
        'ms',
        'ts - -',
        'ssa mat ..t ..t',
        's.sa mtca c..s tc.s',
        't.sas',
        'ts.cm',
        'sas b.at ccs btat',
        'tttt tsmat cabs ctst',
        '.st.a',
        '.tmatt .tbs.t .ctt .tscts .scctc .taatc .mta .mma.t',
        '..at.tb ..bsc ..sbss ..attst',
        '..bmts ..bt ..tt..m ..mmat ..tt.tt ..tcsam ..stam ..tb.ms ..ccatm',
        '...tt.mt ...att.a ...s..ts ...b...t ...aa ...ts ...tat ...tm - -',
        '-',
        '- -',
        '- - - - - - - - - - - - - - - .......b .......m',
        '.......b ......s',
        '......s .....tt .....cc ....sbt ..ta..a ..sata ..tsttb ..ts.ta ..aas ..bstss ..tttt ..scast ..ts.s ..mm ..tamta ..st.tt ..tt.s ..st.s',
        '...at ...sctms ...a.mba',
        '..baaba ..tabs ..st.mt ..catt ..caata ..scmt ..ts.ct ..cata ..at.st ..tst ..acaab ..saasa ..bats ..matts ..aamb ..ttsst ..tstt ..ts..t ..tscat ..a.att',
        '.cmc.c .tmb .mtb.t .sccmt .st.ss .ttsm .sb.b .tb..s .tsacm .ttb .ct.tb .mt..a .at.t .tat',
        '.mtbca',
        'bam.c smacm at.tb bst.m bamts',
        'ca.t a.tc sta a.tt s.c',
        '.s .b .tm - att',
    )
    stone=dict(t='tuff',s='stone',a='andesite',m='moss_block',
               b='mossy_cobblestone',c='cobblestone')
    for (last,mid,low,edge),strip in zip(shelves,veneer,strict=True):
        b.land(mid,first,low-1,last,67)
        if low<=edge:b.land(low,first,edge,last,66)
        for z,row in zip(range(first,last+1),strip.split(),strict=True):
            for x,k in enumerate(row,mid):
                if k in stone:b.set(x,67 if x<low else 66,z,stone[k])
        first=last+1
    b.land(1861,1862,1863,1862,67)
    b.land(1863,1863,1863,1863,67)
    b.set(1862,67,1862,'mossy_cobblestone')
    b.set(1863,67,1862,'stone')
    for z in (1855,1856):
        b.set(1862,67,z,'mossy_cobblestone_slab' if z==1855 else 'cobblestone_slab')
        b.set(1861,67,z,'tuff' if z==1855 else 'stone')
        b.set(1860,68,z,'andesite_slab')


def _lotus_west_inner164(b):
    """曲院北院西边。工程分布图89第39处与书00005462在西折内同见两条纵排。
    样1704仍为一内排。短排按晚形概括，门位沿旧通道，南梢随横隔另开。
    """
    from timber import _Frame, _roof

    # 西折、短排、内排中心距14和13。两道夹路都留在旧地面，明间齐平。
    left, right = 1851, 1857
    posts = (1459, 1465, 1472, 1479, 1485, 1491)
    b.fill(left, 68, posts[0], right, 68, posts[-1], 'stone_bricks')
    b.fill(left, 68, 1475, right, 68, 1477, 'andesite')
    for z in (posts[0], posts[-1], 1485):
        # 原横墙在两道夹路内仍旧，入屋后去掉墙帽和两侧瓦沿，收成满高横隔。
        b.fill(left, 69, z, right, 73, z, 'white_terracotta')
        b.fill(left, 69, z, right, 69, z, 'stone_bricks')
    for z in (1484, 1486):
        b.fill(left, 72, z, right, 72, z, 'air')
    for x in (left, right):
        b.fill(x, 69, 1459, x, 69, 1491, 'stone_bricks')
        b.fill(x, 70, 1459, x, 70, 1491, 'spruce_planks')
        b.fill(x, 71, 1459, x, 72, 1491, 'white_stained_glass_pane')
        b.fill(x, 73, 1459, x, 73, 1491, 'dark_oak_log[axis=z]')
        for z in posts:
            b.set(x, 69, z, 'polished_andesite')
            b.fill(x, 70, z, x, 72, z, 'stripped_spruce_log')
        for z in (1468, 1482):
            b.fill(x, 71, z, x, 72, z, 'spruce_planks')
        # 原东西甬道宽三格。南间只向西侧小院开，不凿腰墙作门。
        for z in ((1476, 1488) if x == left else (1476,)):
            b.fill(x, 69, z-1, x, 72, z+1, 'air')
            b.fill(x, 68, z-1, x, 68, z+1, 'smooth_stone')
            for i in (z-2, z+2):
                b.fill(x, 69, i, x, 72, i, 'stripped_spruce_log')
    # 北梢间木隔居中通行。灯与板榻仅示室内尺度，不作房名依据。
    for x in (1852, 1856):
        b.fill(x, 69, 1465, x, 72, 1465, 'stripped_spruce_log')
        b.fill(x, 69, 1460, x, 69, 1463, 'spruce_slab[type=top]')
    for z in posts:
        b.fill(left, 73, z, right, 73, z, 'dark_oak_log[axis=x]')
    for z in (1465, 1482, 1488):
        b.fill(1852, 73, z, 1856, 73, z, 'dark_oak_log[axis=x]')
        b.set(1854, 72, z, 'lantern[hanging=true]')
    _roof(_Frame(b, 1854, 1475, 'w'), 74, 33, 7, 1, 'gable', 'gray',
          'service', tuple(z-1475 for z in posts))
    # 西端墙体原抵槛窗。借紧邻柱收实一格，不把横墙改成通道。
    b.fill(1845, 71, 1485, 1845, 73, 1485, 'stripped_spruce_log')


def lotus_returns188(A, low, ox=0, oz=0, book=None):
    """西夹院两端。待 passage187 收隔顶后施作，不让廊下半踏反推堤脚。"""
    from blockstates import sid, string
    edits = {}

    def put(x, y, z, before, new):
        p = x, y, z
        old = int(A[z-oz, y-low, x-ox])
        if old == sid(new):
            return
        if old != sid(before) or p in edits:
            raise ValueError(('曲院西夹院原格已变', p, string(old)))
        edits[p] = old, int(sid(new))

    grass = 'grass_block[snowy=false]'
    brick = 'stone_bricks'
    stone = 'polished_andesite'
    beam = 'dark_oak_log[axis=z]'
    tile = 'deepslate_tile_slab'

    # 书00005462两排间北横笔，与长排山角取齐，折两格接短排。旧夹道留通。
    # 南侧只取西端向南的折笔和短横界。留天光，不照北口再架一门。
    def shoulder(x, z, north):
        if not north:
            put(x, 68, z, grass, brick)
        if x != 1861:  # 复用内排原台沿，上接原有挑木，避开槛窗。
            put(x, 69, z, 'air', brick)
        put(x, 70, z, 'air', 'light_gray_terracotta')
        put(x, 71, z, 'air', 'white_terracotta')
        put(x, 72, z, 'air', 'deepslate_tiles' if north or x == 1861 else tile)
        if north and x != 1861:
            put(x, 73, z, 'air', tile)

    for x, z in ((1857, 1458), (1857, 1457), (1858, 1457), (1861, 1457)):
        shoulder(x, z, True)
    for x in (1859, 1860):
        put(x, 72, 1457, 'air', 'dark_oak_log[axis=x]')
        put(x, 73, 1457, 'air', tile)
    for z in (1492, 1493, 1494):
        shoulder(1851, z, False)
    for x in (*range(1851, 1858), 1861):
        shoulder(x, 1495, False)
    for x in (1858, 1859, 1860):
        put(x, 68, 1495, grass, 'andesite')

    # 西廊第二柱间向岸，踏沿落在原岸顶。只收台前一进，不在水上设埠。
    for z in (1453, 1454, 1455):
        put(1832, 68, z, grass, 'andesite')
        put(1833, 69, z, 'air', 'stone_brick_stairs[facing=east]')
        put(1834, 69, z, brick, stone)

    # 外排明间两面同宽，门心在短排以南四格。方石落在级外，旧阶向不变。
    for x in (1835, 1845):
        for z in range(1476, 1485):
            put(x, 73, z, 'spruce_planks', beam)
            if 1476 < z < 1484:
                put(x, 69, z, brick, 'smooth_stone')
    for z in range(1477, 1484):
        put(1832, 68, z, grass, stone if z in (1477, 1483) else 'andesite')
        if z >= 1479:
            put(1848, 68, z, grass, stone if z == 1483 else 'andesite')

    # 短排明间落石础，南梢仍只朝西。原横隔、南梢顶板、三处门心均不动。
    for x, z in ((1851, 1474), (1851, 1478), (1857, 1474), (1857, 1478),
                 (1851, 1486), (1851, 1490)):
        put(x, 69, z, 'stripped_spruce_log', stone)
    for z in range(1487, 1490):
        put(1850, 68, z, grass, 'andesite')

    for (x, y, z), (old, new) in edits.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(edits)


def _lotus_wings129(b):
    """曲院北院。卷首 i359 在隔河之南。样1704北房错进，样1203东边增一纵列。"""
    def wing(x,z,w,d,n,face,style='service'):
        hall(b,x,69,z,w,d,bays=n,facing=face,style=style,base=1,h=6,
             roof='gable',overhang=1,interior=False)
    def line(x,z,u,v):
        wall(b,x,69,z,u,v,height=4)
    # 保留外排五间。旧廊自北而来，原先穿进西槛窗和整座屋面，今止于北山。
    gallery(b,1836,69,1444,1836,1463,width=5,tile='gray')
    for j in (1446,1459):
        b.fill(1839,69,j,1839,69,j+2,'stone_brick_stairs[facing=west]')
    line(1839,1444,1846,1444)
    for z in (1444,1463):
        b.fill(1833,69,z,1833,74,z,'dark_oak_log')
        b.set(1833,69,z,'stone_bricks')
    # 七格西内排与外排之间夹长院，南段有一根横线，墙头分别收在柱上。
    wing(1867,1476,39,11,7,'e','study')
    line(1846,1485,1861,1485)
    # 西院南面一线随山脚折到楼西山。避开西南山腹与旧楼梯，转折位置推排。
    line(1872,1496,1872,1502)
    line(1872,1502,1884,1502)
    line(1884,1502,1896,1512)
    line(1896,1512,1896,1536)
    line(1896,1536,1905,1536)

    # 北面长排东段与东北临河小折屋分开。三间向南、三间折向院，近水留土肩。
    wing(1984,1446,33,11,5,'s','study')
    wing(2014,1449,17,9,3,'s')
    wing(2020,1462,17,9,3,'w')
    line(1965,1446,1967,1446)
    line(2001,1447,2005,1447)
    # 折角处山墙抵后檐。明间前阶靠近，北屋南口的东侧收住墙垛，明间可南出。
    b.fill(2016,74,1454,2022,74,1454,'dark_oak_log[axis=x]')
    # 样1203东双排：两山近齐，窄天井夹在两列中间。东房后另有狭长外院。
    for x,face in ((1979,'w'),(1998,'e')):
        wing(x,1476,29,11,5,face)
    # 南屋在正殿东，短屋另离一山。东内排南山细线折接南房，外短屋偏东。
    wing(1983,1511,25,11,5,'s','study')
    wing(2013,1512,15,9,3,'n')
    line(1974,1491,1974,1505)
    line(1974,1499,1995,1499)
    line(1995,1499,1995,1505)
    # 殿东空长框取檐下过道，南北均可行，无据不设重门。
    gallery(b,1961,69,1505,1970,1505,width=5,tile='gray')
    for z,f in ((1502,'south'),(1508,'north')):
        b.fill(1963,69,z,1968,69,z,'stone_brick_stairs[facing='+f+']')
    # 柱间通路，明间互见。顺旧东西横甬道走，不改殿前旧线和北溪桥。
    for x,z,u,v in ((1848,1475,1860,1477),(1849,1457,1851,1484),
                    (1851,1456,1860,1458),(1859,1455,1861,1465),
                    (1875,1475,2009,1477),(1934,1456,2008,1458),
                    (1988,1456,1990,1496),(1980,1495,2009,1497),
                    (2008,1456,2010,1505),(2009,1461,2014,1463),(2026,1461,2028,1477),(2010,1475,2026,1477),
                    (2010,1503,2014,1505),(1964,1477,1966,1501),
                    (1964,1509,1966,1521),(1958,1520,1984,1522),
                    (1982,1519,1984,1521),(1957,1522,1959,1526),
                    (1946,1525,1958,1527),(1983,1453,1985,1458),
                    (2008,1455,2015,1457)):
        b.fill(x,68,z,u,68,v,'andesite')
    # 木隔、低榻和檐灯为游览补配。格扇退开，不给附屋拟用途。
    for x,ends in ((1867,15),(1979,11),(1998,11)):
        for s in (-1,1):
            for a in (-1,1):
                i=x+3*a
                z=1476+ends*s
                b.fill(i,70,z,i,73,z,'stripped_spruce_log')
                b.fill(i-a,70,z,i-a,70,z,'spruce_planks')
                b.fill(i-a,71,z,i-a,72,z,'spruce_fence')
                b.set(i-a,73,z,'dark_oak_log[axis=x]')
            b.fill(x-3,70,z+s*2,x+3,70,z+s*2,'dark_oak_slab[type=top]')
            b.fill(x-3,73,z,x+3,73,z,'dark_oak_log[axis=x]')
        for i in (x-5,x+5):
            for z in (1474,1478):
                b.set(i,74,z,'dark_oak_log[axis=x]')
                b.set(i,73,z,'lantern[hanging=true]')
    for x,z in ((2014,1449),(2020,1462),(2013,1512),(1983,1511),(1984,1446)):
        b.fill(x-2,74,z,x+2,74,z,'dark_oak_log[axis=x]')
        b.set(x,73,z,'lantern[hanging=true]')
    for x,z in ((2014,1446),(2013,1515),(1983,1507),(1984,1443)):
        for a in (-1,1):
            i=x+4*a
            b.fill(i-1,70,z,i+1,70,z,'spruce_slab[type=top]')


def _lotus_dock_rooms162(b):
    """曲院湖南坞背山一排。样1704南面短框约十格，东止于坞身三分之二处。"""
    from timber import _Frame, _roof
    # 坞东出，附屋在坞南。避开西南水弯，东端不到回头岗。两排之间留原岸路。
    posts = (1872, 1877, 1882, 1887, 1893, 1898, 1903, 1909, 1914, 1919, 1924)
    # 保存原土岗南肩。靠屋背低、往南略起，再向河边降落。只在原干土上收坡。
    for z, a, c, h in (
        (2212,1877,1924,69), (2213,1878,1925,69), (2214,1879,1925,69),
        (2215,1880,1925,69), (2216,1882,1924,69), (2217,1885,1924,69),
        (2218,1904,1922,69), (2219,1906,1921,69),
        (2213,1881,1922,70), (2214,1882,1923,70), (2215,1883,1923,70),
        (2216,1886,1922,70), (2217,1906,1921,70),
        (2214,1888,1895,71), (2214,1908,1919,71), (2215,1910,1918,71),
    ):
        b.land(a,z,c,z,h)
    b.fill(1872,67,2203,1924,68,2211,'stone_bricks')
    b.fill(1872,69,2203,1924,69,2211,'polished_andesite')
    b.fill(1873,69,2204,1923,69,2210,'stone_bricks')
    b.fill(1873,70,2204,1923,72,2210,'air')
    # 北檐露柱，南面靠山留高窗。北面三处进出、两道隔扇和空板皆为推拟。
    for x in (1872,1924):
        b.fill(x,70,2204,x,75,2210,'stone_bricks')
    for z in (2203,2211):
        b.fill(1872,75,z,1924,75,z,'dark_oak_log[axis=x]')
        edge = z+(-1 if z==2203 else 1)
        b.fill(1872,75,edge,1924,75,edge,'stripped_spruce_log[axis=x]')
        for x in posts:
            b.set(x,70,z,'andesite')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            b.set(x,74,edge,'spruce_planks')
    for x in posts:
        b.fill(x,75,2204,x,75,2210,'stripped_spruce_log[axis=z]')
    for n,(a,c) in enumerate(zip(posts,posts[1:])):
        u,v = a+1,c-1
        b.fill(u,70,2211,v,74,2211,'stone_bricks')
        if n%2:
            b.fill(u,73,2211,v,73,2211,'spruce_fence')
            b.fill(u,74,2211,v,74,2211,'stripped_spruce_log[axis=x]')
        b.fill(u,74,2203,v,74,2203,'dark_oak_log[axis=x]')
        if n in (0,4,8):
            b.fill(u,69,2202,v-1,69,2202,'stone_brick_stairs[facing=south]')
            b.fill(v,70,2203,v,73,2203,'spruce_planks')
            b.fill(v,70,2204,v,73,2204,'stripped_spruce_log')
            b.fill(u,75,2205,v,75,2205,'dark_oak_log[axis=x]')
            b.set(u+1,74,2205,'lantern[hanging=true]')
        else:
            b.fill(u,70,2203,v,70,2203,'spruce_planks')
            b.fill(u,71,2203,v,71,2203,'stripped_spruce_log[axis=x]')
            b.fill(u,72,2203,v,73,2203,'spruce_fence')
            for x in (u,v):
                b.fill(x,72,2203,x,73,2203,'white_stained_glass_pane')
            b.fill(u,71,2210,v,71,2210,'spruce_slab')
            for x in (u,v):
                b.set(x,70,2210,'stripped_spruce_log')
    for x in (1887,1909):
        for z in (2205,2209):
            b.fill(x,70,z,x,74,z,'dark_oak_log')
            c = z+(-1 if z<2207 else 1)
            b.fill(x,70,c,x,71,c,'spruce_planks')
            b.fill(x,72,c,x,73,c,'oak_fence')
        b.fill(x,74,2204,x,74,2210,'stripped_spruce_log[axis=z]')
    _roof(_Frame(b,1898,2207,'s'),76,53,9,1,'gable','gray','service',
          [x-1898 for x in posts])


def _lotus_garden(b):
    _south_boathouse(b)
    _land(b, 523, 651, 571, 663)
    _land(b, 540, 663, 571, 677)
    # 殿前石路止于北桥台，勿把缘石及路心续到桥肚。
    _path(b, (547, 650), (547, 669), (552, 677), (552, 682))
    _path(b, (526, 657), (566, 657))
    _path(b, (547, 636), (547, 641))
    _water(b, 532, 643, 554, 646)
    _bridge(b, 547, 641, 547, 648)
    _path(b, (547, 648), (547, 651))
    _hall(b, 529, 649, 27, 13, 5, 'garden', roof='juan')
    _hall(b, 540, 649, 39, 15, 5, 'garden', levels=2, interior=False)
    _hall(b, 552, 649, 25, 11, 5, 'service', roof='gable')
    _hall(b, 524, 658, 33, 11, 5, 'service', 'e', roof='gable')
    _hall(b, 550, 664, 33, 13, 5, 'garden', roof='juan')
    _hall(b, 543, 672, 21, 13, 3, 'garden', levels=2, interior=False)
    x, z = P(550, 664)
    _tablet(b, x, 75, z + 6, '曲院風荷')
    x, z = P(543, 672)
    _tablet(b, x, 82, z + 6, '洛伽勝境')
    _altar(b, x, z - 2, 70, 1)
    _lotus_west_turn(b)
    _lotus_wings129(b)
    _lotus_west_inner164(b)
    _gate(b, 552, 680, w=17)
    _bridge(b, 552, 682, 552, 696, 7, 1)
    _piles(b, 550.5, 689.5, 553.5, 692.5)


    # 贴西岸曲线接九孔桥。西端略伸出堤岸处设石台，东头接小路。
    _path(
        b,
        (552, 696),
        (545, 696),
        (537, 701),
        (532.5, 709),
        (530, 718),
        (527.5, 729),
        (527.5, 747),
        (528.5, 755),
        (528.5, 757),
        width=5,
    )
    _lotus_north(b)
    _lotus_dock_spur(b)
    _lotus_dock(b)
    _lotus_dock_rooms162(b)
    _land(b, 526, 754, 529.75, 759)
    _land(b, 569, 755, 572, 759)
    _nine_arch(b)
    _lotus_jinao_bank(b)
    # 东岸土地标记与原堤肩不变。亭向西迎桥，南通高板桥方向。
    _land(b, 568, 759.25, 572.25, 764)
    _path(b, (571.25, 757), (571.25, 759.25), (570, 759.25))
    _path(b, (570.75, 759), (570.75, 762), (570, 763.5))
    _lotus_rainbow(b)


    for i, rect in enumerate(
        (
            (538, 713, 561, 724),
            (534, 733, 545, 744),
            (554, 731, 566, 746),
            (534, 769, 543, 790),
            (551, 774, 560, 805),
            (537, 799, 551, 813),
        )
    ):
        _lotus(b, *rect, 1800 + i)
    # 西堤沿岸斜望桥孔，往南沿原路到金鳌坊。
    _point(b, '曲院风荷', 527.5, 744)


def _terrace_bronzes(b, x, z):
    """阁前月台所记铜鹿、铜鼎各一对。具体左右、朝向及器形为估配。"""
    for s in (-1, 1):
        a = x + s * 8
        # 鼎上双耳，器腹、三足与方座分层。
        c = z + 18
        b.fill(a - 1, 71, c - 1, a + 1, 71, c + 1, 'smooth_stone')
        for i, j in ((-1, -1), (1, -1), (0, 1)):
            b.set(a + i, 72, c + j, 'warped_fence')
        b.fill(a - 1, 73, c - 1, a + 1, 73, c + 1, 'waxed_oxidized_cut_copper')
        b.set(a, 73, c, 'cauldron')
        for i in (-1, 1):
            b.set(a + i, 74, c, 'warped_fence')
        # 鹿身顺进深，昂首向前，两角用铜杆略示。
        c = z + 24
        b.fill(a - 1, 71, c - 2, a + 1, 71, c + 2, 'smooth_stone')
        for j in (-1, 1):
            b.set(a, 72, c + j, 'warped_fence')
        b.fill(a, 73, c - 1, a, 73, c + 1, 'waxed_weathered_cut_copper')
        b.set(a, 74, c + 1, 'waxed_weathered_copper')
        b.set(a, 74, c + 2, 'waxed_weathered_cut_copper_slab')
        b.set(a, 75, c + 1, 'warped_fence')
        for i in (-1, 1):
            b.set(a + i, 75, c + 1, 'warped_fence')
            b.set(a + i, 76, c + 1, 'lightning_rod[facing=up]')


def _bookcases(b, x, y, z):
    # 《文源阁〈四库全书〉残本》（571页129）。一架取宽两格、进深一格，
    # 背靠背分列。图书编目有各部总数，未见在阁内的逐间分贮位置。
    level = (71, 79, 86).index(y)
    first, last = (-5, 3) if level == 0 else (-10, 6)
    for j, color, allocation in (
        (-16, 'cyan', (4, 8, 8)),
        (-8, 'red', (5, 14, 14)),
        (10, 'white', (4, 9, 9)),
        (18, 'gray', (4, 12, 12)),
    ):
        n = allocation[level]
        pairs = (n + 1) // 2
        # 史部架多，三组并列。其余各部在架间留出可横穿的空隙。
        split = 3 if pairs > 5 else 2
        length = pairs * 2 + (pairs - 1) // split
        start = first + (last - first + 1 - length) // 2
        for k in range(n):
            a = x + j + k % 2
            c = z + start + 2 * (k // 2) + k // (2 * split)
            # 卷571页129。下层横匣临走道，上层书衣依四部取色。
            # 一个开格只示一函，未按总册数放大书体。木匣的提手位置为推定。
            out = -1 if k % 2 == 0 else 1
            face = 'west' if out < 0 else 'east'
            b.fill(a, y, c, a, y, c + 1, 'dark_oak_planks')
            b.fill(a, y + 1, c, a, y + 1, c + 1, 'stripped_spruce_log[axis=z]')
            b.set(a + out, y + 1, c + 1, 'dark_oak_button[face=wall,facing=' + face + ']')
            # 资料6页27引《养吉斋丛录》上下夹楠木片，束带后入匣。
            # 半开的一侧示两片夹书，邻格示匣中摊出的册帙。每架不代表册数。
            b.set(a, y + 2, c, 'spruce_slab[type=top]')
            b.set(a, y + 3, c, color + '_wool')
            b.set(a, y + 4, c, 'spruce_slab')
            b.set(a, y + 2, c + 1, 'bookshelf')
            b.set(a, y + 3, c + 1, 'smooth_sandstone')
            b.set(a, y + 4, c + 1, 'spruce_slab')
        # 端部取书、校书处。书衣平置案头。
        b.set(x + j, y, z + last + 2, 'lectern[facing=south]')
        b.set(x + j + 1, y, z + last + 2, 'dark_oak_planks')
        b.set(x + j + 1, y + 1, z + last + 2, color + '_carpet')


def _library_hill(b):
    """南山障景，西趣亭、东月台。清华 T0049 只用来与旧样底及文字互校。"""
    x, z = P(433, 496)
    # 以连续岩体覆在折进的石径上。洞口北出即见水，转向东西方能至阁。
    rng = Random(3006)
    for i in range(-25, 26):
        for k in range(-7, 9):
            off = abs(k + (abs(i) // 5 % 3) - 1)
            shoulder = min(abs(i + 15), abs(i - 14))
            h = max(14 - abs(i) // 2, 9 - shoulder // 2) - off + rng.randrange(-1, 2)
            if h < 1 or (abs(i) > 19 and off > 4):
                continue
            a, c = x + i, z + k
            b.fill(a, 68, c, a, 68 + h, c, rng.choice(('tuff', 'stone', 'andesite', 'mossy_cobblestone')))
            if rng.randrange(3) == 0:
                b.set(a, 68 + h, c, 'moss_block')
    for j in range(-9, 10):
        center = x + (2 if -3 <= j <= 2 else 1 if -6 <= j <= 5 else 0)
        for i in range(-2, 3):
            a, c = center + i, z + j
            b.set(a, 68, c, 'stone_bricks' if abs(i) == 2 else 'andesite')
            b.fill(a, 69, c, a, 73 - abs(i), c, 'air')
    for side in (-1, 1):
        # 洞北沿南岸的窄道须在水线外，向两翼分别绕行。
        _path(b, (433, 493.75), (433 + 4.5 * side, 493.75), (433 + 7 * side, 493),
              (433 + 8.25 * side, 491), width=3)
        _path(b, (433, 499), (433 + 8 * side, 499), (433 + 8 * side, 493),
              (433 + 9 * side, 490), (433 + 9 * side, 485), width=3)
    # 样1081池南山脚。按试装实测的旧路底和山下空段落石至池床，止于路北缘。
    # 两侧贴水，正对洞口略凹。此为承托和收口，图中无驳石砌法及水深。
    shelf = ((1457,1487), (1457,1486), (1457,1484), (1457,1483), (1457,1481),
             (1459,1480), (1459,1478), (1460,1476), (1460,1474), (1461,1471), (1466,1469))
    for row, (left, right) in enumerate(shelf):
        w = 822+row
        for u in range(left, right+1):
            stone = ('tuff', 'stone', 'andesite', 'mossy_cobblestone')[(u//2+row) % 4]
            b.fill(u, 64, w, u, 67, w, stone)
        if row < 3:
            lo, hi = ((1465,1475), (1465,1473), (1466,1471))[row]
            b.fill(lo, 63, w, hi, 63, w, 'andesite')
    for u in (1458,1462,1463,1482,1485):
        b.set(u, 67, 822, 'andesite_stairs[facing=south]')
    for u in (1472,1473,1475,1476,1477,1480):
        b.set(u, 66, 822, 'stone_stairs[half=top,facing=south]')
    b.set(1461, 68, 825, 'tuff')
    # 月洞门外地坪在 Z694 已升高，半级对齐坎沿。门径见图，踏面属游览处理。
    b.fill(1475, 68, 694, 1477, 68, 694, 'andesite_slab')
    b.fill(1475, 68, 695, 1477, 68, 696, 'andesite')
    # 西亭置于石矶，东小台与阁前陈铜鹿的台明分开。
    for side in (-1, 1):
        a, c = x + side * 32, z + 2
        if side == -1:
            b.fill(a - 5, 67, c - 5, a + 5, 70, c + 5, 'stone_bricks')
            b.fill(a - 5, 71, c - 5, a + 5, 71, c + 5, 'smooth_stone')
        else:
            # 东台西南原有望台脚位。以山石半级顺坡接入，不动机位脚下。
            for j, k, h in ((-14, 7, 69), (-14, 5, 70), (-15, 4, 71)):
                b.set(a+j, h, c+k, 'andesite_slab')
            # 样1081小方框与T0049内外线合看。东台收为七格见方，内五格，肩石接原磴。
            b.fill(a-3, 67, c-3, a+3, 70, c+3, 'stone_bricks')
            b.fill(a-3, 71, c-3, a+3, 71, c+3, 'polished_andesite')
            b.fill(a-2, 71, c-2, a+2, 71, c+2, 'smooth_stone')
            for d in (-1, 1):
                for k in (4, 5):
                    b.fill(a-1, 67, c+k*d, a+1, 70, c+k*d, 'stone_bricks')
                    b.fill(a-1, 71, c+k*d, a+1, 71, c+k*d, 'andesite')
            # 由方台向南北收分。山面参图上石纹，凸凹与高低推配。
            rock = ('andesite', 'tuff', 'mossy_cobblestone', 'stone')
            edges = ('0122---2110', '1233---3221', '12-------31', '23-------22',
                     '23-------23', '12-------32', '12-------22', '22-------21',
                     '23-------21', '2232---3221', '1221---2110')
            for k, row in enumerate(edges, -5):
                for j, level in enumerate(row, -5):
                    if level == '-':
                        continue
                    h = 68 + int(level)
                    b.fill(a+j, 67, c+k, a+j, h, c+k, rock[(j//2-k//2) % 4])
                    if (2*j+k) % 3 == 1:
                        b.set(a+j, h+1, c+k, 'andesite_slab')
            # 资料570第74页只记御书，题面留素，沿用旧立石位置。东西山侧以矮石收边。
            for d in (-1, 1):
                b.fill(a+3*d, 72, c-2, a+3*d, 72, c+2, 'polished_andesite_slab')
                for k in (-3, 3):
                    b.set(a+3*d, 72, c+k, 'andesite')
            b.fill(a-3, 72, c+2, a-2, 72, c+2, 'andesite')
            b.fill(a-3, 73, c+2, a-3, 75, c+2, 'polished_andesite')
            b.set(a-2, 73, c+2, 'tuff')
            b.set(a-2, 74, c+2, 'stone_slab')
        for d in (-1, 1):
            for j in range(3):
                Z = c + (6 + j) * d
                b.fill(a - 1, 68, Z, a + 1, 70 - j, Z, 'stone_bricks')
                b.fill(a - 1, 71 - j, Z, a + 1, 71 - j, Z,
                       'stone_brick_stairs[facing=' + ('north' if d == 1 else 'south') + ']')
        if side == -1:
            pavilion(b, a, 71, c, size=7, sides=4, tile='gray', h=6)
    # 书楼北部有小山挡住月洞门，现岸与河道之间不另加桥。
    _land(b, 428, 462, 438, 463)
    _path(b, (433, 462.5), (433, 464.25), (430, 465.5), (430, 468), width=3)
    for i in (-2, -1, 0, 1, 2):
        b.fill(x + i, 69 + int(abs(i) == 2), 700, x + i, 73 - int(abs(i) == 2), 700, 'air')
    _rock(b, 433, 466.5, 5, 3061)
    _rock(b, 435, 466, 3, 3062)


def _wenyuan_frame(b):
    """据旧样底分面阔，纵深取图176文字及样1203、样1081测比。"""
    from timber import _Frame, _roof
    xs = (1454,1457,1465,1473,1483,1491,1499)
    # 明间中线 X1478，底层两檐留廊。通宽 45 柱距格，四次间各八格。
    b.fill(1453,69,732,1500,69,759,'stone_bricks')
    b.fill(1453,70,732,1500,70,759,'polished_andesite')
    for h in (70,78,85):
        b.fill(1455,h,734,1498,h,757,'dark_oak_planks')
    for u in (1454,1499):
        b.fill(u,71,733,u,94,758,'white_terracotta')
        b.fill(u,71,733,u,72,758,'stone_bricks')
        b.fill(u,93,733,u,94,758,'dark_oak_log[axis=z]')
    # 进深 25 柱距格分作 4、4、9、4、4。中间两线留梁位，内柱在 _wenyuan_bents172 中落脚。
    for z,side in ((733,-1),(758,1)):
        inner = z-4*side
        beam = z-8*side
        for u in xs[1:-1]:
            b.fill(u,71,inner,u,94,inner,'stripped_dark_oak_log')
            b.set(u,71,inner,'polished_andesite')
        for h in (77,84,94):
            b.fill(1457,h,inner,1498,h,inner,'spruce_log[axis=x]')
            b.fill(1457,h,beam,1498,h,beam,'dark_oak_log[axis=x]')
        # 底层扇面退到内柱，西梢封在梯间外。明间开向前廊。
        for a,d in zip(xs,xs[1:]):
            c=(a+d)//2
            if a==1454:
                b.fill(a+1,71,z,d-1,77,z,'dark_oak_planks')
                continue
            b.fill(a+1,71,inner,d-1,72,inner,'dark_oak_planks')
            b.fill(a+1,73,inner,d-1,76,inner,'gray_stained_glass_pane')
            for j in (a+2,c,d-2):
                b.fill(j,73,inner,j,76,inner,'spruce_fence')
            b.fill(a+1,76,inner,d-1,76,inner,'spruce_trapdoor[half=top]')
        b.fill(1454,77,z,1499,77,z,'dark_oak_log[axis=x]')
        b.fill(1454,78,z,1499,78,z,'dark_prismarine')
        # 暗层不推整排见光扇窗。深色板壁上压腰枋，腰瓦出挑。
        b.fill(1454,79,z,1499,84,z,'dark_oak_planks')
        for u in xs:
            b.fill(u,71,z,u,94,z,'stripped_mangrove_log')
            b.set(u,71,z,'polished_andesite')
            b.set(u,77,z,'stripped_warped_stem')
            b.fill(u,78,z+side,u,78,z+3*side,'spruce_log[axis=z]')
            b.set(u,77,z+side,'dark_oak_stairs[half=top,facing='+('north' if side==1 else 'south')+']')
        # 腰檐遮夹层，靠墙抬起，檐口露绿剪边。挑檩下有明层前后廊。
        for n in range(1,6):
            v=z+n*side
            low=83-n
            b.fill(1454,low,v,1499,low,v,'dark_oak_log[axis=x]')
            b.fill(1454,low+1,v,1499,low+1,v,
                   'dark_prismarine' if n in (1,5) else 'polished_blackstone_bricks')
            b.fill(1454,low+2,v,1499,low+2,v,
                   'dark_prismarine_slab' if n in (1,5) else 'polished_blackstone_brick_slab')
            if n in (2,3,4):
                for u in (1454,1499):
                    b.set(u,low+1,v,'dark_prismarine')
                    b.set(u,low+2,v,'dark_prismarine_slab')
        for u in xs:
            b.fill(u,78,z+side,u,78,z+4*side,'spruce_log[axis=z]')
            for n in (1,2,3):
                b.fill(u,79,z+n*side,u,82-n,z+n*side,'dark_oak_planks')
        b.fill(1454,85,z,1499,85,z,'dark_prismarine')
        # 明层五宽格加一窄格。按各间之中排槛窗，两梢山墙不开圆门。
        for a,d in zip(xs,xs[1:]):
            b.fill(a+1,86,z,d-1,87,z,'dark_oak_planks')
            b.fill(a+1,88,z,d-1,92,z,'gray_stained_glass_pane')
            b.fill(a+1,93,z,d-1,93,z,'dark_prismarine')
            b.fill(a+1,94,z,d-1,94,z,'dark_oak_log[axis=x]')
            if d-a>4:
                for j in range(a+2,d,2):
                    b.fill(j,88,z,j,92,z,'spruce_fence')
                b.fill(a+1,92,z,d-1,92,z,'spruce_trapdoor[half=top]')
            else:
                b.fill(a+1,88,z,a+1,92,z,'spruce_fence')
        for u in xs:
            b.fill(u,94,z+side,u,94,z+2*side,'spruce_log[axis=z]')
            b.set(u,93,z+side,'dark_oak_planks')
        b.fill(1454,94,z+2*side,1499,94,z+2*side,'dark_oak_log[axis=x]')
    for h in (77,84,94):
        for u in xs[1:-1]:
            b.fill(u,h,733,u,h,758,'dark_oak_log[axis=z]')
    for x in (1455,1456):
        b.fill(x,70,733,x,70,758,'spruce_planks')
    for u in (1475,1481):
        b.fill(u,71,754,u,76,754,'stripped_spruce_log')
        for z in (753,755):
            b.fill(u,71,z,u,75,z,'dark_oak_trapdoor[open=true,facing='+('east' if u<1478 else 'west')+']')
    b.fill(1476,71,754,1480,76,754,'air')
    # 资料152页101立面参照。东山墙前端留拱口，净三格，入口与侧阶同轴。
    # 北侧券脚与隔扇齐，南侧靠前檐通柱，柱身不截断。
    b.fill(1499,71,754,1499,75,754,'polished_andesite')
    b.set(1499,76,754,'stone_brick_slab')
    b.fill(1499,71,755,1499,74,757,'air')
    b.set(1499,75,756,'air')
    b.fill(1500,76,754,1500,76,758,'dark_oak_log[axis=z]')
    b.fill(1500,77,753,1500,77,759,'dark_prismarine_slab')
    for v in (755,757):
        b.set(1499,75,v,'polished_andesite_stairs[half=top,facing='+('north' if v==755 else 'south')+']')
    # 北檐廊经东端回入阁，不冲案屏。
    b.fill(1493,71,737,1496,76,737,'air')
    for u in (1492,1497):
        b.fill(u,71,737,u,76,737,'stripped_spruce_log')
    for u in (1461,1495):
        for v in (735,756):
            b.set(u,77,v,'dark_oak_planks')
            b.set(u,76,v,'lantern[hanging=true]')
    _roof(_Frame(b,1476,745,'s'),95,46,26,3,'gable','black','study',tuple(u-1476 for u in xs))
    for z in (730,761):
        b.fill(1454,95,z,1499,95,z,'dark_prismarine_slab')
    # 山带和正脊剪边参图45，颜色由同制阁楼及资料152页101复原图推拟。
    for u in (1454,1499):
        for v in range(730,762):
            for h in range(95,108):
                tile=b.get(u,h,v) or ''
                if tile.startswith('polished_blackstone'):
                    b.set(u,h,v,tile.replace('polished_blackstone_bricks','dark_prismarine')
                          .replace('polished_blackstone_brick_slab','dark_prismarine_slab')
                          .replace('polished_blackstone','dark_prismarine'))
    for v in (745,746):
        for u in range(1455,1499):
            for h in range(102,108):
                if b.get(u,h,v)=='polished_blackstone':
                    b.set(u,h,v,'dark_prismarine')
    _tablet(b,1478,93,758,'文源閣')


def _wenyuan_loft(b):
    # 架数、书衣依资料571页129。三层架位及灯位为推配。
    for y,h in ((71,8),(79,7),(86,9)):
        _bookcases(b,1476,y,745)
        for u in (1463,1471,1484,1492):
            # 游览照明在架外取用现成枋位，各层只落四盏，不按火具原状处理。
            z=741 if u in (1463,1484) else 750
            b.set(u,y+h-2,z,'dark_oak_planks')
            b.set(u,y+h-3,z,'lantern[hanging=true]')
    # 案后素屏与内挑栏参资料5图178。资料2图42同图异题，只取类比。
    # 内柱之间切小一圈，梁端挑出一格承坐槛，楼板四边仍通行。
    b.fill(1475,77,741,1481,78,749,'air')
    for s in (-1,1):
        u=1478+4*s
        b.fill(u,77,740,u,77,750,'spruce_log[axis=z]')
        b.fill(u,78,740,u,78,750,'dark_oak_log[axis=z]')
        b.fill(u,79,740,u,79,750,'dark_oak_fence')
        for v in (741,745,749):
            b.set(u+s,76,v,'dark_oak_planks')
            b.set(u,76,v,'dark_oak_stairs[half=top,facing='+('west' if s<0 else 'east')+']')
        z=745+5*s
        b.fill(1474,78,z,1482,78,z,'dark_oak_log[axis=x]')
        b.fill(1474,79,z,1482,79,z,'dark_oak_fence')
        for u in (1474,1482):
            b.set(u,79,z,'stripped_spruce_log')
            b.set(u,80,z,'dark_oak_slab')
        # 夹层借光小窗只向阁内，朝廊的窗后仍有木壁。
        z=737 if s<0 else 754
        for u in range(1475,1482):
            b.set(u,79,z,'dark_oak_planks')
            b.fill(u,80,z,u,82,z,'gray_stained_glass_pane' if u%2==0 else 'spruce_fence')
            b.set(u,83,z,'dark_oak_log[axis=x]')
        for u in (1474,1482):
            b.fill(u,79,z,u,83,z,'stripped_spruce_log')
    for h in (84,94):
        b.fill(1478,h,734,1478,h,757,'dark_oak_log[axis=z]')
        for v in (735,745,756):
            b.set(1478,h-1,v,'lantern[hanging=true]')
    # 保留书案和屏，移回北内柱线。案头摊卷根据残本作示意。
    b.fill(1476,71,740,1480,71,741,'dark_oak_planks')
    b.set(1478,72,740,'white_carpet')
    b.set(1479,72,740,'red_carpet')
    b.set(1480,72,741,'flower_pot')
    b.set(1476,72,741,'lantern')
    b.set(1478,71,738,'spruce_stairs[facing=north]')
    for u in range(1475,1482):
        h=75 if abs(u-1478)<=1 else 74
        b.fill(u,71,737,u,h,737,'dark_oak_planks')
        if 1475<u<1481:
            b.fill(u,72,737,u,h-1,737,'smooth_sandstone')
    for u in (1473,1483):
        b.fill(u,76,742,u,76,748,'dark_prismarine')
        b.set(u,75,745,'lantern[hanging=true]')
    # 五尺梢间内留双格暗梯。与书间隔板相接，三处梯口不穿经部架位。
    for u in (1455,1456):
        for y,h in ((71,8),(79,7)):
            for j in range(h):
                v=752-j
                b.fill(u,y+j,v,u,y+j+3,v,'air')
                b.set(u,y+j,v,'spruce_stairs[facing=north]')
                if j:
                    b.set(u,y+j-1,v,'dark_oak_planks')
        for v in (734,757):
            b.fill(u,71,v,u,94,v,'spruce_planks')
    for y,h in ((71,8),(79,7),(86,9)):
        b.fill(1457,y,734,1457,y+h-2,757,'spruce_planks')
        for v in (737,745,752,756):
            b.fill(1457,y,v,1457,y+h-2,v,'stripped_dark_oak_log')
        if y!=86:
            b.fill(1457,y,753,1457,y+4,755,'air')
        if y!=71:
            b.fill(1457,y,741,1457,y+4,743,'air')
        for v in (738,746,747,749,750):
            b.fill(1457,y+2,v,1457,y+4,v,'spruce_fence')
        for v in (742,755):
            b.set(1456,y+h-2,v,'dark_oak_planks')
            b.set(1456,y+h-3,v,'lantern[hanging=true]')


def _wenyuan_terrace(b):
    # 样1081与样1203的月台两侧近与阁齐宽，达池岸。台不向池中下正阶。
    # 承接双侧来路。资料152页101能辨东面两段，西面对置及级数为推测。
    # 收去原西侧紧贴甬路的几股峰头，连续留出靠岸步道。
    b.fill(1449,69,766,1459,83,775,'air')
    b.fill(1449,68,768,1452,68,775,'polished_andesite')
    b.fill(1453,69,760,1500,69,776,'stone_bricks')
    b.fill(1453,70,760,1500,70,776,'smooth_stone')
    b.fill(1453,68,776,1500,68,776,'stone_bricks')
    for u in (1454,1457,1465,1473,1483,1491,1499):
        b.fill(u,70,760,u,70,775,'polished_andesite')
    for v in (761,768,775):
        b.fill(1454,70,v,1499,70,v,'polished_andesite')
    b.fill(1453,69,776,1500,69,776,'polished_andesite')
    for u,s in ((1453,-1),(1500,1)):
        for v in (756 if s>0 else 761,771):
            face = 'east' if s<0 else 'west'
            b.fill(u+s,69,v-2,u+s,69,v+2,'stone_bricks')
            for n in (1,2):
                b.fill(u+n*s,71-n,v-2,u+n*s,71-n,v+2,'stone_brick_stairs[facing='+face+']')
                for j in (-3,3):
                    b.fill(u+n*s,69,v+j,u+n*s,71-n,v+j,'polished_andesite')
                    b.set(u+n*s,72-n,v+j,'stone_brick_slab')
    # 阁前低槛和边柱按复原图的分段做，前沿不留与池心直通的开口。
    for u in range(1453,1501):
        if u in (1453,1458,1464,1470,1476,1482,1488,1494,1500):
            b.set(u,71,776,'polished_diorite')
            b.set(u,72,776,'polished_diorite_slab')
        else:
            b.set(u,71,776,'polished_diorite_slab')
    for u,n in ((1453,761),(1500,756)):
        for v in range(n+3,776):
            if abs(v-771)<3:
                continue
            if v in (n+3,768,774):
                b.set(u,71,v,'polished_diorite')
                b.set(u,72,v,'polished_diorite_slab')
            else:
                b.set(u,71,v,'polished_diorite_slab')
    _terrace_bronzes(b,1476,747)


def _wenyuan_inscription(b):
    # 东亭座 14 尺，碑实测通高约 550 厘米。图44及资料571页50。
    x,z=1510,746
    pavilion(b,x,69,z,size=9,sides=4,tile='black',h=14)
    # 亭式自带的中灯紧贴碑首。保留碑高及两侧悬灯，留出碑顶与梁底间的空隙。
    if b.get(x,81,z)=='lantern[hanging=true]':
        b.set(x,81,z,'air')
    b.fill(x-2,70,z-1,x+2,70,z+1,'polished_andesite')
    b.fill(x-2,71,z-1,x+2,71,z+1,'chiseled_stone_bricks')
    b.fill(x-1,72,z,x+1,78,z,'smooth_stone')
    b.fill(x-2,79,z-1,x+2,79,z+1,'polished_andesite')
    b.fill(x-1,80,z,x+1,80,z,'chiseled_stone_bricks')
    # 收角与滴边按残碑肩部轮廓，留素面，不臆刻碑文、补块或铁锔。
    for s in (-1,1):
        b.fill(x+2*s,79,z-1,x+2*s,79,z+1,'polished_andesite_slab')
        b.fill(x+s,80,z,x+s,80,z,'polished_andesite_stairs[facing='+('east' if s<0 else 'west')+']')
        b.set(x+3*s,81,z,'dark_oak_log[axis=x]')
        b.set(x+4*s,81,z,'dark_oak_log[axis=x]')
        b.set(x+3*s,80,z,'lantern[hanging=true]')
        b.fill(x+4*s,81,z-4,x+4*s,81,z+4,'dark_oak_log[axis=z]')


def _wenyuan_peak(b):
    # 样1081、样1203池中另有台脚。保持旧水线和基础，水上一层削去四角。
    # 资料570页74及152页102的正面有凿平的数处框面，凹处和通孔分开做。
    a,c=1476,800
    b.fill(a-3,61,c-2,a+2,66,c+2,'mossy_cobblestone')
    for v,span in ((0,5),(1,5),(2,4),(3,3)):
        for s in (-1,1):
            b.fill(a-span,66,c+s*v,a+span,66,c+s*v,'andesite')
    b.fill(a-3,67,c-2,a+3,68,c+2,'air')
    # 资料152第102页，近石右后见东碑。按由南向北读，照片左为西。
    # 上东、下西为成组平面，腰间暗隙斜走。p 显平面，r 留窝，点为少数穿眼。
    # 台脚与水线不变。背面进退、孔深和挑沿厚度推配，不照深影逐处打洞。
    rows = ('  r##  ', ' r#r#r ', ' r#ppr#', '#r.rppr', 'rr#ppp#',
            'r.rpppp', '##.rrpr', 'rppr.p#', '#pprrp#', 'rp.rpp#', '#r.rr.r')
    for h, row in enumerate(rows):
        y = 77-h
        for j, g in enumerate(row, -3):
            if g in ' .':
                continue
            front = c if g == 'r' else c+1
            back = c-2 if -1 <= j <= 1 and h in (2, 3, 5, 6, 7, 9, 10) else c-1
            b.fill(a+j, y, back, a+j, y, front, 'tuff' if (j+2*h)%4 else 'stone')
            if g == 'p':
                b.set(a+j, y, front, 'polished_andesite')
    # 峰顶东高西低。右上三段分坎，左下两面收窄；沿口落在贴面的半级石背。
    b.set(a+1, 78, c, 'stone_slab')
    for j, y in ((-2, 75), (0, 74), (-2, 73), (0, 68), (-2, 67)):
        b.set(a+j, y, c+1, 'andesite_slab')
    for y, j in ((75, 0), (75, 1), (73, 2), (72, 1), (72, 2), (70, -2), (70, -1), (69, 2)):
        b.set(a+j, y, c+1, 'polished_andesite_stairs[facing=north]')
    for j, y in ((-2, 77), (2, 77), (-3, 75)):
        b.set(a+j, y, c, 'stone_slab')
    for j, y in ((-3, 71), (-2, 71), (2, 72), (1, 68)):
        b.set(a+j, y, c+2, 'andesite_slab')


def _wenyuan_north165(b):
    """样1081、1704北门内西半山及西墙石脚。按图留凹口，层理和地面作法推拟。"""
    # 西脊北凹南合，门西另收一肩。行列北起，数字是院地以上的整格数。
    # 压在墙檐下的西侧小石单列，和北山留出原图空地。
    beds = (
        (1432, 706, (
            '  12',
            ' 12321      11221',
            ' 13442     1233432',
            '124542     34556431',
            '234532    12456532',
            '234442    2344321',
            ' 223432  245543',
            '   24432234542',
            '  12334455431',
            '    23466532',
            '    3455441',
            '   123432',
            '     122')),
        (1452, 706, (
            '    11',
            '   2332',
            '   24532',
            '    34421',
            '    235431',
            '   1235542',
            '  22345431',
            ' 13455432',
            '123453211',
            ' 234421',
            ' 12232',
            '  121')),
        (1467, 711, (
            '    12',
            '   23',
            '  12432',
            '   2343',
            '   1354',
            '  23',
            '134443',
            ' 2344',
            '  12331',
            '    12')),
        (1429, 725, (
            ' 11',
            ' 221',
            ' 2332',
            '1234321',
            '13445421',
            '2345321',
            '123432',
            ' 13431',
            ' 2331',
            ' 132',
            '  1')),
    )
    for left, north, rows in beds:
        for dz, row in enumerate(rows):
            for dx, cell in enumerate(row):
                if cell == ' ':
                    continue
                x, z, height = left+dx, north+dz, int(cell)
                if b.get(x, 69, z) is not None:
                    continue
                for y in range(69, 69+height):
                    band = (x//3 + (z+1)//3 + (y-69)//2) % 5
                    stone = ('tuff', 'stone', 'andesite', 'stone', 'tuff')[band]
                    if y == 69 and (x+z)//3 % 4 == 1:
                        stone = 'mossy_cobblestone'
                    b.set(x, y, z, stone)
                if (x*3+z) % 7 in (0, 1):
                    b.set(x, 69+height, z, 'stone_slab' if z % 3 else 'andesite_slab')
                elif height <= 2 and (x-z) % 5 == 0:
                    b.set(x, 68+height, z, 'moss_block')

    # 折线里原有一格草地夹在两道砖边之间。
    b.set(1470, 68, 707, 'andesite')
    # 样1081后檐外点线。接旧折径和池西土路，留在同一地坪，不作满铺石甬道。
    for z, a, c in ((721,1463,1465), (722,1463,1466), (723,1464,1469),
                    (724,1465,1475), (725,1469,1488), (726,1474,1484),
                    (724,1484,1496), (723,1490,1496)):
        for x in range(a, c+1):
            b.set(x, 68, z, ('coarse_dirt', 'gravel', 'packed_mud', 'coarse_dirt', 'packed_mud')[(x+z*2) % 5])


def _wenyuan_edges(b):
    """文源阁院内。样1081、1704与T0049交读，止于明水，查水图上沟线不取。"""
    # 碑亭北的小池，北阔而西端收尖，南侧只余东半。让开西边原有穿行带。
    spans = ((9, 12), (6, 13), (3, 14), (1, 14), (0, 15), (1, 15),
             (3, 15), (5, 15), (7, 14), (8, 14), (8, 14), (9, 14), (9, 13), (10, 12))
    pool = set()
    for z, (l, r) in enumerate(spans, 705):
        l, r = 1505 + l, 1505 + r
        b.water(l, z, r, z)
        b.fill(l, 63, z, r, 63, z, 'clay')
        b.fill(l, 64, z, r, 65, z, 'water')
        pool.update((x, z) for x in range(l, r+1))

    # 贴水石根，向南和西南压低，北岸随墙内小山。水深、石缝及出水高度推拟。
    rock = ('tuff', 'andesite', 'stone', 'mossy_cobblestone')
    def ridge(x, z, rise):
        if b.get(x, 68, z) or any(b.get(x, y, z) for y in range(69, 70+rise)):
            return
        k = (x//2 + z//3) % 4
        b.fill(x, 68, z, x, 68+rise, z, rock[k])
        if (x+z) % 7 == 0:
            b.set(x, 68+rise, z, 'moss_block')
        elif (x-z) % 3 == 0:
            b.set(x, 69+rise, z, 'andesite_slab' if k < 2 else 'stone_slab')

    bank = {(x+i, z+j) for x, z in pool for i in (-1, 0, 1) for j in (-1, 0, 1)} - pool
    # 西南凹岸留回身落脚的石面，供落水后回岸，阶差和走法为游览处理。
    ledges = ((1512, 715), (1512, 714), (1511, 714), (1510, 714), (1509, 714), (1509, 715))
    for n, (x, z) in enumerate(ledges):
        h = 65 + n//2
        b.land(x, z, x, z, h)
        b.fill(x, 63, z, x, h, z, rock[n%4])
        if n%2:
            b.set(x, h+1, z, 'stone_slab' if n == 3 else 'andesite_slab')
    b.fill(1510, 65, 715, 1511, 68, 715, 'tuff')
    b.fill(1508, 66, 714, 1508, 68, 714, 'stone')
    for x, z in sorted(bank.difference(ledges)):
        b.fill(x, 63, z, x, 65, z, 'mossy_cobblestone' if x%3 else 'tuff')
        b.fill(x, 66, z, x, 67, z, rock[(x//3 + z//2) % 3])
        ridge(x, z, int(z < 707 or x > 1520))
    # 北墙月洞内叠石分段，西接原障景的东端。中留旧径，东段贴池西北肩。
    for x, z, tiers in ((1489, 708, (1, 2, 3, 2, 2, 1)), (1487, 710, (2, 4, 4, 3, 1, 2, 1)),
                        (1489, 711, (2, 3, 2, 0, 1)), (1505, 706, (1, 2, 3, 2, 1, 1)),
                        (1507, 705, (2, 3, 1, 1, 0)), (1509, 704, (1, 1, 2, 2, 1)),
                        (1521, 709, (2, 1)), (1522, 710, (1,))):
        for i, rise in enumerate(tiers):
            if (x+i, z) not in pool and (x+i, z) not in bank:
                ridge(x+i, z, rise)

    # 样1081双线折角。原11×7内台及峰体全留，水上加半格高外沿，不占水层。
    for dz, half in enumerate((6, 6, 6, 5, 4)):
        for z in sorted({800-dz, 800+dz}):
            for x in range(1476-half, 1477+half):
                if b.get(x, 66, z) is None:
                    b.set(x, 66, z, 'polished_andesite_slab')

    # 样1081、1704台前临池一线平直。只贴原岸下两皮，不改台面、走道和水格。
    b.land(1454, 778, 1499, 778, 67)
    b.fill(1454, 66, 778, 1499, 66, 778, 'stone_bricks')
    b.fill(1454, 67, 778, 1499, 67, 778, 'polished_andesite')

    # 趣亭与东台脚下石磴外侧，夹石退向南山。不包台面，不动两道三格踏跺。
    for a, s in ((1444, -1), (1508, 1)):
        for dx, dz, tiers in ((-5, 6, (1, 2, 2, 1)), (2, 6, (1, 2, 2, 2, 1)),
                              (3, 7, (1, 1, 0)), (-5, 7, (0, 1)), (3, -6, (1, 2, 1))):
            for i, rise in enumerate(tiers):
                ridge(a+s*(dx+i), 834+dz, rise)
        for j, rise in enumerate((1, 2, 2, 1, 1, 2, 2, 1)):
            ridge(a+6*s, 832+j, rise)
        for j, rise in enumerate((1, 2, 3, 2, 1)):
            ridge(a-6*s, 835+j, rise)
        for j, rise in enumerate((1, 2, 1)):
            ridge(a-7*s, 836+j, rise)

    # 西趣亭东出的点线石径（样1081，T0049仅校走向）。顺原石肩折上，
    # 不动亭基、两道踏跺、山洞和望亭脚石。半级与外侧收脚按现有石缝推配。
    for x, y, z, rock in (
        (1451, 70, 838, 'andesite'),
        (1452, 70, 836, 'mossy_cobblestone_slab'),
        (1453, 70, 836, 'stone'),
        (1454, 71, 836, 'andesite_slab'),
        (1457, 71, 837, 'stone_slab'),
        (1459, 70, 839, 'tuff'),
        (1459, 71, 839, 'andesite_slab'),
    ):
        b.set(x, y, z, rock)


def _wenyuan_reading138(b):
    """西梢梯口与明间案屏。保留三层书架、抽函和案上陈设的全部换格。"""
    # 资料2页82–83，资料5页206。五尺梢间仍为双格梯。
    # 两跑同向，夹层绕出再入。四口加木楣、短托，梯下用半格斜托，
    # 上层南端只开内槛窗，隔着护栏可见梯井。落位与木作均推配。
    for y, center in ((71,754),(79,742),(79,754),(86,742)):
        b.fill(1457,y+5,center-1,1457,y+5,center+1,'dark_oak_log[axis=z]')
        for d, face in ((-1,'north'),(1,'south')):
            z = center + d
            b.fill(1457,y,z+d,1457,y+4,z+d,'stripped_dark_oak_log')
            b.set(1457,y+4,z,'spruce_stairs[half=top,facing='+face+']')
    for x in (1455,1456):
        for y, rise in ((71,8),(79,7)):
            for j in range(2,rise):
                b.set(x,y+j-2,752-j,'dark_oak_stairs[half=top,facing=south]')
        # 梯井南沿的楼板收薄半格，楼面不动，给通过的头顶多留半格。
        for y,z in ((78,749),(85,750)):
            b.set(x,y,z,'dark_oak_slab[type=top]')
        b.set(x,86,750,'dark_oak_fence')
    b.fill(1457,88,753,1457,90,755,'spruce_fence')
    b.fill(1457,91,753,1457,91,755,'dark_oak_log[axis=z]')

    # 资料152页100载书桌，资料5图178与资料2图42同照异题，仅参案屏关系。
    # 原屏嵌入后檐槛窗。按两旁旧扇续回，屏座独立在室内一格，案后横行不动。
    for x in range(1475,1482):
        b.fill(x,71,737,x,72,737,'dark_oak_planks')
        b.fill(x,73,737,x,75,737,
               'spruce_fence' if x in (1475,1478,1481) else 'gray_stained_glass_pane')
    for x in (1476,1480):
        b.fill(x,71,738,x,73,738,'stripped_dark_oak_log')
        b.set(x,74,738,'dark_oak_stairs[half=bottom,facing='+('east' if x<1478 else 'west')+']')
    for x in (1477,1479):
        b.set(x,71,738,'dark_oak_planks')
        b.fill(x,72,738,x,73,738,'smooth_sandstone')
    b.fill(1478,72,738,1478,73,738,'birch_trapdoor[open=true,facing=south]')
    b.fill(1477,74,738,1479,74,738,'dark_oak_log[axis=x]')
    b.set(1478,75,738,'dark_oak_slab')

    # 四部架尾承函小案只收案脚。保留原高整面承托、斜案与案上书衣。
    for y,z in ((71,750),(79,753),(86,753)):
        for x in (1461,1469,1487,1495):
            b.set(x,y,z,'dark_oak_stairs[half=top,facing=north]')


def _wenyuan_bents172(b):
    """阁底层前后内柱。资料2页83、85，收进原分间，不动三层抽函与梯口。"""
    # 前后廊内各一列，四根明柱。西端入梯壁，东端入山墙。
    # 上部承托只用短梁表现，不将底柱直插夹层取书路。
    for z, side in ((741,-1),(750,1)):
        for x in (1465,1473,1483,1491):
            b.set(x,71,z,'polished_andesite')
            b.fill(x,72,z,x,75,z,'stripped_dark_oak_log')
            b.set(x,76,z,'dark_oak_planks')
            for dx,face in ((-1,'east'),(1,'west')):
                # 明间挑空的梁头、案上旧托优先。
                if not b.get(x+dx,76,z):
                    b.set(x+dx,76,z,'dark_oak_stairs[half=top,facing='+face+']')
            for y in (76,83):
                for k in (1,2,3):
                    b.set(x,y,z+side*k,'spruce_log[axis=z]')

    # 梯间原开扇与四口不变。北柱藏板内，南柱在窗南端让格，收在窗框侧。
    b.set(1457,71,741,'polished_andesite')
    b.fill(1457,72,741,1457,76,741,'stripped_dark_oak_log')
    for foot in (71,79,86):
        for z in (748,751):
            b.fill(1457,foot,z,1457,foot+5,z,'stripped_dark_oak_log')
        for z in (746,749):
            for y in (foot+1,foot+5):
                b.fill(1457,y,z,1457,y,z+1,'dark_oak_log[axis=z]')
    # 南北门下随板齐平。将原楼面处悬在门中的竖材端面改作横木。
    for y in (78,85):
        for z in (742,754):
            b.fill(1457,y,z-2,1457,y,z+2,'dark_oak_log[axis=z]')
    b.fill(1457,87,753,1457,87,755,'dark_oak_log[axis=z]')


def _library(b):
    """文源阁，黑瓦绿剪边、六间两层夹暗层，南院石山障景。"""
    _land(b, 421, 463, 445, 481)
    _wall(b, (421, 500), (421, 463), (445, 463), (445, 485))
    _wall(b, (445, 489), (445, 501), (421, 501), (421, 500))
    _gate(b, 433, 501, w=21)
    _gate(b, 445, 487, 'e')
    _path(b, (433, 478), (433, 482))
    _path(b, (433, 500), (440, 495), (442, 487), (439, 481), (433, 481))
    _path(b, (433, 500), (425, 495), (424, 485), (428, 481), (433, 481))
    _water(b, 427, 483, 439, 492)
    _water(b, 429, 492, 437, 493)
    _water(b, 426, 485, 440, 490)
    for i, (u, v) in enumerate(
        (
            (422.5, 495),
            (426, 492),
            (439, 492),
            (443.5, 495),
            (425, 489),
            (426, 481),
            (442, 480),
        )
    ):
        _rock(b, u, v, 4 + i % 3, 440 + i, shore=True)
    _library_hill(b)
    _wenyuan_frame(b)
    _wenyuan_loft(b)
    _wenyuan_reading138(b)
    _wenyuan_bents172(b)
    _wenyuan_terrace(b)
    _wenyuan_peak(b)
    _wenyuan_inscription(b)
    _path(b, (441.5, 476), (441.5, 478), (440, 480))
    _point(b, '文源阁', 424.25, 487.25)
    _wenyuan_edges(b)
    _wenyuan_north165(b)


def _fields(b, u, v, U, V):
    """田埂、浅沟和作物。灌溉槽取含水台阶，四周都是田埂。"""
    x, z = P(u, v)
    X, Z = P(U, V)
    b.land(x, z, X, Z)
    b.fill(x, 68, z, X, 68, Z, 'coarse_dirt')
    for i in range(x + 1, X):
        if (i - x) % 9 == 0:
            b.fill(i, 68, z + 1, i, 68, Z - 1, 'smooth_stone_slab[waterlogged=true]')
        else:
            for k in range(z + 1, Z):
                if (k - z) % 21:
                    b.set(i, 68, k, 'farmland[moisture=7]')
                    b.set(i, 69, k, 'wheat[age=' + str(5 + ((i * 17 + k * 7) % 3)) + ']')


def _courts(b, x, z):
    # 天井内没有可考的花石清单。沿各扇踏步接短径，旧石隅、花木随敞口退让。
    for i,k in ((-1,-1),(1,-1),(-1,1),(1,1)):
        a,c = x+12*i,z+12*k
        for u in range(-5,6):
            for v in range(-5,6):
                # 图77柱距12格，套方约9格、7格。取散水、内沿及庭心地表分色，
                # 图上未注高差，不另加两道台阶。留原植穴与各门前的十字短径。
                radius = max(abs(u),abs(v))
                pavement = 'andesite' if radius == 5 else 'grass_block'
                if radius == 4 and not (i < 0 and (u,v) in ((-4,-2),(-4,3),(-3,4))):
                    pavement = 'polished_andesite'
                if min(abs(u+3*i),abs(v+3*k)) <= 1:
                    pavement = 'smooth_stone' if abs(u+3*i)+abs(v+3*k)<3 else 'stone_bricks'
                b.set(a+u,68,c+v,pavement)
        if k < 0 and i < 0:
            for p,q,h in ((-3,-3,2),(-2,-3,1),(-4,-3,1),(-3,-2,1),(-2,1,1)):
                b.fill(a+p,69,c+q,a+p,68+h,c+q,'tuff' if h==2 else 'andesite')
            for p,q in ((-4,-2),(-2,-2),(-3,1),(1,-1)):
                b.set(a+p,69,c+q,'fern')
        elif k < 0:
            for p,q in ((3,-3),(4,-2),(3,1)):
                b.set(a+p,69,c+q,'polished_andesite')
                b.set(a+p,70,c+q,'potted_bamboo')
            b.fill(a-1,69,c+1,a+1,69,c+1,'smooth_stone_slab')
        elif i < 0:
            for p,q in ((-4,3),(-3,3),(-2,3),(-3,4),(-3,-1),(-2,-1)):
                b.set(a+p,69,c+q,'flowering_azalea' if p%2 else 'azalea')
            for q in (2,4):
                b.fill(a-1,69,c+q,a+1,69,c+q,'stone_brick_slab')
            b.set(a,69,c+3,'allium')
            # 绢本二十花干出南脊之上，偏西侧，西南井为画意推定。
            # 与版画所见不同，树种及咸丰末年存否不详。分杈在瓦口内，不穿两坡。
            _bank_tree(b,a,68,c,[
                [(0,5,0),(-1,10,0),(-2,14,0),(-5,17,0),(2,2,2)],
                [(0,5,0),(-1,10,0),(-2,14,0),(-3,18,-1),(-2,21,-1),(2,2,2)],
                [(0,5,0),(-1,10,0),(-2,14,0),(-5,14,2),(2,1,2)],
                [(0,5,0),(-1,10,0),(1,13,0),(3,15,-1),(2,2,2)],
                [(0,5,0),(-1,10,0),(1,13,0),(2,16,2),(2,1,2)]],flower=True,trunk='oak_log')
        else:
            b.fill(a+2,68,c+2,a+4,68,c+4,'polished_andesite')
            b.fill(a+3,69,c+2,a+3,69,c+4,'smooth_stone_slab')
            b.set(a,69,c,'flowering_azalea')
        # 北侧望田，南侧凭窗。四隅留空，临窗短榻不挡通向别院的门。
        if k < 0:
            b.fill(a - 2, 70, z - 23, a + 2, 70, z - 23, 'spruce_slab')
            b.set(a, 70, z - 23, 'dark_oak_planks')
            b.set(a, 71, z - 23, 'white_carpet' if i < 0 else 'flower_pot')
        else:
            b.fill(a - 2, 70, z + 22, a + 2, 70, z + 22, 'dark_oak_slab')
            for p in (-3, 3):
                b.set(a + p, 70, z + 22, 'stripped_spruce_log')


def _paddy_water(b, field, trunks, branches, tracks, decks, seed):
    # 两景田内自成水网。含水上半砖作埂下过水处，明渠不接外湖。
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    rim = {p for p in field if any((p[0]+i, p[1]+j) not in field for i, j in dirs)}
    head = trunks & (field - rim)
    wet = (head | branches) & (field - rim)
    lip = {(x+i, z+j) for x, z in head for i, j in dirs} - wet
    for x, z in sorted(field):
        p = x, z
        soil = 'coarse_dirt'
        if p in wet:
            if p in decks:
                soil = 'spruce_slab[type=top,waterlogged=true]'
            elif p in tracks:
                soil = 'mud_brick_slab[type=top,waterlogged=true]'
            elif p in head:
                soil = 'water'
            else:
                soil = 'mud_brick_slab[waterlogged=true]'
        elif p in lip:
            soil = 'packed_mud'
        elif p not in rim and p not in tracks:
            if any((x+i, z+j) in wet for i in range(-4, 5) for j in range(-4, 5)):
                soil = 'farmland[moisture=7]'
                stage = (x//8 + z//14 + seed) % 5
                age = 7 if stage < 3 else 9 - stage
                b.set(x, 69, z, 'wheat[age=' + str(age) + ']')
            else:
                soil = 'packed_mud'
        b.set(x, 68, z, soil)


def _paddy_fold(b, u, v, U, V, *, across=False):
    # 多稼轩东沿狭长田的纵圳，田字房东从两小殿前横引。畦宽和材料均拟。
    x, z = P(u, v)
    X, Z = P(U, V)
    b.land(x, z, X, Z)
    b.fill(x, 67, z, X, 67, Z, 'dirt')
    b.fill(x, 69, z, X, 69, Z, 'air')
    grid = {(i, k) for i in range(x, X+1) for k in range(z, Z+1)}
    if across:
        h = {(i, z+5) for i in range(x+4, X-3)}
        cuts = {(i, k) for i, k in grid if (i-x) % 8 == 4}
        paths = {(i, k) for i, k in grid if (i-x) % 24 in (15, 16) or k == z+15}
    else:
        h = {(x+8, k) for k in range(z+3, Z-2)}
        cuts = {(i, k) for i, k in grid if (k-z) % 8 == 4}
        paths = {(i, k) for i, k in grid if (i-x) % 21 == 0 or k-z in (8, 9, 17)}
    _paddy_water(b, grid, h, cuts, paths, paths & h, v)


def _north_paddy(b):
    """样1081、样1704、样1203西北连续田面。外田由总装生成，不把灌溉接到河里。"""
    band = {}
    for z in range(1120, 1197):
        if z <= 1149:
            # 原稿西北五间值房处在晚图稻田内。南北纵埂仍可走到原土场一线。
            a = 1416 + max(0, 4 - (z-1120)) if z < 1131 else 1371 + max(0, 4 - (z-1131))
            c = 1492 - max(0, 6 - (z-1120))
        elif z <= 1163:
            a = 1348 + max(0, 5 - (z-1150))
            c = 1492 - max(0, z-1155)**2//6
        else:
            a = 1348 + max(0, z-1191)
            c = 1376 - max(0, z-1192)
        band[z] = (a,c)
    field = {(x,z) for z,(a,c) in band.items() for x in range(a,c+1)}
    # 田界可证，以下畦距、通水缝、横木及跨沟板仅为稻作示意。保留旧两道南北实路。
    # 田界据晚图。两道横圳各接末道支沟，埂下用含水板。沟路为田作示意。
    head = {(x,1159) for x in range(1352,1481)}
    head |= {(1366,z) for z in range(1159,1191)}
    head |= {(x,1135) for x in range(1377,1489)}
    head |= {(x,z) for x in (1439,1440) for z in range(1124,1160)}
    cuts = {(x,z) for x,z in field if (z <= 1163 and (x-1352)%8 == 0)
            or (z > 1163 and (z-1166)%8 == 0)}
    paths = {(x,z) for x,z in field if z in (1137,1138,1156,1157,1177)
             or x in (1360,1361,1387,1388,1424,1425,1458,1459,1477)}
    # 一道折埂沿西面入田，北面各垄留一线土唇，不将田埂误作长桥。
    paths |= {(x,z) for x,z in field if (x <= 1388 and z in (1148,1149))
              or (1372 <= x <= 1414 and z == 1132)}
    for z,(a,c) in band.items():
        b.land(a,z,c,z)
        b.fill(a,67,z,c,67,z,'dirt')
        b.fill(a,69,z,c,69,z,'air')
    _paddy_water(b, field, head, cuts, paths, paths & head, 3)
    # 横圳在田字房东北转入两格明沟。分水口只示石颊、横木，不推设闸机。
    for x in (1438, 1441):
        b.fill(x, 68, 1153, x, 68, 1155, 'stone_bricks')
        b.set(x, 69, 1154, 'stripped_spruce_log')
        for k in (1153, 1155):
            b.set(x, 69, k, 'stone_brick_slab')
    b.fill(1438, 70, 1154, 1441, 70, 1154, 'stripped_dark_oak_log[axis=x]')
    for i in (1387, 1424):
        for x in (i-1, i+2):
            for z in (1158, 1160):
                b.set(x, 68, z, 'stone_bricks')
                b.set(x, 69, z, 'spruce_slab')
        for z in (1158, 1160):
            b.fill(i, 68, z, i+1, 68, z, 'spruce_planks')
            if i == 1424:
                # 北门的纵埂下也是沟，在两头的跳板下保留过水缝，脚面不改。
                b.set(i,68,z,'spruce_slab[type=top,waterlogged=true]')
    # 北檐留场，绕行小径联横埂和殿北明间。
    b.land(1378,1164,1460,1167)
    b.fill(1378,68,1164,1460,68,1167,'grass_block')
    b.fill(1378,69,1164,1460,69,1167,'air')
    b.fill(1426,68,1166,1459,68,1166,'coarse_dirt')
    b.fill(1458,68,1164,1459,68,1166,'coarse_dirt')
    b.fill(1424, 68, 1164, 1425, 68, 1168, 'coarse_dirt')
    b.fill(1400, 68, 1166, 1423, 68, 1166, 'coarse_dirt')


def _bank_tree(b, x, y, z, limbs, *, flower=False, pine=False, trunk=None):
    """岸树。各杈由分枝点接向冠心，团叶与偏枝按绘画疏密取意。"""
    bark = trunk or ('cherry_log' if flower else 'oak_log')
    leaf = 'cherry_leaves[persistent=true]' if flower else 'oak_leaves[persistent=true]'
    b.set(x, y, z, 'rooted_dirt' if y == 68 else 'moss_block')
    if pine:
        bark, leaf = 'spruce_log', 'spruce_leaves[persistent=true]'
    for branch in limbs:
        p = (0, 0, 0)
        for u, h, v in branch[:-1]:
            b.branch(x + p[0], y + p[1] + 1, z + p[2], x + u, y + h + 1, z + v, bark)
            p = (u, h, v)
    for branch in limbs:
        (u, h, v), (rx, ry, rz) = branch[-2:]
        for i in range(-rx, rx + 1):
            for k in range(-rz, rz + 1):
                for j in range(-ry, ry + 1):
                    if (i/rx)**2 + (k/rz)**2 + (j/ry)**2 > 1.05:
                        continue
                    loc = (x + u + i, y + 1 + h + j, z + v + k)
                    if b.get(*loc) in (None, 'air'):
                        b.set(*loc, leaf)


def _farm_bank(b):
    """绢本二十。西南角有白色入水级，临池有偏出的大树与低花树。"""
    # 此岸地表 Y68，外水面 Y66。仅沿既有旱岸退三级，最后一级接水，不填池。
    b.land(1392, 1234, 1398, 1236)
    b.water(1392, 1237, 1398, 1238)
    b.water(1393, 1239, 1397, 1240)
    # 绢本、图咏水粉本均见白边，岸上一级与两侧垂带相接。
    # 第四道横线以平台前沿表示，水位、入水级数不据透视强改。
    b.fill(1393, 68, 1234, 1397, 68, 1234, 'smooth_stone')
    b.fill(1392, 68, 1235, 1398, 68, 1235, 'polished_diorite')
    for a in (1392, 1398):
        b.set(a, 69, 1235, 'polished_diorite_slab')
    for n in range(3):
        z, y = 1236 + n, 68 - n
        b.fill(1393, 63, z, 1397, y - 1, z, 'stone_bricks')
        b.fill(1393, y, z, 1397, y, z, 'polished_diorite_stairs[facing=north]')
        for a in (1392, 1398):
            b.fill(a, 63, z, a, y-1, z, 'stone_bricks')
            b.set(a, y, z, 'polished_diorite')
            b.set(a, y + 1, z, 'polished_diorite_slab')
    for x, z in ((1386, 1233), (1402, 1235), (1439, 1235)):
        b.land(x - 1, z - 1, x + 1, z + 1)
    _bank_tree(b, 1402, 68, 1235, [
        [(-1,4,1), (-5,9,2), (-6,16,1), (4,4,4)],
        [(-1,4,1), (-5,9,2), (-10,12,1), (3,3,3)],
        [(-1,4,1), (-1,9,4), (1,14,4), (3,4,3)],
        [(-1,4,1), (-1,9,4), (-3,12,6), (3,3,3)]])
    _bank_tree(b, 1439, 68, 1235, [
        [(0,5,0), (-1,12,2), (-1,19,1), (4,5,3)],
        [(0,5,0), (3,9,3), (5,15,2), (4,4,4)],
        [(0,5,0), (-1,12,2), (-5,14,3), (3,4,3)]])
    _bank_tree(b, 1386, 68, 1233, [
        [(0,3,0), (-3,5,1), (3,2,3)],
        [(0,3,0), (2,7,-1), (2,3,3)]], flower=True)


def _east_rice_rooms(b):
    # 样1081、样1203，东门外两座小殿错落相连。楼名与实体层数分开处理。
    _hall(b, 446, 581, 21, 11, 3, 'service', roof='juan', interior=False)
    _hall(b, 453, 584, 19, 9, 3, 'service', roof='gable', interior=False)
    # 将向阳一面退成檐下小廊。西房为格窗，东房南面敞开。
    for x, z, w, d in ((1528, 1172, 10, 5), (1556, 1184, 9, 4)):
        for k in range(-w+1, w):
            if abs(k) == w-6:
                continue
            b.fill(x+k, 70, z+d, x+k, 73, z+d, 'air')
            if abs(k) <= w-7:
                continue
            b.set(x+k, 70, z+d-2, 'spruce_planks' if w == 10 else 'spruce_slab')
            if w == 10:
                b.fill(x+k, 71, z+d-2, x+k, 73, z+d-2,
                       'dark_oak_log' if abs(k) in (4, 7, 9) else 'white_stained_glass_pane')
                b.set(x+k, 74, z+d-2, 'dark_oak_log[axis=x]')
        for i in (-1, 1):
            a = x+i*(w-6)
            b.set(a, 73, z, 'lantern[hanging=true]')
            b.fill(a, 70, z+d, a, 74, z+d, 'stripped_spruce_log')
            b.fill(a, 70, z+d-2, a, 74, z+d-2, 'stripped_spruce_log')
            b.fill(a, 74, z+d-2, a, 74, z+d, 'dark_oak_log[axis=z]')
            b.fill(a, 70, z-d+1, a+3*i, 70, z-d+1, 'dark_oak_slab')
        b.fill(x-w, 74, z+d, x+w, 74, z+d, 'dark_oak_log[axis=x]')
        b.fill(x-w+1, 70, z-d+1, x-w+2, 70, z+1, 'air')
        b.fill(x-w+1, 70, z-d+1, x-3, 70, z-d+1, 'dark_oak_slab')
    # 仅在两处山面的人行孔撤槛。中段窄道折向东南，不伸入外田。
    for x, z in ((1538, 1175), (1547, 1182)):
        b.fill(x, 70, z-1, x, 73, z+1, 'air')
        b.fill(x, 74, z-1, x, 74, z+1, 'dark_oak_log[axis=z]')
    b.fill(1539, 69, 1174, 1544, 69, 1176, 'smooth_stone')
    b.fill(1542, 69, 1176, 1544, 69, 1182, 'smooth_stone')
    b.fill(1542, 69, 1181, 1546, 69, 1183, 'smooth_stone')
    b.fill(1539, 69, 1177, 1541, 69, 1177, 'stone_brick_stairs[facing=north]')
    b.fill(1542, 69, 1184, 1544, 69, 1184, 'stone_brick_stairs[facing=north]')
    # 绢本二十的藤架在两处建筑之间。循既有斜路，在干地落脚，跨度为拟。
    leaf = 'oak_leaves[persistent=true]'
    bloom = 'flowering_azalea_leaves[persistent=true]'
    for i, x in enumerate((1490, 1496, 1502, 1508)):
        z = 1189-i
        b.fill(x, 74, z-3, x, 74, z+3, 'stripped_spruce_log[axis=z]')
        for s in (-1, 1):
            a = z+3*s
            b.set(x, 68, a, 'stone_bricks')
            b.set(x, 69, a, 'polished_andesite')
            b.fill(x, 70, a, x, 73, a, 'stripped_spruce_log')
            b.set(x, 73, a-s, 'spruce_slab[type=top]')
            if i == 3:
                continue
            b.fill(x, 75, a, x+3, 75, a, 'stripped_spruce_log[axis=x]')
            b.fill(x+3, 75, a-1, x+6, 75, a-1, 'stripped_spruce_log[axis=x]')
            b.fill(x+1, 73, a, x+1, 75, a, bloom if i+s==1 else leaf)
            b.set(x+1, 72, a, bloom)
            b.set(x+2, 75, a, leaf)
            b.set(x+2, 74, a, bloom)
            b.set(x+1, 73, a-s, leaf)
        if i < 3:
            for j in (1, 3, 5):
                k = z - (j > 3)
                b.fill(x+j, 76, k-4, x+j, 76, k+4, 'spruce_planks')
                for c in range(-3, 4):
                    if (i*3+j+c)%6 not in (0, 4):
                        b.set(x+j, 77, k+c, bloom if (i+2*j+c)%7==0 else leaf)
                        b.set(x+j-1, 77, k+c, leaf)


def _tian_cover(b, x, z):
    """田字房一体卷棚。十字深、围房浅，内角取两坡较高处，外角向檐尖收。"""
    # 图档一第134页是构造试算，并非实测。举折约在距脊4、3格处，按半格取整。
    # 下表为距脊逐格的升高，单位半格。十字不向越过围脊的外坡伸出。
    cross = (7, 7, 6, 5, 4, 3, 2, 1, 0)
    side = (7, 7, 6, 4, 3, 2, 1, 0)
    edge = (7, 7, 6, 4, 3, 2, 1, 0, 0)
    for i in range(-32, 33):
        for k in range(-32, 33):
            a, c = x+i, z+k
            lo, hi = sorted((abs(i), abs(k)))
            # 台明压边与四井内沿。楼面脚高70，天井落一级。
            if hi <= 30 and (lo <= 6 or hi >= 18):
                surface = 'smooth_stone' if lo >= 6 and hi <= 18 else 'spruce_planks'
                if hi == 30:
                    # 绢本南、东廊下浅色乱石台帮，角石与阶前地栿同为浅灰。
                    surface = 'smooth_stone' if lo <= 3 or lo >= 28 else (
                        'cut_sandstone' if (i + 3*k) % 7 in (0,1,4) else 'sandstone')
                b.set(a, 69, c, surface)
            if hi > 24:
                # 沿外檐不再留下三条直达檐口的高脊。绢本的四角微翘。
                rise = edge[hi-24]
                rise += max(0, lo-28)
                hip = lo >= 24 and lo == hi
            else:
                rise = max(cross[lo] if lo < len(cross) else -1,
                           side[24-hi] if 24-hi < len(side) else -1)
                hip = False
            if rise < 0:
                continue
            h = 78 + rise//2
            # 四井内角按两坡交线作斜沟，近围脊少一格，末格收至檐口。
            # 卷棚脊上不再加硬脊。图76弧顶以一格全瓦和左右半级收圆。
            dx = i - (24 if i > 12 else -24 if i < -12 else 0)
            dz = k - (24 if k > 12 else -24 if k < -12 else 0)
            # 试算的十字与围房第二步架不等。十字距脊4至8恰与围房3至7同高，
            # 八处混接从距脊三格的过渡格转一道，另八处按等坡对角。
            vx, vz = abs(dx), abs(dz)
            px = cross if abs(i)<12 else side
            pz = cross if abs(k)<12 else side
            valley = (hi < 24 and 0 < vx < len(px) and 0 < vz < len(pz) and
                      (px[vx] == pz[vz] or vx == vz == 3))
            tile = 'polished_deepslate' if hip or valley else 'deepslate_tiles'
            if rise % 2 == 0:
                tile = 'polished_deepslate_slab' if hip or valley else 'deepslate_tile_slab'
            if rise == 7 and not hip and (hi == 25 or min(abs(dx),abs(dz)) == 1):
                along_x = (abs(i)==25) if hi==25 else (abs(dx)==1)
                facing = ('west' if dx>0 else 'east') if along_x else ('north' if dz>0 else 'south')
                tile = ('polished_deepslate_stairs' if valley else 'deepslate_tile_stairs') + '[facing='+facing+']'
            b.set(a, h, c, tile)
            b.set(a, h-1, c, 'polished_deepslate' if hip or hi >= 31 else 'dark_oak_planks')
            if hi <= 29 and (lo <= 6 or hi >= 18):
                axis = 'x' if vx >= vz else 'z'
                b.set(a, 77, c, 'dark_oak_log[axis='+axis+']' if valley else 'spruce_planks')
            elif hi == 30 or (lo == 7 and hi <= 17) or (hi == 17 and lo >= 7):
                b.set(a, 77, c, 'dark_oak_planks')
            if hi in (31,32) and lo > 28:
                b.fill(a, 77, c, a, h-1, c, 'dark_prismarine' if hi == 31 else 'polished_deepslate')
    # 下弦与角梁。四井不架跨空梁。图77内柱六行，每行六、四、六、六、四、六。
    coords = (-20, -12, -4, 4, 12, 20)
    for i in coords:
        for k in coords:
            if abs(i) == abs(k) == 12:
                continue
            a, c = x+i, z+k
            b.set(a, 70, c, 'polished_andesite')
            b.fill(a, 71, c, a, 75, c, 'stripped_mangrove_log')
            b.set(a, 76, c, 'warped_planks')
            for dx,dz,face in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
                b.set(a+dx, 75, c+dz, 'dark_oak_stairs[facing='+face+',half=top]')
        spans = ((-26,-18),(-6,6),(18,26)) if abs(i)==12 else ((-26,26),)
        for u,v in spans:
            b.fill(x+i, 76, z+u, x+i, 76, z+v, 'dark_oak_log[axis=z]')
            b.fill(x+u, 76, z+i, x+v, 76, z+i, 'dark_oak_log[axis=x]')
    for i in (-24,0,24):
        for k in (-24,0,24):
            b.set(x+i,77,z+k,'dark_oak_planks')
            b.set(x+i,76,z+k,'lantern[hanging=true]')


def _tian_windows(b, x, z):
    """图咏二十、样1081、图75至77。南面绢本可见廊栏、退扇和明间开口。"""
    green = 'stripped_warped_stem'
    paper = 'white_stained_glass_pane'
    # 四井的四角及小间中柱。图76虚实相间，跨井宽两小间、每间对扇。
    for i,k in ((-1,-1),(-1,1),(1,-1),(1,1)):
        X,Z=x+12*i,z+12*k
        for u,v in ((1,0),(-1,0),(0,1),(0,-1)):
            middle = u*i+v*k < 0
            toward = ('east' if u==1 else 'west') if u else ('south' if v==1 else 'north')
            # 井口四边向内出一格。檐下接中柱，转角让两向挑木在同一格交接。
            # 只循剖面图76的短出檐和本屋柱网推拟托木，不定斗栱和花式。
            for t in (-5,0,5):
                a,c = X+5*u+t*v, Z+5*v+t*u
                if t==0:
                    b.set(a,77,c,'dark_oak_log[axis='+('x' if u else 'z')+']')
                    b.set(a,76,c,'warped_stairs[half=top,facing='+toward+']')
                elif u:
                    b.set(a,76,c,'dark_oak_slab[type=top]')
            for t in range(-6,7):
                a,c = X+6*u+t*v, Z+6*v+t*u
                b.set(a,76,c,'dark_prismarine')
                if t in (-6,0,6):
                    b.set(a,70,c,'polished_andesite')
                    # 井内沿用外檐绿柱红格。资料0第133页配图题名不合，仅比照用色。
                    b.fill(a,71,c,a,75,c,green if t==0 else 'stripped_mangrove_log')
                    continue
                # 图76的槛约占墙高三成，槛上分上下两段。四井不用同一种开法。
                # 晚样不定扇位。留朝十字的通路及绕厅所需小门，其余作整排槛窗。
                bar = 'stripped_mangrove_log[axis='+('z' if u else 'x')+']'
                shut = (i,k,u,v) in ((-1,1,1,0),(1,1,0,1),(1,-1,1,0),(1,1,-1,0))
                entry = not shut and ((t*i*k > 0) == middle)
                openings = (3,4) if (i,k,u,v)==(-1,1,-1,0) else (2,3)
                if entry and abs(t) in openings:
                    b.set(a-u,69,c-v,'polished_andesite_stairs[facing='+toward+']')
                    b.set(a,74,c,bar)
                    b.set(a,75,c,paper)
                    continue
                # 从踏步反推两边框，不让窗心直接临门洞。西南井西口仍偏北一格。
                uprights = (openings[0]-1, openings[1]+1) if entry else (3,)
                b.set(a,70,c,'polished_andesite')
                if abs(t) in uprights:
                    b.fill(a,71,c,a,75,c,'stripped_mangrove_log')
                else:
                    b.set(a,71,c,bar)
                    b.fill(a,72,c,a,75,c,paper)
                    # 旧平扇在腰档下留通长横缝。用横连的红木栏件代短棂，槛上两格、档上一格。
                    # 色和分格参照绢本南面及图76，不把四井扇位当作实录。
                    b.set(a,74,c,'mangrove_fence')
    # 外廊，四个面各七间。尽间分出小角廊，中央开栏，侧阶与十字轴线相接。
    for u,v,face in ((0,-1,'south'),(0,1,'north'),(-1,0,'east'),(1,0,'west')):
        axis = 'z' if u else 'x'
        for t in range(-29,30):
            a,c = x+29*u+t*v, z+29*v+t*u
            b.set(a,76,c,'dark_prismarine')
            b.set(a,77,c,'warped_planks')
            if abs(t) in (4,12,20,26,29):
                b.set(a,70,c,'polished_andesite')
                b.fill(a,71,c,a,75,c,green)
                b.set(a+u,76,c+v,'warped_planks')
                b.set(a-u,76,c-v,'dark_oak_log[axis='+('x' if u else 'z')+']')
                b.set(a+u,75,c+v,'warped_stairs[half=top,facing='+face+']')
            elif abs(t) == 2:
                # 图75栏缺约为柱间三成，绢本低栏于阶口收头。方块留三格。
                b.set(a,70,c,'warped_fence')
            elif abs(t) > 2:
                # 南面栏身深红，上搭绿色横木。柱高约四倍栏高，仍留明间三格净空。
                b.set(a,70,c,'mangrove_fence')
                b.set(a,71,c,'warped_slab')
            # 只处理檐下额枋和雀替。北额正背、左右空隙均保留。
            if abs(t) not in (4,12,20,26,29) and (v != -1 or abs(t)>3):
                if abs(t) in (3,5,11,13,19,21,25,27,28):
                    sign = 1 if t > 0 else -1
                    if abs(t) in (5,13,21,27):
                        sign = -sign
                    side = ('east' if v*sign>0 else 'west') if v else ('south' if u*sign>0 else 'north')
                    b.set(a,75,c,'warped_stairs[half=top,facing='+side+']')
                if abs(t) in (0,8,16,23):
                    b.set(a,76,c,'warped_planks')
                    b.set(a,77,c,'dark_prismarine')
            if abs(t) > 26:
                continue
            a,c = a-3*u,c-3*v
            b.set(a,76,c,'dark_oak_log[axis='+axis+']')
            # 绢本南檐绿柱夹红梃，脊下门分四扇。其余三面随七间柱路推演。
            if abs(t) in (4,12,20,26):
                b.fill(a,70,c,a,75,c,green)
            elif abs(t)<=3:
                # 图76十字通门的门头有三块横披。按整格分为二、一、二，左右收扇。
                b.set(a,74,c,'dark_oak_log[axis='+axis+']')
                b.set(a,75,c,'stripped_mangrove_log' if abs(t)==1 else paper)
                if abs(t)>=2:
                    b.set(a,70,c,'mangrove_planks')
                    b.set(a,71,c,'stripped_acacia_log' if abs(t)==2 else 'stripped_mangrove_log')
                    b.fill(a,72,c,a,73,c,paper if abs(t)==2 else 'stripped_mangrove_log')
            else:
                # 绿灰槛墙、腰档上短下长。北面挑开的位置另见下文。
                b.set(a,70,c,'polished_andesite')
                b.set(a,71,c,'dark_prismarine')
                if abs(t) in (8,16,23):
                    b.fill(a,72,c,a,75,c,'stripped_mangrove_log')
                else:
                    b.fill(a,72,c,a,75,c,paper)
                    b.set(a,74,c,'mangrove_trapdoor[half=bottom,facing='+face+']')
        # 图75踏跺比明间略窄，收至五格。两边压脚石，台明顶仍通行。
        for t in range(-3,4):
            a,c = x+31*u+t*v,z+31*v+t*u
            b.set(a,69,c,'stone_brick_stairs[facing='+face+']' if abs(t)<3 else 'smooth_stone')
        for t in (-16,16):
            a,c = x+27*u+t*v,z+27*v+t*u
            b.set(a,76,c,'dark_oak_planks')
            b.set(a,75,c,'lantern[hanging=true]')
    # 《田字房记》记开窗受风。北榻外就一柱两边各启一扇，露出低处的稻田。
    # 开扇取上支形意，支法、扇位、榻与窗的对应仅供体验，无原物尺寸。
    for i in (-15,-14,-13,-11,-10,-9):
        a = x+i
        b.fill(a,72,z-26,a,73,z-26,'air')
        b.set(a,74,z-26,'mangrove_trapdoor[half=top,facing=south]')
        b.set(a,74,z-27,'mangrove_trapdoor[half=top,facing=south]')
        if i in (-15,-13,-11,-9):
            b.set(a,74,z-27,'dark_oak_stairs[half=top,facing=south]')
    # 夜行补光只吊在过梁下。井边踏石比厅内低一级，均从室内照出门槛。
    for d in (-1, 1):
        for direction in (-1, 1):
            a, c = x+5*d, z+27*direction
            b.set(a,76,c,'dark_oak_log[axis=z]')
            b.set(a,75,c,'lantern[hanging=true]')
            b.set(x+9*d,75,z+4*direction,'lantern[hanging=true]')
    # 绢本南门前有一段深蓝色短件，下缘卷曲。只摹廓形，不拟作题额。
    b.fill(x-1,74,z+27,x+1,74,z+27,'blue_terracotta')
    for i in (-1,1):
        b.set(x+i,75,z+27,'dark_oak_fence')
    _tablet(b,x,76,z-29,'麥雨稻風',north=True)


def _tian_shore(b):
    # 依四门记载和复原图77补足东、西轴线步口。入原园路，保留门外草面。
    for x0,x1 in ((1391,1393),(1455,1458)):
        b.fill(x0,68,1199,x1,68,1201,'andesite')
    b.fill(1456,68,1197,1458,68,1199,'andesite')
    # 绢本池岸两树下卧石，水阶当西南角。仅就原岸换料，不占水，也不续砌整条堤。
    for z, lips in ((1237, ((1401,1405),(1408,1411),(1414,1420),(1432,1442))),
                    (1238, ((1444,1448),(1451,1454)))):
        for x0,x1 in lips:
            for a in range(x0,x1+1):
                b.set(a,66,z,'tuff' if a%3 else 'stone')
                if a in (1409,1410,1415,1416,1445,1453):
                    b.set(a,67,z,'mossy_cobblestone_slab')
                else:
                    b.set(a,67,z,'andesite' if a%4 in (0,1) else 'moss_block')
                if 1405 <= a <= 1420 or z == 1238:
                    b.set(a,68,z,'air')
    # 根旁压一组卧石，草坡间断露土。南缘主径与下水阶不动。
    for a,c in ((1401,1235),(1403,1235),(1417,1235),(1438,1235),(1440,1235)):
        b.set(a,68,c,'tuff')
        b.set(a,69,c,'mossy_cobblestone_slab')


def _tian_screens147(b, x, z):
    """绢本二十的南次、梢间。另按西南井现有的三处通口作收扇。"""
    # 绢本南门两侧各两整间，粗中梃两侧细棂密排。红色薄片只取棂影，
    # 不指作红玻璃或新增窗扇。沿用上下纸面、原腰档及廊下两条脚线。
    for sign in (-1, 1):
        for d in (6, 10, 14, 18):
            a = x + sign*d
            for h in (72, 73, 75):
                b.set(a,h,z+26,'red_stained_glass_pane')
    # 井窗图只可参照图76，收扇从既有通道推定。南北折回厅侧，西贴井侧，
    # 不塞两格门洞，不把西南井的细节套到另外三井。
    for d in (-1, 1):
        for a in (x-11, x-8):
            face = 'south' if d == 1 else 'north'
            c = z+12+7*d
            b.set(a,70,c,'dark_oak_trapdoor[open=true,facing='+face+']')
            b.fill(a,71,c,a,73,c,'mangrove_trapdoor[open=true,facing='+face+']')
    for c in (z+7, z+10):
        b.set(x-17,70,c,'dark_oak_trapdoor[open=true,facing=east]')
        b.fill(x-17,71,c,x-17,73,c,'mangrove_trapdoor[open=true,facing=east]')


def _tian_sw190(b, x, z):
    """田字房。0/134、2/95 核十字和围房，5/91 参柱位。柱上短托与井边收口均为推拟。"""
    # 十字房两排梁位在井边留空，盖板上只于实柱轴加短托，不贯穿天井或抬瓦。
    for i in (-20, -12, -4, 4, 12, 20):
        for j in (-20, -12, -4, 4, 12, 20):
            if min(abs(i), abs(j)) == 4:
                b.set(x+i,78,z+j,'dark_oak_log[axis=y]')

    # 西南井四角。井柱与金柱各错两格，顺井边两向接至既有梁。
    for dx in (-1, 1):
        for dz in (-1, 1):
            a, c = x-12+6*dx, z+12+6*dz
            for u,v,face,axis in ((dx,0,'west' if dx > 0 else 'east','x'),
                                  (0,dz,'north' if dz > 0 else 'south','z')):
                b.set(a+u,76,c+v,'dark_oak_log[axis='+axis+']')
                b.set(a+u,75,c+v,'warped_stairs[half=top,facing='+face+']')

    # 三处原有收扇上端加短帽，内两格取薄上槛。南北贴厅内，西口贴井内。
    for u,v,dx,dz,face in ((-11,5,1,0,'south'),(-11,19,1,0,'north'),(-17,7,0,1,'west')):
        for k in range(4):
            cap = 'dark_oak_stairs[half=top,facing='+face+']' if k in (0,3) else 'mangrove_slab[type=top]'
            b.set(x+u+k*dx,74,z+v+k*dz,cap)

    # 绢本二十南面明间左右，红色腰档嵌入窗平面，保留上下棂心与前廊栏杆。
    for d in (-1, 1):
        for i in range(5,20):
            if i not in (8,12,16):
                b.set(x+d*i,74,z+26,'mangrove_fence')


def _farm(b):
    """澹泊宁静。按样1081、样1203保留四院，七间环廊的明间与十字相接。"""
    _land(b, 411, 579, 429, 597)
    _path(b, (405, 590), (411, 590), (414, 588))
    _path(b, (420, 594), (420, 597))
    x, z = P(420, 588)
    _tian_cover(b,x,z)
    _courts(b,x,z)
    _tian_windows(b,x,z)
    # 资料152第96页概述北部有床。依原北窗短榻加深一席，位置与床式未详。
    b.fill(x-15,70,z-24,x-9,70,z-23,'dark_oak_planks')
    b.fill(x-14,71,z-24,x-10,71,z-23,'light_gray_carpet')
    for u in (-15,-9):
        b.fill(x+u,71,z-24,x+u,71,z-23,'dark_oak_slab')
    # 北榻前一具脚踏为登临推拟，避开贯通东西的廊道。
    b.fill(x-12,70,z-22,x-11,70,z-22,'spruce_slab')
    _tian_screens147(b,x,z)
    _tian_sw190(b,x,z)
    _east_rice_rooms(b)
    _path(b, (428, 587), (440, 585), (446, 583))
    _paddy_fold(b, 430, 589, 448, 595, across=True)
    _north_paddy(b)
    _farm_bank(b)
    _tian_shore(b)
    _point(b, '澹泊宁静', 420, 597)


def _fan_south_path(b):
    """样1081南门点线到桥西。样030-1水口两岸，溪底与原板下净面不变。"""
    # 样1081：池北院南墙开一小门，门外点线南抵东西向横路。
    # 坐标以五间房中线为准，向西让一格借旧廊端柱。水粉本取短檐、浅墙，不拟额。
    b.fill(1437, 68, 950, 1441, 68, 952, 'andesite')
    b.fill(1437, 68, 950, 1441, 68, 950, 'smooth_stone')
    for a, j in ((1436, 952), (1442, 950), (1442, 952)):
        b.set(a, 69, j, 'smooth_stone')
        b.fill(a, 70, j, a, 72, j, 'stripped_dark_oak_log')
        b.set(a, 73, j, 'dark_prismarine')
    for j in (950, 952):
        b.fill(1437, 73, j, 1441, 73, j, 'dark_oak_log[axis=x]')
        for a, face in ((1437, 'west'), (1441, 'east')):
            b.set(a, 72, j, 'dark_oak_stairs[facing='+face+',half=top]')
    b.fill(1437, 74, 950, 1442, 74, 952, 'spruce_planks')
    b.fill(1436, 74, 951, 1436, 74, 952, 'dark_oak_log[axis=z]')
    for j, face in ((949, 'south'), (953, 'north')):
        b.fill(1437 if j == 949 else 1436, 74, j, 1443, 74, j,
               'deepslate_tile_stairs[facing='+face+']')
        b.fill(1437 if j == 949 else 1436, 75, (j+951)//2, 1443, 75, (j+951)//2,
               'deepslate_tile_stairs[facing='+face+']')
    b.fill(1437, 75, 951, 1443, 75, 951, 'deepslate_tiles')
    b.fill(1437, 76, 951, 1443, 76, 951, 'deepslate_tile_slab')

    # 南界起于门东柱。东折处既有斜路、院前横路与两段导览穿越；
    # 东界整段只标齐地墙脚，不将通行净空当成图上另有门洞。
    b.fill(1443, 69, 950, 1456, 69, 950, 'stone_bricks')
    b.fill(1443, 70, 950, 1456, 71, 950, 'white_terracotta')
    b.fill(1443, 72, 950, 1456, 72, 950, 'deepslate_tile_slab')
    b.fill(1456, 68, 929, 1456, 68, 949, 'stone_bricks')

    # 依田垄取两格。复用西、南埂的粗土边，既有院前路与殿前石路各接一头。
    # 门外横过三格接田埂。西南角抬一格与田埂齐平，不沿图上点线横穿作物。
    def tread(x, z, edge):
        if b.get(x, 68, z) is not None:
            return
        b.set(x, 68, z, 'coarse_dirt' if edge and (x+z)%4 else 'packed_mud')
        b.set(x, 69, z, 'air')

    for x in range(1440, 1445):
        tread(x, 953, False)
        tread(x, 954, True)
    for z in range(955, 989):
        for x in (1443, 1444):
            tread(x, z, x == 1443)
    for x in range(1443, 1501):
        if x <= 1482:
            tread(x, 989, True)
        tread(x, 988, x > 1481)
        if x >= 1481:
            tread(x, 987, False)
    # 三处低石贴田脚。不得衍生入水砌台。
    for x in (1443, 1444, 1445):
        b.set(x, 68, 989, 'andesite' if x != 1444 else 'stone')

    # 南口两岸收至五格，西石斜长、东石短出，居中留空。
    for z, west, east in ((973, 1510, 1513), (974, 1510, 1514), (975, 1509, 1514)):
        for x, d, tip, face in ((1508, 1, west, 'west'), (1514, -1, east, 'east')):
            if b.get(x, 66, z) is None:
                b.fill(x, 66, z, x, 67, z, 'andesite' if z == 974 else 'tuff')
            for a in range(x+d, tip+d, d):
                b.set(a, 67, z, 'andesite_stairs[facing='+face+',half=top]' if a == tip else 'tuff')
    # 板端顺石岸收头。南边只作低石，露出原外撇岸坡。桥托和通水断面不改。
    for x in (1508, 1514):
        for z in (985, 989):
            b.set(x, 66, z, 'tuff')
            b.set(x, 67, z, 'andesite' if z == 985 else 'andesite_slab')


def _fan_rill(b, x, z):
    """样1081点线小径及样030-1南溪一板、东岸二峰。水面不设桥墩。"""
    c = z + 23
    # 殿南阶以西侧窄路引向石板，顺驳岸缓收。
    for j in range(10, 23):
        a = x - min(2, (j - 10) // 3)
        b.fill(a - 1, 66, z + j, a + 1, 67, z + j, 'stone')
        b.fill(a - 1, 68, z + j, a + 1, 68, z + j, 'andesite')
        b.fill(a - 1, 69, z + j, a + 1, 71, z + j, 'air')
    for j in (-1, 0, 1):
        k = c + j
        b.fill(x - 3, 66, k, x + 4, 67, k, 'stone')
        b.fill(x - 3, 68, k, x + 4, 68, k, 'andesite')
        # 台边石路保留原高。短板两头各咬住一格岸台。
        b.fill(x + 10, 65, k, x + 18, 67, k, 'andesite')
        b.fill(x + 10, 68, k, x + 18, 68, k, 'stone')
        b.fill(x + 4, 68, k, x + 10, 68, k, 'smooth_stone' if not j else 'polished_andesite')
        b.fill(x - 3, 69, k, x + 18, 71, k, 'air')
    # 探出的梁底倒阶离水一格，不在渠心设桥桩。
    for a, facing in ((x + 5, 'west'), (x + 9, 'east')):
        b.fill(a, 67, c - 1, a, 67, c + 1, 'andesite_stairs[facing=' + facing + ',half=top]')
    # 东岸背后接入园地。石面随峰脚稍有出入，消去旧桥头与溪唇的错位。
    for j in range(9,22):
        v=z+j
        b.land(x+10,v,x+13,v,67)
        if j in (9,10,12,14,15,17,19,20,21):
            b.fill(x+10,65,v,x+10,66,v,'andesite' if j%3 else 'tuff')
            if j in (10,15,17,20):
                b.set(x+10,67,v,'mossy_cobblestone'if j in (10,20)else'tuff')
    for i in (9,10,11):
        b.fill(x+i,66,z-9,x+i,67,z-9,'tuff'if i!=10 else'andesite')
    # 样030-1溪岸两侧有碎石驳岸。西岸转角收坡，石块不占溪面。
    for j, h in ((11, 68), (12, 67), (14, 67), (15, 68), (16, 67), (19, 67), (20, 67), (21, 68)):
        a = x + 3 + (j % 3 != 0)
        b.fill(a, 65, z + j, a, h - 1, z + j, 'tuff')
        b.set(a, h, z + j, 'stone' if j % 2 else 'andesite_slab')
        if h == 68 and j > 11:
            b.fill(a - 1, 65, z + j, a - 1, 67, z + j, 'andesite')
    # 二峰只取平面位置与前后大小。留出峰孔，不指定哪块为御题原石。
    for j, rows in ((12, ('121','343','253','231')), (17, ('211','342','222'))):
        for k, row in enumerate(rows):
            for i, v in enumerate(row):
                a, t = x + 11 + i, z + j + k - 1
                h = 67 + int(v)
                b.fill(a, 65, t, a, min(68, h - 1), t, 'andesite' if (i+k)%2 else 'tuff')
                if h == 68:
                    b.set(a, 68, t, 'stone' if i == 1 else 'andesite_slab')
    # 样1081小径过板东折南。两处半级为顺接现状岸坡而配，不据图定石材、级数。
    b.fill(1523, 68, 986, 1523, 68, 988, 'andesite_slab')
    for k, left, right in ((986, 1524, 1526), (987, 1524, 1527), (988, 1524, 1527),
                           (989, 1524, 1526), (990, 1524, 1526)):
        b.fill(left, 67, k, right, 67, k, 'andesite')
        b.fill(left, 68, k, right, 68, k, 'cave_air')
    b.fill(1524, 67, 991, 1526, 67, 991, 'stone_slab')
    # 顺岸让出水线与峰石，南折后收作二格。外沿略留碎石。
    for k, left, right in ((992, 1521, 1526), (993, 1521, 1524), (994, 1521, 1523)):
        b.fill(left, 66, k, right, 66, k, 'stone')
    for k in range(995, 1006):
        b.fill(1520, 66, k, 1521, 66, k, 'andesite' if k % 4 else 'stone')
    for a, k in ((1524, 986), (1527, 988), (1526, 989), (1524, 990),
                 (1526, 992), (1523, 993), (1521, 994), (1521, 997),
                 (1520, 1001), (1521, 1004)):
        b.set(a, 67 if k < 991 else 66, k, 'gravel')
    # 样030-1以扇心至板桥的距离复量。两石中心在南约12、16格，
    # 横向按东间净距重校。两峰约在东柱线外三格，留通隙，孔隙与收顶推拟。
    for i, j in ((11, 10), (13, 15), (12, 19), (11, 20)):
        b.fill(x + i, 65, z + j, x + i, 67, z + j, 'tuff')
        b.set(x + i, 68, z + j, 'andesite_slab')
    rock = {
        '.': 'air', 't': 'tuff', 'a': 'andesite', 's': 'stone', 'h': 'andesite_slab',
        'w': 'andesite_stairs[facing=west,half=top]', 'n': 'stone_stairs[facing=north]',
        'e': 'andesite_stairs[facing=east]', 'v': 'stone_stairs[facing=south,half=top]',
    }
    for j, layers in (
        (10, (
            ('.an', 'taa', '.st', 'ts.'),
            ('..s', 'ta.', '.a.', 'et.'),
            ('.wa', 's..', '...', '.tv'),
            ('.st', 'a.t', '.va', 'as.'),
            ('..h', 'etn', 'ss.', 'h..'),
            ('...', '.t.', 'ea.', '...'),
            ('...', '.h.', '...', '...'),
        )),
        (15, (
            ('a.s', 'att', 'sa.'),
            ('s.a', '.s.', '.t.'),
            ('v.w', 'ta.', 'e..'),
            ('t.n', 'as.', '...'),
            ('h..', '...', '...'),
        )),
    ):
        for dh, layer in enumerate(layers):
            for k, row in enumerate(layer):
                for i, ch in enumerate(row):
                    a, t = x + 11 + i, z + j + k
                    if dh == 0 and ch != '.':
                        b.set(a, 68, t, 'andesite' if (i+k)%2 else 'tuff')
                    if ch != '.' or dh < 4:
                        b.set(a, 69 + dh, t, rock[ch])
    # 按两处口宽重排。北口两边夹石，南口偏西石唇伸入；不强定图上未标的石高。
    for s in (-1, 1):
        k=z+9*s
        east=9 if s<0 else 10
        for a in (x+4, x+east):
            b.set(a,68,k,'tuff')
            b.set(a,69,k,'andesite_slab'if(a==x+4)==(s>0)else'stone')
        b.set(x+east+1,68,k,'andesite_slab')
    for i,j,top in (
        (5,-9,'stone_slab'), (4,-10,'stone_slab'), (8,-9,'andesite_slab'),
        (5,9,'andesite'), (6,9,'stone_slab'), (5,10,'stone_slab'),
        (6,10,'andesite_slab'), (5,11,None), (9,9,'andesite_slab'),
    ):
        b.set(x+i,68,z+j,'tuff'if(i+j)%3 else'andesite')
        if top:b.set(x+i,69,z+j,top)
    # 样030-1平台西北外缘另有一小组横石，北、南正中各见扁长石记。
    # 只在原台边以上收束阶肩，连同东北隅贴岸小石一起处理。低处过人，高低及步级推定。
    # 叠石下顺原承台包边，不动过水层。西岸脚石与低台之间以半级收坡。
    b.fill(x-16, 68, z-8, x-14, 68, z+8, 'andesite')
    b.fill(x+14, 68, z-8, x+16, 68, z+8, 'andesite')
    b.set(x+2, 68, z+13, 'andesite_slab')
    for i, j, face in ((-14, -7, 'east'), (-14, -6, 'south'), (-14, -5, 'east'),
                       (-15, -5, 'south'), (-14, -4, 'north'), (-14, -3, 'east'),
                       (14, -8, 'west'), (15, -8, 'west'), (14, -7, 'north')):
        b.set(x+i, 68, z+j, 'tuff')
        b.set(x+i, 69, z+j, 'andesite_stairs[facing='+face+']')
    for i,j in ((-14,-6),(-14,-5),(-14,-4),(14,-8)):
        b.set(x+i, 69, z+j, 'andesite')
        b.set(x+i, 70, z+j, 'stone_slab' if j%2==0 else 'tuff')
    for s in (-1, 1):
        k = z+9*s
        for i in range(-3, 4):
            if abs(i)<=1:
                b.set(x+i,69,k,'stone_stairs[facing='+('north' if s>0 else 'south')+']')
            else:
                b.set(x+i,69,k,'andesite' if abs(i)==2 else 'tuff')
                b.set(x+i,70,k,'andesite_slab' if abs(i)==2 else 'stone_slab')
        for i in (-3, 2, 3):
            b.set(x+i,68,z+10*s,'andesite')
            b.set(x+i,69,z+10*s,'stone_slab' if i!=3 else 'andesite_slab')
    # 北岸读匾点至庭前石径的过渡，不改水岸线。
    b.set(x, 68, z - 17, 'cave_air')
    b.set(x + 1, 68, z - 16, 'andesite')
    b.set(x + 1, 68, z - 17, 'andesite_slab')


def _feather_fan(b, x, z):
    """样030-1东次间，样007-18扇架立面。水下轮系无确图，仅做板面以上。"""
    # 三板并排，东西板端保留可揭的小块。原承台及水道不动，十字托架压住中央。
    for s in (-1,1):
        face='east' if s>0 else 'west'
        for j in (-1,1):
            b.set(x+s,68,z+j,'cave_air')
            b.set(x+s,69,z+j,'oak_trapdoor[half=top,facing='+face+']')
    b.fill(x,69,z-1,x,69,z+1,'stripped_spruce_log[axis=z]')
    b.fill(x-1,69,z,x+1,69,z,'stripped_dark_oak_log[axis=x]')
    # 圆心下对明水，只露至板底。东板中段下仍是原有承台和桩。
    b.set(x,68,z,'cave_air')
    b.set(x,69,z,'stripped_mangrove_log[axis=y]')
    # 图48扇心约在板上三尺一寸八分，折两格。上下半羽在 Y72 咬合。
    # 横杆借细链截面，轴拐取铜色。扇骨、外沿与上部旗珠均为静态转译。
    b.fill(x-3, 70, z, x-1, 70, z, 'chain[axis=x]')
    b.set(x, 70, z, 'waxed_cut_copper_stairs[facing=north]')
    b.set(x, 71, z, 'waxed_cut_copper_stairs[facing=north,half=top]')
    b.set(x, 72, z, 'chain')
    for s in (-1, 1):
        face = 'north' if s < 0 else 'south'
        b.set(x, 70, z+s, 'dark_oak_fence')
        b.set(x, 71, z+s, 'bamboo_mosaic_stairs[half=top,facing='+face+']')
        b.set(x, 72, z+s, 'bamboo_mosaic_slab')
        b.set(x, 73, z+s, 'mangrove_trapdoor[half=bottom,facing='+face+']')
    b.set(x, 73, z, 'waxed_cut_copper_stairs[facing=east]')


def _fengle_return(b):
    """样1081丰乐轩西向五间，北端横过东廊。槛窗、朱栏参照绢本，开合与灯位推拟。"""
    # 北折廊，按图上分缝约八段，两端含轩前檐廊及东长廊本身的宽度。
    gallery(b, 1381, 69, 977, 1408, 977, width=5, tile='gray')
    posts = (1381, 1384, 1388, 1392, 1395, 1399, 1403, 1406, 1410)
    for x in range(1381, 1411):
        for z in (975, 979):
            if z == 979 and x <= 1395:
                continue
            if x in posts:
                b.set(x, 70, z, 'smooth_stone')
                b.fill(x, 71, z, x, 73, z, 'stripped_mangrove_log')
                b.fill(x, 74, 975, x, 74, 979, 'dark_oak_log[axis=z]')
            elif x < 1406:
                # 靠庭一面留挂落与坐槛，廊下随柱间取景。
                b.set(x, 70, z, 'mangrove_planks')
                b.fill(x, 71, z, x, 72, z, 'air')
                b.set(x, 73, z, 'spruce_fence' if x-1 in posts or x+1 in posts else 'dark_oak_slab[type=top]')
            else:
                b.fill(x, 70, z, x, 73, z, 'air')
    b.fill(1381, 74, 975, 1410, 74, 975, 'dark_oak_log[axis=x]')
    b.fill(1395, 74, 979, 1410, 74, 979, 'dark_oak_log[axis=x]')
    # 柱落在原有开间接缝，北端从山墙及原西檐廊都可入轩。
    b.fill(1388, 70, 979, 1390, 73, 979, 'air')
    b.fill(1388, 74, 979, 1390, 74, 979, 'dark_oak_log[axis=x]')
    for x in (1387, 1391):
        b.fill(x, 70, 979, x, 74, 979, 'stripped_dark_oak_log')
    for x in (1381, 1384, 1395):
        b.fill(x, 74, 975, x, 74, 979, 'dark_oak_log[axis=z]')
    # 南山墙白粉墙、灰裙及一具小窗披檐。压低槛线，坐观池面。
    for x in range(1385, 1395):
        b.set(x, 70, 1013, 'stone_bricks')
        b.fill(x, 71, 1013, x, 74, 1013, 'white_terracotta')
    for x in (1386, 1390):
        b.fill(x, 71, 1013, x, 73, 1013, 'stripped_spruce_log')
        b.set(x, 73, 1014, 'dark_oak_stairs[facing=north,half=top]')
    b.fill(1387, 71, 1013, 1389, 71, 1013, 'yellow_stained_glass_pane')
    b.fill(1387, 72, 1013, 1389, 72, 1013, 'spruce_fence')
    b.fill(1387, 73, 1013, 1389, 73, 1013, 'dark_oak_log[axis=x]')
    b.fill(1386, 74, 1014, 1390, 74, 1014, 'deepslate_tile_stairs[facing=north]')
    b.fill(1386, 73, 1015, 1390, 73, 1015, 'deepslate_tile_slab[type=top]')
    b.fill(1387, 73, 1014, 1389, 73, 1014, 'spruce_trapdoor[half=top,facing=south]')
    # 西轩内只表达五间构架与靠窗坐槛。不添额、佛供或具体用途家具。
    for z in (985, 992, 1000, 1007):
        b.fill(1385, 75, z, 1394, 75, z, 'spruce_log[axis=x]')
        for x, side in ((1385, 'west'), (1394, 'east')):
            b.set(x, 74, z, 'dark_oak_stairs[facing='+side+',half=top]')
    b.fill(1386, 70, 1012, 1390, 70, 1012, 'dark_oak_slab')
    for z in (985, 1007):
        b.set(1390, 74, z, 'lantern[hanging=true]')
    # 样1081西向五间通前后廊。东侧外柱仍落旧柱础，槛墙退入两格，
    # 北端穿到横廊，南端收在山墙。门扇开合和窗格用色依画意推配。
    seams = (979, 985, 992, 1000, 1007, 1013)
    for k in range(979, 1014):
        if k in seams:
            b.set(1393, 70, k, 'smooth_stone')
            b.fill(1393, 71, k, 1393, 74, k, 'stripped_mangrove_log')
            if k not in (979, 1013):
                b.set(1392, 74, k, 'dark_oak_stairs[half=top,facing=east]')
        elif not 992 < k < 1000:
            b.fill(1395, 70, k, 1395, 74, k, 'air')
            b.set(1393, 70, k, 'stone_bricks')
            b.set(1393, 71, k, 'spruce_planks')
            if k in (982, 988, 1003, 1010):
                b.fill(1393, 72, k, 1393, 74, k, 'stripped_spruce_log')
            else:
                b.fill(1393, 72, k, 1393, 73, k, 'white_stained_glass_pane')
                b.set(1393, 74, k, 'spruce_fence')
        if 980 < k < 1013 and k not in seams:
            b.set(1393, 75, k, 'dark_oak_log[axis=z]')
    b.fill(1394, 70, 979, 1394, 73, 979, 'air')
    b.set(1394, 74, 979, 'dark_oak_log[axis=x]')
    # 短梁内端承在后金柱，外侧保留原檐枋和廊下净高。
    for k in seams[1:-1]:
        b.set(1394, 74, k, 'dark_oak_stairs[half=top,facing=east]')
    # 横廊沿图重排柱距，撤下旧分格悬灯及与十字头叠在一起的构件。
    for x in (1388, 1401):
        b.fill(x, 73, 976, x, 73, 978, 'air')
    b.fill(1401, 74, 976, 1401, 74, 978, 'air')
    b.fill(1406, 70, 974, 1410, 73, 974, 'air')
    b.fill(1407, 74, 974, 1409, 74, 974, 'air')
    b.set(1408, 73, 975, 'lantern[hanging=true]')
    for x in (1384, 1395, 1403):
        b.set(x, 73, 977, 'lantern[hanging=true]')
    # 原向庭院的一段开口，中设半级，与轩后阶相望。位置为游览斟酌。
    b.fill(1405, 69, 996, 1405, 69, 998, 'stone_brick_slab')
    # 再向南沿池出岸，接三间折廊。
    joints = (979, 982, 985, 989, 992, 995, 999, 1002, 1006, 1010, 1014, 1018, 1022)
    for z in range(980, 1010):
        b.fill(1406, 73, z, 1410, 73, z, 'air')
        b.fill(1407, 74, z, 1409, 74, z, 'air')
        for x in (1406, 1410):
            b.fill(x, 70, z, x, 72, z, 'air')
            if x == 1410 and z >= 1007:
                continue
            if z in joints:
                b.set(x, 70, z, 'smooth_stone')
                b.fill(x, 71, z, x, 72, z, 'stripped_mangrove_log')
                b.set(x, 73, z, 'dark_prismarine')
                b.fill(x, 74, z, 1408, 74, z, 'dark_oak_log[axis=x]')
                side = 'west' if x == 1406 else 'east'
                b.set((x+1408)//2, 73, z, 'dark_oak_stairs[half=top,facing='+side+']')
            elif x == 1406 and 995 < z < 999:
                b.set(x, 73, z, 'spruce_fence')
            elif (x == 1406 and z < 999) or (x == 1410 and z < 985):
                # 西侧朱栏留空看庭，往南过池岸转为隔窗。
                b.set(x, 70, z, 'mangrove_planks')
                b.set(x, 73, z, 'spruce_fence')
                if z-1 in joints or z+1 in joints:
                    b.set(x, 71, z, 'mangrove_fence')
            else:
                b.set(x, 70, z, 'dark_oak_planks')
                b.set(x, 73, z, 'dark_prismarine')
                if x == 1410 and 989 < z < 992:
                    b.set(x+1, 73, z, 'spruce_trapdoor[half=top,facing=east]')
                else:
                    b.set(x, 71, z, 'yellow_stained_glass_pane')
                    b.set(x, 72, z, 'spruce_fence')
        if z in (982, 992, 1002, 1009):
            b.set(1408, 73, z, 'lantern[hanging=true]')

    # 绢本、水粉本并见轩南至东折廊的高台，水粉本露粉墙，绢本花木遮顶。
    # 台脚外缘接廊台，补短缺口，贴水下只收至原池床，保留开阔水面。
    for u in range(1381, 1405):
        b.fill(u, 64, 1015, u, 65, 1015, 'andesite' if u % 5 else 'tuff')
        b.fill(u, 66, 1015, u, 67, 1015, 'stone_bricks')
        b.set(u, 68, 1015, 'polished_andesite')
    # 轩基前旧有一格直出的土沿，就原有岸线转一格收梢，不推出池中。
    b.fill(1381, 65, 1016, 1396, 65, 1016, 'andesite')
    b.fill(1381, 66, 1016, 1396, 67, 1016, 'stone_bricks')
    b.fill(1381, 68, 1016, 1396, 68, 1016, 'smooth_stone_slab')
    b.fill(1397, 64, 1013, 1404, 67, 1014, 'stone')
    b.fill(1397, 68, 1013, 1405, 68, 1013, 'grass_block')
    b.fill(1397, 68, 1014, 1404, 68, 1014, 'stone_bricks')
    b.fill(1397, 69, 1014, 1405, 69, 1014, 'smooth_stone')
    # 向外让一格，西头回接轩柱，东头抵廊柱。仅合南界，中部入廊口照旧。
    b.fill(1396, 70, 1013, 1396, 72, 1013, 'white_terracotta')
    b.set(1396, 73, 1013, 'deepslate_tile_slab')
    b.fill(1396, 70, 1014, 1405, 72, 1014, 'white_terracotta')
    b.fill(1396, 73, 1014, 1405, 73, 1014, 'deepslate_tile_slab')
    # 花影、庭中乔木参绢本，树种及枝位推拟。
    leaf = 'azalea_leaves[persistent=true]'
    bloom = 'flowering_azalea_leaves[persistent=true]'
    for u, foot, trail in ((1397, 72, 73), (1398, 69, 71), (1399, 70, 72),
                           (1400, 72, 75), (1401, 71, 73), (1402, 69, 71),
                           (1403, 70, 72), (1404, 73, 74)):
        b.fill(u, foot, 1013, u, 73, 1013, leaf)
        b.set(u, 74, 1014, bloom if u in (1398, 1401, 1403) else leaf)
        if u in (1398, 1399, 1402):
            b.set(u, 74, 1013, bloom)
        if trail <= 74:
            b.fill(u, trail, 1015, u, 74, 1015, leaf)
            b.set(u, trail, 1015, bloom)
    for u in (1398, 1402):
        b.fill(u, 69, 1013, u, 71, 1013, 'oak_fence')
        b.set(u, 69, 1012, leaf)
        b.set(u+1, 69, 1012, bloom)
        b.set(u+1, 71, 1013, bloom)
    b.fill(1400, 69, 985, 1400, 76, 985, 'oak_log')
    b.fill(1399, 74, 985, 1401, 74, 985, 'oak_log[axis=x]')
    b.fill(1400, 76, 984, 1400, 76, 986, 'oak_log[axis=z]')
    for a, h, k, rad in ((1398, 75, 985, 2), (1402, 75, 985, 2),
                          (1400, 77, 983, 3), (1400, 77, 987, 2), (1400, 78, 985, 3)):
        for i in range(-rad, rad+1):
            for j in range(-rad, rad+1):
                if i*i+j*j <= rad*rad+1 and not b.get(a+i, h, k+j):
                    b.set(a+i, h, k+j, 'oak_leaves[persistent=true]')
    # 东廊外临水石脚，保留可走窄沿与下廊半磴。
    b.fill(1411, 65, 969, 1411, 65, 1013, 'andesite')
    b.fill(1411, 66, 969, 1411, 67, 1013, 'stone_bricks')
    b.fill(1411, 68, 969, 1411, 68, 1013, 'polished_andesite')


def fengle_south187(A, low, ox=0, oz=0, book=None):
    """待岸坡完成再收丰乐轩南台。样1081、绢本水木明瑟。既有水线与亭下实台均不动。"""
    from blockstates import sid, string
    edits = {}

    def put(x, y, z, before, new):
        pt = x, y, z
        assert pt not in edits
        old = int(A[z-oz, y-low, x-ox])
        if old == sid(new):
            return
        if old != sid(before):
            raise ValueError(('丰乐轩南台或廊檐已变', pt, string(old)))
        edits[pt] = old, int(sid(new))

    # 西山脚石列在土岸之内。西阶下行者沿原岸折东，落一半石便接台下窄沿。
    grass = 'grass_block[snowy=false]'
    cut = 'polished_andesite'
    half = 'smooth_stone_slab'
    for z, toe, top in ((1015, 'andesite', 'tuff'), (1016, 'tuff', 'andesite'),
                        (1017, 'andesite', 'mossy_cobblestone')):
        put(1379, 65, z, 'dirt', toe)
        put(1379, 66, z, 'dirt', top)
    put(1379, 67, 1015, 'moss_block', 'mossy_cobblestone')
    put(1379, 67, 1017, grass, 'tuff')
    put(1379, 68, 1015, 'air', 'andesite_slab')
    put(1380, 67, 1017, grass, 'andesite')
    for x, z in ((1378, 1014), (1378, 1015), (1380, 1017)):
        put(x, 65, z, 'dirt', 'andesite')
        put(x, 66, z, 'dirt', 'tuff' if x == 1378 else 'andesite')
    for z in (1015, 1016):
        put(1380, 68, z, grass, cut)

    # 轩南长台落水。原砌体外表又被两道土肩盖住，顺现有两次转角收口。
    # 仅换露边，不把山石交给自动补岸。下为落水石，上沿压条与旧石带齐。
    rim = ('stone', 'cobblestone', 'stone', 'stone', 'tuff', 'moss_block', 'andesite',
           'stone', 'coarse_dirt', 'gravel', 'moss_block', 'gravel', 'mossy_cobblestone',
           'moss_block', grass, grass)
    for x, top in enumerate(rim, 1381):
        put(x, 65, 1018, 'dirt', 'andesite')
        put(x, 66, 1018, 'dirt', 'stone_bricks')
        put(x, 67, 1018, top, cut)
        if x in (1381, 1396):
            put(x, 67, 1017, 'gravel' if x == 1381 else grass, 'stone_bricks')
            put(x, 68, 1017, 'air', half)
        else:
            put(x, 68, 1017, {1388:'tuff', 1393:'andesite'}.get(x, grass), half)
    for x, z in ((1397, 1017), (1398, 1017), (1398, 1016)):
        put(x, 65, z, 'dirt', 'andesite')
        put(x, 66, z, 'dirt', 'stone_bricks')
        put(x, 67, z, 'tuff', cut)
    put(1397, 68, 1016, grass, half)

    # 绢本轩南山面，灰裙下见暖色窄带，窗两侧有短梆。窗下石沿不设突出门槛。
    # 西廊的两格敞口不封。花影下是接到长廊柱脚的粉墙，保留墙头。
    for x in range(1385, 1395):
        put(x, 69, 1014, 'smooth_stone', 'cut_sandstone')
        if x != 1393:
            put(x, 70, 1013, 'stone_bricks', 'deepslate_bricks')
    for x in (1386, 1390):
        put(x, 72, 1014, 'air', 'dark_oak_trapdoor[facing=south,open=true]')
    for x in range(1396, 1406):
        put(x, 70, 1014, 'white_terracotta', 'light_gray_terracotta')
    put(1396, 70, 1013, 'white_terracotta', 'light_gray_terracotta')

    # 廊肘在三间之外。南檐比方室低，西端出挑约半个柱距，端瓦微翘。
    # 不盖高檐，不碰 ledge179 已修的台帮、抬枋和方室正窗。
    for x in range(1405, 1422):
        put(x, 75, 1024, 'air', 'deepslate_tile_slab')
    for z in range(1019, 1025):
        put(1404, 75, z, 'air', 'deepslate_tiles' if z >= 1023 else 'deepslate_tile_slab')
    put(1404, 76, 1024, 'air', 'deepslate_tile_slab')
    for x in (1406, 1410, 1414, 1418):
        put(x, 74, 1024, 'air', 'dark_oak_slab[type=top]')
    put(1404, 74, 1022, 'air', 'dark_oak_slab[type=top]')
    put(1404, 74, 1023, 'air', 'dark_oak_slab[type=top]')

    for (x, y, z), (old, new) in edits.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(edits)


def _fishing_hall(b):
    """样1081。东长廊向南越过轩的南山，折东三间，尽端一间方室，南面连窗。"""
    from voxel import B
    # 图39的廊肘三面见水。保留原池，南廊伸出原岸，不让按柱脚推算的地面填回池内。
    b.water(1420, 1004, 1440, 1024)
    # 堂东池边与南折廊之间图中通水，去原矩形土舌。西沿仍留一格窄岸和既有登廊阶。
    b.water(1412, 1004, 1419, 1013)
    b.water(1403, 1014, 1419, 1024)
    # 保留原水面，廊台下部外伸两格内不因靠近柱脚而回填。
    b.water(1403, 1013, 1403, 1013)
    b.water(1403, 1025, 1442, 1026)
    b.water(1441, 1024, 1442, 1024)
    # 绢本和水粉本都画到水面的连续台壁，包石齐南沿。水底无剖样，按池床下限封基。
    # 方室收至八格，廊南墙与方室南面齐。廊肘内池水直抵墙根。
    edges = set()
    for l, n, r, s in ((1405, 1014, 1411, 1024), (1411, 1017, 1420, 1024),
                       (1420, 1012, 1432, 1024)):
        edges.update((u, k) for u in range(l, r+1) for k in range(n, s+1))
    for u, k in sorted(edges):
        rim = any((u+i, k+j) not in edges for i,j in ((-1,0),(1,0),(0,-1),(0,1)))
        b.fill(u, 61, k, u, 67, k, 'stone_bricks' if rim else 'stone')
        if rim:
            b.set(u, 65, k, 'andesite')
            b.set(u, 67, k, 'polished_andesite')
        b.set(u, 68, k, 'stone_bricks' if rim else 'polished_andesite')
    gallery(b, 1408, 69, 1012, 1408, 1020, width=5, tile='gray')
    gallery(b, 1408, 69, 1020, 1422, 1020, width=5, tile='gray')
    # 两路拐角加方头。先取走通用廊柱、横梁，再合北来檐线，内角通行。
    b.fill(1406, 69, 1010, 1410, 69, 1022, 'stone_bricks')
    b.fill(1406, 70, 1010, 1410, 74, 1022, 'air')
    b.fill(1411, 70, 1018, 1422, 74, 1022, 'air')
    for u in (1406, 1407):
        for k in (1021, 1022):
            b.set(u, 75, k, 'deepslate_tiles')
            b.set(u, 76, k, 'deepslate_tile_slab')
        b.set(u, 75, 1023, 'deepslate_tile_slab')
    for k in (1021, 1022):
        b.set(1405, 75, k, 'deepslate_tile_slab')
    # 轩东临庭一面的柱窗与南折三间相接。两侧连窗只分格，不另加题额。
    def sash(u, k, post, axis, j):
        b.set(u, 74, k, 'dark_oak_log[axis=' + axis + ']')
        if post:
            b.set(u, 70, k, 'smooth_stone')
            b.fill(u, 71, k, u, 73, k, 'stripped_mangrove_log')
            return
        b.set(u, 70, k, 'dark_oak_planks')
        # 绢本二十二景，南窗连列，东长廊在转角前也分上下格。
        # 透片相接，横棂独列。外檐下的暗带仍在窗外，不横断通透的扇心。
        centre = j % 4 == 0
        tint = 'brown' if centre and k == 1022 else ('yellow' if j % 2 else 'light_gray')
        b.fill(u, 71, k, u, 72, k, tint + '_stained_glass_pane')
        b.set(u, 73, k, 'dark_oak_fence' if centre else 'mangrove_fence')
    for k in range(1010, 1023):
        for u in (1406, 1410):
            if u==1410 and k>1018:
                continue
            sash(u, k, k in (1010, 1014, 1018, 1022), 'z', k)
        if k in (1010, 1014, 1018, 1022):
            b.fill(1406, 74, k, 1410, 74, k, 'dark_oak_log[axis=x]')
    # 端头的三片槛窗封住南向折角。绢本可见方室西侧的连续窗列。
    for u in (1407, 1408, 1409):
        sash(u, 1022, False, 'x', u)
    for u in range(1410, 1423):
        for k in (1018, 1022):
            sash(u, k, u in (1410, 1414, 1418, 1422), 'x', u)
        if u in (1410, 1414, 1418):
            b.fill(u, 74, 1018, u, 74, 1022, 'dark_oak_log[axis=z]')
    # 样1081，纵廊外角与横廊三间分读。南侧压边到西角折回，齐原有两路瓦行。
    b.set(1405, 75, 1023, 'deepslate_tile_slab')
    b.fill(1405, 74, 1018, 1405, 74, 1023, 'warped_slab[type=top]')
    for k in (1018, 1022):
        b.set(1405, 73, k, 'dark_oak_stairs[facing=east,half=top]')
    # 两道眉枋取自绢本南面深浅分色，连窗前出细挑檐。
    for u in range(1406, 1422):
        b.set(u, 74, 1023, 'warped_slab[type=top]')
        if (u-1406)%4==0:
            b.set(u, 73, 1023, 'dark_oak_stairs[facing=north,half=top]')
    b.set(1411, 69, 1009, 'stone_brick_slab')
    b.set(1408, 73, 1014, 'lantern[hanging=true]')
    b.set(1414, 73, 1020, 'lantern[hanging=true]')

    # 图39南面通折廊，室身向北凸出。绢本南头连槛，入口只从西侧廊内开。
    x, z = 1426, 1018
    b.fill(x-5, 69, z-5, x+5, 69, z+5, 'smooth_stone')
    b.fill(x-4, 69, z-4, x+4, 69, z+4, 'spruce_planks')
    for sign in (-1, 1):
        for i in range(-4, 5):
            for side in (0, 1):
                u, k = (x+4*sign, z+i) if side else (x+i, z+4*sign)
                if side and sign<0 and 0<i<4:
                    b.fill(u, 70, k, u, 73, k, 'air')
                    b.set(u, 74, k, 'dark_oak_log[axis=z]')
                    continue
                if abs(i)==4 or (side and sign<0 and i==0):
                    b.set(u, 70, k, 'smooth_stone')
                    b.fill(u, 71, k, u, 75, k, 'stripped_mangrove_log')
                    continue
                b.set(u, 75, k, 'dark_oak_log[axis=' + ('z' if side else 'x') + ']')
                b.set(u, 74, k, 'warped_planks')
                b.set(u, 70, k, 'stone_bricks')
                b.set(u, 73, k, 'dark_oak_fence' if not i else 'mangrove_fence')
                # 绢本见南面长窗、东面槛下红格。南面中央用一道暗缝分两组。
                if not side and sign > 0:
                    b.set(u, 70, k, 'dark_oak_planks')
                if side and sign > 0:
                    b.set(u, 70, k, 'dark_oak_planks')
                    b.set(u+1, 70, k, 'mangrove_trapdoor[open=true,facing=east]')
                if side and sign > 0 and -1 <= i <= 1:
                    # 保留向长洲的三格开窗。取支起的姿态，未设水门。
                    b.set(u+1, 73, k, 'dark_oak_trapdoor[half=top,facing=east]')
                else:
                    tint = 'brown' if i == 0 else ('light_gray' if i%2 else 'yellow')
                    b.fill(u, 71, k, u, 72, k, tint + '_stained_glass_pane')
        b.fill(x+sign*2, 75, z-4, x+sign*2, 75, z+4, 'spruce_log[axis=z]')
        b.fill(x-4, 75, z+sign*2, x+4, 75, z+sign*2, 'spruce_log[axis=x]')
        b.set(x+sign*2, 74, z-2, 'lantern[hanging=true]')
    # 北窗下的坐槛仅作游憩提示。全留南侧一进看折廊窗和东岸池面。
    b.fill(x-2, 70, z-3, x+2, 70, z-3, 'dark_oak_slab')
    b.fill(x-1, 75, z-1, x+1, 75, z+1, 'stripped_spruce_log[axis=x]')
    b.set(x, 75, z, 'chiseled_sandstone')
    # 只取卷棚歇山上部。方室比折廊高一层檩，南向山花，西面跨到短廊上。
    a = B()
    hall(a, x, 69, z, 9, 9, bays=1, roof='juan_xie', style='garden', facing='e',
         base=1, h=7, overhang=2, interior=False)
    for (u, y, k), mat in a.blocks.items():
        if y>=76 or (y==75 and (abs(u-x)>4 or abs(k-z)>4)):
            if mat!='air' and not (u<x-4 and 1018<=k<=1022 and y==75):
                b.set(u, y, k, mat)
    for sign in (-1, 1):
        for i in (-4, 0, 4):
            b.set(x+sign*5, 75, z+i, 'dark_oak_log[axis=x]')
            b.set(x+i, 75, z+sign*5, 'dark_oak_log[axis=z]')

    # 低廊到此收头。南面方室眉枋升一格，绕向东面。出头木、端柱、入室口不动。
    for i in range(-4, 5):
        for u, k, face in ((x+i, z+5, 'north'), (x+5, z+i, 'west')):
            if abs(i) in (0, 4):
                b.set(u, 74, k, 'dark_oak_stairs[half=top,facing='+face+']')
            elif b.get(u, 75, k) in ('air', None):
                b.set(u, 75, k, 'warped_slab[type=top]')
    b.set(1431, 75, 1023, 'warped_slab[type=top]')

    # 绢本第二十二景，南面低廊座薄，方室座厚，中段夹暖色面，浅带绕东角。
    # 高差沿用原半格。只换外皮，不增加台面宽度，不动池水和水下连续基础。
    b.fill(1406, 69, 1023, 1420, 69, 1023, 'smooth_stone_slab')
    for u in range(1405, 1433):
        b.set(u, 68, 1024, 'polished_diorite')
        b.set(u, 67, 1024, 'stone_bricks')
    b.fill(1432, 68, 1013, 1432, 68, 1023, 'polished_diorite')
    for i in range(-4, 5):
        stone = 'cut_sandstone' if abs(i) != 4 else 'smooth_stone'
        b.set(x+i, 69, z+5, stone)
        b.set(x+5, 69, z+i, stone)


def _shuimu_channel_banks(b):
    """样030-1、1081。东西两岸从台下接续，东次间过溪，板缝下稍让水。"""
    # 保留通溪原宽及十五桩，不再由通用水榭把西座、明间下全部凿成方池。
    # 石岸内侧随板口退一至二格。榭下不可见的岸折、材质和高度属推拟。
    for z in range(956, 973):
        d = abs(z - 964)
        edge = 1507 if d <= 1 else 1508 if d <= 3 else 1509
        b.land(1488, z, edge - 1, z)
        if edge < 1509:
            b.water(edge, z, 1508, z)
        east=1513 if z<=959 else 1514
        b.land(east,z,1520,z)
        for x, face in ((edge - 1, 'west'), (east, 'east')):
            # 石脚随床入土；后收半级露石缝，梁下不砌通长齐墙。
            k = (x + 3*z) % 7
            b.fill(x, 64, z, x, 65, z, 'tuff' if k in (1, 2, 5) else 'andesite')
            b.set(x, 66, z, ('stone', 'tuff', 'tuff', 'andesite', 'stone',
                             'mossy_cobblestone', 'andesite')[k])
            b.set(x, 67, z, 'andesite_stairs[half=top,facing=' + face + ']'
                  if k in (0, 4) else 'tuff' if k in (1, 3, 6) else 'stone')
    for x in range(1489, 1520, 7):
        for z in (957, 964, 971):
            b.fill(x, 61, z, x, 67, z, 'stripped_spruce_log')
    b.fill(1488, 68, 956, 1520, 68, 972, 'dark_oak_planks')
    # 北额低脚位东边原有半级。西边顺原坡补半级，原脚位及东西旧路不挪。
    b.set(1501, 68, 947, 'gravel')
    b.set(1502, 68, 947, 'andesite')
    b.set(1503, 68, 947, 'andesite_slab')
    b.set(1503, 68, 948, 'tuff')
    b.set(1504, 68, 948, 'andesite')


def _fengle_islet149(b):
    """样1081与样1203。长洲北头三间、北折廊和廊后小格。屋名未定。"""
    from voxel import B

    beam = 'dark_oak_log[axis=x]'
    cross = 'dark_oak_log[axis=z]'
    green = 'stripped_warped_stem'
    red = 'stripped_mangrove_log'
    frame = 'stripped_mangrove_log[axis=z]'
    stone = 'polished_andesite'
    glass = 'light_gray_stained_glass_pane'
    plaster = 'white_terracotta'
    # 西半幅原为整片畦。撤屋身下的一道含水畦槽，东两道与洲南低岸均留。
    b.fill(1444,68,964,1461,68,988,'coarse_dirt')
    b.fill(1444,69,965,1461,69,987,'air')
    # 洲西、北岸只贴岸内第一列，保持沟宽与原来的水面高程。
    for x,z in ([(i,968) for i in range(1412,1442)] +
                [(1441,j) for j in range(969,986)]):
        b.set(x,65,z,'andesite')
        b.fill(x,66,z,x,67,z,'stone_bricks')
        b.set(x,68,z,stone)
    # 南山下留石脚，包岸至台帮收头。出旧低滩的一边仍退成半阶。
    b.fill(1442,68,969,1442,68,985,'andesite')
    b.fill(1442,67,985,1444,67,985,'stone_bricks')
    b.fill(1442,68,985,1444,68,985,stone)
    b.set(1441,68,986,'andesite_slab')
    # 三间外檐与内柱。绢本二十二南山粉墙、灰裙，东向退扇，檐廊两侧分列。
    b.fill(1445,69,969,1459,69,985,stone)
    b.fill(1448,69,970,1456,69,984,'spruce_planks')
    for z in (969,974,980,985):
        b.fill(1445,75,z,1459,75,z,beam)
        for x in (1445,1447,1457,1459):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,green)
    for z in (969,985):
        b.fill(1447,70,z,1457,71,z,'stone_bricks')
        b.fill(1447,72,z,1457,74,z,plaster)
        b.fill(1447,75,z,1457,75,z,beam)
        for x in range(1448,1457):
            b.fill(x,76,z,x,76+min(3,(5-abs(x-1452))//2),z,plaster)
    for x in (1445,1459):
        face = 'east' if x==1445 else 'west'
        b.fill(x,75,969,x,75,985,cross)
        for z in (969,974,980,985):
            b.set(x,74,z,'dark_prismarine')
            b.set(x-1 if x==1445 else x+1,75,z,'warped_stairs[half=top,facing='+face+']')
            for k in (z-1,z+1):
                if 969<k<985:
                    b.set(x,74,k,'dark_oak_stairs[half=top,facing='+('south' if k<z else 'north')+']')
    # 东向明间供出入，西面临水保留连续窗。西侧外廊可由北折廊直接走到南端。
    for x in (1447,1457):
        b.fill(x,75,970,x,75,984,cross)
        for z in range(970,985):
            if z in (974,980):
                continue
            b.set(x,74,z,'warped_planks')
            if x==1457 and 976<=z<=978:
                b.set(x,74,z,frame)
                continue
            b.set(x,70,z,'stone_bricks')
            if z in (975,979):
                b.fill(x,71,z,x,73,z,red)
            else:
                b.set(x,71,z,frame)
                b.set(x,72,z,glass)
                b.set(x,73,z,'yellow_stained_glass_pane')
        for z in (972,982):
            b.set(x,73,z,'spruce_fence')
    for z in (975,979):
        b.set(1456,70,z,'dark_oak_trapdoor[facing=west,open=true]')
        b.fill(1456,71,z,1456,73,z,'mangrove_trapdoor[facing=west,open=true]')
    for z in (972,982):
        # 灯梁两端各接至通长枋内侧，不使三短木悬在堂中。
        b.fill(1448,75,z,1456,75,z,beam)
        b.set(1452,74,z,'lantern[hanging=true]')
    for x,z in ((1448,972),(1448,982)):
        b.fill(x,70,z-1,x,70,z+1,'spruce_slab')
    # 屋盖顺长向，南山不起额。东、西檐下各留一列通行和侧阶。
    roof = B()
    hall(roof,1452,69,977,17,15,bays=3,style='garden',facing='e',roof='juan',
         base=1,h=7,overhang=2,interior=False)
    for (x,y,z),material in roof.blocks.items():
        if y>=76 and material!='air':
            b.set(x,y,z,material)
    for x,face in ((1444,'east'),(1460,'west')):
        b.fill(x,69,976,x,69,978,'polished_andesite_stairs[facing='+face+']')
    b.fill(1461,68,967,1461,68,987,'andesite')
    b.fill(1444,68,986,1460,68,987,'andesite')
    # 以既有陆脊收北折廊，不架过水桥。东西两岸纵向行走线与中间横路留透。
    b.fill(1410,68,964,1460,68,967,'smooth_stone')
    b.fill(1442,68,968,1460,68,968,stone)
    for x in (1446,1458):
        b.set(x,69,968,'polished_andesite_stairs[facing=south]')
    for x in range(1409,1461):
        for z in (964,968):
            if x<=1410 and z==968:
                continue
            b.set(x,73,z,cross if x in (1409,1460) else beam)
            b.set(x,74,z,'dark_prismarine')
        for z in range(963,970):
            edge = abs(z-966)
            if x<1412 and z>=968:
                continue
            if edge==3:
                b.set(x,75,z,'deepslate_tile_slab')
            elif edge==2:
                b.set(x,75,z,'deepslate_tiles')
            else:
                b.set(x,75,z,'dark_oak_log[axis=x]')
                b.set(x,76,z,'deepslate_tile_slab' if edge else 'deepslate_tiles')
    b.set(1409,69,964,stone)
    b.fill(1409,70,964,1409,72,964,red)
    b.fill(1409,73,964,1409,73,966,cross)
    b.fill(1409,68,964,1409,68,966,'smooth_stone')
    for x in (1412,1417,1422,1427,1432,1437,1442,1445,1452,1459):
        b.fill(x,74,964,x,74,968,cross)
        for z in (964,968):
            b.set(x,69,z,stone)
            b.fill(x,70,z,x,72,z,red)
            b.set(x,73,z,'dark_prismarine')
    for x in range(1413,1442):
        if (x-1412)%5:
            b.set(x,69,968,'mangrove_planks')
            b.set(x,72,968,'spruce_fence')
            if (x-1412)%5 in (1,4):
                b.set(x,70,968,'mangrove_fence')
    for x in (1422,1437,1452):
        b.set(x,73,966,'lantern[hanging=true]')
    # 廊西头北侧数格长短不一。小屋两段坐北朝南，隔断止于明柱，不定用途。
    b.fill(1413,68,955,1423,68,963,'stone_bricks')
    b.fill(1414,68,963,1422,68,963,stone)
    b.fill(1413,69,955,1423,69,961,stone)
    b.fill(1414,69,956,1422,69,960,'spruce_planks')
    for x in (1413,1423):
        b.fill(x,70,955,x,75,961,plaster)
        b.fill(x,70,955,x,70,961,'stone_bricks')
        b.fill(x,76,956,x,76,960,cross)
    for z in (955,961):
        b.fill(1413,70,z,1423,73,z,plaster)
        b.fill(1413,70,z,1423,70,z,'stone_bricks')
        b.fill(1413,74,z,1423,74,z,beam)
        for x in (1413,1419,1423):
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
    b.fill(1415,70,961,1417,73,961,'air')
    b.fill(1415,69,962,1417,69,962,'polished_andesite_stairs[facing=north]')
    b.fill(1420,71,961,1422,72,961,glass)
    b.fill(1419,74,956,1419,74,960,cross)
    b.fill(1419,70,956,1419,73,957,'spruce_planks')
    b.set(1419,73,958,'lantern[hanging=true]')
    for z in range(954,963):
        r = 4-abs(z-958)
        y = 75+r//2
        if y>75:
            b.fill(1413,75,z,1423,y-1,z,beam)
        b.fill(1412,y,z,1424,y,z,'deepslate_tiles' if r%2 else 'deepslate_tile_slab')
        for x in (1412,1424):
            b.set(x,y,z,'polished_deepslate' if r%2 else 'polished_deepslate_slab')
    # 绢本山墙前花木一高一低。用两种浅深叶色记位置，不据画面判品种和末年存续。
    _bank_tree(b,1451,68,993,[
        [(0,4,0),(-1,7,0),(-3,10,-1),(2,2,2)],
        [(0,4,0),(-1,7,0),(0,13,0),(2,2,2)],
        [(0,4,0),(2,8,1),(3,10,1),(2,2,2)],
        [(0,4,0),(1,7,-2),(2,2,2)]],trunk='oak_log')
    for x in range(1446,1457):
        for z in range(989,997):
            for y in range(74,85):
                if b.get(x,y,z)=='oak_leaves[persistent=true]':
                    b.set(x,y,z,'birch_leaves[persistent=true]')
    _bank_tree(b,1445,68,999,[
        [(0,2,0),(-1,5,0),(1,2,2)],[(0,2,0),(1,6,-1),(2,2,2)],
        [(0,2,0),(2,4,1),(2,1,2)]],flower=True,trunk='oak_log')


def _water_fan(b):
    # 样1081和样1203互校。东侧三间水榭跨溪，西向五间丰乐轩南出钓鱼矶。
    _land(b, 408, 513, 439, 525)
    _land(b, 411, 525, 424, 530)
    _land(b, 408, 531, 416, 541)
    _hall(b, 424, 518, 35, 15, 5, 'study', roof='juan')
    _hall(b, 416, 523, 19, 11, 3, 'service', 'e', roof='gable')
    _col(b, (416, 525), (423, 525), (423, 520))
    _col(b, (412, 525), (412, 530), (416, 530), (416, 541))
    _hall(b, 411, 537, 35, 15, 5, 'garden', 'w', roof='juan', interior=False)
    _fengle_return(b)
    _fishing_hall(b)
    _water(b, 417, 530.25, 424, 538.75)
    # 样1081及样1203中，东岸北端向西接廊肘。原柱础不动，内角一格半阶为折转高差推配。
    b.set(1409, 69, 967, 'stone_brick_slab')
    # 样1081对岸长洲与咸丰末样1203相合，三间以南为实地。撤内凿方池，洲外水界不动。
    # 洲西低滩循岸收向原北路。下两格的露石和退坡按方块行走推拟，不另立码头。
    # 低滩沿岸缓转，留足两步宽，至露石收窄。西界在原干岸，水面不动。
    b.land(1443, 991, 1443, 995, 66)
    b.land(1441, 994, 1442, 1013, 66)
    b.land(1443, 1013, 1449, 1013, 66)
    b.land(1449, 1014, 1449, 1014, 66)
    b.set(1443, 68, 990, 'andesite_stairs[facing=north]')
    b.set(1443, 67, 991, 'andesite_stairs[facing=north]')
    b.set(1443, 68, 992, 'air')
    b.fill(1443, 67, 992, 1443, 67, 994, 'air')
    _path(b, (432, 512), (431, 520), (428, 525), (424, 525))
    _bridge(b, 432, 503, 432, 512, 7, 2, True)
    _path(b, (432, 503), (433, 502))
    _fields(b, 425, 529, 434, 535)
    _path(b, (428, 525), (434, 525), (437, 524), (440, 526))
    # 台下引溪按东次间宽取格，出南桥后再沿旧沟缓放。上游北池外缘及南汊保留。
    b.water(1509,904,1518,940)
    for a,c,end in ((941,942,1517),(943,944,1516),(945,946,1515),
                    (947,949,1514),(950,952,1513),(953,959,1512),
                    (960,990,1513),(991,992,1514),(993,994,1515),
                    (995,996,1516),(997,998,1517),(999,1004,1518)):
        b.water(1509,a,end,c)
    _shuimu_channel_banks(b)
    x, z = P(440, 529)
    # 样030-1，三间各一丈，进深一丈四尺，通围廊深四尺。
    _hall(b, 440, 529, 25, 15, 3, 'garden', roof='xie', h=8, interior=False)
    b.fill(x - 12, 70, z - 7, x + 12, 75, z + 7, 'air')
    for s in (-1, 1):
        for i in (-12, -9, -3, 3, 9, 12):
            b.fill(x + i, 70, z + 7 * s, x + i, 76, z + 7 * s, 'stripped_mangrove_log')
            b.set(x + i, 70, z + 7 * s, 'polished_andesite')
        for i in (-9, -3, 3, 9):
            b.fill(x + i, 70, z + 4 * s, x + i, 76, z + 4 * s, 'stripped_dark_oak_log')
        for i in (-4, 4):
            b.fill(x + 12 * s, 70, z + i, x + 12 * s, 76, z + i, 'stripped_mangrove_log')
        b.fill(x - 9, 76, z + 4 * s, x + 9, 76, z + 4 * s, 'spruce_log[axis=x]')
        b.fill(x + 9 * s, 76, z - 4, x + 9 * s, 76, z + 4, 'spruce_log[axis=z]')
        b.fill(x + 2 * s, 70, z + 4, x + 2 * s, 74, z + 4, 'spruce_fence')
    b.fill(x - 2, 70, z - 4, x + 2, 71, z - 4, 'dark_oak_planks')
    b.fill(x - 2, 72, z - 4, x + 2, 75, z - 4, 'gray_stained_glass_pane')
    _tablet(b, x, 75, z + 7, '水木明瑟')
    # 样030-1落地罩与八字围屏。门心贯通三间，西侧不取红线展入围廊的加床方案。
    for s in (-1, 1):
        a = x + 3 * s
        b.fill(a, 75, z - 3, a, 75, z + 3, 'dark_oak_log[axis=z]')
        for j in (-3, 3):
            b.fill(a, 70, z + j, a, 74, z + j, 'dark_oak_fence')
            b.set(a, 74, z + (2 if j > 0 else -2), 'dark_oak_stairs[half=top,facing='
                  + ('south' if j > 0 else 'north') + ']')
    a = x - 9
    b.fill(a, 70, z - 2, a, 73, z + 2, 'stripped_dark_oak_log')
    b.fill(a, 74, z - 2, a, 74, z + 2, 'dark_oak_slab')
    for j in (-1, 0, 1):
        b.fill(a, 71, z + j, a, 73, z + j, 'stripped_birch_log' if j else 'yellow_terracotta')
        b.set(a + 1, 70, z + j, 'dark_oak_planks')
        b.set(a + 1, 71, z + j, 'yellow_carpet')
    b.set(a + 2, 70, z, 'dark_oak_slab')
    for s in (-1, 1):
        # 两翼随柱网向前收一格。
        b.fill(a + 1, 70, z + 3*s, a + 1, 73, z + 3*s, 'stripped_dark_oak_log')
        b.fill(a + 1, 71, z + 3*s, a + 1, 72, z + 3*s, 'stripped_birch_log')
        b.fill(a + 1, 73, z + 2*s, a + 1, 73, z + 3*s, 'dark_oak_log[axis=z]')
        b.set(a + 1, 70, z + 2*s, 'dark_oak_planks')
        b.set(a + 1, 71, z + 2*s, 'flower_pot')
    # 样030-1的两面额。北额保持原题，室内东西缝罩下不设门槛。
    _tablet(b, x, 75, z - 7, '一溪清水引風涼', north=True)
    for s in (-1, 1):
        t = z + 4*s
        b.fill(x - 2, 75, t, x + 2, 75, t, 'dark_oak_log[axis=x]')
        b.fill(x - 1, 74, t, x + 1, 74, t, 'spruce_fence')
        b.fill(x + 3*s, 76, z - 3, x + 3*s, 76, z + 3, 'spruce_log[axis=z]')
        for j in (-2, 2):
            b.set(x + j, 74, t, 'spruce_stairs[half=top,facing='
                  + ('west' if j < 0 else 'east') + ']')
        b.fill(x + 3*s, 74, z - 1, x + 3*s, 74, z + 1, 'spruce_trapdoor[half=top,facing=east]')
        # 八字屏细木收边。座前留出看扇的一线，侧几仍在原位。
        b.set(x - 9, 73, z + s, 'mangrove_planks')
        b.set(x - 9, 71, z + 2*s, 'dark_oak_planks')
        b.set(x - 8, 74, z + 3*s, 'dark_oak_slab')
        b.set(x - 8, 71, z + s, 'dark_oak_stairs[facing=west]')
    b.set(x - 9, 72, z, 'stripped_birch_log')
    b.set(x - 9, 73, z, 'yellow_terracotta')
    # 样030-1明间前后各画四分。以北面四扇合拢、南面分向两边示意，
    # 启闭并非档案所定。侧窗和罩下留通，不按朱线改设西床。
    for s in (-1, 1):
        a = x + 2*s
        b.fill(a, 72, z-4, a, 73, z-4, 'oak_trapdoor[open=true,facing=north]')
        b.fill(a, 70, z+4, a, 71, z+4, 'spruce_planks')
        b.fill(a, 72, z+4, a, 73, z+4, 'oak_trapdoor[open=true,facing=north]')
        face = 'east' if s < 0 else 'west'
        for h, wood in ((70, 'dark_oak'), (71, 'dark_oak'), (72, 'oak'), (73, 'oak')):
            b.set(a, h, z+5, wood+'_trapdoor[open=true,facing='+face+']')
    b.fill(x, 71, z-4, x, 73, z-4, 'stripped_dark_oak_log')
    for j in (-1, 1):
        b.fill(x+j, 72, z-4, x+j, 73, z-4, 'yellow_stained_glass')
    # 东山内柱之间有两短划，借图36复原视图作三段槛窗。柱外保留通廊。
    # 旧梁灯向内移一格，以让出山面。
    # 窗下实槛，中格低开；不以此断定原始隔扇做法、窗芯或机扇背板。
    for j in range(-3, 4):
        b.set(x+9, 70, z+j, 'stone_bricks')
        if j in (-1, 1):
            b.fill(x+9, 71, z+j, x+9, 75, z+j, 'stripped_dark_oak_log')
        else:
            b.set(x+9, 71, z+j, 'spruce_planks' if j else 'yellow_stained_glass_pane')
            b.set(x+9, 72, z+j, 'yellow_stained_glass_pane')
            b.set(x+9, 73, z+j, 'spruce_fence')
            b.set(x+9, 74, z+j, 'dark_oak_planks')
            b.set(x+9, 75, z+j, 'spruce_log[axis=z]')
    # 样030-1东次间墨点偏西，离西柱约四成间广。板面下不臆造轮轴。
    _feather_fan(b, x + 5, z)
    for s in (-1, 1):
        # 两盏梁下灯供夜览，避开羽缘和两缝落地罩。
        b.set(x + 8, 76, z + 2*s, 'spruce_log[axis=x]')
        b.set(x + 8, 75, z + 2*s, 'chain')
        b.set(x + 8, 74, z + 2*s, 'lantern[hanging=true]')
    _fan_rill(b, x, z)
    _fan_south_path(b)
    _fengle_islet149(b)
    _point(b, '水木明瑟', 437, 524)


def _cunbi_ridge(b):
    """样044-3西侧点线折至亭前。依山石轮廓盘折，标高、坡石和磴路推拟。"""
    # 两条岩脊在亭西错出，中间留盘磴。北脊向西南落，南脊贴小池西汊。
    for x,z,rows in (
        (1198,1107,(
            '.........12322234421',
            '.......1234455686431',
            '....123456677676532.',
            '...246789776854432..',
            '...2456786654211....',
            '...232454321........',
            '...11.1231..........')),
        (1198,1114,(
            '..11.......',
            '..2321.....',
            '.15332.....',
            '.35644321..',
            '.467675421.',
            '.3465676431',
            '..123356543',
            '....112232.')),
        (1213,1116,(
            '....12..',
            '...2432.',
            '..346631',
            '.2357632',
            '1245642.',
            '.13421..')),
        (1208,1123,(
            '...12..',
            '..2342.',
            '.3432..',
            '.221...')),
    ):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=='.':
                    continue
                a,t=x+i,z+j
                for dh in range(int(c)):
                    kind=('tuff','stone','andesite','tuff','mossy_cobblestone','andesite')[(i+2*j+dh//2)%6]
                    if dh==int(c)-1:
                        if (i+j)%3==0:
                            kind='andesite_slab'
                        elif (i+j)%3==1:
                            kind='stone_stairs[facing='+('north' if j>2 else 'west')+']'
                    b.set(a,69+dh,t,kind)
    # 挑出的石檐在路外，留低缝见光。亭西接台后折向南，再绕到西汊以西。
    for x,y,z,d in ((1209,73,1110,'north'),(1207,74,1111,'north'),
                    (1216,72,1117,'south'),(1217,72,1121,'north'),
                    (1206,72,1118,'south'),(1217,70,1122,'north')):
        b.set(x,y,z,'andesite_stairs[facing='+d+',half=top]')
    for x,z,u,v in ((1217,1111,1221,1115),(1210,1114,1216,1115),(1210,1116,1211,1118)):
        b.fill(x,69,z,u,69,v,'tuff')
        b.fill(x,70,z,u,70,v,'andesite')
    for x in (1210,1211):
        b.set(x,69,1119,'tuff')
        b.set(x,70,1119,'stone_stairs[facing=north]')
        b.set(x,69,1120,'andesite_stairs[facing=north]')
    for x,z,u,v in ((1210,1121,1211,1122),(1204,1122,1209,1123),(1204,1124,1205,1125)):
        b.fill(x,68,z,u,68,v,'andesite')


def _cunbi(b):
    """样044-3一签两方，东南方错下约半边。连檐、台基和登亭路线推拟。"""
    # 《多稼轩十景》诗注谓缚竹为亭。以竹节柱、纤栏和编竹檐面示意，
    # 不是两座另有名目的亭。山石应在台脚，不许穿进两方之间的过道。
    squares = ((1222, 1109), (1227, 1111))
    pads = set()
    roof = {}
    for x, z in squares:
        for i in range(-1, 7):
            for j in range(-1, 7):
                p = x+i, z+j
                pads.add(p)
                d = min(i+1, j+1, 6-i, 6-j)
                roof[p] = max(roof.get(p, -1), d)
    # 西方南口外留一块山石平台，地面衔接原池北站位。东面石磴入山路。
    pads.update((u,v) for u in range(1221,1228) for v in range(1116,1119))
    for u,v in sorted(pads):
        b.set(u,69,v,'andesite' if (u+v)%3 else 'tuff')
        b.set(u,70,v,'smooth_stone' if (u,v) in roof else 'andesite')
        b.fill(u,71,v,u,78,v,'air')
    for x, z in squares:
        for i in range(6):
            b.fill(x+i,75,z,x+i,75,z+5,'bamboo_planks' if i in (0,5) else 'bamboo_slab[type=top]')
        for j in (0,5):
            b.fill(x,75,z+j,x+5,75,z+j,'stripped_bamboo_block[axis=x]')
            for i in (0,5):
                u,v = x+i,z+j
                b.set(u,71,v,'polished_andesite')
                b.fill(u,72,v,u,73,v,'bamboo_fence')
                b.set(u,74,v,'bamboo_block')
                for a,c in ((u-1 if not i else u+1,v),(u,v-1 if not j else v+1)):
                    b.set(a,75,c,'spruce_slab[type=top]')
        # 灯为夜览补设。梁下净高三格。
        m = 3 if x==1222 else 2
        b.set(x+m,75,z+2,'bamboo_mosaic')
        b.set(x+m,74,z+2,'lantern[hanging=true]')
    # 西北侧留山路。沿图中石带收成一肩，避免旧石穿亭。
    for i, row in enumerate(('..123223212....','.132223441223..','122321121113231','2312....1122311')):
        for j,n in enumerate(row):
            if n=='.':
                continue
            u,v = 1218+j, 1104+i
            if n!='1':
                b.fill(u,69,v,u,67+int(n),v,'tuff')
            b.set(u,68+int(n),v,'stone' if i==1 else 'andesite_slab')
    # 方框相接处只用一线梁，开放两格横过。北侧、西侧栏避开来路。
    b.fill(1227,75,1109,1227,75,1116,'stripped_bamboo_block[axis=z]')
    for x,z,u,v in ((1223,1109,1226,1109),(1228,1111,1231,1111),
                    (1222,1110,1222,1110),(1222,1113,1222,1113),(1226,1114,1226,1114)):
        b.fill(x,71,z,u,71,v,'bamboo_fence')
    b.fill(1223,71,1110,1225,71,1110,'bamboo_mosaic_slab')
    b.fill(1228,71,1116,1231,71,1116,'bamboo_mosaic_slab')
    for (u,v), d in sorted(roof.items()):
        # 逐层压坡。两块屋面取高者收谷口，四隅用较深竹色。
        if d:
            b.fill(u,76,v,u,75+d,v,'bamboo_mosaic')
        cap = 'spruce_slab' if not d else 'bamboo_mosaic_slab'
        b.set(u,76+d,v,cap)
    for x,z in squares:
        i = 2 if x==1222 else 3
        b.set(x+i,79,z+2,'stripped_bamboo_block')
        b.set(x+i,80,z+2,'spruce_fence')
    b.fill(1235,68,1114,1236,68,1115,'andesite')
    for j in (1114,1115):
        b.set(1234,69,j,'andesite_stairs[facing=west]')
        b.set(1233,70,j,'andesite_stairs[facing=west]')
        b.set(1237,69,j,'stone_brick_stairs[facing=east]')
    for x in range(1221,1225):
        b.set(x,69,1119,'tuff')
        b.set(x,70,1119,'andesite_stairs[facing=north]')
        b.set(x,69,1120,'andesite_stairs[facing=north]')
    _cunbi_ridge(b)
    for i,j,h in ((1220,1116,2),
                  (1226,1119,1),(1227,1119,2),(1228,1118,1),
                  (1231,1118,2),(1232,1118,3),(1233,1118,1),
                  (1232,1119,2),(1233,1119,3),(1234,1119,2)):
        b.fill(i,69,j,i,68+h,j,'tuff' if i%2 else 'andesite')
        b.set(i,69+h,j,'andesite_slab')


def _crystal_turn(b):
    """样044-3水晶域东端，先北两间再转东。短划取窗格，空框只作露地。"""
    # 折廊通行沿 X1232、Z1124，西临北池。台沿出水，不往石池添柱脚。
    # 北侧原山脚回避廊角，石脚保留在水线以下。
    b.fill(1231,69,1123,1234,69,1134,'smooth_stone')
    b.fill(1235,69,1123,1242,69,1125,'stone_bricks')
    b.fill(1231,70,1123,1242,74,1125,'air')
    b.fill(1231,70,1126,1234,74,1134,'air')
    b.fill(1231,70,1135,1232,70,1135,'air')
    # 尽端一间向东，北侧见三道分画。两道与大廊交接的柱留在边线。
    for x in (1231,1234,1239,1242):
        for z in (1123,1125):
            if x==1239 and z==1123:
                continue
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,'stripped_dark_oak_log')
            b.set(x,74,z,'dark_prismarine')
    b.fill(1231,74,1123,1242,74,1123,'dark_oak_log[axis=x]')
    b.fill(1231,74,1125,1242,74,1125,'dark_oak_log[axis=x]')
    b.fill(1239,74,1123,1239,74,1124,'spruce_log[axis=z]')
    b.set(1239,74,1125,'dark_prismarine')
    b.fill(1242,74,1123,1242,74,1125,'spruce_log[axis=z]')
    # 面池二间，每间四分。中留支起一扇，从廊中回望竹亭和西溪石口。
    for x in (1231,1234):
        b.fill(x,74,1123,x,74,1135,'dark_oak_log[axis=z]')
        for z in (1130,1135):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,'stripped_dark_oak_log')
            b.set(x,74,z,'dark_prismarine')
    for z in (1125,1130,1135):
        b.fill(1232,74,z,1233,74,z,'spruce_log[axis=x]')
        b.set(1232,73,z,'spruce_stairs[facing=west,half=top]')
    for z in (1126,1127,1128,1129,1131,1132,1133,1134):
        b.set(1231,70,z,'dark_oak_planks')
        b.set(1231,73,z,'spruce_slab[type=top]')
        if z in (1127,1128,1132,1133):
            b.set(1230,73,z,'spruce_trapdoor[half=bottom,facing=west]')
        else:
            b.set(1231,71,z,'yellow_stained_glass_pane')
            b.set(1231,72,z,'spruce_fence')
        b.set(1234,70,z,'dark_oak_slab')
        b.set(1234,73,z,'dark_oak_fence')
    for x,z in ((1232,1124),(1233,1130)):
        b.set(x,74,z,'spruce_log[axis=x]')
        b.set(x,73,z,'lantern[hanging=true]')
    # 北折入既有长廊，接主屋处从高檐下收口。
    for z in range(1122,1135):
        for x in range(1230,1236):
            b.set(x,75,z,'deepslate_tile_slab' if x in (1230,1235) else 'deepslate_tiles')
            if x in (1232,1233):
                b.set(x,76,z,'polished_deepslate_slab')
    for x in range(1234,1244):
        for z in range(1122,1127):
            if (x<1236 and z>1124) or (1237<=x<=1243 and z<1124):
                continue
            b.set(x,75,z,'deepslate_tile_slab' if z in (1122,1126) else 'deepslate_tiles')
            if z==1124:
                b.set(x,76,z,'polished_deepslate_slab')
    # 样044-3。两竖边(图上约937、1145)之间与临池单间同长。
    # 多稼轩原长廊仍在东侧，接头以原廊边柱内收三格至 X1239。
    # 北沿转角短画单独取作透空格心，东向一间三道分画取四扇。
    for x in (1232,1233):
        b.set(x,70,1123,'dark_oak_planks')
        b.set(x,73,1123,'spruce_slab[type=top]')
    b.fill(1232,71,1123,1232,72,1123,'spruce_fence')
    b.set(1233,71,1123,'white_stained_glass_pane')
    b.set(1233,72,1123,'spruce_fence')
    # 西廊南归的柱头止于转角，北行口保留 X1239 至 1241 三格。
    for x in (1235,1236,1237,1238):
        b.set(x,70,1123,'dark_oak_planks')
        b.set(x,71,1123,'white_stained_glass_pane' if x in (1235,1238) else 'spruce_fence')
        b.set(x,72,1123,'spruce_fence')
        b.set(x,73,1123,'spruce_slab[type=top]')
        b.set(x,70,1125,'dark_oak_slab')
    # 廊东狭院。空框不盖房。南端五格见方，双侧各有内线，以压边石示意。
    b.fill(1235,69,1126,1239,69,1143,'polished_andesite')
    b.fill(1236,69,1126,1238,69,1137,'stone_bricks')
    b.fill(1234,69,1138,1239,69,1138,'smooth_stone')
    b.fill(1234,69,1143,1239,69,1143,'smooth_stone')
    b.fill(1236,69,1139,1237,69,1142,'smooth_stone')
    for x in (1235,1238):
        b.fill(x,69,1139,x,69,1142,'polished_andesite')
        b.fill(x,70,1139,x,70,1142,'andesite_slab')
        for z in (1139,1142):
            b.set(x,70,z,'stone_brick_slab')
    # 随图中东墙线延至山脚。图上未明记门，保留去多稼轩的通口和原路标高。
    for z in range(1126,1148):
        b.set(1239,69,z,'polished_andesite' if z<=1143 else 'stone_bricks')
        if z in (1135,1136,1137):
            b.set(1239,74,z,'dark_oak_log[axis=x]')
            continue
        b.set(1239,70,z,'stone_bricks' if z<=1143 else 'white_terracotta')
        b.fill(1239,71,z,1239,72,z,'white_terracotta')
        b.set(1239,73,z,'deepslate_tile_slab')
    for z in (1134,1138):
        b.fill(1239,71,z,1239,73,z,'stripped_dark_oak_log')
        b.set(1239,74,z,'dark_oak_log[axis=x]')
    b.fill(1239,73,1135,1239,73,1137,'dark_oak_log[axis=z]')
    for x in (1238,1239,1240):
        b.fill(x,75,1134,x,75,1138,'deepslate_tiles' if x==1239 else 'deepslate_tile_slab')
    b.fill(1239,76,1134,1239,76,1138,'polished_deepslate_slab')
    # 墙东原斜路的北端在长廊下，添两格下阶。阶与门帽均为通行推排。
    b.fill(1240,69,1126,1241,69,1126,'stone_brick_stairs[facing=north]')
    b.fill(1240,68,1127,1241,68,1128,'andesite')
    # 东门下连既有斜路。南出沿两道边石中间下阶，留山墙脚回转。
    b.fill(1240,69,1135,1242,69,1137,'polished_andesite')
    b.fill(1243,69,1135,1243,69,1137,'stone_brick_stairs[facing=west]')
    b.fill(1244,68,1135,1246,68,1137,'andesite')
    b.fill(1235,69,1144,1238,69,1144,'stone_brick_stairs[facing=north]')
    b.fill(1235,68,1145,1238,68,1147,'andesite')
    b.fill(1236,68,1148,1237,68,1149,'andesite')
    b.fill(1236,68,1150,1237,68,1151,'coarse_dirt')
    b.fill(1238,68,1151,1240,68,1151,'coarse_dirt')
    # 地样可见墙端擦过山线。顺转折收山，西留屋侧小径，东侧保持敞开。
    for x,z,h in ((1238,1147,70),(1238,1148,71),(1239,1148,72),(1240,1148,70),
                  (1238,1149,70),(1239,1149,70),(1240,1149,69),(1239,1150,69)):
        b.fill(x,69,z,x,h,z,'tuff')
        b.set(x,h,z,'mossy_cobblestone' if (x+z)%3 else 'andesite_slab')


def _crystal_room(b):
    """样044-3 水晶域三间北廊。样1203西侧小室从山墙通入，室名不题。"""
    x, z = P(370, 573)
    def line(i, h, j, u, y, v, m):
        b.fill(x+i, h, z+j, x+u, y, z+v, m)
    def put(i, h, j, m):
        b.set(x+i, h, z+j, m)

    post = 'stripped_dark_oak_log'
    beam = 'dark_oak_log[axis=x]'
    cross = 'dark_oak_log[axis=z]'
    rail = 'dark_oak_planks'
    wall = 'white_terracotta'
    glass = 'white_stained_glass_pane'
    # 保留卷棚屋架和北檐挑木。山墙至后墙明砖脚，后檐不开中门。
    _hall(b, 370, 573, 19, 11, 3, 'garden', 'n', 'juan', h=8, o=2, interior=False)
    line(-9, 70, -5, 9, 75, 5, 'air')
    line(-10, 69, -6, 10, 69, 6, 'polished_andesite')
    line(-9, 69, -5, 9, 69, -3, 'smooth_stone')
    line(-9, 69, -2, 9, 69, 5, 'spruce_planks')
    line(-9, 70, 5, 9, 70, 5, 'stone_bricks')
    line(-9, 71, 5, 9, 75, 5, wall)
    for i in (-9, 9):
        line(i, 70, -2, i, 70, 5, 'stone_bricks')
        line(i, 71, -2, i, 75, 5, wall)
    for j in (-5, -2, 5):
        line(-9, 76, j, 9, 76, j, beam)
        line(-9, 75, j, 9, 75, j, 'dark_prismarine')
        for i in (-9, -3, 3, 9):
            line(i, 70, j, i, 75, j, 'stripped_mangrove_log' if j == -5 else post)
            if j == -5:
                put(i, 70, j, 'polished_andesite')
    # 《圆明园的故事》水晶域匾。额名有据，挂于北廊明间为推定。
    _tablet(b, x, 75, z-5, '水晶域', north=True)
    # 北廊通东侧旧廊，南面收台。西间槛窗、中间长扇、东间圆洞照平面符号转写。
    for j in (-7, 7):
        line(-4, 69, j, 4, 69, j, 'air')
    line(10, 69, -5, 13, 69, -2, 'smooth_stone')
    line(-8, 70, -2, -4, 70, -2, rail)
    line(-8, 71, -2, -4, 73, -2, glass)
    for i in (-8, -4, -2, 2):
        line(i, 70, -2, i, 74, -2, 'spruce_planks')
        line(i, 71, -2, i, 73, -2, 'spruce_fence')
    for i in (-7, -5):
        put(i, 73, -2, 'dark_oak_fence')
    line(-8, 74, -2, 8, 74, -2, beam)
    # 仅取图上椭圆约四成开间的投影，不据此定其原有式样。
    for i in (4, 8):
        line(i, 70, -2, i, 73, -2, rail)
    for i in (5, 7):
        side = 'east' if i == 7 else 'west'
        put(i, 70, -2, 'dark_oak_stairs[facing=' + side + ']')
        put(i, 73, -2, 'dark_oak_stairs[facing=' + side + ',half=top]')
    put(6, 73, -2, 'dark_oak_slab[type=top]')
    put(6, 70, -2, 'dark_oak_slab')
    # 北廊低栏留出西端下池石阶。池东小坐处为推拟。
    for a in (-2, 4):
        line(a, 70, -5, a + 4, 70, -5, 'dark_oak_slab')
        for i in (a, a+4):
            put(i, 70, -5, 'dark_oak_stairs[facing=' + ('west' if i == a else 'east') + ']')
    line(-7, 69, -7, -5, 69, -7, 'stone_brick_stairs[facing=south]')
    line(-7, 69, -6, -5, 69, -5, 'smooth_stone')
    # 东间和明间之间画有隔断。后半留口通行，举头见梁下枋、隔架与望板。
    for a in (-9, -3, 3, 9):
        line(a, 76, -5, a, 76, 5, cross)
        for j, facing in ((-1, 'north'), (4, 'south')):
            put(a, 75, j, 'spruce_stairs[facing=' + facing + ',half=top]')
    for a in (-8, -2, 4):
        line(a, 76, -1, a + 4, 76, 4, 'stripped_spruce_log[axis=x]')
        line(a, 76, 1, a + 4, 76, 1, beam)
        line(a+1, 75, 5, a+3, 75, 5, 'warped_planks')
    line(3, 70, -1, 3, 74, 0, rail)
    line(3, 71, -1, 3, 73, -1, glass)
    line(3, 70, 4, 3, 74, 4, post)
    line(3, 74, 0, 3, 74, 4, cross)
    for j in (1, 3):
        put(3, 73, j, 'dark_oak_stairs[facing=' + ('north' if j == 1 else 'south') + ',half=top]')
    # 仅置矮榻和小案，西墙门至东间不置家具。
    line(5, 70, 4, 8, 70, 4, 'spruce_stairs[facing=south]')
    line(6, 70, 3, 7, 70, 3, 'dark_oak_slab')
    for i in (-7, -5):
        put(i, 70, -1, 'spruce_stairs[facing=' + ('east' if i == -7 else 'west') + ',half=top]')
    put(-6, 70, -1, 'spruce_slab[type=top]')
    put(-6, 71, -1, 'flower_pot')
    # 图51西山留门，墨线在进深中段，约一间面阔的四分之一至三分之一。
    # 两步宽通口与明间后路相对，小室仍不指实题名。不加来历未明的陈设。
    line(-9, 70, 1, -9, 73, 2, 'air')
    line(-9, 74, -1, -9, 74, 4, cross)
    for j in (0, 3):
        line(-9, 70, j, -9, 74, j, post)
        put(-10, 73, j, 'spruce_stairs[facing=east,half=top]')
        put(-8, 73, j, 'spruce_stairs[facing=west,half=top]')
    # 前檐明间墨线分四。两侧以薄板收拢，中留走道。东间南北隔断留中部开口。
    for i in (-2, 2):
        put(i, 70, -2, rail)
        for h in (71, 72, 73):
            put(i, h, -2, 'oak_trapdoor[open=true,facing=south]')
            put(i, h, -1, 'oak_trapdoor[open=true,facing=' + ('east' if i<0 else 'west') + ']')
        put(i, 70, -1, 'dark_oak_trapdoor[open=true,facing=' + ('east' if i<0 else 'west') + ']')
        put(i, 74, -1, 'spruce_stairs[facing=north,half=top]')
    for j in (0, 4):
        line(3, 70, j, 3, 73, j, post)
        put(3, 73, j, 'spruce_planks')
    line(3, 70, 3, 3, 73, 3, 'spruce_fence')
    put(3, 70, 3, rail)
    put(3, 73, 3, post)
    put(3, 73, 2, 'spruce_stairs[half=top,facing=south]')
    # 单间附屋较主屋收矮，从西山墙门进入。北窗低槛看石池，西面留小方窗。
    line(-16, 69, -3, -10, 69, 6, 'polished_andesite')
    line(-15, 69, -2, -10, 69, 5, 'spruce_planks')
    for j in (-2, 5):
        line(-15, 70, j, -10, 70, j, 'stone_bricks')
        line(-15, 71, j, -10, 74, j, wall)
        line(-15, 75, j, -10, 75, j, beam)
        line(-15, 70, j, -15, 74, j, post)
    line(-15, 70, -1, -15, 70, 4, 'stone_bricks')
    line(-15, 71, -1, -15, 74, 4, wall)
    line(-15, 72, 0, -15, 73, 2, glass)
    put(-15, 73, 1, 'spruce_fence')
    line(-14, 70, -2, -10, 70, -2, rail)
    line(-14, 71, -2, -10, 73, -2, 'air')
    for a in (-14, -10):
        line(a, 71, -2, a, 73, -2, 'spruce_fence')
    line(-14, 74, -2, -10, 74, -2, beam)
    line(-14, 74, -3, -10, 74, -3, 'spruce_trapdoor[facing=north,half=top]')
    line(-15, 75, -1, -10, 75, 4, 'stripped_spruce_log[axis=x]')
    for a in (-15, -12, -10):
        line(a, 75, -2, a, 75, 5, cross)
    line(-14, 70, 4, -12, 70, 4, 'spruce_slab')
    put(-11, 70, 4, rail)
    put(-11, 71, 4, 'lantern')
    # 一间小屋的卷棚在主屋山面下收口，山尖用白灰封砌。
    for j in range(-3, 7):
        k = min(j + 3, 6 - j)
        e = 76 + k // 2
        for a in (-15, -10):
            if e > 76:
                line(a, 76, j, a, e - 1, j, wall)
        if e > 76:
            line(-15, e-1, j, -10, e-1, j, beam)
            put(-16, e-1, j, 'polished_deepslate')
        line(-16, e, j, -10, e, j, 'deepslate_tiles' if k % 2 else 'deepslate_tile_slab')
        put(-16, e, j, 'polished_deepslate' if k % 2 else 'polished_deepslate_slab')
    line(-15, 75, -3, -10, 75, -3, beam)
    line(-15, 75, 6, -10, 75, 6, beam)


def _crystal_return147(b):
    """样044-3西山前廊端一窄格，北沿向西折短线。西端图残，不外推院门。"""
    # 西山沿廊宽约三分之一间。小屋前窗仍向北，廊内可从原台直入。
    b.fill(1213,69,1134,1213,69,1136,'polished_andesite')
    b.fill(1214,69,1135,1214,69,1136,'smooth_stone')
    b.set(1213,70,1135,'polished_andesite')
    b.fill(1213,71,1135,1213,75,1135,'stripped_mangrove_log')
    b.fill(1213,76,1135,1214,76,1135,'dark_oak_log[axis=x]')
    b.set(1214,75,1135,'dark_prismarine')
    b.set(1213,75,1134,'dark_oak_stairs[half=top,facing=south]')
    b.set(1213,76,1134,'cyan_terracotta')
    for a in (1213,1214):
        b.set(a,76,1136,'dark_oak_log[axis=z]')
        b.set(a,77,1136,'deepslate_tile_slab[type=top]')
    b.set(1213,77,1133,'deepslate_tile_slab')
    b.fill(1213,77,1134,1213,77,1135,'deepslate_tiles')
    b.set(1213,78,1134,'deepslate_tile_slab')
    b.set(1213,78,1135,'polished_deepslate')
    b.fill(1213,78,1136,1213,78,1137,'deepslate_tiles')
    b.fill(1213,79,1136,1213,79,1137,'deepslate_tile_slab')
    b.fill(1212,77,1133,1212,77,1135,'polished_deepslate_slab')
    b.fill(1212,77,1136,1212,77,1137,'polished_deepslate')
    # 低脚到西端石边为止。折线不明高度，岸边保留原走道。
    b.fill(1210,69,1133,1215,69,1133,'stone_brick_slab')
    b.set(1210,69,1133,'andesite_slab')
    b.set(1211,69,1133,'tuff')
    b.set(1215,69,1133,'stone_bricks')
    b.set(1216,69,1133,'stone_brick_slab')
    # 西山小门净两格，薄扇收在小室一侧，不给小室另悬匾。
    for c in (1140,1143):
        b.set(1214,70,c,'dark_oak_trapdoor[open=true,facing=west]')
        b.fill(1214,71,c,1214,72,c,'oak_trapdoor[open=true,facing=west]')


def _crystal_pool(b):
    """水晶域北石池。原山院已独立整平，池底和周边另以整石收边，不与大水面相通。"""
    x, z = P(370, 573)
    # 东贴曲廊，西北压入山脚，西边留原游路转向南。房前石磴以西为入廊路。
    sides = [(-2, 4), (-4, 6), (-7, 7), (-9, 9), (-10, 9), (-10, 10),
             (-12, 10), (-12, 9), (-13, 9), (-12, 10), (-9, 10), (-3, 8), (0, 5)]
    wet = {(i, j) for j, (a, c) in enumerate(sides, -19) for i in range(a, c + 1)}
    # 石岸上留出寸碧亭踏道前的干地，西北支汊见石而止，不冒作通流。
    wet -= {(i, j) for i in range(-5, 2) for j in (-19, -18)}
    wet |= {(-13,-12),(-14,-12),(-15,-12),(-15,-13),(-16,-13),(-17,-13),(-17,-14),(-18,-14)}
    rim = {(i+u, j+v) for i, j in wet for u in (-1, 0, 1) for v in (-1, 0, 1)} - wet
    for i, j in sorted(rim | wet):
        b.set(x+i, 67, z+j, 'stone' if (i-j) % 3 else 'andesite')
        b.set(x+i, 68, z+j, 'water' if (i, j) in wet else 'andesite' if i % 4 else 'tuff')
    # 样044-3山路折向廊西。石池北缘留观水处，南侧接踏步，东侧不塞廊。
    for j, a, c in ((-20,-16,-1), (-19,-14,-6), (-18,-14,-10), (-17,-15,-12),
                    (-8,-15,-11), (-7,-15,-9), (-6,-12,-11)):
        for i in range(a, c+1):
            if (i,j) not in wet:
                b.set(x+i, 68, z+j, 'andesite')
    for i in range(-5, 2):
        b.set(x+i, 68, z-18, 'smooth_stone')
    for i in (-8, -7, -6, -5):
        b.set(x+i, 68, z-8, 'polished_andesite')
    # 西来旧径在溪头折向石磴，石坡前收为两格宽。入室不必蹚水。
    for j in range(-14, -6):
        i = -20 if j < -9 else -19
        b.fill(x+i, 68, z+j, x+i+1, 68, z+j, 'andesite')
    for j in (-8, -7):
        b.fill(x-19, 68, z+j, x-10, 68, z+j, 'andesite')
    b.fill(x-9, 68, z-8, x-9, 68, z-7, 'polished_andesite')
    # 岸石自西北山脚向池北分成两丛，南檐外另立一组低石，西窗保留漏景。
    patches = (
        (-16,-16, ('013420','122310','021100')),
        (-11,-18, ('123210','011200')),
        (5,-20, ('000231','012342','001232','000012')),
        (-15,-10, ('121','211')),
        (-20,0, ('1230','2431','3121','1010')),
        (-13,8, ('012200','021210')),
        (-5,8, ('011321000','123432120','000121111')),
        (4,8, ('0002110','0123211','0011100')),
    )
    for a, c, course in patches:
        for t,row in enumerate(course):
            for u,n in enumerate(row):
                i,j = a+u,c+t
                if n=='0' or (i,j) in wet:
                    continue
                b.set(x+i, 68, z+j, 'tuff')
                for h in range(int(n)):
                    stone = ('tuff','andesite','stone','tuff','mossy_cobblestone')[(i+2*j+h//2)%5]
                    b.set(x+i, 69+h, z+j, 'andesite_slab' if h+1==int(n) and (i-j)%3==1 else stone)


def _rice_scent(b):
    """样044-3东向门和西北小门。按多稼轩七间校局部相对尺寸。"""
    x, z = P(393, 560)
    # 黄签外廊矩形约宽15、长16格，东、西各收三格，门位沿原东墙。
    # 地样不足以定屋顶。沿用朴素灰瓦双坡，以东面作正面。
    _hall(b, 393, 560, 17, 16, 3, 'service', 'e', roof='gable', interior=False)
    b.fill(x-7, 70, z-8, x+8, 74, z+8, 'air')
    b.fill(x-9, 69, z-3, x-9, 69, z+3, 'air')
    beam = 'dark_oak_log'
    post = 'stripped_spruce_log'
    lime = 'white_terracotta'
    def pier(a, c):
        b.set(a, 70, c, 'polished_andesite')
        b.fill(a, 71, c, a, 74, c, post)

    # 方廊只取地样可辨的四面和两层框线。柱脚与檐下短撑依间长配置。
    for i in (-7, 8):
        b.fill(x+i, 75, z-8, x+i, 75, z+8, beam+'[axis=z]')
        for j in (-8, -5, 5, 8):
            pier(x+i, z+j)
        for j in (-6, 6):
            b.set(x+i, 70, z+j, 'spruce_slab')
    for j in (-8, 8):
        b.fill(x-7, 75, z+j, x+8, 75, z+j, beam+'[axis=x]')
    for i in (-4, 5):
        b.fill(x+i, 70, z-5, x+i, 70, z+5, 'stone_bricks')
        b.fill(x+i, 71, z-5, x+i, 74, z+5, lime)
        b.fill(x+i, 75, z-5, x+i, 75, z+5, beam+'[axis=z]')
        for j in (-8, -5, 5, 8):
            pier(x+i, z+j)
    # 北、南两缝按图中分段留方窗。窗棂、坐槛无详图可据。
    for d in (-1, 1):
        c = z+5*d
        b.fill(x-4, 75, c, x+5, 75, c, beam+'[axis=x]')
        b.fill(x-3, 70, c, x+4, 70, c, 'dark_oak_planks')
        b.fill(x-3, 71, c, x+4, 74, c, lime)
        for i in (-1, 2):
            b.fill(x+i, 70, c, x+i, 74, c, post)
        for i in (-3, -2, 0, 1, 3, 4):
            b.fill(x+i, 71, c, x+i, 73, c, 'white_stained_glass_pane')
            b.set(x+i, 74, c, 'spruce_fence')
        b.fill(x-1, 70, c-d, x+3, 70, c-d, 'dark_oak_slab')
        b.fill(x-4, 75, z+3*d, x+5, 75, z+3*d, beam+'[axis=x]')
        b.set(x, 74, z+3*d, 'lantern[hanging=true]')

    # 东槛双弧正对云步，西槛窄口偏北。东洞中线不移，侧口从西廊转北。
    b.fill(x+5, 70, z-3, x+5, 75, z+3, 'polished_andesite')
    b.fill(x+5, 70, z-1, x+5, 74, z+1, 'air')
    for d, side in ((-1, 'north'), (1, 'south')):
        c = z+2*d
        b.fill(x+5, 71, c, x+5, 73, c, 'air')
        for h, half in ((70, 'bottom'), (74, 'top')):
            b.set(x+5, h, c, f'polished_andesite_stairs[facing={side},half={half}]')
    b.fill(x-4, 70, z-4, x-4, 74, z-1, 'dark_oak_planks')
    b.fill(x-4, 70, z-3, x-4, 73, z-2, 'air')
    # 地样东阶前端收窄，北端阶与西廊同宽。只转写轮廓，不逐线认级。
    for i in range(-3, 4):
        b.set(x+10, 69, z+i, 'stone_brick_stairs[facing=west]')
        if abs(i) <= 1:
            b.set(x+10, 69, z+i, 'smooth_stone')
            b.set(x+11, 69, z+i, 'stone_brick_stairs[facing=west]')
    b.fill(x-7, 69, z-10, x-5, 69, z-10, 'stone_brick_stairs[facing=south]')
    # 点线向西北弯出再折南，至院墙处朝西。取原小径尺度。
    _path(b, (391.5, 557.25), (389.75, 556.5), (389.25, 557.5),
          (389.25, 562.5), (388.5, 562.5), width=3, paving='andesite')


def _grain_yard(b):
    """样044-3北院，随两端弧角收墙。以七间柱距折算，不把单线当作有顶夹廊。"""
    # 垣宽约43格，进深约25格。西北外侧有水口签，不引新水入院。
    edge={(x,1083) for x in range(1258,1295)}
    for s in (-1,1):
        a=1254 if s==-1 else 1298
        edge.update((a,z) for z in range(1087,1109))
        edge.update((a-s*i,1083+j) for i,j in ((0,3),(1,3),(1,2),(2,2),(2,1),(3,1),(3,0)))
    for a,c in sorted(edge):
        b.set(a,69,c,'stone_bricks')
        b.fill(a,70,c,a,72,c,'white_terracotta')
        b.set(a,73,c,'polished_deepslate_slab')
    # 东墙向内短框，隔三画。门外点路先北后东，接稻香亭北磴。
    # 折扇、门帽和路宽无定制。两扇各收一边，中二格贯通。
    for z in (1095,1100):
        b.set(1298,69,z,'polished_andesite')
        b.fill(1298,70,z,1298,72,z,'stripped_dark_oak_log')
    b.fill(1298,69,1096,1298,72,1099,'air')
    for z in (1096,1099):
        b.set(1298,69,z,'dark_oak_planks')
        b.fill(1298,70,z,1298,71,z,'spruce_fence')
        b.set(1298,72,z,'dark_oak_planks')
    b.fill(1298,73,1095,1298,73,1100,'dark_oak_log[axis=z]')
    for x in (1297,1299):
        b.fill(x,73,1095,x,73,1100,'stone_slab[type=top]')
    b.fill(1298,74,1095,1298,74,1100,'polished_deepslate_slab')
    for a,c in ((1297,1100),(1299,1095)):
        b.set(a,73,c,'dark_oak_log[axis=x]')
        b.set(a,72,c,'lantern[hanging=true]')
    # 点线原末段在院内戛止。沿原路东移至院墙外，再折入门。
    for a in range(1295,1303):
        b.fill(a,68,1097,a,68,1098,'andesite')


def _grain_bay(b,x,z):
    """多稼轩东山。窗宽六格余，小抱厦自墙外出约七格半。"""
    a=x+21
    # 抱厦对稻畦，三面通透。上缘翻起处略低于横轩，南磴及其位置仍为推定。
    b.fill(a+1,69,z-5,a+9,69,z+5,'stone_bricks')
    b.fill(a+1,70,z-5,a+9,70,z+5,'smooth_stone')
    for d in (-1,1):
        v=z+d*5
        b.set(a+8,71,v,'polished_andesite')
        b.fill(a+8,72,v,a+8,76,v,'stripped_spruce_log')
        b.fill(a,76,v,a+8,76,v,'dark_oak_log[axis=x]')
        b.fill(a+1,75,v,a+2,75,v,'spruce_slab[type=top]')
        b.fill(a+7,75,v,a+9,75,v,'spruce_slab[type=top]')
        b.set(a+8,75,v,'stripped_spruce_log')
    b.fill(a+8,76,z-4,a+8,76,z+4,'spruce_log[axis=z]')
    for k in range(-6,7):
        n=(0,0,1,1,2,3,4)[6-abs(k)]
        y=77+n//2
        b.fill(a+1,y-1,z+k,a+9,y-1,z+k,'spruce_planks')
        b.fill(a+1,y,z+k,a+9,y,z+k,'stone' if n%2 else 'stone_slab')
        if k==0:b.fill(a+1,y,z,a+9,y,z,'polished_andesite')
        if abs(k)<5:
            b.fill(a+8,77,z+k,a+8,max(y-1,77),z+k,'spruce_planks')
    b.fill(a+3,69,z+6,a+6,69,z+6,'stone_brick_stairs[facing=north]')
    b.fill(a+3,70,z+5,a+6,70,z+5,'stone_brick_stairs[facing=north]')
    b.set(a+8,75,z-3,'lantern[hanging=true]')
    b.fill(a,72,z-3,a,75,z+3,'air')
    b.fill(a,76,z-4,a,76,z+4,'dark_oak_log[axis=z]')
    # 绢本《映水兰香》东山抱厦。长框内两圆相交，台两侧有矮槛。
    # 地盘只示窗位。用前后错一格的两道薄梃与半阶勾边，中间仍可望田。
    for d in (-1,1):
        v = z+5*d
        b.fill(a+8,72,v,a+8,75,v,'stripped_warped_stem')
        b.fill(a+1,76,v,a+8,76,v,'dark_prismarine')
        for i in range(1,8):
            if d==1 and 3<=i<=6:
                continue
            b.set(a+i,71,v,'dark_prismarine_slab')
        for i in (1,7):
            b.set(a+i,75,v,'warped_slab[type=top]')
        # 两圆共用窗腰，外侧留实框。不同深度的梃在侧看时叠合。
        u = a if d<0 else a+1
        facing = 'north' if d<0 else 'south'
        b.fill(u,72,z,u,74,z,'dark_oak_trapdoor[facing='+facing+',open=true]')
        b.fill(a,72,z+4*d,a,75,z+4*d,'smooth_sandstone')
        b.set(a,71,z+2*d,'smooth_sandstone')
        b.set(a,76,z+2*d,'smooth_sandstone')
        for k in (1,3):
            edge = d if k==3 else -d
            side = 'north' if edge<0 else 'south'
            for y,half in ((72,'bottom'),(75,'top')):
                b.set(a,y,z+d*k,'smooth_sandstone_stairs[facing='+side+',half='+half+']')
            b.set(a,71,z+d*k,'smooth_sandstone')
    b.fill(a,71,z,a+1,71,z,'smooth_sandstone')
    b.fill(a,75,z,a+1,75,z,'smooth_sandstone')
    b.fill(a+8,76,z-4,a+8,76,z+4,'dark_prismarine')
    for k in (-3,0,3):
        b.set(a+8,76,z+k,'warped_planks')
    # “座席间”可据，坐处并无逐件陈设档。只沿窗留低面，中不立柜。
    b.fill(a-1,71,z-2,a-1,71,z+2,'spruce_slab')
    b.fill(a-2,71,z+3,a-1,71,z+3,'dark_oak_slab[type=top]')
    b.set(a-2,72,z+3,'potted_azalea_bush')


def _grain_hall(b,x,z):
    """样044-3横轩。北侧中三间出槛，四旁间后退，南面明间收扇。"""
    cols=(-21,-15,-9,-3,3,9,15,21)
    post='stripped_spruce_log'
    beam='dark_oak_log'
    def pier(i,k):
        b.set(x+i,71,z+k,'polished_andesite')
        b.fill(x+i,72,z+k,x+i,76,z+k,post)
    b.fill(x-22,69,z-9,x+22,69,z+9,'stone_bricks')
    b.fill(x-22,70,z-9,x+22,70,z+9,'smooth_stone')
    b.fill(x-21,70,z-8,x+21,70,z+8,'stone_bricks')
    for i in cols:
        for j in (-8,-5,5,8):
            pier(i,j)
        b.fill(x+i,77,z-8,x+i,77,z+8,beam+'[axis=z]')
        for j in (-8,8):
            b.fill(x+i-1,76,z+j,x+i+1,76,z+j,'dark_oak_slab[type=top]')
            b.set(x+i,76,z+j,post)
        if abs(i)<=15:b.set(x+i,76,z,'lantern[hanging=true]')
    for j in (-8,-5,5,8):
        b.fill(x-21,77,z+j,x+21,77,z+j,beam+'[axis=x]')
    # 山墙窗心按东抱厦另开。西山内侧不套田字殿陈设。
    for i in (-21,21):
        b.fill(x+i,71,z-4,x+i,71,z+4,'stone_bricks')
        b.fill(x+i,72,z-4,x+i,76,z+4,'white_terracotta')
    # 窗带。余六间在南廊内，北侧中三间则封至外檐。支扇姿势用作示意。
    def light(i,k,sign,prop):
        a=x+i;c=z+k
        b.fill(a-2,71,c,a+2,71,c,'dark_oak_planks')
        b.fill(a-2,75,c,a+2,75,c,'spruce_fence')
        b.fill(a-2,76,c,a+2,76,c,'spruce_log[axis=x]')
        for t in range(-2,3):
            if t==0:
                b.fill(a,72,c,a,74,c,'stripped_dark_oak_log')
            elif prop and t*sign>0:
                b.set(a+t,72,c,'white_stained_glass_pane')
                b.fill(a+t,74,c,a+t,74,c+sign,'spruce_slab[type=top]')
            else:
                b.fill(a+t,72,c,a+t,74,c,'white_stained_glass_pane')
    for i in range(-18,19,6):
        if i:
            light(i,5,1,abs(i)==6)
        if abs(i)<=6:
            light(i,-8,-1,i!=0)
        else:
            light(i,-5,-1,False)
    # 四小段的南明间。门梃略开，收扇靠两柱。
    for i in (-2,2):
        b.set(x+i,71,z+5,'spruce_planks')
        b.fill(x+i,72,z+5,x+i,74,z+5,'spruce_fence')
    b.fill(x-2,75,z+5,x+2,75,z+5,'dark_oak_fence')
    b.fill(x-2,76,z+5,x+2,76,z+5,'dark_oak_log[axis=x]')
    # 由两旁开间入廊，横穿次间两端窄门进室。门头与踏级为模型折算。
    for s in (-1,1):
        a=x+s*9
        b.fill(a,75,z-7,a,75,z-6,'spruce_fence')
        b.fill(a,76,z-7,a,76,z-6,'dark_oak_log[axis=z]')
        i=x+s*12
        b.fill(i-2,69,z-10,i+2,69,z-10,'stone_bricks')
        b.fill(i-2,69,z-11,i+2,69,z-11,'stone_brick_stairs[facing=south]')
        b.fill(i-2,70,z-10,i+2,70,z-10,'stone_brick_stairs[facing=south]')
        b.set(x+s*15,75,z-9,'lantern[hanging=true]')
        b.set(x+s*15,75,z+9,'lantern[hanging=true]')
        b.fill(x+s*15,76,z-9,x+s*15,76,z-9,'spruce_planks')
        b.fill(x+s*15,76,z+9,x+s*15,76,z+9,'spruce_planks')
    b.fill(x-2,69,z+10,x+2,69,z+10,'stone_bricks')
    b.fill(x-2,69,z+11,x+2,69,z+11,'stone_brick_stairs[facing=north]')
    b.fill(x-2,70,z+10,x+2,70,z+10,'stone_brick_stairs[facing=north]')
    for s in (-1,1):
        b.fill(x+s*3,69,z+10,x+s*3,70,z+10,'smooth_stone')
        b.set(x+s*3,69,z+11,'smooth_stone')

    # 资料152页97记内壁农具图。原画布局无考，仅取耙、锄两种的轮廓，借壁面浅浮线表意。
    a=x-20
    b.fill(a-1,72,z-4,a-1,76,z+4,'smooth_sandstone')
    b.fill(a,73,z-4,a,73,z,'dark_oak_fence')
    for t in (-4,-2,0):
        b.set(a,72,z+t,'dark_oak_fence')
    b.fill(a,74,z-2,a,76,z-2,'dark_oak_fence')
    b.fill(a,72,z+3,a,76,z+3,'dark_oak_fence')
    b.set(a,72,z+2,'polished_deepslate_stairs[half=top,facing=south]')
    b.set(a,72,z+3,'stripped_dark_oak_log[axis=z]')
    b.fill(a,77,z,a+4,77,z,'spruce_log[axis=x]')
    b.set(a+3,76,z,'lantern[hanging=true]')
    # 图50与《乾隆御品》页90的石板瓦，按各间留压条。山尖和屋楞高度据画意推定。
    for k in range(-10,11):
        n=(0,0,1,1,2,3,4,5,7,9,10)[10-abs(k)]
        h=78+n//2
        for i in range(-22,23):
            a=x+i;c=z+k
            if abs(i)==21 and abs(k)<8 and h>78:
                b.fill(a,78,c,a,h-1,c,'white_terracotta')
            if abs(k)<10:
                b.set(a,h-1,c,'spruce_planks' if i not in cols else 'dark_oak_log[axis=z]')
            if not k:
                b.set(a,h,c,'polished_andesite')
                b.set(a,h+1,c,'polished_andesite_slab')
            elif i in cols:
                b.set(a,h,c,'polished_deepslate' if n%2 else 'polished_deepslate_slab')
            else:
                b.set(a,h,c,'stone' if n%2 else 'stone_slab')
    _grain_bay(b,x,z)
    _grain_yard(b)


def _pool_veranda(b):
    # 南池榭沿用原位置和五间尺度，借图中观稼轩不施户牖的做法，
    # 不凭这张地盘把池上五间认成观稼轩。东廊从山柱外起。
    x, z = P(387, 580)
    _hall(b, 387, 580, 27, 11, 5, 'garden', roof='juan', interior=False)
    b.fill(x-12, 76, z-1, x+12, 76, z+1, 'dark_oak_planks')
    b.fill(x-13, 70, z-5, x+13, 75, z+5, 'air')
    for i in (-13, -8, -3, 3, 8, 13):
        for k in (-5, 5):
            b.set(x+i, 70, z+k, 'polished_andesite')
            b.fill(x+i, 71, z+k, x+i, 76, z+k, 'stripped_mangrove_log')
            b.fill(x+i-1, 75, z+k, x+i+1, 75, z+k, 'dark_oak_slab[type=top]')
            b.set(x+i, 75, z+k, 'stripped_mangrove_log')
        b.fill(x+i, 76, z-5, x+i, 76, z+5, 'dark_oak_log[axis=z]')
    for s in (-1, 1):
        for i in (-12, -7, 4, 9):
            b.fill(x+i, 70, z+s*5, x+i+3, 70, z+s*5, 'spruce_slab')
        b.fill(x+s*13, 70, z-3, x+s*13, 70, z+3, 'spruce_slab')
    b.fill(x+13, 70, z-2, x+13, 70, z+2, 'air')
    b.fill(x-13, 70, z-2, x-13, 70, z+2, 'air')
    b.fill(x+14, 70, z-2, x+35, 74, z+2, 'air')
    _col(b, (390.5, 580), (396, 580))
    # 映水兰香南池与武陵春色洞南池分属两处。此榭南阶取实岸，级数、宽窄均拟。
    # 原石阶西三格悬在水上，撤回台明边，向东偏收接岸。水面与檐下通道不变。
    b.fill(x-2,69,z+7,x,69,z+7,'air')
    b.fill(x+1,68,z+7,x+3,68,z+8,'andesite')
    b.fill(x+1,69,z+7,x+3,69,z+7,'stone_brick_stairs[facing=north]')
    for dz, h in ((9,68),(11,67)):
        b.fill(x+2,h-1,z+dz,x+4,h-1,z+dz,'tuff')
        b.fill(x+2,h,z+dz,x+4,h,z+dz,'andesite_stairs[facing=north]')
    b.fill(x+2,67,z+10,x+4,67,z+10,'andesite')
    # 临池端木沿与横梁只在台明下接原桩，不向池中增桩。
    b.fill(x-13,68,z+6,x+13,68,z+6,'dark_oak_log[axis=x]')
    for i in (-13,-8,-3,3,8,13):
        b.set(x+i,68,z+6,'stripped_dark_oak_log[axis=z]')


def _western_yard(b):
    """样044-3。引胜轩在高处，北折踏廊接互妙楼前檐。标高和登楼梯为推拟。"""
    f, s = b.fill, b.set
    post, tie = 'stripped_mangrove_log', 'dark_prismarine'
    tx, tz = 'dark_oak_log[axis=x]', 'dark_oak_log[axis=z]'
    lamp = 'lantern[hanging=true]'

    # 东折仍沿原东廊入寸碧亭。北屋伸出廊下，西首接长磴，东首接转角。
    gallery(b, 1225, 69, 1100, 1240, 1100)
    gallery(b, 1240, 69, 1100, 1240, 1124)
    f(1205,69,1088,1225,69,1102,'smooth_stone')
    f(1206,69,1092,1224,69,1098,'spruce_planks')
    # 下层见南面一明两次。次间三短笔以三道棂代，楼上重复分格。
    bays = (1206,1212,1219,1225)
    for y in (70,76):
        if y==76:
            f(1205,75,1088,1225,75,1102,'spruce_planks')
            for z in (1088,1102):
                f(1205,75,z,1225,75,z,tx)
                f(1205,76,z,1225,76,z,'dark_oak_fence')
            for x in (1205,1225):
                f(x,76,1088,x,76,1102,'dark_oak_fence')
        for x in (1205,1225):
            f(x,y,1091,x,y+4,1099,'white_terracotta')
            f(x,y,1091,x,y,1099,'stone_bricks' if y==70 else tz)
            f(x,y+1,1094,x,y+2,1096,'light_gray_stained_glass_pane')
        for z in (1091,1099):
            f(1206,y,z,1224,y+3,z,'spruce_planks')
            for i,j in zip(bays,bays[1:]):
                f(i+1,y+1,z,j-1,y+2,z,'light_gray_stained_glass_pane')
                for a in ((i+1,i+3,i+5) if z==1099 and j-i==6 else ((i+j)//2,)):
                    f(a,y+1,z,a,y+2,z,'spruce_fence')
                f(i+1,y+3,z,j-1,y+3,z,'dark_oak_fence')
            f(1206,y+4,z,1225,y+4,z,tx)
        f(1214,y,1099,1217,y+3,1099,'air')
        for x in (1213,1218):
            f(x,y,1099,x,y+3,1099,'spruce_trapdoor[open=true,facing='+('east' if x==1213 else 'west')+']')
        for z in (1088,1091,1099,1102):
            f(1205,y+4,z,1225,y+4,z,tx)
            for x in bays:
                f(x,y,z,x,y+3,z,post)
                s(x,y+3,z,tie)
                if y==70:
                    s(x,y,z,'smooth_stone')
        for x in bays:
            f(x,y+4,1088,x,y+4,1102,tz)
        for x in (1209,1222):
            for z in (1095,1102):
                f(x-3,y+4,z,x+2,y+4,z,tx)
                s(x,y+3,z,lamp)
    # 北内檐留木梯口，沿后窗向东登楼。二层南槛前留出两格。
    f(1211,74,1092,1217,75,1093,'air')
    f(1210,76,1092,1210,76,1094,'spruce_fence')
    f(1211,76,1094,1216,76,1094,'spruce_fence')
    for i in range(6):
        x = 1211+i
        if i:
            f(x,70,1092,x,69+i,1093,'spruce_planks')
        f(x,70+i,1092,x,70+i,1093,'spruce_stairs[facing=east]')
        if i>1:
            f(x,70,1092,x,68+i,1093,'air')
            f(x,69+i,1092,x,69+i,1093,'dark_oak_stairs[facing=west,half=top]')
    f(1216,70,1092,1216,74,1093,'stripped_dark_oak_log')
    f(1217,75,1092,1217,75,1093,'spruce_planks')
    for z in range(1087,1104):
        d = 8-abs(z-1095)
        h = 81+d//2
        f(1204,h,z,1226,h,z,'deepslate_tiles' if d%2 else 'deepslate_tile_slab')
        if z==1095:
            f(1204,h,z,1226,h,z,'polished_deepslate')
        for x in (1205,1225):
            f(x,81,z,x,h,z,'white_terracotta')
            s(x,h,z,'deepslate_tiles')
        if h>81:
            for x in bays[1:-1]:
                s(x,h-1,z,tz)
    # 山院西缘有独立的窄廊，向南绕至点线石路。台外以山石收边。
    f(1183,69,1103,1196,74,1121,'stone')
    f(1183,69,1122,1196,74,1128,'stone_bricks')
    for z in range(1104,1124):
        for x in range(1197,1199+(z%3==0)):
            h = 73-(x-1197)*2-(z%4==1)
            f(x,69,z,x,h,z,'tuff' if z%3 else 'andesite')
            s(x,h+1,z,'andesite_slab' if (x+z)%2 else 'mossy_cobblestone')
    # 引胜轩。东檐三间各有短划，南北经狭廊入室，开扇位置取中。
    f(1187,74,1105,1196,74,1123,'smooth_stone')
    f(1189,74,1106,1193,74,1122,'spruce_planks')
    f(1188,75,1105,1188,79,1123,'white_terracotta')
    for z in (1105,1123):
        f(1188,75,z,1194,79,z,'white_terracotta')
        f(1190,76,z,1192,77,z,'light_gray_stained_glass_pane')
    for z in (1108,1114,1120):
        f(1188,76,z-1,1188,77,z+1,'spruce_fence')
        f(1194,75,z-2,1194,75,z+2,'spruce_planks')
        f(1194,76,z-2,1194,78,z+2,'light_gray_stained_glass_pane')
        for t in (-2,0,2):
            f(1194,76,z+t,1194,78,z+t,'spruce_fence')
        f(1194,79,z-2,1194,79,z+2,'dark_oak_fence')
        f(1188,80,z,1196,80,z,tx)
        s(1191,79,z,lamp)
    f(1194,75,1113,1194,78,1115,'air')
    for x in (1188,1194,1196):
        f(x,80,1105,x,80,1123,tz)
        for z in (1105,1111,1117,1123):
            f(x,75,z,x,79,z,post)
            s(x,79,z,tie)
            if x==1196:
                s(x,75,z,'smooth_stone')
    for z in range(1105,1124):
        if not b.get(1196,75,z):
            s(1196,75,z,'dark_oak_fence')
    for x in range(1186,1199):
        d = 6-abs(x-1192)
        h = 81+d//2
        f(x,h,1104,x,h,1124,'deepslate_tiles' if d%2 else 'deepslate_tile_slab')
        if d==6:
            f(x,h,1104,x,h,1124,'polished_deepslate')
        for z in (1105,1123):
            f(x,81,z,x,h,z,'white_terracotta')
            s(x,h,z,'deepslate_tiles')
    # 北折廊密线段约十至十一格，以十个半级逐步抬高。每段正脊与两坡随踏面。
    for x in range(1185,1206):
        rise = min(10,max(0,1201-x))
        h = 70+rise//2
        f(x,69,1098,x,h-1,1102,'stone_bricks')
        if rise%2:
            f(x,h,1099,x,h,1101,'smooth_stone_slab')
        for z in (1098,1102):
            s(x,h,z,'dark_oak_fence')
            s(x,h+4,z,tx)
            if x in (1187,1191,1196,1201,1205):
                f(x,h,z,x,h+3,z,post)
                s(x,h+3,z,tie)
                f(x,h+4,1098,x,h+4,1102,tz)
        for z in range(1097,1104):
            k = abs(z-1100)
            if k<2:
                s(x,h+5,z,tx)
            s(x,h+5+(3-k)//2,z,'polished_deepslate' if not k else
              ('deepslate_tiles' if k%2==0 else 'deepslate_tile_slab'))
        if x in (1191,1201):
            s(x,h+3,1100,lamp)
    # 西廊北头斜折，南头转向山路。沿廊穿行不穿西轩后墙。
    f(1183,69,1100,1187,74,1104,'stone_bricks')
    f(1184,69,1099,1186,74,1099,'stone_bricks')
    gallery(b,1185,74,1102,1185,1126,width=3)
    gallery(b,1185,74,1126,1196,1126)
    # 分开檐柱和山墙。后廊柱中距二格，出转角汇入南边较宽的廊。
    f(1185,75,1102,1186,78,1102,'air')
    for z in range(1103,1125):
        if not b.get(1184,75,z):
            s(1184,75,z,'dark_oak_fence')
    f(1183,74,1103,1183,74,1123,'moss_block')
    for z in (1108,1114,1120):
        s(1185,78,z,lamp)
    for x,z in ((1183,1100),(1184,1099),(1185,1098)):
        f(x,75,z,x,78,z,post)
        f(x,79,z,x,80,z,'dark_oak_planks')
    for x in range(1182,1186):
        for z in range(1098,1103):
            if x+z>=2282:
                s(x,80,z,'deepslate_tiles')
    for z in (1103,1125):
        f(1186,74,z,1195,74,z+1,'stone_bricks')
    for z in (1104,1124):
        f(1187,80,z,1196,80,z,tx)
    for x in range(1197,1203):
        h = 75-(x-1196)
        f(x,68,1125,x,h-1,1127,'stone_bricks')
        f(x,h,1125,x,h,1127,'andesite_stairs[facing=west]')
        for z in (1124,1128):
            f(x,68,z,x,h,z,'andesite')
            s(x,h+1,z,'andesite_slab')
    f(1203,68,1125,1205,68,1127,'andesite')
    # 三面高台的外沿。图中南侧有细画石脚，西北以缓坡过渡，留通路。
    for z in range(1100,1129):
        if (z<=1102 or z>=1124) and not b.get(1183,75,z):
            s(1183,75,z,'dark_oak_fence')
        if z<1102 or z>1127:
            continue
        height = (4,4,3,3,4,5,5,4,4,4,3,2,3,4,4,5,5,5,4,4,3,4,4,4,3,2)[z-1102]
        for i in range(height):
            x = 1182-i
            f(x,69,z,x,68+height-i,z,'dirt')
            s(x,68+height-i,z,'moss_block' if (x+2*z)%5==0 else 'grass_block')
    # 沿南廊接山石，保留南侧向水晶域的原路。
    for x in range(1183,1197):
        if not b.get(x,75,1128):
            s(x,75,1128,'dark_oak_fence')
        for i in range(1+(1185<=x<=1195)):
            h = 70+(x*3%5)//2+int(1189<=x<=1192)-2*i
            if h<69:
                continue
            z = 1129+i
            f(x,69,z,x,h,z,'tuff' if x%3 else 'andesite')
            s(x,h+1,z,('mossy_cobblestone','andesite_slab','stone_slab')[x%3])
    f(1192,75,1103,1196,75,1103,'dark_oak_fence')
    s(1196,75,1104,'dark_oak_fence')


def _orchid_rocks132(b, x, z, rows):
    """小石组以各行厚薄收口。高跨院墙的石脚只靠墙，不削墙。"""
    for j, row in enumerate(rows):
        for i, h in enumerate(row):
            if h == '.':
                continue
            for k in range(int(h)):
                block = ('andesite', 'tuff', 'stone', 'mossy_cobblestone')[(j+3*i+2*k)%4]
                if k+1 == int(h) and (i+j)%3 == 1:
                    block = 'andesite_slab' if i%2 else 'stone_slab'
                b.set(x+i,69+k,z+j,block)


def _crane_steps132(b):
    """样044-3 招鹤磴。点径从引胜轩南端绕三角地，不把石磴作有顶亭。"""
    # 院西单线在高台西南折收，与檐廊下叠石相接。
    wall(b,1180,69,1131,1180,1132,height=5)
    wall(b,1180,69,1131,1183,1131,height=5)
    _orchid_rocks132(b,1181,1130,('..2321','...21.'))
    _orchid_rocks132(b,1181,1136,('..1','122','253','241','.2.','.1.'))
    _orchid_rocks132(b,1194,1135,('..12321','.13542.','1356531','..34421','..1321.','...11..'))
    _orchid_rocks132(b,1196,1141,('.12442','..351.','..231.','...1..'))
    _orchid_rocks132(b,1186,1150,('..121.12321..','13434345321..','.224332143...','....121..2...'))
    # 北宽南尖。东隅圆点不立柱，北沿用低石缘。西磴由环径侧上。
    for j, r in enumerate((3,3,2,2,1,1,0)):
        for x in range(1191-r,1192+r):
            z = 1139+j
            b.set(x,69,z,'stone_bricks' if abs(x-1191)==r else 'andesite')
            if not j or (x==1191+r and j<=3):
                b.set(x,70,z,'polished_andesite_slab')
    b.fill(1187,69,1140,1187,69,1141,'andesite_stairs[facing=east]')
    b.set(1188,69,1141,'andesite')
    b.set(1189,69,1144,'stone_brick_stairs[facing=east]')
    b.set(1195,69,1140,'mossy_cobblestone')
    # 残图的南缘石脚，原静香屋西窗、池石和引胜轩石梯均保留。
    _orchid_rocks132(b,1201,1149,('.1.11.11','.2353231','133242..','..121...'))
    _orchid_rocks132(b,1216,1151,('..21..1121','132321343.','..121.21..'))


def _orchid_duty132(b):
    """山脚值房。样044-3东列上下两排错山，样1704、1203及故宫三园图补西南残幅。"""
    def lodge(x,z,w,face,n=3):
        # 四面向院。短房两格取偏门，三间明间朝庭，背檐为实墙。
        hall(b,x,70,z,w,7,bays=n,style='service',facing=face,base=0,
             h=6,roof='gable',overhang=1,interior=False)
        dx,dz = {'w':(-1,0),'e':(1,0),'s':(0,1),'n':(0,-1)}[face]
        stair = {'w':'east','e':'west','s':'north','n':'south'}[face]
        def at(u,y,v,m):
            b.set(x+dz*u+dx*v,y,z-dx*u+dz*v,m)
        for i in range(1-w//2,w//2):
            if i in (-3,3) and n==3:
                continue
            at(i,70,-3,'stone_bricks')
            for y in (71,72,73):
                at(i,y,-3,'white_terracotta')
        if n==2:
            for u in range(-5,6):
                at(u,70,3,'stripped_spruce_log' if not u else 'stone_bricks')
                for y in (71,72,73):
                    at(u,y,3,'stripped_spruce_log' if not u else
                       'white_stained_glass_pane' if u in (-4,-3,-2) and y<73 else 'spruce_planks')
                if not u:
                    for y in (71,72,73):
                        at(u,y,-3,'stripped_spruce_log')
            door = 3
        else:
            door = 0
        for i in range(door-1,door+2):
            for y in (70,71,72):
                at(i,y,3,'air')
            at(i,69,5,'stone_brick_stairs[facing='+stair+']')
        for i in (door-2,door+2):
            at(i,70,3,'andesite')
            for y in (71,72,73):
                at(i,y,3,'stripped_spruce_log')
        # 室内不分派用处，沿背墙设窄木台，柱枋下置灯。
        for i in range(2-w//2,w//2-1):
            if i not in (0,1):
                at(i,70,-2,'spruce_slab')
        at(0,74,0,'dark_oak_log[axis='+('x' if dx else 'z')+']')
        at(0,73,0,'lantern[hanging=true]')

    lodge(1207,1176,17,'s')
    lodge(1189,1192,17,'e')
    lodge(1206,1211,13,'n',2)
    lodge(1229,1181,19,'w')
    lodge(1234,1207,17,'w')
    # 东北一小格连到东界。借北山脚内的房山开口进入，向南留窗。
    b.fill(1233,69,1172,1238,69,1177,'stone_bricks')
    for z in (1172,1177):
        b.fill(1233,70,z,1238,70,z,'stone_bricks')
        b.fill(1233,71,z,1238,73,z,'white_terracotta')
        for x in (1233,1238):
            b.fill(x,70,z,x,73,z,'stripped_spruce_log')
    b.fill(1235,71,1177,1236,72,1177,'white_stained_glass_pane')
    b.fill(1231,70,1174,1232,72,1175,'air')
    for z in range(1171,1179):
        y = 75-min(abs(z-1174),abs(z-1175))//2
        b.fill(1233,74,z,1239,y,z,'deepslate_tiles')
        if z in (1171,1173,1176,1178):
            b.fill(1233,y,z,1239,y,z,'deepslate_tile_slab')
    b.fill(1233,76,1174,1239,76,1174,'polished_deepslate_slab')

    # 东墙北端收于石脚，水晶域墙末旧石至 Z1150，不封两组叠石间的旧路。
    # 南段后退到下排背檐，门外 X1240 是原岸路。
    for z in range(1156,1199):
        if 1191<=z<=1193:
            continue
        x=1239
        b.fill(x,69,z,x,70,z,'stone_bricks')
        b.fill(x,71,z,x,73,z,'white_terracotta')
        if not 1172<=z<=1177:
            b.set(x,74,z,'deepslate_tile_slab')
    b.fill(1238,69,1198,1238,73,1198,'stone_bricks')
    b.fill(1237,69,1198,1237,73,1198,'stone_bricks')
    b.fill(1237,74,1198,1238,74,1198,'deepslate_tile_slab')
    for z in (1190,1194):
        b.fill(1239,70,z,1239,73,z,'stripped_spruce_log')
    b.fill(1239,73,1190,1239,73,1194,'dark_oak_log[axis=z]')
    for x in (1238,1239,1240):
        b.fill(x,74,1189,x,74,1195,'deepslate_tiles' if x==1239 else 'deepslate_tile_slab')
    b.fill(1239,75,1189,1239,75,1195,'polished_deepslate_slab')
    b.fill(1232,69,1216,1237,70,1216,'stone_bricks')
    b.fill(1232,71,1216,1237,73,1216,'white_terracotta')
    b.fill(1232,74,1216,1237,74,1216,'deepslate_tile_slab')

    # 台阶与院路间收成窄砖甬道，转角不断开。踏前不劈山。
    for x,z,u,v in ((1206,1182,1208,1189),(1194,1191,1202,1193),
                    (1220,1180,1223,1182),(1219,1181,1221,1189),
                    (1202,1195,1204,1205),(1219,1195,1221,1208),
                    (1222,1206,1228,1208)):
        b.fill(x,68,z,u,68,v,'andesite')
    # 图上东界外细石，院北曲线只作坡脚散石。两端均留出回身地。
    _orchid_rocks132(b,1236,1153,('..21','.324','1235','..2.'))
    _orchid_rocks132(b,1236,1159,('..1','.23','.31','..2'))
    _orchid_rocks132(b,1240,1158,('1','3','4','2','1'))
    _orchid_rocks132(b,1240,1178,('1','3','4','2','1'))
    _orchid_rocks132(b,1202,1162,('....123231','.12321221.','143321..1.','..11......'))
    _orchid_rocks132(b,1227,1163,('....121.','.1123521','123243..','.21.21..'))


def _yinsheng_south154(b):
    """样044-3，引胜轩南短廊与招鹤磴。墨界辨档，檐高和随原石级下折的做法推拟。"""
    # 南廊在轩南山墙前另分两缝。沿现有梁线收枋，西后廊转角和轩东入口仍畅。
    tie = 'dark_oak_log[axis=z]'
    for x in (1188, 1194):
        for z in (1124, 1128):
            b.set(x, 75, z, 'smooth_stone')
            b.fill(x, 76, z, x, 77, z, 'stripped_mangrove_log')
            b.set(x, 78, z, 'dark_prismarine')
        b.fill(x, 79, 1125, x, 79, 1127, tie)

    # 正身东檐线外还有两档，至池口弯线前收。跨在两侧旧石帮上，不改三格宽的梯步。
    for x in range(1197, 1203):
        # 二进一落。底架随原坡升降，上端接原廊，末架高一些，廊口不压视线。
        h = 80 - (x-1196)//2
        foot = 75 - (x-1197)
        frame = x in (1199, 1202)
        for z in (1124, 1128):
            if frame:
                b.set(x, foot, z, 'smooth_stone')
                b.fill(x, foot+1, z, x, h-3, z, 'stripped_mangrove_log')
                b.set(x, h-2, z, 'dark_prismarine')
            b.set(x, h-1, z, 'dark_oak_log[axis=x]')
        if frame:
            for z, face in ((1125, 'north'), (1127, 'south')):
                b.set(x, h-2, z, 'dark_oak_stairs[half=top,facing='+face+']')
        b.fill(x, h-1, 1125, x, h-1, 1127, tie if frame else 'spruce_planks')
        b.fill(x, h, 1124, x, h, 1128, 'deepslate_tiles')
        for z in (1123, 1129):
            b.set(x, h, z, 'deepslate_tile_slab' if x%2 else 'deepslate_tiles')
        for z in (1125, 1127):
            b.set(x, h+1, z, 'deepslate_tile_slab' if x%2 else 'deepslate_tiles')
        b.set(x, h+1, 1126, 'polished_deepslate')
        if x%2 == 0:
            b.set(x, h+2, 1126, 'polished_deepslate_slab')
    # 北坡低于轩檐，交接处不掀原瓦。
    b.set(1196, 81, 1124, 'deepslate_tiles')
    b.set(1198, 80, 1124, 'deepslate_tiles')

    # 点径夹在西缘长石和东侧斜石间，绕过三角磴南尖。只在路外补石尾，不联作墙。
    _orchid_rocks132(b, 1182, 1132, ('1.', '21', '32', '23', '1.'))
    _orchid_rocks132(b, 1182, 1147, ('1....', '32...', '.232.', '...12'))
    _orchid_rocks132(b, 1194, 1133, ('...21.', '.12332', '11....'))


def _crystal_bays167(b):
    """样044-3 水晶域。区分西次间素界、东次间隔架与西山墙门，不由残图增房。"""
    # 西次间分界没有东次间的门扇笔画，梁下两头收短木，中央仍通。
    # 中线的两格保留原梁高和看向西山墙门的净空；做法为推拟。
    for end, inner, face in ((1139,1140,'north'), (1144,1143,'south')):
        b.set(1221,74,end,'dark_oak_log[axis=z]')
        b.set(1221,73,end,'spruce_stairs[half=top,facing='+face+']')
        b.set(1221,75,inner,'dark_oak_log[axis=z]')
        b.set(1221,74,inner,'dark_oak_stairs[half=top,facing='+face+']')
    # 东隔架门口居中。两侧短格保留下槛，按图上隔扇分画收束上部。
    for z in (1139,1143):
        b.set(1227,71,z,'white_stained_glass_pane')
        b.set(1227,72,z,'spruce_fence')
        b.set(1227,73,z,'dark_oak_log[axis=z]')
    for z in (1140,1143):
        # 西山墙门扇与门楣之间沿门柱加抱框，门洞仍是两格。
        b.set(1214,74,z,'dark_oak_log[axis=x]')

    # 石溪西南唇向东收尖，垫在原岸，不动水块和西廊踏步。
    for x,z in ((1208,1128),(1208,1129),(1208,1130),(1209,1129),(1210,1129),(1212,1131)):
        b.set(x,69,z,'andesite_slab' if x!=1209 and (x+z)%2 == 0 else 'tuff')
    b.set(1209,70,1129,'andesite_slab')

    # 图51屋南西簇斜出，北横片孤置，南簇较长，东簇近墙。
    # 保留原石，补齐西、南、东三段的轮廓。空处与墙角原脚路都不设门。
    for x0,z0,rows in (
        (1215,1149,('.21..','2431.','354..','3....','142..','231..','1....')),
        (1221,1153,('....131...','..1234321.','.2432211..','11211.....')),
        (1228,1150,('.....431','.12453..','1234311.','...1....')),
    ):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=='.':
                    continue
                x,z=x0+i,z0+j
                for dy in range(int(c)):
                    if b.get(x,69+dy,z) not in (None,'air'):
                        continue
                    kind=('tuff','andesite','stone','mossy_cobblestone','tuff')[(x+2*z+dy//2)%5]
                    if dy+1==int(c) and (x+z)%3!=1:
                        kind='andesite_slab'
                    b.set(x,69+dy,z,kind)


def _crystal_west178(b):
    """样044-3西山门、北面西次间。样1203门外小室沿旧址，不据此定额。"""
    along = 'dark_oak_log[axis=z]'
    wood = 'stripped_dark_oak_log'
    # 山墙门的两侧旧抱框头接实。旧扇收在西侧，门内两格不落槛。
    b.fill(1214, 74, 1141, 1214, 74, 1142, along)
    b.fill(1216, 74, 1140, 1216, 74, 1143, along)
    # 北面西次间两端短框内收，窗心留透，避免栅条与玻璃片隔缝。
    for x in (1216, 1220):
        b.fill(x, 71, 1138, x, 73, 1138, wood)
    b.set(1218, 73, 1138, 'dark_oak_fence')

    # 以下小室取朴素支窗和低榻示意。北窗留空看池，西山是窗，不再开门。
    b.fill(1211, 73, 1138, 1213, 73, 1138, 'spruce_fence')
    for x in (1210, 1214):
        # 侧扇贴实梃南面，不能悬在栅条与墙面之间。
        b.fill(x, 71, 1138, x, 72, 1138, wood)
        b.fill(x, 71, 1139, x, 72, 1139, 'spruce_trapdoor[open=true,facing=south]')
    for z in (1139, 1143):
        b.fill(1209, 71, z, 1209, 74, z, wood)
    for y in (71, 74):
        b.fill(1209, y, 1140, 1209, y, 1142, along)
    b.fill(1209, 73, 1140, 1209, 73, 1142, 'spruce_fence')
    # 三格旧凳面下两头见脚，榻前留空。灯和门扇不移。
    b.set(1210, 70, 1144, 'spruce_stairs[half=top,facing=west]')
    b.set(1211, 70, 1144, 'spruce_slab[type=top]')
    b.set(1212, 70, 1144, 'spruce_stairs[half=top,facing=east]')
    # 西窗外石簇南脚只削低南半格。借旧石从高处平视通门，不另作阶道。
    b.set(1206, 69, 1143, 'andesite_stairs[facing=north]')


def _crystal_sill186(b):
    """样044-3西山门、前装修两端短框和廊西短折。门外缺纸，沿旧室，不题额。"""
    # 西次间约82图点合六格。端柱以西仍见约28图点，按两格补出廊脚。
    # 北边略向南错出，止于折线，不续院墙。贴窗一带收在原台，级数为推拟。
    b.fill(1211, 69, 1134, 1212, 69, 1135, 'polished_andesite')
    b.fill(1211, 69, 1136, 1212, 69, 1136, 'smooth_stone')
    b.set(1209, 69, 1134, 'andesite_slab')
    b.fill(1210, 69, 1134, 1210, 69, 1136, 'stone_brick_stairs[facing=east]')
    # 旧西端柱后以短梁接小室檐枋，柱前后各自出挑。收低屋瓦口，保留过道。
    b.set(1213, 75, 1136, 'dark_oak_log[axis=z]')
    b.set(1213, 74, 1136, 'spruce_stairs[half=top,facing=north]')
    b.set(1214, 75, 1136, 'dark_oak_log[axis=z]')
    # 西山透口两格。门下通铺同高地栿，东侧窄贴脸抵柱，西侧仍是原来的收扇。
    b.fill(1215, 69, 1140, 1215, 69, 1143, 'stripped_dark_oak_log[axis=z]')
    for z in (1140, 1143):
        b.fill(1216, 70, z, 1216, 72, z, 'dark_oak_trapdoor[open=true,facing=east]')
    # 北面西间两侧短框内收，中留三格看池。窗前沿旧案位，短足改承座面外端。
    for x in (1216, 1220):
        b.fill(x, 71, 1139, x, 73, 1139, 'spruce_trapdoor[open=true,facing=south]')
        b.set(x, 74, 1139, 'spruce_stairs[half=top,facing=north]')
    b.set(1217, 70, 1139, 'spruce_stairs[half=top,facing=west]')
    b.set(1219, 70, 1139, 'spruce_stairs[half=top,facing=east]')


def _orchid(b):
    """映水兰香，西围院中叠山，七间横轩东出田际，南附鱼池。"""
    _land(b, 357, 558, 391, 577)
    _land(b, 357, 577, 374, 594)
    _path(b, (361, 569), (373, 569), (376, 572), (386, 572))
    _western_yard(b)
    _cunbi(b)
    _grain_hall(b, *P(383,567))
    _rice_scent(b)
    _wall(b, (359, 571), (359, 592), (372, 592))
    _water(b, 375, 578, 387, 589)
    _piles(b, 383, 578, 391, 581.5)
    _pool_veranda(b)
    _col(b, (377, 586), (383, 586), (383, 581))
    _piles(b, 376.5, 585.5, 383.5, 586.5)
    _piles(b, 382.5, 580.5, 383.5, 585.5)
    # 引胜轩下绕招鹤磴，支路沿西房与北房之间入院。东便门接池西原折廊。
    _path(b, (361,571), (360.25,571.75), (360.25,574.25), (361.5,575),
          (363,574.75), (364.5,574.5), (364.5,571), width=3, paving='coarse_dirt')
    _path(b, (363.75,574.5), (363.75,576.75), (363,580.5),
          (363,586), (364.5,586), width=3, paving='coarse_dirt')
    _path(b, (364.5,586), (369,586), (377,586))
    _crane_steps132(b)
    _orchid_duty132(b)
    # 折廊西头与岸路相接，脚下仍是水面，半级消除返程直坎。游走推定，不加水中桥脚。
    b.fill(1251,69,1191,1251,69,1193,'stone_brick_stairs[facing=east]')
    _paddy_fold(b, 389, 570, 399, 576)
    _paddy_fold(b, 389, 585, 398, 591)
    _path(b, (394, 582), (400, 582), (400, 590), (405, 590))
    _crystal_room(b)
    _crystal_pool(b)
    _crystal_turn(b)
    _crystal_return147(b)
    _yinsheng_south154(b)
    _crystal_bays167(b)
    _crystal_west178(b)
    _crystal_sill186(b)
    _point(b, '映水兰香', 383, 572)


def _double_canopy(b, x, z):
    """妙证无声殿：方形下檐上起一层短柱、窗带及第二层攒尖顶。"""
    for i in range(-16, 17):
        for k in range(-16, 17):
            d = max(abs(i), abs(k))
            t = 16 - d
            a, c = x + i, z + k
            if d <= 12:
                # 下檐残坡止于窗槛，窗内保留通高空腔。
                b.fill(a, 89 if d < 12 else 92, c, a, 102, c, 'air')
            if d == 12:
                # 绢本上檐正、东两面各三格窗带，朱柱与下檐中三间对缝。
                post = min(abs(i), abs(k)) in (4, 12)
                if post:
                    b.fill(a, 84, c, a, 95, c, 'stripped_mangrove_log')
                    b.set(a, 95, c, 'chiseled_sandstone')
                else:
                    b.set(a, 89, c, 'mangrove_planks')
                    b.set(a, 90, c, 'dark_prismarine')
                    b.fill(a, 91, c, a, 94, c, 'white_stained_glass_pane')
                    b.set(a, 95, c, 'warped_planks')
                b.set(a, 96, c, 'dark_oak_planks')
            lift = round(0.58 * t + 0.064 * t * t)
            lift += max(0, min(abs(i), abs(k)) - 13)
            h = 97 + lift // 2
            b.set(a, h - 1, c, 'dark_prismarine')
            b.set(a, h, c, 'dark_prismarine' if lift % 2 else 'dark_prismarine_slab')
            if abs(i) == abs(k):
                b.set(a, h, c, 'prismarine_bricks')
                b.set(a, h + 1, c, 'dark_prismarine_slab')
    # 短柱下段以方框梁联结。中空上层仅采光，不增楼板。
    for d in (-12, 12):
        b.fill(x-12, 87, z+d, x+12, 87, z+d, 'dark_oak_log[axis=x]')
        b.fill(x+d, 87, z-12, x+d, 87, z+12, 'dark_oak_log[axis=z]')
    # 收攒处下设短芯，正对四隅斜脊交点，补齐最陡的两步坡。
    b.fill(x, 106, z, x, 108, z, 'stripped_dark_oak_log')
    for j in (-1,1):
        b.set(x+j,106,z,'dark_oak_log[axis=x]')
        b.set(x,106,z+j,'dark_oak_log[axis=z]')
    b.set(x, 111, z, 'dark_prismarine')
    b.fill(x, 112, z, x, 113, z, 'gold_block')
    b.set(x, 114, z, 'lightning_rod[facing=up]')


def _quiet_joints(b):
    """样019-1西院仅东山有横线小框。山墙西的空隙不据对称封合。"""
    # 正身与抱厦相接处起肩墙。西端从山柱旁台沿上砌，东端接既有长墙。
    b.fill(332, 70, 1240, 332, 72, 1240, 'red_terracotta')
    b.set(337, 69, 1240, 'stone_bricks')
    b.fill(337, 70, 1240, 337, 72, 1240, 'red_terracotta')
    for x in (333, 336):
        b.set(x, 69, 1240, 'polished_andesite')
        b.fill(x, 70, 1240, x, 72, 1240, 'stripped_dark_oak_log')
    b.fill(332, 73, 1240, 337, 73, 1240, 'dark_oak_log[axis=x]')
    b.fill(332, 74, 1240, 337, 74, 1240, 'deepslate_tile_slab')
    b.fill(334, 68, 1239, 335, 68, 1241, 'polished_andesite')

    # 东院前房两山的小门沿原位落墩。两院向穿堂的侧门借绢本朱框，不增门扇。
    for x in (423, 426, 458, 461):
        b.set(x, 69, 1241, 'polished_andesite')
    # 两耳山面与长墙间原各留一格，台沿高一格。仅为步行在朝南尽头搭半级。
    for x in (339, 421):
        b.set(x, 69, 1230, 'smooth_stone_slab')
    for x in (338, 422):
        for z in (1253, 1257):
            b.set(x, 69, z, 'polished_andesite')
            b.fill(x, 70, z, x, 72, z, 'stripped_mangrove_log')
        b.fill(x, 73, 1253, x, 73, 1257, 'stripped_mangrove_log[axis=z]')
        b.fill(x, 68, 1254, x, 68, 1256, 'polished_andesite')


def _quiet_stream_finish(b):
    """图咏十六月地云居。按现有木桥的坡折收边，留原桩排、跨中净空和水域。"""
    for cx, radius, north, south, rise in ((380, 3, 1462, 1498, 2), (324, 2, 1456, 1484, 1)):
        red = cx == 380
        # 画上朱栏浅木边，望柱顶青色。西桥的同类构造只用素木示意。
        seat = 'stripped_oak_log[axis=z]' if red else 'stripped_spruce_log[axis=z]'
        rail = 'mangrove_fence' if red else 'dark_oak_fence'
        for x in (cx - radius, cx + radius):
            for z in range(north, south + 1):
                h = 68 + min(rise, (z - north) // 3, (south - z) // 3)
                if b.get(x, h - 1, z) in ('stripped_mangrove_log', 'stripped_dark_oak_log'):
                    if red:
                        b.set(x, h + 2, z, 'prismarine_brick_slab')
                    continue
                t = min(z - north, south - z)
                # 低段和西桥把边枋收在桥板侧面。三格净空的行列不得压缩。
                if t == 1:
                    b.set(x, h - 1, z, seat)
                elif h < 70:
                    b.set(x, h, z, seat)
                else:
                    b.set(x, h - 1, z, 'oak_slab[type=top]')
                # 折坡处把下段尽头的栏柱续高一格，接上段横档。只占原栏所在的边列。
                if t % 3 == 0 and t <= 3 * rise:
                    dz = -1 if z - north == t else 1
                    # 踏面两端在栏下收为平木，栏脚落足。中央原阶全留。
                    if h == 70:
                        b.set(x, h, z, 'spruce_planks')
                    b.set(x, h + 1, z + dz, rail)

        # 仅整理两端木桥板下露出的直土坎，随两侧散石收头。水面及以下原样保留。
        for z, sign in ((north + 1, 1), (south - 1, -1)):
            for i in range(1 - radius, radius):
                b.set(cx + i, 67, z, 'andesite' if i * sign < 0 else 'tuff')
            for i in (-radius, 1 - radius, radius):
                b.set(cx + i * sign, 66, z, 'mossy_cobblestone' if i == radius else 'tuff')


def _temple_banks(b):
    # 样1203西河桥在后院之西，东河桥在武陵春色前院之西。
    # 东岸山势较高，桥西小径沿山脚转南，两岸均只就近接坡。
    _path(b, (125, 597), (126.75, 597), width=3)
    _path(b, (133.5, 597), (134.25, 598), (134.25, 607), (137, 607), width=3)
    _bridge(b, 126.75, 597, 133.5, 597, 5, rise=1)
    _path(b, (240, 631), (240.5, 639), (241, 644.5), (239.5, 646), width=3)
    _path(b, (246.75, 631), (249, 631), width=3)
    _bridge(b, 240, 631, 246.75, 631, 5, rise=1)
    # 样019-1前溪双桥。图咏16可见朱栏木桥，木色与坡度只作近似。
    _path(b, (159, 651), (159, 653.5), width=7, paving='polished_andesite')
    _path(b, (159, 648), (152, 648), (145, 651), (145, 652), width=3)
    _path(b, (159, 662.5), (159, 663.5), width=5)
    _path(b, (145, 659), (145, 660), width=3)
    _bridge(b, 159, 653.5, 159, 662.5, 7, rise=2, vermilion=True)
    _bridge(b, 145, 652, 145, 659, 5, rise=1)
    _quiet_joints(b)
    _quiet_stream_finish(b)


def _cloister(b):
    """样019-1，后佛楼耳房、穿堂及左右偏院。偏院门与前院不共用。"""
    # 莲花法藏两侧隔墙不开门，通后院的门在殿内。两道短穿堂连八角殿。
    _wall(b, (146, 608), (155, 608), color='red', tile='green')
    _wall(b, (163, 608), (171, 608), color='red', tile='green')
    _col(b, (159, 595.5), (159, 598.5), width=7, tile='green')
    _col(b, (159, 602), (159, 603), width=7, tile='green')
    _wall(b, (148.5, 592), (148.5, 608), color='red', tile='green')
    _wall(b, (169.5, 592), (169.5, 608), color='red', tile='green')
    _quiet_west_court(b)
    _quiet_east_court(b)


def _quiet_east_court(b):
    """清净地东偏院。样019-1前抱厦与后排各五间，南门同西院落在一道横墙上。"""
    post = 'stripped_mangrove_log'
    beam = 'dark_oak_log[axis=x]'
    tie = 'stripped_spruce_log[axis=z]'
    cols = (427, 433, 439, 445, 451, 457)

    # 同图前屋正身两山各一细线，线上小框另设矮门。隔墙只到山柱。
    # 后院东西过门无确切开向，留两格通行；北墙不设对外门。
    for x in (422, 457):
        b.fill(x + 1, 69, 1241, x + 4, 73, 1241, 'red_terracotta')
        b.fill(x + 2, 69, 1241, x + 3, 72, 1241, 'air')
        for i in (x + 1, x + 4):
            b.fill(i, 69, 1241, i, 72, 1241, 'stripped_dark_oak_log')
        b.fill(x + 1, 73, 1241, x + 4, 73, 1241, beam)
        b.fill(x + 1, 74, 1241, x + 4, 74, 1241, 'deepslate_tile_slab')
        b.fill(x + 2, 68, 1240, x + 3, 68, 1242, 'polished_andesite')

    def post_row(z, top):
        for x in cols:
            b.set(x, 70, z, 'polished_andesite')
            b.fill(x, 71, z, x, top - 1, z, post)
        b.fill(427, top, z, 457, top, z, beam)

    def closure(z, front, through):
        # 早画东院抱厦的中三间用长扇，东梢间槛墙。后罩只作素扇。
        for x in (430, 436, 442, 448, 454):
            for i in range(-2, 3):
                u = x + i
                if x == 442 and through:
                    if abs(i) == 2:
                        b.fill(u, 70, z, u, 74, z, 'mangrove_planks')
                        b.fill(u, 72, z, u, 73, z, 'mangrove_fence')
                        b.fill(u, 70, z - 1, u, 74, z - 1,
                               'mangrove_trapdoor[open=true,facing=' + ('east' if i < 0 else 'west') + ']')
                else:
                    long = front and x in (436, 448)
                    b.fill(u, 70, z, u, 71, z, 'mangrove_planks' if long else 'stone_bricks')
                    b.fill(u, 72, z, u, 74, z,
                           'white_stained_glass_pane' if i % 2 == 0 else 'mangrove_planks')
                    if long and i % 2 == 0:
                        b.set(u, 71, z, 'mangrove_trapdoor[open=true,facing=south]')
                b.set(u, 75, z, beam)
            if front and x in (436, 442, 448):
                b.fill(x - 1, 75, z + 1, x + 1, 75, z + 1, 'bamboo_mosaic_slab[type=top]')

    def slope(middle, half, h):
        # 前后两屋各出一格边。抱厦另起脊，在正身檐下相接。
        for z in range(middle - half, middle + half + 1):
            rise = half - abs(z - middle)
            y = h + rise // 2
            if y > h:
                b.fill(427, h, z, 457, y - 1, z, 'spruce_planks')
                for i in (427, 457):
                    b.fill(i, h, z, i, y - 1, z, 'red_terracotta')
            b.fill(426, y, z, 458, y, z,
                   'deepslate_tiles' if rise % 2 or z == middle else 'deepslate_tile_slab')
        b.fill(426, h + half // 2 + 1, middle, 458, h + half // 2 + 1, middle, 'polished_deepslate_slab')

    # 后排进深不到正身一半。把后墙收在北垣里，留一条开敞夹院。
    b.fill(426, 69, 1217, 458, 69, 1223, 'polished_andesite')
    b.fill(427, 69, 1217, 457, 69, 1222, 'stone_bricks')
    b.fill(427, 70, 1217, 457, 75, 1217, 'white_terracotta')
    for i in (427, 457):
        b.fill(i, 70, 1218, i, 75, 1221, 'red_terracotta')
    for x in cols:
        b.fill(x, 76, 1217, x, 76, 1222, tie)
        if x not in (427, 457):
            b.fill(x, 70, 1218, x, 74, 1219, 'spruce_planks')
            b.set(x, 75, 1220, 'lantern[hanging=true]')
    for z in (1217, 1222):
        post_row(z, 76)
    closure(1222, False, True)
    b.fill(440, 69, 1224, 444, 69, 1224, 'stone_brick_stairs[facing=north]')
    slope(1220, 4, 77)

    # 主屋北窄廊、正身、五间抱厦。山墙前段窗参绢本，背面开扇和内栏只作推拟。
    b.fill(426, 69, 1226, 458, 69, 1248, 'polished_andesite')
    b.fill(427, 69, 1227, 457, 69, 1247, 'smooth_stone')
    b.fill(440, 68, 1225, 444, 68, 1225, 'andesite')
    b.fill(440, 69, 1226, 444, 69, 1226, 'stone_brick_stairs[facing=south]')
    b.fill(440, 69, 1249, 444, 69, 1249, 'stone_brick_stairs[facing=north]')
    for i in (427, 457):
        b.fill(i, 70, 1227, i, 75, 1247, 'red_terracotta')
        b.fill(i, 70, 1242, i, 71, 1246, 'stone_bricks')
        for z in range(1242, 1247):
            b.fill(i, 72, z, i, 74, z, 'mangrove_planks' if z % 2 else 'white_stained_glass_pane')
    for x in cols:
        b.fill(x, 76, 1227, x, 76, 1247, tie)
        if x in (427, 457):
            continue
        b.fill(x, 70, 1230, x, 74, 1232, 'spruce_planks')
        b.fill(x, 72, 1231, x, 73, 1232, 'spruce_fence')
        b.fill(x, 75, 1230, x, 75, 1241, 'dark_oak_log[axis=z]')
        b.set(x, 74, 1235, 'lantern[hanging=true]')
        b.set(x, 75, 1244, 'lantern[hanging=true]')
    for z in (1227, 1230, 1241, 1247):
        post_row(z, 76)
    closure(1227, False, True)
    closure(1247, True, True)
    slope(1244, 4, 77)
    slope(1234, 8, 77)

    # 南门与西偏院南门齐。西侧小门进穿堂院，不通法源楼。
    for x in (439, 440, 444, 445):
        b.fill(x, 69, 1280, x, 74, 1280, post)
        b.set(x, 73, 1281, 'spruce_stairs[facing=north,half=top]')
    b.fill(441, 69, 1280, 443, 72, 1280, 'air')
    b.fill(439, 73, 1280, 445, 73, 1280, beam)
    b.fill(439, 74, 1280, 445, 74, 1280, 'warped_planks')
    for j in (-1, 1):
        b.fill(438, 75, 1280 + j, 446, 75, 1280 + j, 'dark_prismarine_slab')
    b.fill(438, 75, 1280, 446, 75, 1280, 'dark_prismarine')
    b.fill(438, 76, 1280, 446, 76, 1280, 'prismarine_brick_slab')
    # 游览附灯挂在门里侧，门前不列杆、不补匾。
    for i in (440, 444):
        b.set(i, 74, 1279, tie)
        b.set(i, 73, 1279, 'lantern[hanging=true]')
    for i in (1253, 1257):
        b.fill(422, 69, i, 422, 72, i, 'stripped_dark_oak_log')
    b.fill(422, 69, 1254, 422, 72, 1256, 'air')
    b.fill(422, 73, 1253, 422, 73, 1257, tie)
    b.fill(441, 68, 1250, 443, 68, 1282, 'andesite')
    b.fill(396, 68, 1254, 440, 68, 1256, 'stone_bricks')
    b.fill(395, 68, 1233, 397, 68, 1254, 'andesite')
    b.fill(391, 68, 1232, 412, 68, 1234, 'stone_bricks')


def _quiet_west_court(b):
    """样019-1西偏院。五间房带同宽抱厦，北檐留一窄进。南门、贴墙的侧门分开。"""
    # 样1203与样1704前后两排相近。后罩房的小门朝南，去掉院墙一侧的通用后阶。
    hall(b, 316, 69, 1220, 31, 7, bays=5, roof='gable', style='service', overhang=1,
         interior=False, h=7, base=1)
    b.fill(300, 69, 1215, 332, 69, 1215, 'air')
    b.fill(301, 69, 1216, 331, 74, 1216, 'red_terracotta')
    b.fill(301, 70, 1217, 331, 74, 1217, 'white_terracotta')
    b.fill(301, 75, 1217, 331, 75, 1217, 'dark_oak_log[axis=x]')
    rear = (301, 307, 313, 319, 325, 331)
    for i in rear[1:-1]:
        b.fill(i, 70, 1217, i, 75, 1217, 'stripped_dark_oak_log')
        b.fill(i, 75, 1218, i, 75, 1223, 'spruce_log[axis=z]')
        b.fill(i, 70, 1218, i, 74, 1219, 'spruce_planks')
        b.set(i, 74, 1221, 'lantern[hanging=true]')
    # 北段用灰石槛。只示分隔、扇门和木作，不以东院的字样给西院定名。
    for i in (304, 310, 322, 328):
        b.fill(i - 2, 70, 1223, i + 2, 70, 1223, 'dark_oak_planks')
        for j in range(-2, 3):
            b.fill(i + j, 71, 1223, i + j, 73, 1223,
                   'spruce_fence' if j % 2 else 'white_stained_glass_pane')
        b.fill(i - 2, 74, 1223, i + 2, 74, 1223, 'stripped_spruce_log[axis=x]')
    b.fill(314, 70, 1223, 318, 73, 1223, 'air')
    b.fill(314, 74, 1223, 318, 74, 1223, 'dark_oak_log[axis=x]')
    hall(b, 316, 69, 1234, 31, 13, bays=5, roof='gable', style='service', overhang=1,
         interior=False, h=8, base=1)
    # 两排屋之间不让两座通用石阶彼此顶住。明间过道同高，两侧下到夹院。
    b.fill(313, 69, 1225, 319, 69, 1226, 'smooth_stone')
    b.fill(313, 69, 1225, 313, 69, 1226, 'stone_brick_stairs[facing=east]')
    b.fill(319, 69, 1225, 319, 69, 1226, 'stone_brick_stairs[facing=west]')
    for i in rear:
        b.fill(i, 76, 1228, i, 76, 1246, 'stripped_dark_oak_log[axis=z]')
        for z in (1228, 1231, 1240, 1246):
            b.set(i, 70, z, 'polished_andesite')
            b.fill(i, 71, z, i, 75, z, 'stripped_mangrove_log')
    # 北三格为后檐窄进。中堂两旁只留漏明木隔，不拟佛龛或卧榻。
    b.fill(301, 75, 1231, 331, 75, 1231, 'spruce_log[axis=x]')
    for i in (307, 313, 319, 325):
        b.fill(i, 70, 1232, i, 74, 1234, 'spruce_planks')
        b.fill(i, 72, 1232, i, 73, 1233, 'spruce_fence')
        b.fill(i, 70, 1238, i, 74, 1239, 'spruce_planks')
        b.fill(i, 75, 1234, i, 75, 1239, 'dark_oak_log[axis=z]')
        b.fill(i, 70, 1235, i, 74, 1235, 'stripped_dark_oak_log')
        b.fill(i, 74, 1236, i, 74, 1237, 'spruce_log[axis=z]')
    b.fill(301, 69, 1241, 331, 69, 1246, 'smooth_stone')
    b.fill(314, 69, 1228, 318, 69, 1246, 'polished_andesite')
    for x in (304, 310, 316, 322, 328):
        # 两道连续五间柱线。抱厦前排敞开，廊后为槛窗和中门。
        b.fill(x - 2, 75, 1240, x + 2, 75, 1240, 'dark_oak_log[axis=x]')
        b.fill(x - 2, 76, 1246, x + 2, 76, 1246, 'dark_oak_log[axis=x]')
        if x == 316:
            b.fill(x - 2, 70, 1240, x + 2, 74, 1240, 'air')
            for d in (-2, 2):
                b.fill(x + d, 70, 1239, x + d, 74, 1239,
                       'mangrove_trapdoor[open=true,facing=' + ('east' if d < 0 else 'west') + ']')
        else:
            for j in range(-2, 3):
                b.fill(x + j, 70, 1240, x + j, 71, 1240, 'mangrove_planks')
                b.fill(x + j, 72, 1240, x + j, 74, 1240,
                       'mangrove_fence' if j % 2 else 'white_stained_glass_pane')
        b.fill(x, 76, 1241, x, 76, 1245, 'spruce_log[axis=z]')
        if x in (310, 322):
            b.set(x, 75, 1244, 'lantern[hanging=true]')
            b.fill(x, 76, 1231, x, 76, 1239, 'spruce_log[axis=z]')
            b.set(x, 75, 1236, 'lantern[hanging=true]')
    for i in rear:
        b.set(i, 75, 1247, 'dark_oak_stairs[facing=north,half=top]')
        b.set(i, 76, 1247, 'stripped_spruce_log[axis=z]')
    # 五间抱厦单独成脊，与后坡在重合的檐线搭接。
    for j in range(-3, 5):
        y = 79 - abs(j) // 2
        b.fill(300, y, 1243 + j, 332, y, 1243 + j,
               'deepslate_tile_slab' if j % 2 else 'deepslate_tiles')
        if abs(j) < 4:
            b.fill(301, 77, 1243 + j, 331, y - 1, 1243 + j, 'spruce_planks')
    b.fill(300, 80, 1243, 332, 80, 1243, 'polished_deepslate_slab')
    b.fill(314, 69, 1247, 318, 69, 1247, 'stone_brick_stairs[facing=north]')
    for i in (313, 319):
        b.set(i, 69, 1247, 'polished_andesite')
    # 图9小方记在西院东墙中段，图说与另一书的解释有异。随本园地盘保留门口。
    b.fill(338, 69, 1254, 338, 72, 1256, 'air')
    b.fill(338, 73, 1253, 338, 73, 1257, 'dark_oak_log[axis=z]')
    for j in (1253, 1257):
        b.fill(338, 69, j, 338, 72, j, 'stripped_dark_oak_log')
    b.fill(315, 68, 1248, 317, 68, 1282, 'andesite')
    b.fill(316, 68, 1254, 364, 68, 1256, 'stone_bricks')
    b.fill(363, 68, 1233, 364, 68, 1254, 'andesite')
    b.fill(346, 68, 1232, 369, 68, 1234, 'stone_bricks')
    # 南门为墙上三段窄门，门外西折接旧桥。肩墙止于门柱。
    b.fill(313, 69, 1280, 319, 74, 1280, 'air')
    for i in (313, 314, 318, 319):
        b.fill(i, 69, 1280, i, 74, 1280, 'stripped_mangrove_log')
        b.set(i, 73, 1281, 'spruce_stairs[facing=north,half=top]')
    b.fill(313, 73, 1280, 319, 73, 1280, 'stripped_dark_oak_log[axis=x]')
    b.fill(313, 74, 1280, 319, 74, 1280, 'warped_planks')
    for j in (-1, 1):
        b.fill(312, 75, 1280 + j, 320, 75, 1280 + j, 'dark_prismarine_slab')
    b.fill(312, 75, 1280, 320, 75, 1280, 'dark_prismarine')
    b.fill(312, 76, 1280, 320, 76, 1280, 'prismarine_brick_slab')
    b.fill(291, 68, 1276, 293, 68, 1282, 'andesite')
    b.fill(292, 68, 1281, 316, 68, 1282, 'stone_bricks')
    b.fill(292, 69, 1281, 317, 70, 1282, 'air')


def _quiet_ears(b):
    """后佛楼左右三间耳房。陈设名见《乾隆御品圆明园》，位置与外形仅作静态示意。"""
    for x in (349, 411):
        hall(b, x, 69, 1223, 19, 11, bays=3, style='temple', roof='juan', tile='gray',
             base=1, overhang=0, h=9, interior=False)
        # 避免通用殿座的背阶压在北墙上。前出一进，槛窗内收，明间开扇。
        b.fill(x - 10, 69, 1216, x + 10, 69, 1216, 'stone_bricks')
        b.fill(x - 8, 70, 1218, x + 8, 76, 1218, 'white_terracotta')
        b.fill(x - 8, 77, 1218, x + 8, 77, 1218, 'dark_oak_log[axis=x]')
        b.fill(x - 8, 70, 1228, x + 8, 76, 1228, 'air')
        b.fill(x - 8, 69, 1227, x + 8, 69, 1229, 'smooth_stone')
        b.fill(x - 9, 77, 1226, x + 9, 77, 1226, 'dark_oak_log[axis=x]')
        b.fill(x - 9, 77, 1228, x + 9, 77, 1228, 'stripped_mangrove_log[axis=x]')
        b.fill(x - 8, 70, 1226, x + 8, 76, 1226, 'air')
        # 两耳明间在图上都比次间宽。柱中分作五、八、五。
        for i in (-9, -4, 4, 9):
            u = x + i
            for z in (1218, 1226, 1228):
                b.set(u, 70, z, 'smooth_sandstone')
                b.fill(u, 71, z, u, 76, z, 'stripped_mangrove_log')
            b.fill(u, 78, 1218, u, 78, 1228, 'dark_oak_log[axis=z]')
        for d in (-1, 1):
            for i in range(5, 9):
                u = x + d * i
                b.fill(u, 70, 1226, u, 71, 1226, 'stone_bricks')
                b.fill(u, 72, 1226, u, 75, 1226,
                       'mangrove_fence' if i % 2 else 'white_stained_glass_pane')
                b.set(u, 76, 1226, 'mangrove_planks')
            b.fill(x + d * 3, 70, 1226, x + d * 3, 75, 1226,
                   'mangrove_trapdoor[open=true,facing=' + ('west' if d > 0 else 'east') + ']')
            b.fill(x + d * 6, 77, 1219, x + d * 6, 77, 1225, 'spruce_log[axis=z]')
            b.set(x + d * 6, 76, 1223, 'lantern[hanging=true]')
        b.fill(x - 3, 76, 1226, x + 3, 76, 1226, 'stripped_mangrove_log[axis=x]')
        for z in (1219, 1225):
            b.fill(x - 4, 77, z, x + 4, 77, z, 'spruce_log[axis=x]')
        b.fill(x, 77, 1219, x, 77, 1225, 'spruce_log[axis=z]')
        b.fill(x - 2, 69, 1230, x + 2, 69, 1230, 'stone_brick_stairs[facing=north]')
        for i in (-3, 3):
            b.set(x + i, 69, 1230, 'polished_andesite')
        # 同一明间尺度内留出周围通路，东西各取不同的静态轮廓。
        for j in range(-2, 3):
            q = 1 if abs(j) == 2 else 2
            b.fill(x - q, 70, 1222 + j, x + q, 70, 1222 + j, 'polished_blackstone_bricks')
        if x < 380:
            # 西耳房只示花瓣层和当中供位，不绘面相，不补开阖机件。
            b.fill(x - 1, 71, 1221, x + 1, 71, 1223, 'red_terracotta')
            for d in (-1, 1):
                for u, z, f in ((x + d * 2, 1222, 'east' if d > 0 else 'west'),
                                 (x, 1222 + d * 2, 'south' if d > 0 else 'north')):
                    b.set(u, 71, z, 'waxed_cut_copper_stairs[facing=' + f + ']')
                for j in (-1, 1):
                    b.set(x + d, 72, 1222 + j, 'waxed_cut_copper_slab')
                b.set(x + d, 72, 1222, 'red_sandstone_stairs[facing=' + ('east' if d > 0 else 'west') + ']')
                b.set(x + d, 73, 1222, 'sandstone_stairs[facing=' + ('west' if d > 0 else 'east') + ']')
            b.set(x, 72, 1223, 'cut_sandstone_slab')
            b.set(x, 72, 1222, 'chiseled_red_sandstone')
            b.set(x, 73, 1222, 'gold_block')
            b.set(x, 74, 1222, 'yellow_terracotta')
            b.set(x, 75, 1222, 'polished_blackstone_slab')
        else:
            # 东明间经架留轴心和收角。既无转动，也不借外寺楼层间的桥制。
            b.fill(x, 71, 1222, x, 76, 1222, 'stripped_dark_oak_log')
            for j in (-1, 0, 1):
                for i in (-1, 0, 1):
                    if not (i or j):
                        continue
                    b.fill(x + i, 71, 1222 + j, x + i, 74, 1222 + j,
                           'stripped_mangrove_log' if i and j else 'bookshelf')
                    b.set(x + i, 75, 1222 + j, 'warped_planks')
            for d in (-1, 1):
                for y in (71, 73, 75):
                    b.fill(x - 1, y, 1222 + 2*d, x + 1, y, 1222 + 2*d, 'dark_oak_slab')
                    b.fill(x + 2*d, y, 1221, x + 2*d, y, 1223, 'dark_oak_slab')
                for i in (-1, 1):
                    b.set(x + i, 76, 1222 + d, 'prismarine_brick_slab')
    # 楼上两侧不加天桥，收栏止于山面。原楼梯沿东山折回。
    for u in (359, 401):
        b.fill(u, 80, 1228, u, 80, 1229, 'mangrove_fence')
        b.fill(u, 80, 1217, u, 80, 1217, 'mangrove_fence')

    # 上口临空的两边收木护栏，退回楼侧；梯下至明间留通道。
    for x in (398, 400):
        b.fill(x, 80, 1220, x, 80, 1224, 'dark_oak_fence')
        for z in (1220, 1224):
            b.set(x, 80, z, 'stripped_mangrove_log')
            b.set(x, 81, z, 'dark_oak_slab')
    b.set(399, 80, 1220, 'dark_oak_fence')
    b.fill(398, 77, 1219, 398, 77, 1225, 'dark_oak_log[axis=z]')
    b.fill(398, 78, 1220, 398, 78, 1224, 'stripped_spruce_log[axis=z]')
    for y in (76, 86):
        b.fill(395, y + 1, 1221, 398, y + 1, 1221, 'spruce_log[axis=x]')
        b.set(397, y, 1221, 'lantern[hanging=true]')


def _quiet_clamps170(b, a, z):
    """清净地门前每柱一对夹杆石。按图132和2004年照取宽身、通槽和上段横带。"""
    # 不越出原砖脚。每石三格宽、两格进，槽内仍见原木柱，四柱与三间路面均留。
    for d in (-1, 1):
        for i in range(a-1, a+2):
            for j in (z+d, z+2*d):
                b.fill(i, 69, j, i, 70, j, 'smooth_stone')
                b.set(i, 71, j, 'polished_andesite')
                # 石顶下横带向两端折回。用半格阴线取势，不照搬残缺或刻祥云。
                if j == z+2*d:
                    face = 'north' if d > 0 else 'south'
                elif i != a:
                    face = 'west' if i > a else 'east'
                else:
                    face = None
                stone = 'polished_andesite_stairs[facing='+face+',half=top]' if face else 'polished_andesite'
                b.set(i, 72, j, stone)
                b.set(i, 73, j, 'smooth_stone_slab')


def _quiet_arch(b):
    """清净地前夹杆石。样019-1给四柱与轴位，图132与2004年照给石脚，四柱三楼见570第54页。"""
    x, z = 380, 1451
    for s in (-1, 1):
        for span, h in ((4, 82), (10, 80)):
            a = x+s*span
            b.fill(a-1, 68, z-2, a+1, 68, z+2, 'stone_bricks')
            b.fill(a, 69, z, a, h, z, 'stripped_mangrove_log')
            _quiet_clamps170(b, a, z)
            b.fill(a, h-1, z-1, a, h-1, z+1, 'dark_oak_log[axis=z]')
            b.set(a, h, z, 'prismarine_bricks')
    for u, v, h in ((-10,-4,76), (-4,4,79), (4,10,76)):
        b.fill(x+u, h, z, x+v, h, z, 'stripped_dark_oak_log[axis=x]')
        b.fill(x+u+1, h+1, z, x+v-1, h+1, z, 'warped_planks')
        b.fill(x+u, h+2, z, x+v, h+2, z, 'dark_oak_log[axis=x]')
        for i in range(u+1,v):
            if min(i-u,v-i)==1:
                b.set(x+i,h-1,z,'dark_oak_slab[type=top]')
            for d in (-1,1):
                b.set(x+i,h+1,z+d,'yellow_terracotta' if i%2==0 else 'cyan_terracotta')
        for i in range(u-1,v+2):
            y = h+3
            b.fill(x+i,y,z-1,x+i,y,z+1,'dark_prismarine')
            b.set(x+i,y+1,z,'prismarine_brick_slab')
            for d in (-1,1):
                b.set(x+i,y,z+2*d,'dark_prismarine' if i<u or i>v else 'dark_prismarine_slab')
                if i in (u-1,v+1):
                    b.set(x+i,y+1,z+2*d,'dark_prismarine_slab')


def _quiet_gate(b):
    """清净地三间门殿。样019-1、样1203，浅龛和券肩参绢本。"""
    from timber import _Frame, _roof
    # 山门南正面出灰勒脚、浅色龛和中间券洞。原题在券上，匾后留整枋。
    x, z = 380, 1416
    b.fill(369,70,1412,391,76,1419,'red_terracotta')
    b.fill(369,70,1412,391,70,1419,'stone_bricks')
    b.fill(369,71,1412,391,71,1419,'polished_andesite')
    b.fill(369,77,1411,391,77,1421,'dark_prismarine')
    b.fill(378,70,1412,382,74,1419,'air')
    # 券上连枋，南向挑出一格承檐头，匾侧留空。
    b.fill(369,76,1420,391,76,1420,'dark_oak_log[axis=x]')
    b.fill(369,76,1411,391,76,1411,'dark_oak_log[axis=x]')
    for i in (-11, -4, 4, 11):
        u = x+i
        b.fill(u,77,1410,u,77,1422,'dark_oak_log[axis=z]')
        b.fill(u,76,1419,u,76,1420,'dark_oak_log[axis=z]')
        for k in (1411,1421):
            b.set(u,76,k,'warped_planks')
            b.set(u,75,k,'dark_oak_stairs[facing='+('south' if k==1411 else 'north')+',half=top]')
    for d in (-1, 1):
        # 绢本两侧券形较矮，石印本券内有竖梃及下横档，能否透光存疑。留实背，不依对称增造。
        a = x + 7*d
        b.fill(a-2,72,1419,a+2,73,1419,'smooth_sandstone')
        b.fill(a-1,74,1419,a+1,74,1419,'smooth_sandstone')
        b.fill(a-1,72,1418,a+1,73,1418,'smooth_sandstone')
        b.fill(a-1,72,1419,a+1,73,1419,'air')
        b.fill(a-1,74,1418,a+1,74,1418,'smooth_sandstone')
        b.set(a,74,1419,'smooth_sandstone_slab[type=top]')
        b.fill(a-1,72,1419,a+1,72,1419,'birch_fence')
        b.set(a,73,1419,'birch_fence')
        b.fill(a-2,71,1420,a+2,71,1420,'smooth_sandstone_slab[type=top]')
        for t in (-1,1):
            j = 'east' if t>0 else 'west'
            b.set(a+2*t,74,1419,'smooth_sandstone_stairs[facing='+('west' if t>0 else 'east')+']')
            b.set(a+t,74,1419,'smooth_sandstone_stairs[facing='+j+',half=top]')
            c = 1419 if t>0 else 1412
            b.fill(x+3*d,70,c,x+3*d,74,c,'smooth_sandstone')
            b.set(x+2*d,74,c,'smooth_sandstone_stairs[facing='+('east' if d>0 else 'west')+',half=top]')
        # 双扇开在洞内，露门钉色。朝向、叶厚和背面取拟。
        b.fill(x+2*d,70,1415,x+2*d,73,1417,'mangrove_planks')
        b.set(x+2*d,72,1417,'yellow_terracotta')
        b.fill(x+3*d,70,1413,x+3*d,73,1418,'stripped_mangrove_log')
        b.set(x+d,74,1415,'lantern[hanging=true]')
    _roof(_Frame(b,x,z,'s'),78,23,11,2,'xie','green','temple',(-11,-4,4,11))
    _tablet(b,x,75,1419,'清淨地')
    # 绢本前阶有三道踏面，踏心较便门阔，左右有浅色垂带。院内背阶比补。
    b.fill(368,69,1409,392,69,1423,'stone_bricks')
    for c in (1409,1423):
        for m in (368,369,391,392):
            b.set(m,69,c,'smooth_sandstone')
    for c in (1409,1420):
        b.fill(368,70,c,392,70,c+(2 if c==1409 else 3),'smooth_sandstone')
        b.fill(370,70,c,390,70,c+(2 if c==1409 else 3),'polished_andesite')
    b.fill(378,70,1412,382,70,1419,'polished_andesite')
    for d in (-1,1):
        c = z+8*d
        for i in (-3,3):
            b.fill(x+i,69,c,x+i,70,c,'smooth_sandstone')
            b.set(x+i,69,c+d,'smooth_sandstone')
            b.set(x+i,69,c+2*d,'smooth_sandstone_slab')
        b.fill(378,69,c,382,69,c,'stone_bricks')
        b.fill(378,70,c,382,70,c,'stone_brick_stairs[facing='+('north' if d>0 else 'south')+']')
        b.fill(378,69,c+d,382,69,c+d,'stone_bricks')
        b.fill(378,69,c+2*d,382,69,c+2*d,'stone_brick_slab')
    # 以院墙为准，两门心取样019-1的347、409，样1203作位置旁证。
    for u in (347,409):
        _quiet_wicket(b, u)
    _quiet_censer(b)


def _quiet_wicket(b, x):
    """清净地正门两旁的小门。平面宽七、深五，灰瓦披檐，下面是窄门与石台。"""
    z = 1416
    b.fill(x-1,68,z-4,x+1,68,z+4,'andesite')
    b.fill(x-3,69,z-2,x+3,69,z+2,'smooth_sandstone')
    b.fill(x-1,69,z-2,x+1,69,z+2,'polished_andesite')
    b.fill(x-1,70,z-2,x+1,73,z+2,'air')
    for d in (-1,1):
        a = x+2*d
        b.fill(a,70,z-1,a+d,73,z+1,'red_terracotta')
        b.fill(a,70,z-1,a+d,70,z+1,'stone_bricks')
        b.fill(a,71,z-1,a+d,71,z+1,'smooth_sandstone')
        b.fill(a,70,z-1,a,73,z+1,'stripped_mangrove_log')
        for v in (-2,2):
            b.set(a,70,z+v,'smooth_sandstone')
            b.set(a+d,70,z+v,'stone_bricks')
            b.set(a+d,71,z+v,'smooth_sandstone_slab')
        b.fill(x+d,70,z-1,x+d,73,z,'mangrove_trapdoor[open=true,facing='+('east' if d<0 else 'west')+']')
        b.fill(x-1,69,z+3*d,x+1,69,z+3*d,'smooth_stone_slab[type=top]')
        b.fill(x-1,69,z+4*d,x+1,69,z+4*d,'smooth_stone_slab')
        for q in (-2,2):
            b.set(x+q,69,z+3*d,'smooth_sandstone')
            b.set(x+q,69,z+4*d,'smooth_sandstone_slab')
        b.fill(x-3,74,z+d,x+3,74,z+d,'dark_oak_log[axis=x]')
        b.fill(x-4,75,z+d,x+4,75,z+d,'deepslate_tiles')
        b.fill(x-4,75,z+2*d,x+4,75,z+2*d,'deepslate_tile_slab')
        for q in (-4,4):
            b.set(x+q,75,z+2*d,'polished_deepslate')
            b.set(x+q,76,z+2*d,'polished_deepslate_slab')
            b.set(x+q,76,z+d,'polished_deepslate_slab')
    b.fill(x-3,74,z,x+3,74,z,'warped_planks')
    b.fill(x-4,75,z,x+4,75,z,'deepslate_tiles')
    b.fill(x-4,76,z,x+4,76,z,'polished_deepslate_slab')
    for u in (x-4,x+4):
        b.set(u,76,z,'polished_deepslate')
        b.set(u,77,z,'polished_deepslate_slab')


def _quiet_censer(b):
    """绢本大炉，下有浅色承盘和细腰石座，上分腹、外耳、细颈与高盖。"""
    x,z=380,1399
    b.fill(x-4,68,z-3,x+4,68,z+3,'polished_andesite')
    # 石座下宽中收。图中可辨三足，背面有无第四足未明。
    for k in (-1,0,1):
        for j in (-1,0,1):
            b.set(x+k,69,z+j,'smooth_sandstone_slab' if j*k else 'smooth_sandstone')
            b.set(x+k,71,z+j,'smooth_sandstone_slab[type=top]' if j*k else 'smooth_sandstone')
            if not (j*k):
                b.set(x+k,70,z+j,'sandstone_wall' if j or k else 'chiseled_sandstone')
            b.set(x+k,73,z+j,'waxed_weathered_cut_copper_slab[type=top]' if j*k else 'waxed_weathered_cut_copper')
            b.set(x+k,74,z+j,'waxed_weathered_copper')
            if not (j*k):
                b.set(x+k,75,z+j,'waxed_weathered_cut_copper_slab' if j or k else 'waxed_exposed_cut_copper')
    for i,j in ((0,1),(-1,-1),(1,-1)):
        b.set(x+i,72,z+j,'waxed_exposed_cut_copper')
    for d in (-1,1):
        b.set(x+2*d,74,z,'waxed_weathered_cut_copper_stairs[facing='+('east' if d>0 else 'west')+']')
        b.fill(x+2*d,75,z,x+2*d,76,z,'waxed_weathered_cut_copper')
        b.set(x+3*d,76,z,'waxed_weathered_cut_copper_slab[type=top]')
    b.fill(x,76,z,x,78,z,'waxed_weathered_cut_copper')
    for j in (-1,1):
        b.set(x,77,z+j,'waxed_weathered_cut_copper_slab')
        b.set(x+j,77,z,'waxed_weathered_cut_copper_slab')
    b.set(x,79,z,'waxed_exposed_cut_copper_slab')


def _lotus_ambulatory(b):
    """样019-1对读样1704、1203。莲花法藏南向五间，隔墙入前柱线，南接三间抱厦。"""
    from timber import _Frame, _roof
    from voxel import B
    x = 380
    col = 'stripped_mangrove_log'
    beam = 'dark_oak_log[axis=x]'
    tie = 'dark_oak_log[axis=z]'
    inner = (-16, -10, -3, 3, 10, 16)
    # 门廊两侧横墙只到殿的两山。北排外廊正接穿堂，一阶落到原八角殿的脚面。
    b.fill(360,69,1260,400,70,1284,'smooth_stone')
    b.fill(361,70,1261,399,70,1283,'polished_andesite')
    b.fill(364,70,1264,396,70,1280,'spruce_planks')
    b.fill(366,69,1283,394,70,1296,'smooth_stone')
    b.fill(367,70,1283,393,70,1295,'polished_andesite')
    b.fill(370,70,1281,390,70,1292,'spruce_planks')
    b.fill(378,70,1260,382,70,1260,'stone_brick_stairs[facing=south]')
    # 正脊居 Z1272。横墙与前金柱同轴，在廊腿之间仍然闭合。
    def pillar(u, k, top):
        b.set(u,71,k,'smooth_sandstone')
        b.fill(u,72,k,u,top-1,k,col)
        b.set(u,top-1,k,'warped_planks')
    def lattice(u, k, i):
        b.set(u,71,k,'stone_bricks')
        b.set(u,72,k,'mangrove_planks')
        b.set(u,73,k,'dark_oak_planks')
        b.fill(u,74,k,u,76,k,'white_stained_glass_pane')
        if i:
            b.fill(u,74,k,u,76,k,'mangrove_fence')
    # 后窗及尽间用槛，后中门照穿堂通路开启。前面中三间穿抱厦。
    for i in range(-15,16):
        if i in inner:
            continue
        if abs(i)>3:
            lattice(x+i,1264,i%3==0)
        if abs(i)>10:
            lattice(x+i,1280,i%3==0)
    for s in (-1,1):
        side = x + 16*s
        b.fill(side,71,1264,side,81,1280,'red_terracotta')
        b.fill(side,71,1264,side,72,1280,'stone_bricks')
        # 通用隔墙的瓦沿只到周廊外，不在廊内柱间再伸出一段低檐。
        for k in (1279,1281):
            b.fill(x+16*s,73,k,x+19*s,73,k,'air')
        b.fill(side,73,1279,side,73,1279,'red_terracotta')
        for i in (17,18,19):
            b.fill(x+i*s,71,1280,x+i*s,76,1280,'red_terracotta')
            b.set(x+i*s,77,1280,'dark_prismarine')
        # 周廊后段通两山，至隔墙止。侧廊的小披檐压在硬山外。
        for k in (1261,1264,1272,1280,1283):
            pillar(x+19*s,k,78)
            b.fill(x+16*s,78,k,x+19*s,78,k,beam)
        for i in range(16,21):
            y = 79+(20-i)//2
            u = x+i*s
            b.fill(u,y-1,1260,u,y-1,1284,tie)
            b.fill(u,y,1260,u,y,1284,'dark_prismarine' if i%2 else 'dark_prismarine_slab')
        for k in (1261,1283):
            b.fill(x+16*s,79,k,x+19*s,79,k,beam)
        b.set(x+s*18,77,1264,'lantern[hanging=true]')
        # 只沿临侧设一对无名供位。保留旧稿的两侧金色标记，不据书中三间一语添像。
        a = x+6*s
        b.fill(a-2,71,1267,a+2,71,1269,'red_sandstone')
        b.fill(a-1,72,1267,a+1,72,1268,'cut_sandstone')
        b.set(a,73,1268,'gold_block')
        b.set(a,74,1268,'smooth_sandstone_slab')
        for j in (-2,2):
            b.fill(a+j,72,1267,a+j,75,1267,'dark_oak_log')
            b.set(a+j,72,1269,'lantern')
        b.fill(a-2,76,1267,a+2,76,1267,beam)
        b.fill(a-2,76,1268,a+2,76,1268,'warped_slab')
        b.fill(a-1,72,1267,a+1,75,1267,'dark_oak_planks')
    for i in inner:
        for k in (1261,1264,1280,1283):
            pillar(x+i,k,79 if k in (1261,1283) else 80)
        b.fill(x+i,80,1260,x+i,80,1284,tie)
        for k in (1261,1283):
            for j in (-1,1):
                b.set(x+i+j,78,k,'warped_stairs[facing='+('west' if j>0 else 'east')+',half=top]')
    for k in (1261,1283):
        b.fill(364,79,k,396,79,k,beam)
    for k in (1264,1280):
        b.fill(364,80,k,396,80,k,beam)
        b.fill(365,77,k,395,77,k,beam)
        b.fill(365,78,k,395,79,k,'dark_prismarine')
        for i in inner[1:-1]:
            b.set(x+i,78,k,'chiseled_sandstone')
    for k in (1267,1272,1277):
        b.fill(365,81,k,395,81,k,beam)
        for i in (-12,12):
            b.fill(x+i,79,k,x+i,80,k,'chain')
            b.set(x+i,78,k,'lantern[hanging=true]')
    _roof(_Frame(b,x,1272,'s'),81,33,17,5,'gable','green','temple',inner)
    # 正身与抱厦共中三间柱轴。两侧槛窗，正面三扇门路，两端过间仍留对向檐廊。
    for s in (-1,1):
        for k in range(1284,1292):
            lattice(x+10*s,k,k%3==0)
        for k in (1283,1287,1292,1295):
            pillar(x+13*s,k,78)
            b.fill(x+10*s,78,k,x+13*s,78,k,beam)
        pillar(x+10*s,1287,78)
        b.fill(x+10*s,77,1283,x+10*s,78,1292,tie)
        b.fill(x+13*s,78,1283,x+13*s,78,1295,tie)
    for i in inner[1:-1]:
        for k in (1292,1295):
            pillar(x+i,k,78)
        b.fill(x+i,78,1282,x+i,78,1296,tie)
    for k in (1292,1295):
        b.fill(367,78,k,393,78,k,beam)
        b.fill(370,77,k,390,77,k,'dark_prismarine')
    for i in (-9,-4,-2,2,4,9):
        # 扇收入门内一格，裙板、腰串、格心各自分出。开合只为参观。
        b.fill(x+i,71,1291,x+i,72,1292,'mangrove_planks')
        b.fill(x+i,73,1291,x+i,73,1292,tie)
        b.fill(x+i,74,1291,x+i,75,1292,'mangrove_fence')
        b.fill(x+i,76,1291,x+i,76,1292,'mangrove_planks')
    for i in (-7,0,7):
        a = x+i
        b.fill(a-2,69,1297,a+2,69,1297,'stone_bricks')
        b.fill(a-2,70,1297,a+2,70,1297,'stone_brick_stairs[facing=north]')
        b.fill(a-2,69,1298,a+2,69,1298,'stone_brick_stairs[facing=north]')
    for i in (-10,-4,4,10):
        b.set(x+i,69,1297,'stone_bricks')
        b.set(x+i,70,1297,'smooth_stone')
        b.set(x+i,69,1298,'smooth_stone')
    for i in (-6,6):
        b.set(x+i,76,1295,'lantern[hanging=true]')
        b.set(x+i,78,1287,'chain')
        b.set(x+i,77,1287,'lantern[hanging=true]')
    # 悬山向两边挑过抱厦山墙，转角与周廊合用一层檐。山尖封在内柱线上。
    shell = B()
    _roof(_Frame(shell,x,1287,'s'),79,27,11,5,'gable','green','temple',inner[1:-1])
    for (u,y,k),m in shell.blocks.items():
        if k<1283:
            continue
        if abs(u-x)==13 and 1283<=k<=1292 and m in ('white_terracotta','red_terracotta','chiseled_sandstone'):
            b.set(x+(10 if u>x else -10),y,k,m)
            continue
        b.set(u,y,k,m)
    for u in (370,390):
        b.fill(u,79,1284,u,79,1290,'red_terracotta')
    b.fill(370,79,1287,390,79,1287,beam)
    for k in (1283,1284):
        b.fill(367,80,k,393,80,k,beam)
    _tablet(b,x,76,1295,'蓮花法藏')


def _source_court(b):
    # 法源楼前垂花门。前出悬柱，内开折屏。三面廊到门两侧均应可穿。
    x, z = 492, 1376
    for s in (-1,1):
        # 东、西墙与廊线相交。柱间净空三格，保留檐条，用横枋承住上方墙帽。
        u = x+24*s
        b.fill(u-1,70,z-1,u+1,72,z+1,'air')
        b.fill(u-1,73,z-1,u+1,73,z+1,'dark_oak_log[axis=x]')
        a = x+7*s
        b.fill(a,70,z-1,a,73,z+1,'air')
        b.fill(a,74,z-1,a,74,z+1,'dark_oak_log[axis=z]')
        b.fill(x+3*s,75,z+3,x+3*s,75,z+5,'stripped_mangrove_log[axis=z]')
        b.fill(x+3*s,73,z+5,x+3*s,74,z+5,'mangrove_planks')
        b.set(x+3*s,72,z+5,'chiseled_sandstone')
        b.set(x+3*s,71,z+5,'dark_prismarine_slab[type=top]')
        b.fill(x+2*s,70,z-2,x+2*s,74,z-1,'dark_oak_planks')
        b.fill(x+2*s,72,z-2,x+2*s,73,z-1,'mangrove_fence')
    b.fill(x-4,76,z+5,x+4,76,z+5,'dark_oak_log[axis=x]')
    b.fill(x-5,77,z+4,x+5,77,z+5,'deepslate_tiles')
    b.fill(x-5,77,z+6,x+5,77,z+6,'deepslate_tile_slab')
    # 乾隆四十四年二月活计档提及清净地东边新建楼座上的琉璃塔。
    # 落在主脊正中是推定，层数和色釉无详图。
    z = 1340
    b.fill(x-1,90,z-1,x+1,90,z+1,'dark_prismarine')
    for h in (91, 93):
        b.set(x,h,z,'yellow_terracotta')
        for i,k in ((-1,0),(1,0),(0,-1),(0,1)):
            b.set(x+i,h,z+k,'prismarine_bricks')
        b.fill(x-1,h+1,z-1,x+1,h+1,z+1,'dark_prismarine')
    b.set(x,95,z,'yellow_terracotta')
    b.set(x,96,z,'lightning_rod[facing=up]')


def _quiet_tower(b, side):
    """清净地。图9南北三间，裙檐下周匝。绢本向院大券居中，山面只见一券。"""
    from timber import _Frame, _roof
    # 样019-1与样1203两楼贴各自的院墙，依两墙放样，门殿中线偏东。
    # 楼身三间在样019-1为短、长、短，侧柱、楼板梁、上层券心三者同轴。
    x, z = 378 + 43 * side, 1392
    bays = (-8, -4, 4, 8)
    w = 'stripped_mangrove_log'
    # 外檐柱线十二乘二十，内身八乘十六，前后两梢各让出一格可行的廊心。
    b.fill(x-7*side, 69, z-11, x+6*side, 69, z+11, 'smooth_stone')
    b.fill(x-6, 69, z-10, x+6, 69, z+10, 'polished_andesite')
    b.fill(x-3, 69, z-7, x+3, 69, z+7, 'spruce_planks')
    # 阶沿外檐明间净口收边，跨度参柱脚推拟。两端避开廊柱。
    b.fill(x-8*side, 69, z-3, x-8*side, 69, z+3,
           'stone_brick_stairs[facing=' + ('east' if side > 0 else 'west') + ']')
    for d in (-1, 1):
        for i in (-6, -4, 4, 6):
            b.fill(x+i, 70, z+10*d, x+i, 76, z+10*d, w)
            b.set(x+i, 70, z+10*d, 'smooth_sandstone')
        for k in bays:
            b.fill(x+6*d, 70, z+k, x+6*d, 76, z+k, w)
            b.set(x+6*d, 70, z+k, 'smooth_sandstone')
        for y in (70, 80):
            a, c = x + 4*d, z + 8*d
            b.fill(a, y, z-8, a, y+6, z+8, 'mangrove_planks')
            # 山面板止于柱间，避免后画的南山面盖过西南角柱。
            b.fill(x-3, y, c, x+3, y+6, c, 'mangrove_planks')
            if y == 70:
                # 楼下向院设门，次间槛窗。外侧只开窗。
                for k in (-7, -6, -5, 5, 6, 7):
                    b.fill(a, y+1, z+k, a, y+4, z+k, 'white_stained_glass_pane')
                b.fill(a, y, z-2, a, y+4, z+2, 'air' if d == -side else 'mangrove_planks')
                # 绢本西楼下层可见柱后白格棂、红边。门洞五格两旁作收扇状。
                for sign in (-1, 1):
                    b.fill(a, 70, z+3*sign, a, 75, z+3*sign, w)
                    b.fill(a, 72, z+6*sign, a, 74, z+6*sign, 'mangrove_fence')
                b.fill(x-2, y+1, c, x+2, y+4, c, 'white_stained_glass_pane')
                b.fill(x, y, c, x, y+5, c, w)
            else:
                # 第十六景绢本两楼上层朱板缝、赭色券心和肩上金线。玻璃仅代透光，
                # 不推定券内材料。南山一券，北面依南面拟补。
                for j in (-6, 0, 6):
                    half = 2 if not j else 1
                    b.fill(a, 81, z+j-half, a, 83 if not j else 82, z+j+half, 'brown_stained_glass_pane')
                    b.fill(a, 84 if not j else 83, z+j-half+1, a, 84 if not j else 83, z+j+half-1, 'brown_stained_glass_pane')
                    b.set(a, 85 if not j else 84, z+j, 'yellow_terracotta')
                    for t in (-1, 1):
                        b.set(a, 84 if not j else 83, z+j+t*half,
                              'smooth_sandstone_stairs[half=top,facing=' + ('north' if t < 0 else 'south') + ']')
                for j in (-3, 3):
                    b.fill(a, 80, z+j, a, 85, z+j, 'stripped_mangrove_log')
                    b.fill(x+j, 80, c, x+j, 85, c, 'stripped_mangrove_log')
                b.fill(x-2, 81, c, x+2, 83, c, 'brown_stained_glass_pane')
                b.fill(x-1, 84, c, x+1, 84, c, 'brown_stained_glass_pane')
                b.set(x, 85, c, 'yellow_terracotta')
                for t in (-1, 1):
                    b.set(x+2*t, 84, c, 'smooth_sandstone_stairs[half=top,facing=' + ('west' if t<0 else 'east') + ']')
            for k in bays:
                b.fill(a, y, z+k, a, y+6, z+k, w)
            b.fill(a, y+6, z-8, a, y+6, z+8, 'warped_planks')
            b.fill(x-3, y+6, c, x+3, y+6, c, 'warped_planks')
        b.fill(x+6*d, 76, z-10, x+6*d, 76, z+10, 'dark_prismarine')
        b.fill(x-6, 76, z+10*d, x+6, 76, z+10*d, 'dark_prismarine')
        # 下层廊枋与内柱间有短梁。北侧靠梯的梁头止于梯井边。
        for k in bays:
            for j in (-1, 1):
                b.set(x+6*d, 75, z+k+j, 'warped_stairs[half=top,facing=' + ('north' if j > 0 else 'south') + ']')
            b.fill(x+4*d, 76, z+k, x+6*d, 76, z+k, 'dark_oak_log[axis=x]')
        for q in (-4, 4):
            b.fill(x+q, 76, z+8*d, x+q, 76, z+10*d, 'dark_oak_log[axis=z]')
        for k in (-6, 6):
            b.set(x+6*d, 75, z+k, 'lantern[hanging=true]')
    # 外挑下檐，楼面外一圈平座边线。上层单檐歇山，南北脊。
    for i in range(-8, 9):
        for k in range(-12, 13):
            r = max(abs(i)-4, abs(k)-8)
            if i*side > 7:
                continue
            if r > 0:
                turn = min(abs(i)-4, abs(k)-8) >= 3
                h = 77 + (4-r)//2
                b.set(x+i, h, z+k, 'polished_deepslate' if turn else 'deepslate_tiles' if r%2 else 'deepslate_tile_slab')
                if turn:
                    b.set(x+i, h+1, z+k, 'polished_deepslate_slab')
                if r <= 2:
                    b.set(x+i, 77, z+k, 'dark_oak_planks')
            if r == 1:
                # 绢本平座边缘有白带，下露一道朱色承边。
                b.set(x+i, 78, z+k, 'red_terracotta')
            if r <= 1:
                b.set(x+i, 79, z+k, 'smooth_sandstone' if r == 1 else 'spruce_planks')
    for y in (77, 87):
        for k in bays:
            b.fill(x-4, y, z+k, x+4, y, z+k, 'dark_oak_log[axis=x]')
        for d in (-1, 1):
            b.fill(x+4*d, y, z-8, x+4*d, y, z+8, 'dark_oak_log[axis=z]')
    _roof(_Frame(b, x, z, 'w' if side > 0 else 'e'), 88, 17, 9, 2, 'xie', 'gray', 'temple', bays)
    # 贴外墙两格宽直跑。梯口、栏与器架均属推设，楼下只留门、窗、梁、灯。
    for n in range(10):
        k, h = z+5-n, 70+n
        for i in (x+side*2, x+side*3):
            if n >= 4:
                b.fill(i, h+1, k, i, max(h+3, 79), k, 'air')
            b.set(i, h, k, 'spruce_stairs[facing=north]')
            if n:
                b.set(i, h-1, k, 'dark_oak_planks')
    # 顺梯收井，截断的北梁在楼板下沿井长边回接。
    for j in (1, 4):
        b.fill(x+side*j, 78, z-8, x+side*j, 78, z+4, 'dark_oak_log[axis=z]')
    b.fill(x+side, 78, z-5, x+4*side, 78, z-5, 'dark_oak_log[axis=x]')
    # 低段上空还原楼板。升到脚面77之前不进洞。
    b.fill(x+2*side, 79, z+1, x+3*side, 79, z+5, 'spruce_planks')
    b.fill(x+side, 80, z-4, x+side, 80, z, 'dark_oak_fence')
    b.fill(x+2*side, 80, z+1, x+3*side, 80, z+1, 'dark_oak_fence')
    for d in (-1, 1):
        b.fill(x-3, 86, z+5*d, x+3, 86, z+5*d, 'dark_oak_log[axis=x]')
        b.set(x, 85, z+5*d, 'lantern[hanging=true]')
        b.fill(x-4*side, 76, z+4*d, x+side, 76, z+4*d, 'dark_oak_log[axis=x]')
        b.set(x, 75, z+4*d, 'lantern[hanging=true]')
    # 西楼下层的槅窗见绢本。上半槅心留光，朱下槛及靠柱的收扇不侵梯道。
    # 东楼院面按西楼相对拟置。上券内未辨罩纱、木板或敞口，不增铃和匾。
    front = x-4*side
    for d in (-1,1):
        b.fill(front,71,z+5*d,front,71,z+7*d,'mangrove_planks')
        b.fill(front,74,z+5*d,front,74,z+7*d,'mangrove_fence')
        b.fill(front+side,70,z+3*d,front+side,71,z+3*d,'mangrove_planks')
        b.fill(front+side,72,z+3*d,front+side,74,z+3*d,'mangrove_fence')
        b.set(front+side,75,z+3*d,'dark_oak_log[axis=x]')
        # 平座下压边露朱带，两端有浅色线。顶板沿原挑头。
        for k in (-8,-4,4,8):
            b.set(x+5*d,78,z+k,'chiseled_sandstone')
    # 两座的器物原位不详，依东钟西鼓拟置，各仅一架，不另题字。
    a = x-side
    if side > 0:
        b.fill(x-4, 86, z, x+4, 86, z, 'dark_oak_log[axis=x]')
        b.set(a, 85, z, 'chain')
        b.set(a, 84, z, 'waxed_exposed_copper')
        for i in (-1, 0, 1):
            for k in (-1, 0, 1):
                if not i and not k:
                    continue
                b.set(a+i, 81, z+k, 'waxed_weathered_cut_copper_slab[type=top]' if i*k else 'waxed_weathered_cut_copper')
                b.set(a+i, 82, z+k, 'waxed_oxidized_copper')
                b.set(a+i, 83, z+k, 'waxed_exposed_cut_copper_slab' if i*k else 'waxed_exposed_cut_copper')
        b.set(a, 83, z, 'waxed_weathered_cut_copper')
    else:
        # 横卧于两道木架，鼓面南北相背，斜收四隅。器物的朝向和颜色均无确证。
        for d in (-1, 1):
            b.fill(a-1, 80, z+d, a+1, 80, z+d, 'dark_oak_log[axis=x]')
            b.set(a+d, 80, z, 'dark_oak_log[axis=z]')
            for t in (-1, 1):
                b.set(a+d, 81, z+t, 'dark_oak_planks')
            for k in (-1, 0, 1):
                for h in (81, 82, 83):
                    if k and h != 82:
                        mat = ('smooth_sandstone_stairs[half=' + ('top' if h == 81 else 'bottom') +
                               ',facing=' + ('west' if k == 1 else 'east') + ']')
                    else:
                        mat = 'smooth_sandstone'
                    b.set(a+k, h, z+2*d, mat)
        for k in (-1, 0, 1):
            b.fill(a, 81, z+k, a, 83, z+k, 'red_terracotta')
            b.set(a, 84, z+k, 'mangrove_slab')
            for d in (-1, 1):
                b.set(a+d, 82, z+k, 'stripped_mangrove_log[axis=z]' if k else 'mangrove_planks')
                b.set(a+d, 83, z+k, 'mangrove_stairs[facing=' + ('west' if d==1 else 'east') + ']')


def _quiet_square(b, x, z):
    """《清净地全样》方殿内五间见方，内柱线通长四十，四面各加三格廊。题额保留原横枋位置。"""
    from timber import _Frame, _roof
    b.fill(x-24, 69, z-23, x+24, 70, z+24, 'stone_bricks')
    b.fill(x-24, 71, z-23, x+24, 71, z+24, 'smooth_stone')
    b.fill(x-22, 71, z-22, x+22, 71, z+22, 'polished_andesite')
    cols = (-20, -12, -4, 4, 12, 20)
    for d in (-1, 1):
        for n in (0, 1, 2):
            # 北沿台明齐檐柱，南沿出一格。后阶不抵双亭踏步。
            c = z+((24 if d < 0 else 25)+n)*d
            if n < 2:
                b.fill(x-3, 69, c, x+3, 70-n, c, 'stone_bricks')
            b.fill(x-3, 71-n, c, x+3, 71-n, c,
                   'stone_brick_stairs[facing=' + ('south' if d < 0 else 'north') + ']')
            for j in (-4, 4):
                b.fill(x+j, 69, c, x+j, 71-n, c, 'smooth_stone')
        for along in (True, False):
            def line(lo, hi, v, y, top, m):
                if along:
                    b.fill(x+lo, y, z+v*d, x+hi, top, z+v*d, m)
                else:
                    b.fill(x+v*d, y, z+lo, x+v*d, top, z+hi, m)
            for u, v in zip(cols, cols[1:]):
                if along and u < 0 < v:
                    for t in (-3, 3):
                        # 明间朱扇向内折收，薄边让出两侧视线。
                        side = 'east' if t < 0 else 'west'
                        for r in (19, 20):
                            line(t, t, r, 72, 79, 'mangrove_trapdoor[open=true,facing='+side+']')
                        line(t, t, 20, 80, 80, 'mangrove_planks')
                    continue
                line(u+1, v-1, 20, 72, 73, 'stone_bricks')
                line(u+1, v-1, 20, 74, 74, 'mangrove_planks')
                line(u+1, v-1, 20, 74 if along and d<0 else 75, 79, 'white_stained_glass_pane')
                # 第十六景正面次间见红梃、横抹头与高灰槛。北、西两面按南东相配。
                mid = (u + v) // 2
                line(mid, mid, 20, 74, 79, 'stripped_mangrove_log')
                if not along or d > 0:
                    for m in (u+1, mid+1):
                        line(m, m+2, 20, 78, 78, 'mangrove_fence')
                line(u+1, v-1, 20, 80, 80, 'mangrove_planks')
            for v in (20, 23):
                axis = 'x' if along else 'z'
                line(-v, v, v, 83, 83, 'dark_oak_log[axis=' + axis + ']')
                for i in (cols if v == 20 else (-23, *cols, 23)):
                    line(i, i, v, 72, 72, 'smooth_sandstone')
                    line(i, i, v, 73, 81, 'stripped_mangrove_log')
                    line(i, i, v, 82, 82, 'chiseled_sandstone')
                    if v == 23:
                        # 外廊柱头收短木，柱脚间留净路。额在内槽明间，不移至外柱。
                        for step in (-1,1):
                            if -23 < i + step < 23:
                                face = ('east' if step < 0 else 'west') if along else ('south' if step < 0 else 'north')
                                line(i+step, i+step, 23, 82, 82, 'warped_stairs[half=top,facing='+face+']')
                        for j in (21, 22):
                            line(i, i, j, 83, 83, 'dark_oak_log[axis=' + ('z' if along else 'x') + ']')
                        if abs(i) < 21:
                            line(i, i, 24, 83, 83, 'dark_prismarine')
            line(-20, 20, 20, 81, 82, 'warped_planks')
            for q in (-16, 16):
                line(q, q, 22, 83, 83, 'dark_oak_log[axis=' + axis + ']')
                line(q, q, 22, 82, 82, 'chain')
                line(q, q, 22, 81, 81, 'lantern[hanging=true]')
    for j in (-12, -4, 4, 12):
        b.fill(x-20, 83, z+j, x+20, 83, z+j, 'dark_oak_log[axis=x]')
        b.fill(x+j, 83, z-20, x+j, 83, z+20, 'dark_oak_log[axis=z]')
        if abs(j) == 12:
            # 样019-1仅见间架，以下用两列内柱承侧梁，中间让出礼佛与供座。
            for k in (-12, -4, 4, 12):
                b.set(x+j, 72, z+k, 'smooth_sandstone')
                b.fill(x+j, 73, z+k, x+j, 81, z+k, 'stripped_mangrove_log')
                b.set(x+j, 82, z+k, 'chiseled_sandstone')
                for n in (-1, 1):
                    b.set(x+j+n, 82, z+k, 'dark_oak_stairs[half=top,facing=' + ('west' if n > 0 else 'east') + ']')
            for k in (-7, 7):
                b.set(x+j, 82, z+k, 'chain')
                b.set(x+j, 81, z+k, 'lantern[hanging=true]')
            continue
        for d in (-1, 1):
            b.set(x+j, 82, z+12*d, 'chain')
            b.set(x+j, 81, z+12*d, 'lantern[hanging=true]')
    _roof(_Frame(b, x, z, 's'), 84, 41, 41, 5, 'hip', 'green', 'temple', cols)


def _quiet_octagon(b, x, z, *, through=False):
    """双亭殿取绢本格心、裙板和下檐，穿堂一座仅取晚图轮廓，南北不设门槛。"""
    from timber import _polygon
    r, f = (8, 70) if through else (8, 71)
    corners, deck, tiles = _polygon(8, r)
    for i, k, edge in deck:
        if not through:
            b.set(x+i, 69, z+k, 'stone_bricks')
        b.set(x+i, f-1, z+k, 'smooth_stone' if edge else 'polished_andesite')
    if not through:
        for d in (-1, 1):
            for n in (1, 2):
                c = z + (r+1+n)*d
                if n == 1:
                    b.fill(x-2, 69, c, x+2, 69, c, 'stone_bricks')
                b.fill(x-2, f-n, c, x+2, f-n, c,
                       'stone_brick_stairs[facing=' + ('south' if d < 0 else 'north') + ']')
                for i in (-3, 3):
                    b.fill(x+i, 69, c, x+i, f-n, c, 'smooth_stone')
    # 折面板壁须在转角连成一体。实心浅色玻璃表示纸糊格扇，直段用薄片。
    def belt(nodes, low, high, top):
        for j, (a, c) in enumerate(nodes):
            u, v = nodes[j-1]
            axis = c == v
            diag = not axis and u != a
            if abs(u) < abs(a):
                u, v, a, c = a, c, u, v
            for h in range(low, high+1):
                if h == high:
                    m = 'dark_oak_planks'
                elif h == high-1:
                    m = 'dark_prismarine'
                elif not top and h < low+2:
                    m = 'mangrove_planks' if h != low or not through else 'stone_bricks'
                elif h == low+2 and not top:
                    m = 'stripped_mangrove_log[axis=' + ('z' if a == u else 'x') + ']'
                else:
                    m = 'white_stained_glass' if diag else 'white_stained_glass_pane'
                b.branch(x+a, h, z+c, x+u, h, z+v, m)
            if not axis:
                i, k = (a+u)//2, (c+v)//2
                if diag:
                    # 中梃落在朝外一列，四向对称。
                    i = (abs(a+u)+1)//2 * (1 if a+u > 0 else -1)
                    k = (abs(c+v))//2 * (1 if c+v > 0 else -1)
                b.fill(x+i, low, z+k, x+i, high-2, z+k, 'mangrove_planks')
            if axis and not top:
                b.fill(x-2, low, z+c, x+2, high-2, z+c, 'air')
                for i in (-2, 2):
                    if not through:
                        b.fill(x+i, low, z+c, x+i, high-2, z+c, 'mangrove_planks')
                        b.fill(x+i, low+2, z+c, x+i, high-3, z+c, 'mangrove_fence')
            if diag and not top:
                # 斜窗中梃取相邻一列，留足窗下空间。
                b.set(x+i, high-1, z+k, 'yellow_terracotta')
        for i, k in nodes:
            b.fill(x+i, low, z+k, x+i, high, z+k, 'stripped_mangrove_log')
            b.set(x+i, low, z+k, 'prismarine_bricks' if top else 'smooth_sandstone')
            b.set(x+i, high-1, z+k, 'chiseled_sandstone')
            b.set(x+i, high, z+k, 'warped_planks')
    e = 77 if through else 79
    belt(corners, f, e-1, False)
    for d in (-1, 1):
        b.fill(x-3, e-1, z+d*3, x+3, e-1, z+d*3, 'dark_oak_log[axis=x]')
        b.fill(x+3*d, e-1, z-r, x+3*d, e-1, z+r, 'dark_oak_log[axis=z]')
        b.set(x+3*d, e-2, z, 'lantern[hanging=true]')
    b.fill(x-r, e-1, z, x+r, e-1, z, 'dark_oak_log[axis=x]')
    b.fill(x, e-1, z-r, x, e-1, z+r, 'dark_oak_log[axis=z]')
    b.set(x, e-1, z, 'chiseled_sandstone')
    for d in (-1, 1):
        # 斜面槛窗下用小木隔段收束，转角柱肩外挑承檐。
        for t in (-1, 1):
            for i, k in ((t*3, d*(r+1)), (t*(r+1), d*3)):
                b.set(x+i, e-1, z+k, 'dark_oak_slab[type=top]')
            if not through:
                b.set(x+6*t, f+1, z+5*d, 'chiseled_sandstone')
    # 只留一层殿内空间。双檐以小八角高窗承上盖，下檐止于高窗外。
    def canopy(rows, start, skirt):
        for i, k, rise, seam in rows:
            if skirt and max(abs(i), abs(k), (abs(i)+abs(k))/sqrt(2)) < 6.5:
                continue
            h = start + rise//2
            if h > start:
                b.set(x+i, h-1, z+k, 'dark_prismarine')
            b.set(x+i, h, z+k, 'prismarine_bricks' if seam else
                  'dark_prismarine' if rise%2 else 'dark_prismarine_slab')
            if not i and not k:
                b.set(x, h+1, z, 'polished_andesite')
                b.set(x, h+2, z, 'andesite_wall')
    if not through:
        upper, _, small = _polygon(8, 6)
        belt(upper, e, e+5, True)
        canopy(small, e+6, False)
    canopy(tiles, e, not through)
    if not through:
        # 东亭绢本下檐正面柱间有朱框格心、腰串和裙板。西座依对置关系参配。
        # 支扇只占左右旁梃，南北中间均留三格。穿堂的第三座不用此做法。
        for s in (-1, 1):
            a = x + 2*s
            b.fill(a,71,z+7,a,72,z+7,'mangrove_planks')
            b.set(a,73,z+7,'stripped_mangrove_log[axis=z]')
            b.fill(a,74,z+7,a,75,z+7,'yellow_stained_glass_pane')
            b.set(a,76,z+7,'mangrove_planks')
            b.set(a,76,z+8,'chiseled_sandstone')
        b.fill(x-1,76,z+8,x+1,76,z+8,'mangrove_fence')
        b.fill(x-2,77,z+8,x+2,77,z+8,'dark_prismarine')
        b.set(x,77,z+8,'warped_planks')


def _quiet_rear_screen(b):
    """绢本第十六景楼南面。上下明间及两次间落地，外侧槛墙。开扇位置按通行推定。"""
    line = 1227
    for h in (70, 80):
        # 南面两外间窗下有一道灰色槛墙。中三间改长扇，东次间下层留双扇开口。
        for left, right in ((359,365), (365,371), (389,395), (395,401)):
            for x in range(left + 1, right):
                b.set(x, h, line, 'stone_bricks')
                b.set(x, h+1, line, 'polished_andesite')
                b.set(x, h+2, line, 'mangrove_planks')
                b.fill(x, h+3, line, x, h+5, line,
                       'mangrove_planks' if x == (left+right)//2 else 'white_stained_glass_pane')
                b.set(x, h+6, line, 'mangrove_fence')
        for left, right in ((371,376), (376,384), (384,389)):
            for x in range(left + 1, right):
                edge = x in (left + 1, right - 1)
                opened = (left == 376 or (h == 70 and left == 384)) and not edge
                if opened:
                    b.fill(x, h, line, x, h+4, line, 'air')
                else:
                    b.fill(x, h, line, x, h+1, line, 'mangrove_planks')
                    b.fill(x, h+2, line, x, h+4, line,
                           'mangrove_fence' if edge else 'white_stained_glass_pane')
                    b.set(x, h+1, line+1, 'mangrove_trapdoor[open=true,facing=south]')
                b.set(x, h+5, line, 'stripped_mangrove_log[axis=x]')
                b.set(x, h+6, line, 'mangrove_fence')
            # 图上各间悬短黄条，未辨材质，无题字。
            b.fill(left+2, h+5, line+1, right-2, h+5, line+1, 'bamboo_mosaic_slab[type=top]')
    # 上层廊外侧红栏带间隔板，浅色横线和格板只示轮廓。保留原八处栏柱及其柱头。
    for a, c in zip((359,365,371,376,384,389,395),(365,371,376,384,389,395,401)):
        for x in range(a+1, c):
            if (x-a)%2 == 0 and x<c-1:
                b.set(x, 80, 1231, 'mangrove_planks')
                b.set(x, 81, 1231, 'mangrove_slab')
            b.set(x, 79, 1231, 'smooth_sandstone')


def _quiet_rear(b):
    """后佛楼。七间楼的北廊临墙，南廊俯临穿堂。两段短廊在入口处与台明齐平。"""
    # 样019-1，后檐与后墙贴近。落柱收在墙线，北廊取窄。墙根不留出界踏道。
    b.fill(377, 69, 1216, 383, 69, 1216, 'stone_bricks')
    b.fill(359, 79, 1216, 401, 79, 1216, 'smooth_stone')
    b.fill(359, 80, 1216, 401, 80, 1216, 'mangrove_fence')
    b.fill(359, 80, 1217, 401, 80, 1217, 'air')
    b.fill(359, 79, 1217, 401, 79, 1217, 'dark_oak_planks')
    for h in (70, 80):
        b.fill(359, h+8, 1216, 401, h+8, 1216, 'dark_oak_log[axis=x]')
        for i in (359, 365, 371, 376, 384, 389, 395, 401):
            b.fill(i, h, 1216, i, h+7, 1216, 'stripped_mangrove_log')
            b.set(i, h, 1216, 'smooth_sandstone')
            b.fill(i, h+8, 1216, i, h+8, 1218, 'dark_oak_log[axis=z]')
        # 绢本正面楼上有一带红栏。中三间下设裙板，两端保留槛墙，明间通向檐廊。
        for d in (-1, 1):
            for j in (5, 6, 7, 8):
                b.set(380+j*d, h, 1227, 'mangrove_planks')
            b.fill(380+3*d, h, 1227, 380+3*d, h+5, 1227, 'mangrove_planks')
            b.fill(380+3*d, h+2, 1227, 380+3*d, h+4, 1227, 'mangrove_fence')
        for i in (362, 398):
            b.fill(i, h+7, 1216, i, h+7, 1218, 'dark_oak_log[axis=z]')
    for i in (359, 365, 371, 376, 384, 389, 395, 401):
        b.set(i, 80, 1231, 'mangrove_planks')
        b.set(i, 81, 1231, 'smooth_sandstone_slab')
    # 原画有楼前石阶，后插入穿堂，阶位不详。踏步让出接廊和正门，分落左右通偏院。
    for d in (-1, 1):
        b.fill(380+11*d, 69, 1232, 380+13*d, 69, 1232, 'stone_brick_stairs[facing=north]')
    # 消去穿堂内多出的踏步棱。
    for z in (1232, 1239, 1240, 1258, 1259, 1268):
        b.fill(378, 69, z, 382, 69, z, 'stone_bricks')


def _fayuan_rooms(b):
    """样019-1东偏院。三间北房错接静室，按柱网取通廊和两面步檐。"""
    from timber import _Frame, _roof, _facade, _post
    wood,beam,cross = 'stripped_warped_stem','spruce_log[axis=x]','spruce_log[axis=z]'
    def post(x,z,h):
        _post(_Frame(b,x,z,'s'),0,0,70,h,wood,'smooth_stone','dark_prismarine')

    # 西山与分院墙同线，屋内不留穿窗的墙帽挑瓦。
    b.fill(525,73,1299,525,73,1313,'air')
    # 室身与檐柱分列。静室三间外两侧另窄一带，不作五间等宽房。
    for x,z,cols,r,depth,side,h in (
            (537,1306,(-13,-4,4,13),7,4,0,77),
            (568,1333,(-14,-5,5,14),11,8,4,78)):
        frame = _Frame(b,x,z,'s')
        a,c = x+cols[0],x+cols[-1]
        l,j = z-r,z+r
        p,q = a-side,c+side
        b.fill(p-1,69,l-1,q+1,69,j+1,'smooth_stone')
        b.fill(p,69,l,q,69,j,'spruce_planks')
        for s in (-1,1):
            k = z+s*r
            _facade(frame,cols,s*depth,70,h,2,'study',False)
            b.fill(p,h-1,k,q,h-1,k,beam)
            b.fill(p,h-2,k,q,h-2,k,'dark_prismarine')
            b.fill(x-2,69,k+s*2,x+2,69,k+s*2,
                   'stone_brick_stairs[facing='+('north' if s>0 else 'south')+']')
            for u in (p,q,*[x+t for t in cols]):
                post(u,k,h)
        for u in (a,c):
            b.fill(u,70,z-depth+1,u,70,z+depth-1,'stone_bricks')
            b.fill(u,71,z-depth+1,u,h-2,z+depth-1,'white_terracotta')
            for k in (z-depth,z+depth):
                post(u,k,h)
            for k in (z-3,z+3):
                post(u,k,h)
            if u!=524:
                b.fill(u,72,z-1,u,h-4,z+1,'white_stained_glass_pane')
                b.fill(u,72,z,u,h-4,z,'stripped_spruce_log')
        for u in (p,q):
            if side:
                for k in (z-depth,z+depth):
                    post(u,k,h)
                b.fill(u,h-2,l,u,h-2,j,'dark_prismarine')
            b.fill(u,h-1,l,u,h-1,j,cross)
        for v in cols:
            b.fill(x+v,h-1,l,x+v,h-1,j,cross)
        for v in (-depth,0,depth):
            b.fill(a,h-1,z+v,c,h-1,z+v,beam)
        # 内檐未见陈设清单。只以两道木枋、挂落收住次间，不立供座。
        for v in cols[1:3]:
            u=x+v
            b.fill(u,h-2,z-depth+1,u,h-2,z+depth-1,cross)
            for k in (z-depth+1,z+depth-1):
                b.fill(u,h-3,k,u,h-3,k,'spruce_fence')
            b.set(u,h-3,z,'lantern[hanging=true]')
        _roof(frame,h,q-p+1,2*r+1,2,'juan_xie' if side else 'gable','gray','study',cols)

    # 连接东山的贴廊。南端并入静室西步檐，北端止于墙角小格。
    b.fill(550,69,1296,554,69,1322,'smooth_stone')
    b.fill(551,69,1296,553,69,1322,'spruce_planks')
    for u in (550,554):
        b.fill(u,75,1296,u,75,1321,cross)
        for k in (1296,1299,1302,1310,1313,1317,1322):
            if k!=1322:
                post(u,k,76)
    for k in (1296,1299,1302,1310,1313,1317):
        b.fill(550,75,k,554,75,k,beam)
    # 两面短步檐都可以折进廊。静室西步檐另由院中登阶。
    b.fill(550,70,1303,550,74,1309,'white_terracotta')
    b.fill(550,71,1305,550,73,1307,'white_stained_glass_pane')
    for k in (1303,1309):
        post(550,k,76)
    for k in (1306,1315):
        b.fill(554,70,k-2,554,70,k+2,'dark_oak_planks')
        b.fill(554,71,k-2,554,71,k+2,'spruce_fence')
        b.fill(554,72,k-2,554,72,k+2,'spruce_slab')
    b.fill(548,69,1332,548,69,1334,'stone_brick_stairs[facing=east]')
    # 灰瓦棚顶低于两屋檐枋，端头藏入披檐。
    for u in range(549,556):
        t=3-abs(u-552)
        for k in range(1295,1322):
            if u<=550 and 1297<=k<=1315:
                continue
            if t>=2:
                b.set(u,76,k,cross)
            b.set(u,76+t//2,k,'deepslate_tiles' if t%2 else 'deepslate_tile_slab')
    # 北端小格上架一短顶，朝廊开敞，不判定屋名和用途。
    b.fill(550,69,1290,560,69,1296,'smooth_stone')
    for u in (550,560):
        b.fill(u,70,1291,u,74,1295,'white_terracotta')
        b.fill(u,75,1290,u,75,1296,cross)
        for k in (1290,1296):
            post(u,k,76)
    b.fill(551,70,1290,559,74,1290,'white_terracotta')
    for k in (1290,1296):
        b.fill(550,75,k,560,75,k,beam)
    _roof(_Frame(b,555,1293,'s'),76,11,7,1,'gable','gray','service',(-5,5))


def _fayuan_east(b):
    """样019-1、1704与1203。北墙抵山，南墙留口。山脚小折和铺地取意。"""
    # 旧短折在北院里误出一段三格死巷。北界实接东端小屋，南面另隔一院。
    wall(b,524,69,1290,550,1290)
    # 东界取细线，自北端小格起，越山脚，复入南墙。东邻房前稍内收。
    edge=((560,1290),(566,1290),(572,1288),(578,1285),(584,1279),
          (590,1277),(596,1277),(602,1278),(607,1281),(611,1286),
          (614,1294),(616,1304),(617,1316),(617,1325),(615,1333),
          (615,1344),(614,1350),(611,1356),(605,1362),(601,1365),(524,1365))
    for (x,z),(u,v) in zip(edge,edge[1:]):
        wall(b,x,69,z,u,v)
    # 三道小记都留作素门，门额、门钉与门扇样式无考。
    for x,z,crossing in ((524,1338,True),(537,1290,False),(582,1365,False)):
        dx,dz=(0,1) if crossing else (1,0)
        axis='z' if crossing else 'x'
        b.fill(x-dx,69,z-dz,x+dx,72,z+dz,'air')
        b.fill(x-2*dx,73,z-2*dz,x+2*dx,73,z+2*dz,'dark_oak_log[axis='+axis+']')
        for t in (-2,2):
            u,v=x+dx*t,z+dz*t
            b.fill(u,70,v,u,72,v,'stripped_spruce_log')
        for t in (-1,1):
            u,v=x+t*dz,z+t*dx
            b.fill(u-2*dx,73,v-2*dz,u+2*dx,73,v+2*dz,'spruce_log[axis='+axis+']')
            b.fill(u-2*dx,74,v-2*dz,u+2*dx,74,v+2*dz,'deepslate_tile_slab')
        b.fill(x-3*dx,74,z-3*dz,x+3*dx,74,z+3*dz,'deepslate_tiles')
        b.fill(x-3*dx,75,z-3*dz,x+3*dx,75,z+3*dz,'deepslate_tile_slab')

    # 西侧跨旧廊接院门，北房、静室的登台分开。留出法源楼原台阶。
    for u,face in ((514,'east'),(518,'west')):
        b.fill(u,69,1348,u,69,1350,'stone_brick_stairs[facing='+face+']')
    def walkline(*points):
        for (x,z),(u,v) in zip(points,points[1:]):
            for i in (-1,0,1):
                a,c=(i,0) if x==u else (0,i)
                b.line(x+a,68,z+c,u+a,68,v+c,'andesite' if i==0 else 'coarse_dirt')
            b.fill(x-1,68,z-1,x+1,68,z+1,'andesite')
    walkline((519,1349),(521,1349),(521,1338),(537,1338),(537,1315))
    walkline((537,1338),(537,1333),(548,1333))
    walkline((537,1286),(537,1297))
    walkline((568,1346),(568,1356),(582,1356),(582,1375),(588,1375),(588,1377))
    walkline((588,1391),(588,1395))
    _fayuan_rooms(b)

    # 贴廊东留一弯山脚。仅作院内堆土，避开围墙、廊基和静室后檐。
    lobes=((564,1304,6,5,2),(568,1310,6,6,3),(573,1304,8,8,4),
           (583,1296,6,6,3),(581,1304,9,7,5),(584,1310,6,6,3))
    for u in range(558,591):
        for v in range(1290,1317):
            rise=max(h*(1-((u-x)/a)**2-((v-z)/c)**2)
                     for x,z,a,c,h in lobes)
            h=round(rise)
            if h>0:
                assert not b.get(u,69,v)
                face=(u*37+v*31+u*v)%17
                cap='grass_block' if face>2 else 'moss_block' if face else 'andesite'
                b.fill(u,68,v,u,67+h,v,'dirt')
                b.set(u,68+h,v,cap)


def _outer_range123(b, x, z, y, face, bays, pitch=4, depth=5, *, open_row=False,
                    high=5, back=False, pier=False, step=True, porch=False):
    """依图中分间排柱。y 是脚面，东向以北为局部正右。坞房与栈廊另做水下支承。"""
    from timber import _Frame, _roof
    t = _Frame(b, x, z, face)
    width = bays * pitch + 1
    start = -(bays * pitch // 2)
    stop = start + width - 1
    a = depth // 2
    ribs = list(range(start, stop + 1, pitch))
    head = y + high
    if not pier:
        X,Z = t.pt(start, -a)
        U,V = t.pt(stop, a)
        if y > 71:
            b.land(X,Z,U,V,y-3)
        t.f(start,y-2,-a,stop,y-2,a,'stone_bricks')
    t.f(start,y-1,-a,stop,y-1,a,'spruce_planks' if pier else 'polished_andesite')
    t.f(start,y,-a,stop,head+1,a,'air')
    fore = a-2 if porch else a
    if not open_row:
        t.f(start+1,y-1,1-a,stop-1,y-1,fore-1,'spruce_planks')
        for end in (start,stop):
            t.f(end,y,-a,end,head-1,fore,'light_gray_terracotta')
            t.f(end,y,-a,end,y,fore,'stone_bricks')
        for sign,v in ((-1,-a),(1,fore)):
            for n,u in enumerate(ribs[:-1]):
                if n == bays//2 and (sign > 0 or back):
                    for edge in (u+1,u+pitch-1):
                        t.f(edge,y,v,edge,head-2,v,'dark_oak_planks')
                        t.s(edge,y+2,v,'spruce_trapdoor[facing='+t.dirs[0 if sign>0 else 2]+',open=true]')
                    t.f(u+1,head-1,v,u+pitch-1,head-1,v,t.beam('dark_oak_log'))
                    continue
                t.f(u+1,y,v,u+pitch-1,head-1,v,'white_terracotta')
                t.f(u+1,y,v,u+pitch-1,y,v,'stone_bricks')
                if sign>0 or n%2==0:
                    t.f(u+1,y+1,v,u+pitch-1,y+1,v,t.beam('spruce_log'))
                    t.f(u+1,y+2,v,u+pitch-1,head-2,v,'light_gray_stained_glass_pane')
                    t.f(u+pitch//2,y+2,v,u+pitch//2,head-2,v,'spruce_fence')
                else:
                    t.s(u+pitch//2,head-2,v,'iron_bars')
        if step:
            for sign in ((1,-1) if back else (1,)):
                u = ribs[bays//2]+pitch//2
                v = sign*(a+1)
                if y>71:
                    b.land(*t.pt(u-1,v),*t.pt(u+1,v),y-3)
                t.f(u-1,y,v,u+1,head-2,v,'air')
                t.f(u-1,y-2,v,u+1,y-2,v,'andesite')
                t.f(u-1,y-1,v,u+1,y-1,v,t.stairs('stone_brick',2 if sign>0 else 0))
    for v in sorted({-a,a,fore}):
        for u in ribs:
            t.s(u,y,v,'chiseled_stone_bricks')
            t.f(u,y+1,v,u,head-1,v,'stripped_spruce_log')
        t.f(start,head-1,v,stop,head-1,v,t.beam('dark_oak_log'))
    for u in ribs:
        # 两端必须搭上檐柱头的顺檩。原梁少了两头，敞栈屋面与柱网隔空。
        t.f(u,head,-a,u,head,a,t.beam('spruce_log',1))
        for side in (-1,1):
            t.s(u,head-1,(a+1)*side,t.stairs('dark_oak',2 if side>0 else 0,True))
    t.f(start,head-1,0,stop,head-1,0,t.beam('spruce_log'))
    for n,u in enumerate(ribs[:-1]):
        if n%3==bays//2%3:
            t.s(u+pitch//2,head-2,0,'lantern[hanging=true]')
    _roof(t,head+1,width,depth,1,'gable','gray','service',ribs)


def _slip_eaves157(b):
    """北船坞。样018-7与样053-1-2定柱间。檐口封板、椽头及小跨脊檩推拟。"""
    # 沿原柱轴收檐。隔开每榀已有的通梁，不加立柱，不越内皮出挑到明槽。
    def run(x, z, dx, dz, y, spans, pitch, depth):
        along = 'dark_oak_log[axis=' + ('x' if dx else 'z') + ']'
        tail = 'stripped_spruce_log[axis=' + ('z' if dx else 'x') + ']'
        for offset in (0, depth):
            for i in range(spans):
                for k in range(1, pitch):
                    u = i*pitch + k
                    b.set(x + dx*u + dz*offset, y, z + dz*u + dx*offset,
                          tail if k in (2, pitch-2) else 'spruce_planks')
        # 三格半跨在横梁顶至脊下只余一格。两端山尖原封砖，北房已有抬梁与脊檩。
        if depth == 6:
            b.fill(x + dx + dz*3, y+1, z + dz + dx*3,
                   x + dx*(spans*pitch-1) + dz*3, y+1, z + dz*(spans*pitch-1) + dx*3, along)

    for x in (589, 606):
        run(x, 1591, 0, 1, 76, 9, 7, 6)
    run(583, 1572, 1, 0, 78, 5, 7, 10)
    run(619, 1573, 1, 0, 76, 1, 6, 6)
    run(566, 1596, 0, 1, 77, 4, 6, 6)


def _north_slip123(b):
    """山高水长北。样018-7的船坞、值房，与样1203及卷首两图叠合。"""
    # 保持冻结试装原水边，不向东西汊添地。横屋下游的明槽宽十格，北来旧水从梁下过。
    for j,k,u,v in ((1570,1570,596,613),(1571,1573,596,612),(1574,1575,595,611),(1576,1576,594,611),
                    (1577,1577,593,611),(1578,1580,593,610),(1581,1582,593,609),
                    (1583,1588,594,609),(1589,1589,594,608),(1590,1594,593,608),
                    (1595,1600,592,608),(1601,1638,593,608),(1639,1643,592,608),
                    (1644,1644,592,609),(1645,1645,593,609),(1646,1649,594,609),
                    (1650,1650,594,610),(1651,1654,595,610),(1655,1655,595,611),
                    (1656,1656,595,612),(1657,1657,595,613)):
        b.water(u,j,v,k)
    # 北横五间带东耳。前檐一进露台，西沿单线止于西栈，不围死两岸。
    b.fill(583,69,1572,619,69,1591,'spruce_planks')
    b.fill(583,70,1572,619,77,1591,'air')
    for i in (583,590,597,604,611,618):
        for j in (1572,1582,1591):
            b.fill(i,62,j,i,68,j,'stripped_spruce_log')
        b.fill(i,68,1572,i,68,1591,'dark_oak_log[axis=z]')
    for j in (1572,1582,1591):
        b.fill(583,68,j,618,68,j,'dark_oak_log[axis=x]')
    _outer_range123(b,600,1577,71,'s',5,7,11,pier=True,high=7,porch=True)
    _outer_range123(b,622,1576,71,'s',1,6,7,high=5)
    for z in (1581,1582):
        b.fill(621,69,z,623,69,z,'andesite')
        b.fill(621,70,z,623,72,z,'air')
    b.fill(620,69,1581,620,69,1582,'andesite')
    b.fill(620,70,1581,620,73,1582,'air')
    b.fill(583,70,1583,583,73,1591,'white_terracotta')
    b.fill(583,70,1583,583,70,1591,'stone_bricks')
    b.fill(583,74,1583,583,74,1591,'deepslate_tile_slab')
    b.fill(583,70,1591,588,73,1591,'white_terracotta')
    b.fill(583,70,1591,588,70,1591,'stone_bricks')
    b.fill(583,74,1591,588,74,1591,'deepslate_tile_slab')
    # 两侧九间，柱脚入泥。屋面从卷首图取灰瓦长脊，水边通敞不设满面墙。
    for x,face in ((592,'e'),(609,'w')):
        _outer_range123(b,x,1623 if face=='e' else 1622,70,face,9,7,7,open_row=True,pier=True,high=6)
        z0 = 1591
        for u in (x-3,x+3):
            b.fill(u,68,z0,u,68,z0+63,'dark_oak_log[axis=z]')
        for z in range(z0,z0+64,7):
            for u in (x-3,x+3):
                b.fill(u,62,z,u,67,z,'stripped_spruce_log')
                b.set(u,67,z,'dark_oak_log')
            b.fill(x-3,68,z,x+3,68,z,'dark_oak_log[axis=x]')
        for z in range(z0+3,z0+63,7):
            b.fill(x-2,69,z,x+2,69,z,'dark_oak_planks')
    b.fill(596,70,1591,605,70,1591,'spruce_fence')
    for i in (596,605):
        b.set(i,70,1591,'dark_oak_log')
        b.set(i,71,1591,'lantern')
    # 样053-1-2沿两栈内皮到口外转斜。西侧试装水边较直，石脚贴干岸收。
    for j,(west,east) in enumerate(((594,606),(594,607),(593,608),(593,609),
                                    (592,610),(592,611),(592,612))):
        z = 1655+j
        for x in (west,east):
            b.fill(x,63,z,x,65,z,'mossy_cobblestone' if j in (2,6) else 'stone_bricks')
            b.set(x,66,z,'andesite' if j<4 else 'tuff')
            if j<3:
                b.set(x,67,z,'stone_brick_slab')
            if x == east and j:
                b.fill(x-1,63,z,x-1,65,z,'andesite')
    # 值房另列，不接到坞上。门向、台阶、垫石与岸脚踏步为配合原坡的推算。
    _outer_range123(b,569,1608,72,'e',4,6,7)
    b.fill(574,70,1604,582,70,1606,'andesite')
    b.fill(574,71,1604,582,74,1606,'air')
    b.fill(574,69,1604,583,69,1606,'stone_bricks')
    b.fill(583,70,1604,583,70,1606,'stone_brick_stairs[facing=west]')
    b.fill(584,69,1604,588,69,1606,'stone_bricks')
    b.fill(584,70,1604,588,73,1606,'air')
    # 房前北高南低，按原坡逐级收进草地。只在两岸落脚处铺散石。
    b.fill(574,69,1607,576,69,1618,'andesite')
    b.fill(574,70,1607,576,73,1618,'air')
    b.fill(574,70,1607,576,70,1607,'stone_brick_stairs[facing=north]')
    b.fill(574,69,1618,576,69,1618,'stone_brick_stairs[facing=north]')
    b.fill(574,68,1618,576,68,1623,'coarse_dirt')
    b.fill(574,69,1619,576,71,1623,'air')
    b.fill(613,68,1650,613,68,1652,'andesite')
    b.fill(613,69,1650,613,69,1652,'stone_brick_stairs[facing=west]')
    b.fill(614,68,1650,616,68,1652,'andesite')
    b.fill(614,69,1650,616,72,1652,'air')
    b.fill(616,68,1652,618,68,1655,'andesite')
    b.fill(616,69,1652,618,72,1655,'air')
    # 依现成岸坪保留与桥西小路相交的同一条等高线，不增铺面。
    b.land(619,1655,628,1655,68)
    _slip_eaves157(b)


def _west_hillside123(b):
    """刘猛将军庙西北独屋与东南素圆。圆内没有柱格或井字题记。"""
    _outer_range123(b,125,946,75,'e',3,6,9,high=6)
    b.land(131,944,133,948,73)
    # 顺西道东侧原坡绕北山墙，只点三处半高露石，不把小屋并入庙墙。
    for u,v,h in ((101,103,71),(105,109,72),(111,115,73),(117,132,74)):
        b.land(u,933,v,934,h-1)
    for x,y in ((104,71),(110,72),(116,73)):
        b.land(x,933,x,934,y-1)
        b.fill(x,y,933,x,y,934,'andesite_slab')
    b.land(132,935,133,944,73)
    # 素圆与庙前坡口由 enclosure._west_rows124 一次收口，避免石圈重叠。


def _east_courts123(b):
    """静室东山口。样019-1两页拼读，样1704、1203校两进与南坡短排。"""
    # 旧三屋归入北横五间、小北房和东厢。山脚最西一排北端向东折一小间。
    row=_outer_range123
    row(b,614,1340,70,'e',4,4)
    row(b,619,1334,70,'s',1,4)
    row(b,636,1336,70,'s',5,5,7,high=6)
    row(b,652,1335,70,'s',1,4)
    row(b,624,1350,70,'e',2,5)
    row(b,648,1350,70,'w',2,5)
    row(b,636,1364,70,'n',7,4,5,back=True)
    # 东院北短排和前后檐三间。东墙回转接山墙，灰瓦压顶。
    row(b,676,1330,73,'s',3,5,5)
    row(b,670,1347,71,'s',3,6,9,high=6,porch=True)
    row(b,654,1359,70,'e',3,4)
    row(b,687,1360,71,'w',3,5)
    row(b,688,1373,71,'w',1,4)
    row(b,671,1379,70,'n',3,6,5,back=True)
    row(b,669,1391,71,'s',6,5,5)
    row(b,672,1404,72,'s',5,5,5)
    row(b,659,1416,72,'s',2,5,5)
    # 东院正房后短垣与东侧长线，房前开口按山墙端点所留白隙。
    def seam(x,z,u,v,y):
        b.fill(x,68,z,u,y,v,'stone_bricks')
        b.fill(x,y+1,z,u,y+3,v,'white_terracotta')
        b.fill(x,y+4,z,u,y+4,v,'deepslate_tile_slab')
    seam(650,1338,650,1344,69)
    seam(650,1356,650,1364,69)
    seam(664,1338,664,1342,70)
    seam(664,1338,685,1338,70)
    seam(685,1338,685,1352,70)
    seam(680,1351,685,1351,70)
    seam(687,1369,687,1370,70)
    seam(652,1366,652,1377,69)
    seam(652,1377,661,1377,69)
    seam(681,1377,687,1377,69)
    seam(687,1376,687,1376,69)
    seam(687,1378,687,1391,70)
    seam(685,1391,686,1391,70)
    seam(687,1392,687,1406,71)
    seam(685,1404,686,1404,71)
    # 院内只沿门阶接坡，四排横房西端错开，山门外的旧路仍贴山脚过。
    def tread(x,z,u,v,y=69,dirn=None):
        if y>70:
            b.land(x,z,u,v,y-2)
        b.fill(x,y-1,z,u,y-1,v, 'stone_brick_stairs[facing='+dirn+']' if dirn else
               ('andesite' if y>69 else 'coarse_dirt'))
        b.fill(x,y,z,u,y+2,v,'air')
    tread(641,1385,672,1386)
    tread(670,1383,672,1384)
    tread(670,1365,672,1375)
    tread(670,1364,672,1364,70,'north')
    tread(670,1353,672,1363,70)
    tread(673,1359,683,1360,70)
    tread(681,1361,682,1374,70)
    tread(673,1371,673,1373,70,'east')
    tread(674,1371,684,1373,70)
    tread(658,1369,669,1370)
    tread(658,1346,659,1368)
    tread(658,1345,659,1345,70,'north')
    tread(658,1342,659,1344,70)
    tread(658,1341,659,1341,71,'north')
    tread(658,1339,659,1340,71)
    tread(658,1338,659,1338,72,'north')
    tread(658,1335,659,1337,72)
    tread(660,1335,677,1336,72)
    tread(674,1334,677,1334,72)
    # 南坡不把各排连接成一所长院，踏步在西端交错上行。
    tread(650,1387,651,1396)
    tread(652,1396,652,1397,70,'east')
    tread(653,1396,673,1397,70)
    tread(671,1395,673,1395,70)
    tread(656,1398,657,1401,70)
    tread(656,1402,657,1402,71,'south')
    tread(656,1403,657,1408,71)
    tread(658,1408,673,1408,71)
    tread(654,1408,655,1421,71)
    tread(656,1420,663,1421,71)
    # 东厢外的单间与西院两短耳均由院内抵达。
    tread(618,1338,620,1342)
    tread(618,1341,634,1342)
    tread(638,1342,644,1343)
    tread(643,1343,644,1357)
    tread(638,1357,642,1358)
    tread(651,1339,653,1349)
    tread(654,1348,657,1349)


def _paired_bays123(b):
    # 样019-1静室东南方框，南北各三格，中留一槽。续用旧台中线及南北两级。
    b.fill(580,69,1378,596,69,1390,'smooth_stone')
    b.fill(581,69,1379,595,69,1389,'stone_bricks')
    for z in (1380,1388):
        _outer_range123(b,588,z,70,'s',3,5,5,open_row=True,high=5)
    for z,d in ((1377,'south'),(1391,'north')):
        b.fill(587,69,z,589,69,z,'stone_brick_stairs[facing='+d+']')
    for x in (581,596):
        b.fill(x,74,1382,x,74,1386,'dark_oak_log[axis=z]')
        b.fill(x,70,1383,x,70,1385,'spruce_fence')


def _quiet_returns137(b):
    """清净地两偏院南门、山脚转弯与莲花法藏抱厦。门心和原有穿堂照旧。"""
    # 样019-1。两门各有两道横线和窄梢间，墙过门心。约七格面宽、四格深，
    # 中线取整格，前后柱距两格，瓦披出至五格。门心三格贯通，不起门槛。
    for a in (316, 442):
        for d in (-1, 1):
            u = a+3*d
            b.set(u, 69, 1280, 'stone_bricks')
            b.fill(u, 70, 1280, u, 72, 1280, 'red_terracotta')
            b.set(a+2*d, 69, 1280, 'polished_andesite')
            b.fill(u, 73, 1279, u, 73, 1281, 'dark_oak_log[axis=z]')
            for s in (-1, 1):
                z = 1280+s
                b.set(u, 69, z, 'polished_andesite')
                b.fill(u, 70, z, u, 72, z, 'stripped_mangrove_log')
                # 侧扇贴里收，东院檐下原来两盏游览灯不动。
                if s < 0:
                    facing = 'west' if d > 0 else 'east'
                    b.fill(a+2*d, 69, z, a+2*d, 72, z,
                           'mangrove_trapdoor[open=true,facing='+facing+']')
                b.set(u, 75, z, 'dark_prismarine')
                b.set(u+d, 74, z, 'dark_prismarine')
                b.set(u+d, 75, z, 'prismarine_brick_slab')
                b.set(u, 74, z+s, 'dark_prismarine')
                b.set(u+d, 74, z+s, 'prismarine_brick_slab')
                b.set(u, 73, z+s, 'spruce_stairs[half=top,facing='+('north' if s > 0 else 'south')+']')
            c = 1280+d
            b.fill(a-3, 74, c, a+3, 74, c, 'stripped_dark_oak_log[axis=x]')
            b.fill(a-2, 74, c+d, a+2, 74, c+d, 'dark_prismarine_slab')
        for u in (a-2, a+2):
            b.set(u, 74, 1279, 'stripped_spruce_log[axis=z]')
            b.set(u, 73, 1279, 'lantern[hanging=true]')

    # 西河桥东首三条桥板在此转南。贴着旧铺地补转角，中间引石按现状固面，
    # 仅四格在低一格的干地上加面石。南门前檐柱占去的路面由檐前两排石带绕过。
    for i in (280, 281, 282):
        for j in range(1235, 1239):
            if i == 280 and j >= 1237:
                continue
            b.set(i, 68, j, 'stone_bricks' if i == 282 or j == 1235 else 'andesite')
    b.fill(311, 68, 1283, 320, 68, 1283, 'andesite')
    b.fill(318, 68, 1282, 320, 68, 1282, 'stone_bricks')

    # 西门前再往东折，山脚保留草地。两头仅利用墙檐下的干地散铺石片。
    # 样1203、故宫书00005462只据门址、墙折及河岸，散水宽窄与用石推拟。
    for z, start, end in ((1281, 320, 327), (1417, 328, 343)):
        for i in range(start, end+1):
            b.set(i, 68, z, ('andesite', 'stone', 'andesite', 'gravel', 'cobblestone')[i%5])
    for j in (1282, 1283, 1285, 1412, 1414, 1415, 1416):
        b.set(327, 68, j, 'andesite' if j%2 else 'cobblestone')
    b.set(343, 68, 1418, 'andesite')

    # 三间隔扇见图说，绢本只作红梃、格心、裙板和檐下彩枋的参照。
    # 折回的内边、裙板暖色纹心及抱厦内两道贴梁花板均为木作推拟。旧供位与题额不动。
    for i in (-9, -4, -2, 2, 4, 9):
        u = 380+i
        b.fill(u, 71, 1290, u, 72, 1290, 'mangrove_planks')
        b.set(u, 73, 1290, 'stripped_dark_oak_log[axis=z]')
        b.fill(u, 74, 1290, u, 75, 1290, 'mangrove_fence')
        b.set(u, 76, 1290, 'stripped_mangrove_log[axis=z]')
        b.set(u, 72, 1292, 'waxed_cut_copper')
        b.set(u, 73, 1292, 'stripped_mangrove_log[axis=z]')
    for u,v in ((370,377),(377,383),(383,390)):
        for z in (1283, 1292):
            y = 78 if z == 1283 else 77
            b.fill(u+1, y, z, v-1, y, z, 'warped_planks')
            b.fill(u+1, y-1, z, v-1, y-1, z, 'mangrove_fence')
            for i,d in ((u+1,'west'), (v-1,'east')):
                b.set(i, y-1, z, 'stripped_mangrove_log')
                b.set(i, y-2, z, 'dark_oak_stairs[half=top,facing='+d+']')
        for i in (u+1, v-1):
            b.set(i, 77, 1292, 'chiseled_sandstone')


def _temple(b):
    """月地云居。清净地山门、方殿、八角亭和东院法源楼。"""
    _land(b, 146, 592, 172, 642)
    _land(b, 136, 592, 180, 604)
    _path(b, (159, 593), (159, 652), width=7, paving='polished_andesite')
    _path(b, (159, 601), (163, 601))
    _path(b, (175, 608), (175, 626), (186, 626))
    _wall(
        b,
        (159, 642),
        (146, 642),
        (146, 608),
        (138, 608),
        (138, 592),
        (179.5, 592),
        (179.5, 608),
        (169.5, 608),
        (171, 608),
        (171, 642),
        (159, 642),
        color='red',
        tile='green',
        height=6,
    )
    x, z = P(159, 642)
    # 样019-1前院的东墙连续，东院另有入口，未见方殿横接墙门。
    for s in (-1, 1):
        _quiet_tower(b, s)
        _quiet_octagon(b, 380 + 28 * s, 1312)
    x, z = P(159, 625)
    _quiet_square(b, x, z)
    _double_canopy(b, x, z)
    _tablet(b, x, 82, z + 20, '妙證無聲')
    # 延续原有三处示意供座，分置中三间，未能据此确定佛数与佛号。
    for u in (-7, 0, 7):
        _altar(b, x + u, z - 9, 72, 1)
    _cloister(b)
    _quiet_octagon(b, 380, 1249, through=True)
    _hall(b, 159, 594, 43, 13, 7, 'temple', roof='gable', tile='green', levels=2)
    _quiet_rear(b)
    _quiet_rear_screen(b)
    _quiet_ears(b)
    # 东院系后改，法源楼前设三面廊。
    _land(b, 179, 611, 199, 634)
    _hall(b, 187, 623, 31, 15, 5, 'study', levels=2)
    _hall(b, 187, 614, 33, 11, 5, 'service', roof='gable')
    # 北墙取直至东院。短框位于三间房以东，非分界处又起一道墙。
    _wall(b, (177.5, 632), (177.5, 610.5), (195, 610.5))
    _wall(b, (177.5, 632), (181, 632))
    _wall(b, (195, 610.5), (195, 632), (193, 632))
    a, c = P(177.5, 626)
    b.fill(a, 69, c - 1, a, 72, c + 1, 'air')
    b.fill(a, 73, c - 2, a, 73, c + 2, 'dark_oak_log[axis=z]')
    _path(b, (189, 626), (190.5, 626), (190.5, 625.25), (193, 625.25), width=3)
    _col(b, (181, 623), (181, 632), (193, 632), (193, 623))
    _gate(b, 187, 632)
    _fayuan_east(b)
    _path(b, (187, 627), (187, 636), (213, 637), (225, 634))
    _east_courts123(b)
    _paired_bays123(b)
    _west_hillside123(b)
    _north_slip123(b)
    # 新勾的东偏院南墙落在旧散石上。把压墙的两股石脚退至檐外，留出南门及横路。
    from voxel import B
    outcrop=B()
    _rock(outcrop, 201, 631, 7, 215)
    for (i,h,j),stone in outcrop.blocks.items():
        if j==1365:j=1367
        b.set(i,h,j,stone)
    _temple_banks(b)
    # 门前溪。桥西南脚循现有干岸留低径，用一阶接正桥。此为步行接坡，非旧样所绘石阶。
    # 样019-1双桥南岸相连。保留水线与两岸驳石，桥西低径外沿的整格土唇以半格露石过渡。
    # 石面接到原低径，不作史料中有定数的桥阶。
    b.set(369, 68, 1495, 'andesite_slab')
    b.land(368, 1496, 370, 1496, 67)
    b.land(368, 1497, 371, 1497, 67)
    b.land(371, 1498, 372, 1498, 67)
    b.land(371, 1499, 376, 1500, 67)
    b.fill(377, 68, 1499, 377, 68, 1500, 'stone_brick_stairs[facing=east]')
    _quiet_arch(b)
    _quiet_gate(b)
    _lotus_ambulatory(b)
    _source_court(b)
    _quiet_returns137(b)
    _point(b, '月地云居', 159, 635)


def _sun_court_hall(b, x, z, depth, cols, tile, sides=True):
    """样020-2。按各殿槽线重排内檐。两梢窄廊不计入面阔。"""
    left, right = cols[0], cols[-1]
    l, r = (left - 3, right + 3) if sides else (left, right)
    n, s = z - depth, z + depth
    grid = (l, *cols, r) if sides else cols
    hall(b, x, 69, z, r - l + 1, 2 * depth + 1, bays=len(grid) - 1,
         style='temple', base=1, overhang=2, tile=tile, h=10, interior=False)
    # 原殿外缘与廊柱同线，北、南两排隔扇各内退三格。脚面一律为70。
    b.fill(l, 70, n, r, 78, s, 'air')
    for u in grid:
        b.fill(u, 78, n, u, 78, s, 'stripped_mangrove_log[axis=z]')
    # 两端窄廊改变檐柱位置，连同挑头、垫板和檐灯一起就柱。
    if sides:
        for edge, sign, face in ((n, -1, 'south'), (s, 1, 'north')):
            v = edge + sign
            b.fill(l, 76, v, r, 78, v + sign, 'air')
            for u in grid:
                b.set(u, 77, v, 'chiseled_sandstone')
                b.set(u, 78, v, 'dark_prismarine')
                b.set(u, 78, v + sign, 'dark_oak_stairs[facing=' + face + ',half=top]')
                for neighbour, direction in ((u - 1, 'east'), (u + 1, 'west')):
                    if l < neighbour < r:
                        b.set(neighbour, 78, v, 'dark_prismarine_stairs[facing=' + direction + ',half=top]')
            for u in (left, right):
                b.set(u, 76, v, 'lantern[hanging=true]')
    for u in (l, r):
        b.fill(u, 70, n + 3, u, 70, s - 3, 'stone_bricks')
        b.fill(u, 71, n + 3, u, 76, s - 3, 'white_terracotta')
        b.fill(u, 77, n, u, 77, s, 'dark_prismarine')
    if sides:
        for u in (left, right):
            b.fill(u, 70, n + 3, u, 70, s - 3, 'stone_bricks')
            b.fill(u, 71, n + 3, u, 76, s - 3, 'mangrove_planks')
            for v in range(n + 4, s - 3):
                if v != z:
                    b.fill(u, 72, v, u, 75, v, 'white_stained_glass_pane')
            b.fill(u, 77, n, u, 77, s, 'dark_prismarine')
    for v in (n, n + 3, s - 3, s):
        b.fill(l, 78, v, r, 78, v, 'stripped_mangrove_log[axis=x]')
        b.fill(l, 77, v, r, 77, v, 'dark_prismarine')
        for u in grid:
            b.set(u, 78, v, 'stripped_mangrove_log[axis=z]')
            b.set(u, 70, v, 'smooth_sandstone')
            b.fill(u, 71, v, u, 76, v, 'stripped_mangrove_log')
            b.set(u, 77, v, 'warped_planks')
        if v in (n, s):
            continue
        for a, c in zip(cols, cols[1:]):
            if a < x < c:
                b.fill(a + 1, 76, v, c - 1, 76, v, 'mangrove_fence')
                b.fill(a + 1, 75, v, c - 1, 75, v, 'stripped_dark_oak_log[axis=x]')
                continue
            b.fill(a + 1, 70, v, c - 1, 70, v, 'stone_bricks')
            b.fill(a + 1, 71, v, c - 1, 76, v, 'mangrove_planks')
            for u in range(a + 1, c):
                if u != (a + c) // 2:
                    b.fill(u, 72, v, u, 75, v, 'white_stained_glass_pane')
                    b.set(u, 76, v, 'mangrove_fence')
    # 内檐纵枋下悬灯，给无像设资料的几间留空。
    for u in (cols[1], cols[-2]):
        b.set(u, 77, z, 'chain')
        b.set(u, 76, z, 'lantern[hanging=true]')


def _lengyan(b):
    """样020-2两半对读。七间照房接两垣，正堂五格含梢间，堂与八方坛共北口。"""
    from voxel import B
    # 临楼的西墙有上下两处小矩框。北一处在照房南、前楼北的院隙内。
    wall(b,668,69,934,668,958,6,'red','green')
    wall(b,668,69,970,668,992,6,'red','green')
    wall(b,668,69,992,704,992,6,'red','green')
    # 贴楼段只补墙心，收檐避开中前楼山柱，南端不中断为另一通口。
    b.fill(668,71,959,668,73,969,'red_terracotta')
    b.fill(668,74,959,668,74,969,'dark_prismarine')
    b.fill(668,75,959,668,75,969,'dark_prismarine_slab')
    for z in (958,970):
        b.set(667,74,z,'red_terracotta')
    north = B()
    _sun_court_hall(north,686,926,8,(668,673,678,683,689,694,699,704),
                    'green',sides=False)
    # 照房西山收在佛楼外皮，东山落到院墙，出檐只覆墙上。
    for (x,y,z),block in north.blocks.items():
        if 668<=x<=704 and (x!=704 or y>=75 or 918<=z<=934):
            b.set(x,y,z,block)
    for x in (668,704):
        b.fill(x,69,918,x,70,934,'stone_bricks')
        b.fill(x,71,918,x,76,934,'white_terracotta')
        for z in (918,921,931,934):
            b.set(x,70,z,'smooth_sandstone')
            b.fill(x,71,z,x,76,z,'stripped_mangrove_log')
    # 两山间均为通檐，入内所用明间门和两边槛窗不能据地盘断开合。
    for x in (673,678,683,689,694,699):
        b.fill(x,77,921,x,77,931,'dark_oak_log[axis=z]')
    for z in (921,931):
        for x in (684,688):
            b.fill(x,70,z,x,74,z,'stripped_spruce_log')
            b.fill(x,72,z,x,73,z,'spruce_fence')
        b.fill(685,75,z,687,75,z,'dark_oak_log[axis=x]')
    # 只取五格，最外两格收窄。明间八格宽与坛的北边相合。
    south = B()
    _sun_court_hall(south,684,956,10,(672,680,688,696),'green')
    for (x,y,z),block in south.blocks.items():
        if x>=669:b.set(x,y,z,block)
    # 内柱间架落到横枋，顺进深两道枋不做落地墙。
    for z in (949,963):
        for x in (681,687):
            b.fill(x,70,z,x,74,z,'stripped_spruce_log')
            b.fill(x,71,z,x,73,z,'spruce_fence')
        b.fill(682,75,z,686,75,z,'dark_oak_log[axis=x]')
    for x in (680,688):
        b.fill(x,77,949,x,77,963,'dark_oak_log[axis=z]')
    # 两梢向内开侧门。北侧旧线可从堂内进东梢，也可走后檐。
    for x in (672,696):
        b.fill(x,70,950,x,74,952,'air')
        b.fill(x,75,950,x,75,952,'dark_oak_log[axis=z]')
        b.fill(x,70,953,x,76,953,'stripped_mangrove_log')
        b.fill(x,70,959,x,76,959,'stripped_mangrove_log')
    pavilion(b,684,69,976,size=21,sides=8,tile='green',h=9)
    # 北边同堂前明间共柱，去掉相冲的台阶；南沿仍接原山脚。
    b.fill(680,69,964,688,69,967,'polished_andesite')
    b.fill(681,70,965,687,75,966,'air')
    for x in (680,688):
        b.set(x,70,966,'smooth_sandstone')
        b.fill(x,71,966,x,76,966,'stripped_mangrove_log')
    b.fill(680,76,966,688,76,966,'stripped_mangrove_log[axis=x]')
    # 一圈磨石收边。八方落柱按图形，铺心、色泽推拟，不摆无据法物。
    for u in range(-8,9):
        for v in range(-8,9):
            a,c=sorted((abs(u),abs(v)))
            if a+c<=11 and (c==8 or a+c==11):
                b.set(684+u,69,976+v,'polished_andesite')
    # 东翼出檐转向瑞应宫，坛前不添跨院的长廊。
    b.fill(695,69,967,700,69,969,'smooth_stone')
    b.fill(695,69,970,699,69,970,'stone_brick_stairs[facing=north]')
    b.fill(701,69,968,701,69,969,'stone_brick_stairs[facing=west]')
    for x,z in ((668,939),(668,973),(704,970)):
        b.fill(x,69,z-1,x,72,z+1,'air')
        b.fill(x,73,z-2,x,73,z+2,'dark_oak_log[axis=z]')
        for v in (z-2,z+2):
            b.set(x,69,v,'smooth_sandstone')
            b.fill(x,70,v,x,72,v,'stripped_mangrove_log')
        b.fill(x-1,68,z-1,x+1,68,z+1,'stone_bricks')
    # 北便口与西楼东墙之间没有屋格。露天石道止于照房南阶。
    b.fill(666,68,938,685,68,940,'stone_bricks')
    b.fill(685,68,936,687,68,940,'smooth_stone')
    for z,face in ((937,'south'),(941,'north')):
        b.fill(667,70,z,667,72,z,'mangrove_trapdoor[open=true,facing='+face+']')
    b.fill(667,73,937,667,73,941,'dark_oak_log[axis=z]')

    # 两梢短梁与参观照明推拟。
    for x,u,v in ((670,669,672),(698,696,699)):
        b.fill(u,77,958,v,77,958,'dark_oak_log[axis=x]')
        b.set(x,76,958,'chain')
        b.set(x,75,958,'lantern[hanging=true]')
    # 图30在两院界墙东侧绘短矩框。与前殿便门大小接近，按同院收口推拟。
    for z, face in ((968, 'south'), (972, 'north')):
        b.set(704, 69, z, 'smooth_sandstone')
        b.set(705, 69, z, 'smooth_sandstone')
        b.fill(705, 70, z, 705, 72, z, 'mangrove_trapdoor[open=true,facing='+face+']')
    b.fill(705, 73, 968, 705, 73, 972, 'stripped_dark_oak_log[axis=z]')
    b.fill(704, 68, 969, 704, 68, 971, 'smooth_stone')


def _yanan_frame(b):
    """样020-4-1。明间收窄，门、柱、斗口同移。两山夹住南廊，隔断只到门内。"""
    cols = (712,718,724,730,737,743,750,756,762,768)

    # 原九间通模的中央柱距八格，改为六格。两对柱头、前后挑头都随新柱线。
    for x,d in ((736,1),(744,-1)):
        for z in (870,879,882):
            b.set(x+d,70,z,'smooth_sandstone')
            b.fill(x+d,71,z,x+d,76,z,'red_terracotta')
            if z==882:b.fill(x,70,z,x,76,z,'air')
        for z0,z1 in ((871,875),(877,878),(880,881)):
            b.fill(x,78,z0,x,78,z1,'air')
            b.fill(x+d,78,z0,x+d,78,z1,'stripped_mangrove_log[axis=z]')
        for z in (869,883):
            blocks=[b.get(i,78,z) for i in range(x-1,x+2)]
            b.fill(x-1,78,z,x+1,78,z,'air')
            for i,v in enumerate(blocks):
                if v:b.set(x+d-1+i,78,z,v)
            for y,w in ((77,z),(78,z+(1 if z==883 else -1))):
                v=b.get(x,y,w)
                if v:
                    b.set(x+d,y,w,v)
                    b.set(x,y,w,'air')
    for left,right in zip(cols,cols[1:]):
        b.fill(left+1,77,869,right-1,77,869,'dark_oak_log[axis=x]')
    # 山墙端部方框较粗，前出到廊沿。东西额枋落在山柱上，前廊止于两山。
    for x,d in ((712,-1),(768,1)):
        b.fill(x+d,69,869,x+d,70,883,'stone_bricks')
        b.fill(x+d,71,869,x+d,76,883,'white_terracotta')
        b.fill(x+d,77,869,x+d,77,883,'dark_prismarine')
        b.fill(x,70,880,x,70,881,'stone_bricks')
        b.fill(x,71,880,x,76,881,'white_terracotta')
        b.fill(x,77,880,x,77,881,'dark_oak_log[axis=z]')
        for z in (869,883):
            b.fill(x+d,70,z,x+d,76,z,'cut_sandstone')
    # 图31内外轮廓之间有边带。后墙连上两山，屋内向北退一格，供案前留出通道。
    b.fill(712,69,869,768,70,869,'stone_bricks')
    b.fill(712,71,869,768,76,869,'white_terracotta')
    b.fill(713,70,870,767,76,870,'air')
    for x in cols:
        b.set(x,70,869,'smooth_sandstone')
        b.fill(x,71,869,x,76,869,'stripped_mangrove_log')
        b.fill(x,77,870,x,77,878,'stripped_dark_oak_log[axis=z]')
    for x in (730,750):
        b.fill(x,70,870,x,76,870,'stripped_mangrove_log')
        for z in (872,876):
            b.fill(x,72,z,x,72,z+(2 if z==872 else 1),'spruce_slab[type=top]')
    b.fill(712,69,868,768,69,868,'stone_bricks')
    # 北面原阶在此已封，北墙没有可据以开门的分格。南面台明用浅色石条。
    for x in (721,759):
        b.fill(x-1,69,884,x+1,69,884,'stone_brick_stairs[facing=north]')
    b.fill(713,78,876,767,78,876,'stripped_mangrove_log[axis=x]')


def _yanan(b):
    """瑞应宫晏安殿。分辨样020-4-1明间旧龛和东起第二间红线改样。"""
    _hall(b, 249, 507, 57, 13, 9, 'temple', roof='gable', interior=False)
    cols = (712, 718, 724, 730, 737, 743, 750, 756, 762, 768)
    # 样020-4-1前九间各绘一组四格。两侧各择一组与明间开启，余作槅扇。
    # 开启次数、槅心、灯位均为推排。出入沿南廊，不另开北门。
    for a, c in zip(cols, cols[1:]):
        mid = (a + c) // 2
        b.fill(a + 1, 76, 879, c - 1, 76, 879, 'mangrove_fence')
        b.fill(a + 1, 75, 879, c - 1, 75, 879, 'stripped_dark_oak_log[axis=x]')
        if mid in (721, 740, 759):
            b.fill(a + 1, 70, 879, c - 1, 74, 879, 'air')
            # 两边各收一扇在门框旁，另两扇循框向里折。
            for u in (a + 1, c - 1):
                b.fill(u, 70, 878, u, 74, 879, 'mangrove_planks')
                b.fill(u, 72, 878, u, 73, 879, 'mangrove_fence')
                b.set(u, 74, 878, 'stripped_dark_oak_log[axis=z]')
            b.fill(a + 2, 74, 879, c - 2, 74, 879, 'mangrove_fence')
        else:
            b.fill(a + 1, 70, 879, c - 1, 74, 879, 'mangrove_planks')
            b.fill(mid, 70, 879, mid, 74, 879, 'stripped_mangrove_log')
            for u in (a+1, a+2, c-2, c-1):
                b.fill(u, 72, 879, u, 73, 879, 'white_stained_glass_pane')
                b.set(u, 74, 879, 'mangrove_fence')
                b.set(u, 71, 880, 'mangrove_trapdoor[open=true,facing=south]')
        if mid in (721, 733, 746, 759):
            b.set(mid, 77, 876, 'chain')
            b.set(mid, 76, 876, 'lantern[hanging=true]')
    # 第三、六间东缝从后墙到前槛有双线，并不越过前廊。
    # 取薄隔断，下实上透，不认作承重砖墙。堂内是否另有便门未详。
    for x in (730, 750):
        b.fill(x, 70, 871, x, 77, 878, 'stripped_dark_oak_log[axis=z]')
        for z in (871, 875, 878):
            b.fill(x, 70, z, x, 76, z, 'stripped_mangrove_log')
        for i, j in ((872,874), (876,877)):
            b.fill(x, 70, i, x, 71, j, 'spruce_planks')
            b.fill(x, 73, i, x, 75, j, 'dark_oak_fence')
    _yanan_frame(b)
    _yanan_seat(b)


def _yanan_seat(b):
    """图31明间向南。依后墙宝椅、神台、龛和龛前另置的供桌分层。"""
    # 图32那座浅龛与四牌是东间改样，未证迁奉，既不混入明间，也不作实设。
    b.fill(737, 70, 870, 743, 70, 872, 'red_sandstone')
    b.fill(738, 71, 869, 742, 74, 869, 'yellow_terracotta')
    for x in (737, 743):
        b.fill(x, 71, 870, x, 73, 872, 'stripped_dark_oak_log')
        b.fill(x, 72, 871, x, 73, 871, 'dark_oak_fence')
        b.set(x, 70, 872, 'chiseled_red_sandstone')
        b.fill(x, 74, 870, x, 74, 872, 'stripped_mangrove_log[axis=z]')
    b.fill(738, 75, 870, 742, 75, 872, 'dark_oak_slab')
    b.fill(737, 74, 872, 743, 74, 872, 'stripped_mangrove_log[axis=x]')
    b.fill(737, 75, 872, 743, 75, 872, 'dark_prismarine_slab')
    for x, side in ((738, 'west'),(742, 'east')):
        b.set(x, 73, 872, 'dark_oak_stairs[facing='+side+',half=top]')
    # 中心小框约宽殿面三十分之一。窄板合围坐面，扶手和靠背只表轮廓。
    b.set(740, 71, 870, 'dark_oak_planks')
    b.set(740, 72, 870, 'stripped_mangrove_log')
    b.set(740, 73, 870, 'dark_oak_slab')
    b.set(740, 71, 871, 'mangrove_slab[type=top]')
    b.set(740, 72, 871, 'red_carpet')
    for x, side in ((739, 'west'), (741, 'east')):
        b.fill(x, 71, 870, x, 72, 870, 'dark_oak_trapdoor[open=true,facing='+side+']')
        b.fill(x, 71, 871, x, 72, 871, 'dark_oak_trapdoor[open=true,facing='+side+']')
    # 龛前供桌两端均收进。案下和台脚之间留暗缝，不与台座同宽。
    b.fill(738, 71, 873, 742, 71, 873, 'dark_oak_slab')
    for x in (738,742):
        b.set(x, 70, 873, 'dark_oak_fence')
    for x in (737,743):
        b.fill(x, 77, 870, x, 77, 879, 'stripped_dark_oak_log[axis=z]')
        b.set(x, 76, 875, 'chain')
        b.set(x, 75, 875, 'lantern[hanging=true]')


def _rui_entry(b):
    """瑞应宫。图30门身约九格，图咏画弧顶门洞和两边厚墙，不作三间透窗。"""
    # 原有瑞應宮额在南面，沿用额枋坐标。面阔取十格柱距，
    # 中心仍留在旧匾下，门背至三殿轴之间用四格横铺接顺。
    gate(b, 744, 69, 993, w=11, d=5, tile='green')
    for z in range(991,996):
        b.fill(739, 70, z, 749, 74, z, 'red_terracotta')
        b.fill(739, 70, z, 749, 71, z, 'stone_bricks')
        b.fill(742, 70, z, 746, 73, z, 'air')
        b.set(744, 74, z, 'smooth_sandstone_slab[type=top]')
        for x, sign, face in ((741,1,'west'), (747,-1,'east')):
            # 两道收分取绢本浅色门缘。上弧以倒阶转折。
            b.fill(x, 70, z, x, 73, z, 'smooth_sandstone')
            b.set(x+sign, 74, z, 'smooth_sandstone')
            for j in (1,2):
                b.set(x+sign*j,72+j,z,'smooth_sandstone_stairs[half=top,facing='+face+']')
            if z in (991,995):
                b.fill(x-2*sign, 70, z, x-2*sign, 71, z, 'smooth_sandstone')
            # 双扇循门里侧贴墙，开启方式为步行推拟。
            if z in (992,993):
                b.fill(x+sign, 70, z, x+sign, 72, z,
                       'mangrove_trapdoor[open=true,facing='+('east' if sign==1 else 'west')+']')
    for z, side in ((997,'north'), (989,'south')):
        b.fill(742, 69, z, 746, 69, z, 'stone_brick_stairs[facing='+side+']')
        for x in (741,747):
            b.set(x, 69, z, 'smooth_sandstone_stairs[facing='+side+']')
    # 五格同材背板，牌左右留空。
    b.fill(742, 75, 996, 746, 75, 996, 'air')
    _tablet(b, 744, 75, 995, '瑞應宮')


def _rui_doors(b):
    """图30与绢本。前殿三间用落地槅扇，两旁窄格另有高槛。"""
    # 前殿三间大槅的裙板低至地面，间内四格，明间仍供穿行。
    for a, c in ((729,736),(744,751)):
        b.fill(a+1, 70, 964, c-1, 71, 964, 'mangrove_planks')
        for x in (a+1,a+2,c-2,c-1):
            b.fill(x, 72, 964, x, 75, 964, 'white_stained_glass_pane')
            b.set(x, 71, 965, 'mangrove_trapdoor[open=true,facing=south]')
        for x in (a+3,c-3):
            b.fill(x, 70, 964, x, 75, 964, 'stripped_mangrove_log')
    for x in (727,752):
        b.fill(x, 70, 964, x+1, 71, 964, 'stone_bricks')
        b.fill(x, 72, 964, x+1, 75, 964, 'mangrove_fence')
    for x in (737,743):
        b.fill(x, 70, 963, x, 74, 964, 'mangrove_planks')
        b.fill(x, 72, 963, x, 74, 964, 'mangrove_fence')


def _rui_streamers(b):
    """图30山门内两方座，参绢本日天琳宇的长杆、横木和深色垂幡。"""
    for x in (711, 769):
        b.fill(x - 1, 69, 986, x + 1, 69, 988, 'smooth_stone')
        # 夹杆石参同景佛楼前遗存记述，不认定为东院原构件。
        for u in (x - 1, x + 1):
            b.set(u, 70, 987, 'chiseled_stone_bricks')
            b.set(u, 71, 987, 'smooth_stone_slab')
        b.fill(x, 70, 987, x, 98, 987, 'stripped_mangrove_log')
        b.fill(x - 3, 92, 987, x + 2, 92, 987, 'stripped_dark_oak_log[axis=x]')
        b.set(x, 99, 987, 'dark_oak_fence')
        # 两幡皆落于杆西。小圆纹及细索以色带、短链概括。
        b.set(x - 2, 91, 987, 'chain')
        b.fill(x - 3, 90, 987, x - 1, 90, 987, 'cut_sandstone_slab')
        b.set(x - 2, 90, 987, 'cut_sandstone')
        b.set(x - 2, 89, 987, 'yellow_terracotta')
        for y in range(75, 89):
            b.set(x - 2, y, 987, 'light_blue_wool' if y % 3 == 0 else 'blue_terracotta')
        b.set(x - 2, 74, 987, 'yellow_terracotta')


def _sun_pole131(b):
    """样020-2 西灯杆方座。咸丰二年匾额图标燈杆，非天桥东南的灯亭。"""
    # 灯脚会使自动贴坡退一格。按冻结面的草沿护住 G362 看楼原站和东下半踏。
    for j,a,c in ((999,616,619),(1000,615,620),(1001,615,619),
                  (1002,613,618),(1003,612,616)):
        b.land(a,j,c,j,69)
    x,z = 622,994
    # 方座落两楼之间，避开北面原方石和西南原观景点。
    b.fill(x-1,69,z-1,x+1,69,z+1,'polished_andesite')
    for i in (-1,1):
        b.set(x+i,70,z,'chiseled_stone_bricks')
        b.set(x+i,71,z,'smooth_stone')
        b.set(x,70,z+i,'smooth_stone_slab')
    # 绢本夹脚的红撑向上合拢。杆高和束箍为推拟。
    red = 'stripped_mangrove_log'
    b.fill(x,70,z,x,102,z,red)
    for i in (-1,1):
        b.set(x+2*i,69,z,'smooth_stone')
        b.fill(x+2*i,70,z,x+2*i,73,z,'mangrove_fence')
        b.fill(x+i,73,z,x+i,76,z,'mangrove_fence')
        b.set(x+i,72,z,'mangrove_fence')
    for y in (77,101):
        b.set(x,y,z,'mangrove_wood')
    b.set(x,103,z,'waxed_cut_copper')
    b.set(x,104,z,'lightning_rod[facing=up]')
    # 杆东一盏，挑木穿杆。铜顶、透光面与收头只摹画中轮廓。
    b.fill(x-1,99,z,x+3,99,z,red+'[axis=x]')
    u = x+3
    b.set(u,100,z,'waxed_cut_copper_slab')
    b.fill(u-1,97,z-1,u+1,97,z+1,'waxed_cut_copper_slab')
    b.set(u,97,z,'waxed_cut_copper')
    b.set(u,98,z,'waxed_cut_copper')
    b.fill(u-1,94,z-1,u+1,94,z+1,'mangrove_slab[type=top]')
    for i in (-1,1):
        for j in (-1,1):
            b.fill(u+i,95,z+j,u+i,96,z+j,'mangrove_fence')
        b.fill(u+i,95,z,u+i,96,z,'yellow_stained_glass')
        b.fill(u,95,z+i,u,96,z+i,'yellow_stained_glass')
    b.fill(u,95,z,u,96,z,'ochre_froglight')

    # 样020-2 方座与西方框之间有竖石带，东侧接既有叠石。分层收进，留出石隙。
    for a,c,rows in (
        (609,987,('..121..','.143221','135432.','.2321..','..2....')),
        (611,992,('..12.','.1231','13521','.241.','.11..')),
        (626,994,('..1221.','.235421','132.21.')),
    ):
        for j,row in enumerate(rows):
            for i,k in enumerate(row):
                if k=='.':
                    continue
                for h in range(int(k)):
                    mat = ('tuff','andesite','stone','mossy_cobblestone')[(3*i+j+2*h)%4]
                    b.set(a+i,69+h,c+j,mat)
                if k in '24' and (i+j)%2:
                    b.set(a+i,68+int(k),c+j,'andesite_slab')


def _sun_wickets131(b):
    """图30前楼两端各一小矩口。保留过梁和原净口，门枕、门扇及披檐参同院。"""
    for x,z,leaf,tile in ((574,974,'spruce','deepslate_tile'),
                          (668,973,'mangrove','dark_prismarine')):
        for i,face in ((-1,'east'),(1,'west')):
            for j in (-2,2):
                if not b.get(x+i,69,z+j):
                    b.set(x+i,69,z+j,'smooth_sandstone_slab')
                b.set(x+i,73,z+j,'dark_oak_stairs[half=top,facing='+face+']')
            b.fill(x+i,74,z-2,x+i,74,z+2,tile+'_stairs[facing='+face+']')
        b.fill(x,74,z-2,x,74,z+2,'deepslate_tiles' if x==574 else tile)
        b.fill(x,75,z-2,x,75,z+2,tile+'_slab')
        for j,face in ((-1,'south'),(1,'north')):
            b.fill(x,69,z+j,x,72,z+j,leaf+'_trapdoor[open=true,facing='+face+']')


def _sun_lamp(b, x, z):
    """景物记略称重檐八方。八柱下通南北，檐间仅做收分，不作可登之楼。"""
    pavilion(b, x, 69, z, size=9, sides=8, tile='green', h=7)
    for i in range(-4, 5):
        for k in range(-4, 5):
            u, v = sorted((abs(i), abs(k)), reverse=True)
            d = max(u, (u + v) / sqrt(2))
            if d > 4.3:
                continue
            a, c = x + i, z + k
            if d <= 3:
                b.fill(a, 76, c, a, 77, c, 'dark_oak_planks')
                b.fill(a, 78, c, a, 83, c, 'air')
                if u == 3 or u + v == 4:
                    b.fill(a, 78, c, a, 79, c,
                           'stripped_mangrove_log' if u == 3 and v == 1 else 'red_terracotta')
                b.set(a, 80, c, 'dark_oak_planks')
            # 上檐独立出跳，循下檐八脊向攒尖。
            ridge = abs(v - .414 * u) < .53
            h = round(1.5 * (4 - d)) + int(ridge and d > 3)
            y = 81 + h // 2
            b.set(a, y - 1, c, 'dark_prismarine')
            b.set(a, y, c, 'prismarine_bricks' if ridge else
                  'dark_prismarine' if h % 2 else 'dark_prismarine_slab')
    b.set(x, 84, z, 'dark_prismarine')
    b.set(x, 85, z, 'gold_block')
    b.set(x, 86, z, 'dark_oak_fence')


def _sun_pairs(b):
    """两楼各七间，左右接山，绢本见前檐通栏。山墙不凿门，廊下相接。"""
    for n, s in ((917, 933), (958, 970)):
        # 样020-2 两扇山之间只有一道线，五格夹巷改作并山。两楼檐口接齐。
        b.fill(620, 69, n, 620, 89, s - 3, 'stone_bricks')
        for h in (70, 80):
            b.fill(619, h, s - 2, 621, h, s, 'dark_oak_planks' if h == 80 else 'polished_andesite')
            b.fill(620, h + 1, s - 2, 620, h + 6, s, 'air')
            b.fill(619, h + 8, s, 621, h + 8, s, 'dark_prismarine')
            b.fill(619, h + 9, s, 621, h + 9, s, 'stripped_mangrove_log[axis=x]')
        b.fill(619, 81, s + 1, 621, 81, s + 1, 'mangrove_fence')
        # 各取本楼明间外、仍在直坡的一架续接，消除两组相撞的翘角和重脊。
        for y in range(90, 100):
            for z in range(n - 2, s + 3):
                b.fill(614, y, z, 626, y, z, b.get(613, y, z) or 'air')

    # 南北向穿堂的山面门洞。过梁和门框只围已有三格通道，北边一步为折梯。
    for a, floors in ((596, (71,)), (645, (71, 81))):
        for f in floors:
            for z in (942, 958):
                for x in (a - 2, a + 2):
                    b.set(x, f, z, 'smooth_sandstone')
                    b.fill(x, f + 1, z, x, f + 6, z, 'stripped_mangrove_log')
                b.fill(a - 1, f + 5, z, a + 1, f + 5, z, 'dark_oak_log[axis=x]')
                b.fill(a - 1, f + 6, z, a + 1, f + 6, z, 'mangrove_fence')
                b.fill(a - 2, f + 7, z, a + 2, f + 7, z, 'dark_prismarine')
            # 辅助灯贴梁下，略偏离正视轴，避开梯道净空。
            b.fill(a + 2, f + 7, 943, a + 2, f + 7, 945, 'stripped_mangrove_log[axis=z]')
            b.set(a + 2, f + 6, 945, 'lantern[hanging=true]')

    for u in (616, 664):
        # 后楼双宽梯口的三面护栏及前楼回折梯口。上、下层门前各留横道。
        b.fill(u, 81, 925, u, 81, 928, 'dark_oak_fence')
        b.fill(u + 1, 81, 924, u + 2, 81, 924, 'dark_oak_fence')
        b.fill(u, 81, 959, u, 81, 964, 'dark_oak_fence')
        for z in (923, 962):
            b.set(u, 79, z, 'dark_oak_log[axis=x]')
            b.set(u, 78, z, 'lantern[hanging=true]')
            b.fill(u - 3, 89, z, u + 3, 89, z, 'dark_oak_log[axis=x]')
            b.set(u, 88, z, 'chain')
            b.set(u, 87, z, 'lantern[hanging=true]')

    # 中路穿堂楼两侧各一狭廊，保留三间界线及西北折梯的净空。
    for x in (637, 651):
        side = 1 if x == 637 else -1
        for f in (71, 81):
            for z in range(945, 958):
                # 外柱开敞，内槽靠柱装下槛和直棂，中间一间通出。北段让梯。
                b.fill(x, f, z, x, f + 6, z, 'air')
                if z in (948, 953):
                    b.set(x, f, z, 'smooth_sandstone')
                    b.fill(x, f + 1, z, x, f + 7, z, 'red_terracotta')
                elif f == 81:
                    b.set(x, f, z, 'mangrove_fence')
                if f == 81:
                    b.set(x - side, f, z, 'air')
            u = x + side * 3
            for z in (946, 948, 953, 957):
                b.fill(u, f, z, u, f + 7, z, 'stripped_mangrove_log')
            for z in (947, 954, 955, 956):
                b.fill(u, f, z, u, f + 6, z, 'mangrove_planks')
                b.fill(u, f + 2, z, u, f + 5, z, 'white_stained_glass_pane')
                b.set(u, f + 6, z, 'mangrove_fence')
            b.fill(u, f + 7, 946, u, f + 7, 957, 'dark_prismarine')
            b.fill(u, f + 8, 946, u, f + 8, 957, 'stripped_mangrove_log[axis=z]')


def _sun_taisui(b):
    """西前楼抱厦和西折平台。样020-2太岁坛与廊有拆盖签，未定供物。"""
    # 抱厦一间。上下层齐楼面，两旁和南面有绕廊，隔扇式样依绢本推拟。
    b.fill(590, 69, 972, 602, 69, 981, 'stone_bricks')
    b.fill(590, 70, 972, 602, 70, 981, 'polished_andesite')
    b.fill(590, 80, 971, 602, 80, 981, 'dark_oak_planks')
    b.fill(591, 81, 971, 601, 81, 971, 'air')
    b.fill(590, 81, 972, 590, 81, 977, 'mangrove_fence')
    b.fill(602, 81, 972, 602, 81, 981, 'mangrove_fence')
    b.fill(590, 81, 981, 602, 81, 981, 'mangrove_fence')
    # 独立南北向小脊。抱厦上层由原额枋下出入，额前保留净口。
    hall(b, 596, 81, 975, 9, 9, bays=1, style='temple', facing='e',
         roof='juan_xie', tile='green', h=9, base=0, overhang=1, interior=False)
    b.fill(592, 81, 971, 600, 87, 979, 'air')
    b.fill(593, 88, 971, 599, 88, 971, 'air')
    for f in (71, 81):
        b.fill(592, f + 8, 972, 600, f + 8, 978, 'dark_oak_planks')
        for z in (973, 978):
            b.fill(592, f + 7, z, 600, f + 7, z, 'dark_prismarine')
            b.fill(592, f + 8, z, 600, f + 8, z, 'stripped_mangrove_log[axis=x]')
        for x in (592, 600):
            for z in (973, 978):
                b.set(x, f, z, 'smooth_sandstone')
                b.fill(x, f + 1, z, x, f + 7, z, 'red_terracotta')
            b.fill(x, f, 974, x, f + 6, 977, 'mangrove_planks')
            b.fill(x, f + 2, 974, x, f + 5, 977, 'white_stained_glass_pane')
            b.fill(x, f + 6, 974, x, f + 6, 977, 'mangrove_fence')
            b.fill(x, f + 7, 971, x, f + 7, 978, 'stripped_mangrove_log[axis=z]')
        for x in (593, 599):
            b.fill(x, f, 978, x, f + 6, 978, 'mangrove_planks')
            b.fill(x, f + 2, 978, x, f + 5, 978, 'mangrove_fence')
            b.set(x, f + 6, 973, 'lantern[hanging=true]')
    for x in (590, 602):
        for z in (973, 977, 981):
            b.fill(x, 71, z, x, 79, z, 'stripped_mangrove_log')
    b.fill(593, 69, 982, 599, 69, 982, 'stone_bricks')
    b.fill(593, 70, 982, 599, 70, 982, 'stone_brick_stairs[facing=north]')
    b.fill(593, 69, 983, 599, 69, 983, 'stone_brick_stairs[facing=north]')
    # 向西折一间。窄边加一格，内外均留出栏和可行走面。
    b.fill(585, 69, 977, 589, 69, 981, 'stone_bricks')
    b.fill(585, 70, 977, 589, 70, 981, 'polished_andesite')
    b.fill(585, 80, 977, 589, 80, 981, 'dark_oak_planks')
    for z in (977, 981):
        b.fill(585, 79, z, 590, 79, z, 'stripped_mangrove_log[axis=x]')
        b.fill(585, 81, z, 590, 81, z, 'mangrove_fence')
    # 西南转角楼，以东开间朝向抱厦。带东廊，西面不开贯通门。
    hall(b, 579, 81, 982, 9, 11, bays=1, style='temple', facing='e',
         roof='juan_xie', tile='green', h=8, base=0, overhang=1, interior=False)
    b.fill(573, 69, 977, 585, 69, 987, 'stone_bricks')
    b.fill(573, 70, 977, 585, 70, 987, 'polished_andesite')
    for f in (71, 81):
        b.fill(574, f, 978, 574, f + 6, 986, 'red_terracotta')
        b.fill(575, f, 978, 582, f + 5, 986, 'mangrove_planks')
        b.fill(575, f, 979, 581, f + 5, 985, 'air')
        b.fill(582, f, 980, 582, f + 5, 984, 'air')
        for z in (978, 986):
            b.fill(575, f + 2, z, 581, f + 4, z, 'white_stained_glass_pane')
            b.fill(575, f + 5, z, 581, f + 5, z, 'mangrove_fence')
            for x in (574, 578, 582, 584):
                b.fill(x, f, z, x, f + 6, z, 'stripped_mangrove_log')
            b.fill(574, f + 7, z, 584, f + 7, z, 'stripped_mangrove_log[axis=x]')
        b.fill(574, f + 7, 979, 584, f + 7, 985, 'dark_oak_planks')
        b.set(579, f + 6, 982, 'lantern[hanging=true]')
    b.fill(574, 79, 978, 584, 79, 986, 'stripped_mangrove_log[axis=z]')
    for z in (977, 987):
        b.fill(573, 81, z, 585, 81, z, 'mangrove_fence')
    b.fill(573, 81, 978, 573, 81, 986, 'mangrove_fence')
    b.fill(585, 81, 982, 585, 81, 986, 'mangrove_fence')


def _sun_bridge(b):
    """样020-2前抱厦一间，平台三间，敞厅一间。绢本只借临边矮栏与红柱。"""
    b.fill(640, 80, 970, 648, 80, 999, 'spruce_planks')
    for x in (640, 648):
        for z in (975, 980, 985, 990, 992, 999):
            b.set(x, 69, z, 'polished_andesite')
            b.fill(x, 70, z, x, 79, z, 'stripped_mangrove_log')
            b.fill(x - 1, 79, z, x + 1, 79, z, 'spruce_log[axis=x]')
        b.fill(x, 81, 971, x, 81, 992, 'mangrove_fence')
        b.fill(x, 79, 972, x, 79, 999, 'stripped_mangrove_log[axis=z]')
    for z in (975, 980, 985, 990, 992, 999):
        b.fill(640, 79, z, 648, 79, z, 'stripped_mangrove_log[axis=x]')
    b.fill(641, 81, 971, 647, 81, 971, 'air')
    for x in (641, 647):
        b.set(x, 89, 972, 'dark_prismarine')
        b.set(x, 88, 972, 'chain')
        b.set(x, 87, 972, 'lantern[hanging=true]')
    # 楼签另记前抱厦一间。桥根楼下接出一间，阶前移，上用桥板为盖。
    # 早画桥面直入前廊，晚样未注起脊，不在楼上另设挡额的亭顶。
    b.fill(640, 69, 972, 648, 69, 975, 'stone_bricks')
    b.fill(640, 70, 972, 648, 70, 975, 'polished_andesite')
    b.fill(641, 69, 976, 647, 69, 976, 'stone_bricks')
    b.fill(641, 70, 976, 647, 70, 976, 'stone_brick_stairs[facing=north]')
    b.fill(641, 69, 977, 647, 69, 977, 'stone_brick_stairs[facing=north]')
    for x in (640, 648):
        b.set(x, 71, 975, 'smooth_sandstone')
        b.fill(x, 72, 975, x, 78, 975, 'red_terracotta')
        b.fill(x, 78, 971, x, 78, 975, 'dark_prismarine')
    b.fill(641, 78, 975, 647, 78, 975, 'dark_prismarine')
    for x in (641, 647):
        b.set(x, 77, 975, 'lantern[hanging=true]')
    # 借南坡进桥底。山脚与柱间一格落差，以踏石分半步收口。
    b.fill(643, 69, 998, 645, 69, 998, 'andesite_slab')
    # 敞厅四柱留空，不设迎面神龛或板墙。桥端檐高与屋色推拟。
    hall(b, 644, 81, 996, 9, 7, bays=1, style='temple', facing='n', base=0,
         roof='xie', tile='green', h=7, overhang=2, interior=False)
    for x in (640, 648):
        b.fill(x, 81, 994, x, 85, 998, 'air')
        b.fill(x, 81, 994, x, 81, 998, 'mangrove_fence')
        b.fill(x, 85, 994, x, 85, 998, 'dark_prismarine')
    b.fill(640, 81, 999, 648, 81, 999, 'mangrove_fence')
    b.fill(641, 81, 993, 647, 84, 993, 'air')


def _rui_east_hall(b):
    """样020-2。三神殿山面接东垣，西缘窄格作廊，背山收实。"""
    _land(b, 258, 530.5, 261, 535.5)
    # 三间南北向。两端双线分别收在山墙和墙垛。东侧临山，不留对穿踏步。
    b.fill(775, 69, 971, 777, 77, 987, 'air')
    _hall(b, 259.25, 532.75, 17, 11, 3, 'temple', 'w', roof='gable', interior=False)
    b.fill(788, 69, 977, 788, 69, 981, 'air')
    for z in (970, 988):
        b.fill(776, 69, z, 786, 70, z, 'stone_bricks')
        b.fill(776, 71, z, 786, 75, z, 'white_terracotta')
        b.fill(776, 76, z, 786, 76, z, 'dark_oak_log[axis=x]')
        b.fill(776, 69, z, 776, 74, z, 'red_terracotta')
        b.fill(777, 70, z + (1 if z == 970 else -1), 777, 76,
               z + (1 if z == 970 else -1), 'white_terracotta')
    # 柱间约五、六、五格。西廊轴深二格。背墙不开洞，门扇形制及隔断推拟。
    b.fill(786, 70, 972, 786, 70, 986, 'stone_bricks')
    b.fill(786, 71, 972, 786, 76, 986, 'white_terracotta')
    for z in (971, 976, 982, 987):
        b.set(786, 70, z, 'smooth_sandstone')
        b.fill(786, 71, z, 786, 77, z, 'stripped_mangrove_log')
        b.fill(776, 78, z, 786, 78, z, 'stripped_mangrove_log[axis=x]')
    b.fill(778, 76, 977, 778, 76, 981, 'dark_oak_log[axis=z]')
    b.fill(778, 69, 977, 778, 69, 981, 'stripped_dark_oak_log[axis=z]')
    for z, side in ((977, 'south'), (981, 'north')):
        b.fill(778, 70, z, 779, 75, z, 'mangrove_trapdoor[open=true,facing='+side+']')
    # 乾隆五十三年添雷神殿有记。雷神殿即三神殿尚属推测。
    # 仅示素台、背板与横枋，不把晏安殿改样的四牌或三个具象神位摆入本殿。
    b.fill(783, 70, 973, 785, 70, 985, 'polished_andesite')
    b.fill(783, 71, 973, 784, 71, 985, 'dark_oak_slab')
    b.fill(785, 71, 973, 785, 75, 985, 'stripped_spruce_wood')
    b.fill(785, 76, 972, 785, 76, 986, 'dark_oak_log[axis=z]')
    for z in (972, 976, 982, 986):
        b.fill(785, 71 if 972 < z < 986 else 70, z, 785, 75, z, 'stripped_dark_oak_log')
    # 只以明间与梢间的柱线收边，枋下空置，不画神牌。
    b.fill(784, 76, 972, 784, 76, 986, 'stripped_dark_oak_log[axis=z]')
    b.fill(784, 75, 973, 784, 75, 985, 'dark_prismarine_slab[type=top]')
    for z in (972, 976, 982, 986):
        b.set(784, 70, z, 'chiseled_sandstone')
        b.fill(784, 71, z, 784, 75, z, 'stripped_mangrove_log')
        b.set(783, 75, z, 'dark_oak_stairs[facing=east,half=top]')
        b.set(783, 76, z, 'dark_oak_log[axis=x]')
        b.set(783, 77, z, 'dark_oak_slab')
    for z in (974, 984):
        b.fill(781, 78, z, 785, 78, z, 'stripped_dark_oak_log[axis=x]')
        b.fill(781, 76, z, 781, 77, z, 'chain')
        b.set(781, 75, z, 'lantern[hanging=true]')
    for z in (973, 985):
        b.set(783, 71, z, 'dark_oak_planks')
        b.set(783, 72, z, 'lantern')


def _sun_river(b):
    """样1203，西河桥两岸间约为图宽的三倍。原木桩、河槽与桥坡保留。"""
    _bridge(b, 181.5, 511, 188, 511, width=5, rise=1)
    # 地形会在新增桥缘两格内自动收水。按原河槽逐行保住两岸，不加宽河道。
    for z, left, right in ((886, 474, 495), (887, 474, 494),
                           (897, 471, 491), (898, 470, 491)):
        b.water(left, z, right, z)
    # 从原来的并桩向两侧挑出横木。保留水面、桩底及两端的地形标记。
    for x in range(470, 497):
        dist = min(x - 470, 496 - x)
        h = 69 if dist >= 3 else 68
        deck = b.get(x, h, 892)
        for s in (-1, 1):
            old, edge = 892 + 2*s, 892 + 4*s
            post = b.get(x, h + 1, old) == 'stripped_dark_oak_log'
            b.fill(x, h, old, x, h, edge, deck)
            b.fill(x, h + 1, old, x, h + 2, old, 'air')
            if post:
                b.fill(x, h - 1, old + s, x, h - 1, edge, 'dark_oak_log[axis=z]')
                b.fill(x, h, edge, x, h + 1, edge, 'stripped_dark_oak_log')
                b.set(x, h + 2, edge, 'dark_oak_slab')
            else:
                b.set(x, h + 1, edge, 'dark_oak_fence')
    # 仅按现有桥头与坡脚接平。图中未辨出下水踏道或埠头。
    for end, sign in ((470, -1), (496, 1)):
        for d in (1, 2):
            x = end + d*sign
            for s in (-1, 1):
                b.fill(x, 68, 892 + s*2, x, 68, 892 + s*(4-d), 'stone_bricks')
                if d == 1:
                    b.set(x, 68, 892 + s*4, 'smooth_stone')
    # 西北低岸与路面差一格，借坡接踏步，作游览处理。
    b.land(467, 887, 468, 889, 67)
    b.land(469, 885, 469, 887, 67)
    b.fill(467, 67, 889, 468, 67, 889, 'andesite')
    b.fill(467, 68, 890, 468, 68, 890, 'stone_brick_stairs[facing=south]')


def _hillside_row124(b, x, z, y, face, bays, pitch, depth, porch=False):
    """卷首西河两山脚的短屋。分格照样，向院开口、垫脚高度、门窗和屋面推配。"""
    from timber import _Frame, _roof
    t = _Frame(b, x, z, face)
    half = bays * pitch // 2
    d = depth // 2
    front = d - 2 if porch else d
    ribs = list(range(-half, half+1, pitch))
    head = y + 5
    if y > 71:
        b.land(*t.pt(-half, -d), *t.pt(half, d), y-3)
    t.f(-half,y-2,-d,half,y-2,d,'stone_bricks')
    t.f(-half,y-1,-d,half,y-1,d,'polished_andesite')
    t.f(1-half,y-1,1-d,half-1,y-1,front-1,'spruce_planks')
    t.f(-half,y,-d,half,head,d,'air')
    for u in (-half,half):
        t.f(u,y,-d,u,head-1,front,'light_gray_terracotta')
        t.f(u,y,-d,u,y,front,'stone_bricks')
    for v in (-d,front):
        for n,u in enumerate(ribs[:-1]):
            if n == bays//2 and v == front:
                for edge in (u+1,u+pitch-1):
                    t.f(edge,y,v,edge,head-2,v,'dark_oak_planks')
                    t.s(edge,y+2,v,'spruce_trapdoor[facing='+t.dirs[0]+',open=true]')
                continue
            t.f(u+1,y,v,u+pitch-1,head-2,v,'white_terracotta')
            t.f(u+1,y,v,u+pitch-1,y,v,'stone_bricks')
            if v==front or n%2==0:
                t.f(u+1,y+1,v,u+pitch-1,y+1,v,t.beam('spruce_log'))
                t.f(u+1,y+2,v,u+pitch-1,head-2,v,'light_gray_stained_glass_pane')
                t.f(u+pitch//2,y+2,v,u+pitch//2,head-2,v,'spruce_fence')
            else:
                t.s(u+pitch//2,head-2,v,'iron_bars')
    for v in sorted({-d,front,d}):
        for u in ribs:
            t.s(u,y,v,'polished_andesite')
            t.f(u,y+1,v,u,head-1,v,'stripped_spruce_log')
        t.f(-half,head-1,v,half,head-1,v,t.beam('dark_oak_log'))
    for u in ribs:
        t.f(u,head,1-d,u,head,d-1,t.beam('spruce_log',1))
        for side in (-1,1):
            t.s(u,head-1,(d+1)*side,t.stairs('dark_oak',2 if side>0 else 0,True))
    t.f(-half,head-1,0,half,head-1,0,t.beam('spruce_log'))
    center = ribs[bays//2] + pitch//2
    t.s(center,head-2,0,'lantern[hanging=true]')
    _roof(t,head+1,2*half+1,depth,1,'gable','gray','service',ribs)
    for i in range(y-69):
        h = y-1-i
        v = d+1+i
        if h>70:
            b.land(*t.pt(center-1,v),*t.pt(center+1,v),h-2)
        t.f(center-1,h-1,v,center+1,h-1,v,'andesite')
        t.f(center-1,h,v,center+1,h+3,v,'air')
        t.f(center-1,h,v,center+1,h,v,t.stairs('stone_brick',2))


def _hill_wall124(b,x,z,x1,z1,port=None):
    """单线随屋山收头，小矩口用砖框木楣，不添楼顶。"""
    vert = x==x1
    def fill(u,v,y,h,mat):
        if vert:
            b.fill(x,y,u,x,h,v,mat)
        else:
            b.fill(u,y,z,v,h,z,mat)
    a,c = (z,z1) if vert else (x,x1)
    fill(a,c,69,69,'stone_bricks')
    fill(a,c,70,72,'white_terracotta')
    fill(a,c,73,73,'deepslate_tiles')
    fill(a,c,74,74,'deepslate_tile_slab')
    if port is None:
        return
    fill(port-1,port+1,69,72,'air')
    for i in (port-2,port+2):
        fill(i,i,69,69,'smooth_stone')
        fill(i,i,70,72,'stripped_dark_oak_log')
    fill(port-2,port+2,73,73,'dark_oak_log[axis='+('z' if vert else 'x')+']')
    fill(port-1,port+1,68,68,'andesite')


# 样020-2左幅。西门近两排中点，东门在北起约四分之一处。
_SUN_LANE163 = ((614, 880), (626, 876))


def _sun_outer124(b):
    # 样020-2左半。西坡三间在后楼山外，南非太岁坛，北非横房。
    _hillside_row124(b,553,936,70,'e',3,6,7)
    _hillside_row124(b,567,892,70,'s',3,6,9)
    _hill_wall124(b,577,892,578,892)
    _hill_wall124(b,573,934,573,957,942)
    _hill_wall124(b,573,971,573,971)
    _hill_wall124(b,574,971,574,977,974)
    # 只在两端的旧台边上坐墙，太岁坛折台和楼门台明的原石保留。
    b.fill(573,69,971,574,70,971,'smooth_sandstone')
    b.set(574,70,977,'polished_andesite')
    _sun_wickets131(b)

    # 样020-2，南北两列五间两端对齐。夹墙在北排前檐收山，不绕进梢间。
    for x, gate_at in _SUN_LANE163:
        _hill_wall124(b,x,872,x,888,gate_at)
    # 样020-2 南排以南仅西边一道墙带小门，东边那道收在五间西山。
    _hill_wall124(b,614,896,614,916,906)
    # 图30右半北凸的另一横房，样1203仍画，避开后山脊，前阶顺坡落庭。
    _hillside_row124(b,681,856,71,'s',5,6,9)
    # 北房东山上折成小袋。下横墙从西边五间的北山线向东延伸，西头不接北房。
    _hill_wall124(b,697,857,704,857)
    _hill_wall124(b,704,858,704,859)
    _hill_wall124(b,697,860,703,860,700)
    _hill_wall124(b,662,866,703,866)
    _hill_wall124(b,696,867,696,887)
    _hill_wall124(b,666,867,666,916,906)
    # 样020-2两页接缝左右各有一小口，东山外另有一口，各自留门枕。
    _hill_wall124(b,662,896,666,896,664)
    _hill_wall124(b,667,896,672,896,670)
    _hill_wall124(b,696,896,703,896,700)
    b.fill(704,69,862,704,72,864,'air')
    b.fill(704,73,861,704,73,865,'dark_oak_log[axis=z]')
    for j in (861,865):
        b.set(704,69,j,'smooth_sandstone')
        b.fill(704,70,j,704,72,j,'stripped_mangrove_log')


def _sun_join127(b):
    """样020-2。西、中两路之间一道墙。夹道南口亦只西墙续向后楼。"""
    # 两端接在台明外棱，后楼南廊仍从并山下横过。墙上未见矩口。
    b.fill(620,69,935,620,69,956,'stone_bricks')
    b.fill(620,70,935,620,70,956,'cut_sandstone')
    b.fill(620,71,934,620,73,957,'white_terracotta')
    b.fill(620,74,934,620,74,957,'deepslate_tiles')
    b.fill(620,75,934,620,75,957,'deepslate_tile_slab')
    for x, face in ((619,'east'),(621,'west')):
        b.fill(x,74,935,x,74,956,'deepslate_tile_stairs[facing='+face+']')
        for z in (935,956):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+face+']')

    # 后排南列西三间、五间在同一条线上并山。接双山，不打通两间屋内。
    for x, end in ((577,575),(578,580)):
        b.fill(x,68,888,x,69,896,'stone_bricks')
        b.fill(x,70,888,x,70,896,'polished_andesite')
        b.fill(x,71,888,x,73,896,'light_gray_terracotta')
        b.fill(x,74,888,x,74,896,'dark_oak_log[axis=z]')
        # 两头同脊异坡。分取本侧正常坡面续瓦，原山头的压边不重出。
        for z in range(886,899):
            for y in range(75,81):
                block = b.get(end,y,z)
                if block and block!='air':
                    b.set(x,y,z,block)
                elif 888<=z<=896 and y<=76 and abs(z-892)<=77-y+2:
                    b.set(x,y,z,'spruce_planks')
    # 门的中心与错列关系由地盘小框定。门枕、退入墙内的门扇和瓦披按院门推配。
    for x, z in ((573,942),(614,906),*_SUN_LANE163,(666,906)):
        b.fill(x,74,z-2,x,74,z+2,'deepslate_tiles')
        b.fill(x,75,z-2,x,75,z+2,'deepslate_tile_slab')
        for u,face in ((x-1,'east'),(x+1,'west')):
            b.fill(u,74,z-2,u,74,z+2,'deepslate_tile_stairs[facing='+face+']')
            for v in (z-2,z+2):
                b.set(u,69,v,'smooth_sandstone_slab')
                b.set(u,73,v,'dark_oak_stairs[half=top,facing='+face+']')
        for u in (x-1,x+1):
            b.fill(u,68,z-1,u,68,z+1,'andesite')
        for v,face in ((z-1,'south'),(z+1,'north')):
            b.fill(x,69,v,x,72,v,'spruce_trapdoor[open=true,facing='+face+']')
    # 北凸房东侧的折角小门保留原标高，补与同排小门等宽的石门枕。
    b.fill(704,68,862,704,68,864,'andesite')


def _sun_five127(b):
    """样020-2右幅，北凸房南面的五开间。前后各留窄檐，明间通道照旧。"""
    # 保留旧屋内的道具数量。西梢间内收的两只桶和一只堆肥桶沿山墙安放。
    for a,c,u,v in ((674,888,674,894),(674,889,675,894),(675,888,676,894)):
        b.set(u,70,v,b.get(a,70,c))
        b.set(a,70,c,'air')
    for outer, inner in ((887,889),(897,895)):
        # 沿用旧屋台基和檐柱，堂内窗线退两格，前后廊从一梢走到另一梢。
        for x in (673,677,681,687,691,695):
            b.set(x,70,inner,'polished_andesite')
            b.fill(x,71,inner,x,73,inner,'stripped_spruce_log')
        for a,c in ((673,677),(677,681),(687,691),(691,695)):
            b.fill(a+1,70,outer,c-1,72,outer,'air')
            b.fill(a+1,70,inner,c-1,70,inner,'stone_bricks')
            b.fill(a+1,71,inner,c-1,72,inner,'white_stained_glass_pane')
            b.fill((a+c)//2,71,inner,(a+c)//2,72,inner,'spruce_fence')
            b.fill(a+1,73,inner,c-1,73,inner,'spruce_planks')
        b.fill(673,74,inner,695,74,inner,'dark_oak_log[axis=x]')
        b.fill(682,73,inner,686,73,inner,'stripped_spruce_log[axis=x]')
        for x,face in ((682,'east'),(686,'west')):
            b.fill(x,70,inner,x,72,inner,'spruce_trapdoor[open=true,facing='+face+']')


def _river_houses124(b):
    # 样027-1西下角、样1704和1203。桥头路在水与屋之间，两屋之间错开半身。
    _hillside_row124(b,876,940,71,'w',2,6,7)
    _hillside_row124(b,880,966,73,'w',3,6,9,porch=True)
    # 北房小耳另收低檐。图上无独立额名，也未画沿河长廊。
    b.fill(874,69,930,878,69,933,'stone_bricks')
    b.fill(874,70,930,878,70,933,'andesite')
    b.fill(874,71,930,878,73,933,'white_terracotta')
    b.fill(875,71,931,877,73,933,'air')
    b.fill(874,71,931,874,73,932,'air')
    for x in (874,878):
        b.fill(x,71,930,x,73,930,'stripped_spruce_log')
    b.fill(873,74,929,879,74,933,'deepslate_tiles')
    b.fill(875,75,929,877,75,933,'deepslate_tile_slab')
    for x,y in ((873,70),(872,69)):
        b.fill(x,y-1,931,x,y-1,932,'stone')
        b.fill(x,y,931,x,y,932,'stone_brick_stairs[facing=east]')
    # 临坡踏石只接脚下已有砾路，不横移两桥。南屋阶前比旧路高出的土沿随阶消落。
    for x,z,X in ((870,932,871),(870,943,870),(868,966,871)):
        b.fill(x,68,z-1,X,68,z+1,'andesite')
        b.fill(x,69,z-1,X,71,z+1,'air')

    # 丁字殿西北三间贴北山，前留窄带；旧西厢三间沿用。南排不是一座五间，
    # 双山分界拆作两屋各两间，山间留隙。最南两间转东西向，循单线接西翼。
    # 北缘离既定水界两格，Z824 在原有的明水范围。南山只接北檐前的石台。
    _hillside_row124(b,911,832,70,'e',3,4,9,porch=True)
    # 东北檐柱下是原岸少一格的干角，收一块垫石，不把台基伸进水口。
    b.set(915,67,826,'andesite')
    _hillside_row124(b,903,881,70,'e',2,6,7)
    for z in (898,910):
        _hillside_row124(b,903,z,70,'e',2,5,7)
    _hillside_row124(b,903,939,70,'e',2,5,7)
    _hillside_row124(b,911,948,70,'n',2,5,7)
    _hill_wall124(b,900,945,900,951)
    _hill_wall124(b,901,951,905,951)
    _hill_wall124(b,917,951,933,951)
    # 单线小矩口压在南坡上，两级顺已有土坡到门。门外接住原来的高地。
    b.fill(923,69,951,927,70,951,'stone_bricks')
    b.fill(924,71,951,926,74,951,'air')
    for i in (923,927):
        b.fill(i,71,951,i,74,951,'stripped_dark_oak_log')
    b.fill(923,75,951,927,75,951,'dark_oak_log[axis=x]')
    b.fill(923,76,951,927,76,951,'deepslate_tile_slab')
    for z,h in ((948,69),(950,70),(955,71)):
        b.fill(924,h-1,z,926,h-1,z,'andesite')
        b.fill(924,h,z,926,h,z,'stone_brick_stairs[facing=south]')
        b.fill(924,h+1,z,926,h+3,z,'air')
    for z,h in ((949,69),(952,70),(953,70),(954,70)):
        b.fill(924,69,z,926,h,z,'andesite')
        b.fill(924,h+1,z,926,h+3,z,'air')
    b.land(924,955,926,955,69)

    # 卷首另一岸的独立三间。样027-1最右，窄格朝水，样1203仍见。
    # 取既有岭西的干坡，西侧就岸分级。它不与宝莲航东亭、花神庙东岸短房相接。
    _hillside_row124(b,1269,840,71,'w',3,6,11,porch=True)


def _sun_rear161(b):
    """日天琳宇两后楼北檐。样020-2两道内横线，前楼仅见南线。"""
    # 后楼南廊内外柱差三格。北廊同取三格，两层相叠及槛窗式样属推拟。
    # 保留原外柱、上层通栏、并山和北明间。东梢间让出两股梯，供座不挪。
    for x in (596, 644):
        for f in (71, 81):
            for dx in range(-22, 23):
                i = x + dx
                if abs(dx) in (4, 10, 17):
                    # 明间两柱落在原座背角的石上，柱头顺原进深梁。
                    if abs(dx) != 4:
                        b.set(i, f, 920, 'smooth_sandstone')
                    b.fill(i, f + 1, 920, i, f + 6, 920, 'stripped_mangrove_log')
                    b.set(i, f + 7, 918, 'chiseled_sandstone')
                elif abs(dx) >= 5:
                    # 五间取下原檐槛窗内收。遇须弥座保留石脚，不叠砌窗台。
                    if dx < 17:
                        for y in range(f, f + 7):
                            if b.get(i, y, 920) in ('red_sandstone', 'cut_sandstone'):
                                continue
                            panel = b.get(i, y, 917)
                            # 现有两侧像背用同色实板收住，避免玻璃窗棂横接像身。
                            if 5 <= abs(dx) <= 7 and f + 2 <= y <= f + 5:
                                panel = 'mangrove_planks'
                            b.set(i, y, 920, panel)
                    b.fill(i, f, 917, i, f + 6, 917, 'air')
            b.fill(x - 22, f + 7, 920, x + 22, f + 7, 920, 'dark_oak_log[axis=x]')
            # 明间和上梯一间用短楣留空，不在供座后另开山门。
            for left, right in ((x - 3, x + 3), (x + 18, x + 22)):
                b.fill(left, f + 6, 920, right, f + 6, 920, 'mangrove_fence')
                b.fill(left, f + 5, 920, right, f + 5, 920, 'stripped_mangrove_log[axis=x]')


def _sun(b):
    """日天琳宇，东西佛楼各以前楼、穿堂、后楼联缀。东为独立寺院。"""
    # 样1203，西河短桥在后排房屋西侧，两端循山脚接岸。
    _path(b, (180.5, 511), (181.5, 511), width=3)
    _path(b, (188, 511), (190, 511), width=3)
    _sun_river(b)
    _land(b, 205, 503, 258, 536)
    _wall(
        b,
        # 样020-2、1203西北端是空出的山界，实墙收于北房东山。
        (238.25, 503),
        (240, 503),
        (240, 505.5),
        (242, 505.5),
        color='red',
        tile='green',
        height=6,
    )
    _wall(
        b,
        (256, 505.5),
        (258, 505.5),
        (258, 536),
        (240, 536),
        (240, 503),
        color='red',
        tile='green',
        height=6,
    )
    _path(b, (208, 514), (239, 514))
    # 样020-2东院三殿同轴。额面在独立清单中固定，门内铺道移四格接殿。
    _path(b, (250, 534.5), (250, 533.75), (249, 533.75), (249, 509))
    for i, u in enumerate((213, 225)):
        # 图30后排两组五间均与前排同宽，沿用前排柱距与明间。
        for v in (505, 511):
            _hall(b, u, v, 35, 9, 5, 'service', roof='gable')
        # 样020-2，后楼前出三间或五间抱厦，西为穿堂，东为穿堂楼。
        levels = 2 if i else 1
        _hall(b, u, 522.25, 35 if i else 21, 9, 5 if i else 3, 'temple',
              tile='green', levels=levels, h=10, base=2, interior=False)
        _hall(b, u, 525.5, 17, 15 if i else 9, 3, 'temple', 'e',
              tile='green', levels=levels, h=10, base=2, interior=False)
        for v, d in [(519.25, 17), (529, 13)]:
            _hall(
                b,
                u,
                v,
                47,
                d,
                7,
                'temple',
                roof='xie',
                tile='green',
                levels=2,
                base=2,
                h=10,
                interior=False,
            )
            x, z = P(u, v)
            for f in (71, 81):
                _altar(b, x, z - (4 if v == 519.25 else 2), f, 3)
        # 供案后留横过的明道，东穿堂门稍偏东，避开西北角的折返梯。
        x, z = P(u, 521.25)
        a = x + i
        for f in (71, 81)[:levels]:
            b.fill(a - 1, f - 1, z - 1, a + 1, f - 1, z + 26, 'spruce_planks')
            b.fill(a - 1, f, z - 1, a + 1, f + 4, z + 26, 'air')
        _path(b, (u, 534), (u, 514))
        _rock(b, u - 3, 535 if i else 536.5, 5, 331 + i)
    _sun_pairs(b)
    _sun_taisui(b)
    _altar_rock_path126(b)
    _sun_bridge(b)
    _tablet(b, 596, 88, 970, '一天喜色')
    _tablet(b, 644, 88, 970, '極樂世界')
    # 样020-2、1203。灯亭与桥尽头东西错列。南沿就现有山脚，入亭后向北下阶。
    _sun_lamp(b, 659, 994)
    b.fill(658, 69, 1000, 660, 69, 1001, 'smooth_stone')
    b.fill(658, 69, 1002, 660, 69, 1005, 'grass_block')
    b.fill(658,69,1006,660,69,1006,'andesite_stairs[facing=north]')
    # 保留上版东沿与瑞应宫南岸脚面。
    for x, z, end, first in ((666, 998, 1000, 666), (744, 1008, 1012, 743)):
        b.fill(x - 1, 69, z + 1, x + 1, 69, end, 'grass_block')
        b.fill(first, 69, z, x + 1, 69, z, 'andesite_slab')
    _hall(b, 235, 511, 23, 11, 5, 'service', roof='gable')
    _lengyan(b)
    _sun_pole131(b)
    _yanan(b)
    # 样020-2东半两条横墙的开口不对列。前殿两侧口距中线约24格，
    # 南垣两口约18格。保留宫门及瑞應宮匾固定位置，只收两旁小门。
    inner_cols = (729, 736, 744, 751)
    _sun_court_hall(b, 740, 915, 9, inner_cols, 'green')
    for left, right in ((704,726),(754,776)):
        wall(b, left, 69, 959, right, 959, 6, 'red', 'green')
        # 绢本横墙偏黄，勒脚呈斑石色，保留两垣交角旧色。
        b.fill(left+1, 69, 959, right-1, 70, 959, 'cut_sandstone')
        b.fill(left+1, 71, 959, right-1, 73, 959, 'yellow_terracotta')
    for z, doors in ((959, (716, 764)), (992, (722, 758))):
        for x in doors:
            b.fill(x - 1, 69, z, x + 1, 72, z, 'air')
            b.fill(x - 2, 73, z, x + 2, 73, z, 'dark_oak_log[axis=x]')
            for i in (x - 2, x + 2):
                b.set(i, 69, z, 'smooth_sandstone')
                b.fill(i, 70, z, i, 72, z, 'stripped_mangrove_log')
            for i, side in ((x-1,'east'), (x+1,'west')):
                b.fill(i, 69, z-1, i, 72, z, 'mangrove_trapdoor[open=true,facing='+side+']')
            b.fill(x - 1, 68, z - 1, x + 1, 68, z + 1, 'stone_bricks')
    _sun_court_hall(b, 740, 959, 8, inner_cols, 'gray')
    _rui_doors(b)
    _rui_streamers(b)
    _rui_entry(b)
    _rui_east_hall(b)
    _sun_outer124(b)
    _sun_join127(b)
    _sun_five127(b)
    _sun_rear161(b)
    _point(b, '日天琳宇', 219, 534.5)


def _peach(b, u, v, seed):
    """以樱花叶代桃花，避免在屋内与游线中随机种植。"""
    x, z = P(u, v)
    rng = Random(seed)
    b.set(x, 68, z, 'grass_block')
    b.fill(x, 69, z, x, 73, z, 'cherry_log')
    for i in range(4):
        X = x + (-1 if i % 2 else 1) * rng.randint(2, 4)
        Z = z + (-1 if i < 2 else 1) * rng.randint(1, 3)
        y = rng.randrange(74, 78)
        b.branch(x, 71, z, X, y, Z, 'cherry_log')
        for a in range(-3, 4):
            for c in range(-3, 4):
                if a * a + c * c > rng.randint(8, 12):
                    continue
                for f in range(y - 1, y + rng.randint(1, 3)):
                    if not b.get(X + a, f, Z + c):
                        b.set(X + a, f, Z + c, 'cherry_leaves[persistent=true]')


def _peach_saddle(b):
    """南门外出入山路，接万方安和一侧既有桥头。折线与阶高为地形转译。"""
    # 样026-001的路从桥头向西北回曲，再沿山坳入南门。止于桥北的干岸。
    axis=((1427,836),(1434,835),(1441,837),(1451,831),(1458,832),(1471,841),
          (1476,842),(1487,836),(1495,837),(1496,837))
    steps=(1446,1451,1455,1459,1462)
    falls=(1478,1482,1486,1490,1494)
    def flank(z):
        return sum(k<z for k in steps)-sum(k<=z for k in falls)
    for (v,a),(w,c) in zip(axis,axis[1:]):
        for z in range(v,w):
            x=round(a+(c-a)*(z-v)/(w-v))
            h=flank(z)
            # 路两翼贴山收坡，外沿草皮。路面在中，转角略放宽。
            for i in range(-h-3,h+4):
                d=abs(i)
                path=d<2 or (d==2 and z%9 in (0,1,2) and z<1496)
                high=h if path else min(h,h+2-d+(1 if i>0 else 0))
                if high<0 or (not path and not h):
                    continue
                y=68+high
                if high:
                    b.fill(x+i,68,z,x+i,y-1,z,'dirt')
                if path:
                    b.set(x+i,y,z,'andesite' if (x+i+z//3)%6 else 'tuff')
                    if z in steps or z in falls:
                        b.set(x+i,y+1,z,'andesite_stairs[facing='+('south' if z in steps else 'north')+']')
                else:
                    b.set(x+i,y,z,'grass_block' if d>3 or (z+i)%4 else 'moss_block')
    # 绢本山腰桃林。枝向外探，保留鞍部回望门楼的空隙。
    for x,z,s in ((834,1455,1),(837,1470,-1),(842,1484,1)):
        base=max(y for y in range(68,75) if b.get(x,y,z) not in (None,'air'))
        _bank_tree(b,x,base,z,[
            [(s,3,0),(2*s,6,-1),(5*s,7,-3),(3,2,3)],
            [(s,3,0),(-s,8,1),(3,2,2)],
            [(s,3,0),(2*s,5,3),(3,1,3)]],flower=True)
    _wuling_south143(b,axis,flank)


def _wuling_south143(b,axis,flank):
    """样026-001与样053-4对读，照南北窄身、双头石嘴和转径取势。"""
    # 在旧颈原位留一低跨。桥宽、平板和埋脚石为格上推拟，不定可通船。
    for z,left,right in ((1496,833,842),(1497,833,844),(1498,834,847),(1499,835,850),
                         (1500,835,851),(1501,836,848),(1502,837,846)):
        b.water(left,z,right,z)
        for x in range(left,right+1):
            # 湾心略深，近石嘴收浅。只处理本次退土的格。
            k=(x*5+z*7)%13
            bed=63 if 1497<=z<=1501 and (z==1500 or k>3) else 64
            b.fill(x,62,z,x,bed-1,z,'clay')
            b.set(x,bed,z,'gravel' if k<6 else 'clay' if k<10 else 'sand')
            if bed==63:
                b.set(x,64,z,'water')
        for x in range(839,842):
            b.set(x,68,z,'smooth_stone' if x==840 else 'polished_andesite')
    for z,a,c in ((1495,834,843),(1503,837,843)):
        for x in range(a,c+1):
            center=839<=x<=841
            b.fill(x,64,z,x,67,z,'stone' if center else 'andesite')
            b.set(x,68,z,'andesite' if center or (z==1495 and x<839) else 'tuff')
        for x in (a,c):
            b.set(x,69,z,'mossy_cobblestone' if (x+z)%3 else 'tuff')
    for x,z in ((834,1494),(844,1495),(838,1503),(842,1503)):
        b.fill(x,64,z,x,68,z,'tuff')
        b.set(x,69,z,'andesite_slab')
    # 石嘴以上旧径和十排踏步不动。仅在两侧回填下坠的草肩，保留桃树。
    shoulders=((826,1459,5),(832,1474,7),(843,1459,7),(850,1472,7),(846,1483,5))
    for (v,a),(w,c) in zip(axis,axis[1:]):
        for z in range(max(v,1446),min(w,1494)):
            mid=round(a+(c-a)*(z-v)/(w-v))
            for x in range(819,861):
                d=abs(x-mid)
                if d<2 or (d==2 and z%9 in (0,1,2)):
                    continue
                h=max(round(t-.76*sqrt((x-u)**2+.53*(z-s)**2)) for u,s,t in shoulders)
                h=min(h,flank(z)+d-1)
                if h<=0 or any(b.get(x,y,z) not in (None,'air','dirt','moss_block','grass_block')
                                for y in range(68,69+h)):
                    continue
                if b.get(x,68+h,z) not in (None,'air'):
                    continue
                b.fill(x,68,z,x,67+h,z,'dirt')
                rock=d<=4 and (z<1454 or z>1483) and (z+x)%5!=0
                b.set(x,68+h,z,('tuff' if x%3 else 'andesite') if rock else 'grass_block')
    # 样1203与故宫书00005462的向湾双凹。只收坡脚表层，稍向东回钩，尽端留脊。
    for x,z,grade in ((1018,1361,(0,0,0,1,2,3,4)),(1047,1356,(0,0,0,1,1,2,3))):
        for j,rise in enumerate(grade):
            width=(3,4,5,5,4,3,2)[j]
            for i in range(-width,width+1):
                u=x+i+int(j>=3)
                cap=68+rise+max(0,abs(i)-width+2)
                ceiling=(71,72,72,73,73,74,74)[j]
                if cap<ceiling:
                    b.fill(u,cap+1,z+j,u,ceiling,z+j,'air')


def _peach_run(x,z,line):
    """到折线的距离、所在段及段内位置。图示水路与步道各有一条控制线。"""
    best,where=1e6,0.
    for n,((a,c),(u,v)) in enumerate(zip(line,line[1:])):
        dx,dz=u-a,v-c
        t=min(1.,max(0.,((x-a)*dx+(z-c)*dz)/(dx*dx+dz*dz)))
        d=(x-a-t*dx)**2+(z-c-t*dz)**2
        if d<best:
            best,where=d,n+t
    return sqrt(best),where


def _peach_layers(b):
    """参照遗址照片（资料152第74页、570第51页）横叠错茬。仅收进已有岩面。"""
    rock={'stone','tuff','andesite','mossy_cobblestone','dirt'}
    bed=rock | {'grass_block','moss_block'}
    inward=((-1,0,'east'),(1,0,'west'),(0,-1,'south'),(0,1,'north'))
    cut=[]
    for x in range(866,934):
        for z in range(1394,1444):
            # 两侧分段倒换青石层的走向，约每三四格换一次出挑深浅。
            u=(x+z//4)//6
            v=(z-x//3)//5
            offset=(u+2*v)%5
            for y in range(69,86):
                if b.get(x,y,z) not in rock or b.get(x,y+1,z) not in bed:
                    continue
                soffit=b.get(x,y-1,z) in (None,'air')
                faces=[f for i,k,f in inward if b.get(x+i,y,z+k) in (None,'air')]
                if not faces and not soffit:
                    continue
                # 明暗随层走，不逐块撒点。壁面隔层凹进，洞顶从原有净空向上收。
                seam=(y+(x+2*z)//27+offset//3)%4
                join=((x+z+2*y)//3+(x-2*z)//13+y//2)%5
                tone=(u+v+y//2)%5
                if soffit and (seam in (0,1) or faces):
                    state=('andesite' if tone<3 else 'stone')+'_slab[type=top]'
                elif faces and seam in (0,2) and (join < (3 if seam==0 else 4)):
                    if y>69 and (offset+seam)%4==0:
                        state='andesite_slab[type=top]'
                    else:
                        f=faces[(offset+y)%len(faces)]
                        state=('stone' if tone==0 else 'andesite')+'_stairs[facing='+f+',half=top]'
                elif seam in (0,2) or (seam==1 and offset!=2):
                    state=('stone','tuff','andesite','andesite','stone')[tone]
                elif seam==3 and offset<4:
                    state=('smooth_basalt','tuff','tuff','stone','tuff')[tone]
                elif b.get(x,y,z)=='dirt':
                    state='tuff'
                else:
                    continue
                cut.append((x,y,z,state))
    for x,y,z,state in cut:
        b.set(x,y,z,state)


def _peach_pass(b):
    """样026-001、样1203。来水自东转北，轩亭在南。洞侧步径和开窗为游线推演。"""
    # 顺自然溪口对接两端。船沿此线末端入，先见山嘴，向右折过岩脚再出北口。
    line=((926,1382),(922,1390),(919,1395),(913,1402),(905,1408),
          (900,1414),(898,1419),(900,1424),(906,1428),(914,1430),
          (923,1430),(934,1429),(946,1426),(956,1422))
    trail=((877,1450),(878,1444),(882,1438),(886,1432),(886,1427),
           (883,1421),(882,1417),(878,1411),(880,1404),(882,1398))
    def belt(x,z):
        d,t=_peach_run(x,z,line)
        width=7.3+min(1.7,abs(t-6)*.27)
        return d,t,width
    # 洞底沿水线逐行留出天然河床，不写水源和空气。土山两侧收边。
    for z in range(1378,1443):
        banks=[x for x in range(886,959) if (f:=belt(x,z))[0]<=f[2]]
        if not banks:
            continue
        left=banks[0]
        for i,a in enumerate(banks):
            if i+1==len(banks) or banks[i+1]>a+1:
                b.water(left,z,a,z)
                if i+1<len(banks):
                    left=banks[i+1]
    # 内弯的山舌靠东岸。收于天然河槽中，只在折弯内侧做山脚。
    b.land(915,1404,927,1423)
    b.land(864,1397,888,1451)
    b.land(875,1439,941,1440)
    b.land(877,1452,908,1458)
    # 主脉错开，土岗外包不规则石层。拱底随着弯道迁移，两个入口斜切。
    peaks=((879,1415,19,17,14),(891,1427,16,15,13),
           (871,1433,10,16,12),(915,1415,18,16,12),(925,1412,9,14,13),
           (902,1423,14,14,10),(911,1433,8,14,8),(886,1402,9,12,12))
    stone=('tuff','stone','andesite','mossy_cobblestone','tuff','stone','andesite')
    for z in range(1390,1448):
        for x in range(855,941):
            d,t,width=belt(x,z)
            q,p=_peach_run(x,z,trail)
            dm=round((x*2+z)/7)
            curl=((dm*13+((z-x)//6)*9)%9-4)*.31
            h=max(r*(1-((x-a)/w)**2-((z-c)/v)**2) for a,c,r,w,v in peaks)
            top=68+round(h+curl)
            floor=68
            by_water=d<width+3
            open_water=d<=width
            foot=q<=2.15
            window=1426<=z<=1430 and 886<=x<=900
            if open_water:
                # 东侧和北侧均有斜顶探出。最窄的连续船路仍在曲线中部。
                rock_in=(x<=920+(z-1428)*.52+curl and x-z<=-491+curl)
                if not rock_in or t<2.8 or t>10.25:
                    continue
                floor=72+round(1.6*(1-(d/width)**2)+curl*.65-2.7*(d/width)**4)
                if t<3.8 or t>9:
                    floor+=1
                floor=max(70,floor)
                if window:
                    floor=max(floor,74-int(z in (1426,1430)))
                top=max(floor+2,top)
            elif foot:
                # 曲栈宽四至五格，入南口顺坡，近水处挑出一小段看水台。
                b.set(x,68,z,'spruce_planks' if 1405<=z<=1440 else 'andesite')
                if p<1.3 or p>8.15:
                    continue
                floor=73+int(q<1.45)+int((p+.3)%3<1.1)
                top=max(floor+2,top)
            elif window:
                b.fill(x,61,z,x,67,z,'tuff')
                b.set(x,68,z,'spruce_planks')
                if d<=width+1.5:
                    b.set(x,69,z,'dark_oak_fence')
                floor=74-int(z in (1426,1430))
                top=max(top,76)
            else:
                if top<69:
                    continue
                floor=61 if by_water or x>911 else 68
            if top<floor:
                continue
            # 沿外缘露岩，山背以土坡收住。岩面使用斜交纹理，避免直立竖条。
            for y in range(floor,top+1):
                facies=((x+z//2-y)//5+(z+x//4+y)//4+2*(y//3))%len(stone)
                state=stone[facies]
                if y==top and not (by_water and (x+3*z)%5==1):
                    state='moss_block' if (x-z//2)%7<4 or by_water else 'grass_block'
                elif y>=top-2 and not by_water and not foot and not window and (x//4-z//5)%3:
                    state='dirt'
                b.set(x,y,z,state)
    _peach_layers(b)
    # 既有地面由 Y68 支承步径。洞内仅在折角置灯，窗边留通景的木护栏。
    for x,z in ((881,1437),(884,1427),(879,1410)):
        b.set(x,69,z,'tuff')
        b.set(x,70,z,'lantern')
    for x,z in ((891,1426),(889,1430)):
        if b.get(x,69,z)=='dark_oak_fence':
            b.set(x,69,z,'stripped_dark_oak_log')
    # 东来船先见左侧的临溪坡脚，再见洞梁。河上不添牌、桩或浮灯。
    for x,z,limbs,flower in (
        (887,1434,[[(0,3,0),(-3,7,1),(-5,8,3),(3,2,3)],[(0,3,0),(1,9,-1),(3,2,3)]],True),
        (917,1418,[[(1,4,0),(5,7,1),(8,8,1),(4,2,3)],[(1,4,0),(-2,11,-2),(4,2,4)],
                   [(1,4,0),(0,14,-1),(4,2,3)]],False),
        (910,1436,[[(0,2,0),(3,4,0),(5,5,-1),(3,1,3)],[(0,2,0),(-2,7,0),(3,2,3)]],True),
        (893,1404,[[(0,3,0),(2,7,-3),(4,8,-5),(3,2,3)],[(0,3,0),(-3,9,-1),(4,2,3)]],True),
        (925,1419,[[(0,4,0),(3,7,2),(5,8,3),(3,2,3)],[(0,4,0),(-3,10,1),(3,2,2)]],True)):
        y=max(i for i in range(68,95) if b.get(x,i,z) not in (None,'air'))
        _bank_tree(b,x,y,z,limbs,flower=flower,pine=not flower)

    # 水院北侧沿岸窄径，绕到东侧洞口。北出口西岸分级向下近水。
    # 泥岸分段露石，贴坡低收。外侧的基脚落到河床，内侧给行船留足余地。
    for x0,x1,z0,z1 in ((916,949,1432,1439),(890,906,1401,1416)):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                d,_,w=belt(x,z)
                slope=((x//3-z//4)%4-2)*.32
                if d<w-1+slope or d>w+1.3 or d<6.6 or b.get(x,68,z) is not None:
                    continue
                top=min(68,66+round((d-w+.7)*1.5+slope))
                for y in range(61,top):
                    b.set(x,y,z,stone[((x+z)//3+y//2)%len(stone)])
                b.set(x,top,z,'moss_block' if (x+z//2)%5<2 else 'andesite')
    b.fill(918,68,1439,941,68,1440,'andesite')
    b.fill(934,68,1439,938,68,1440,'smooth_stone')
    # 南门外原路南折，从山脚绕至洞前，另一支沿桃林折向临池轩。
    # 北口向北稍迂，绕过次峰后到溪边石阶。
    for path in (
        ((836,1426),(842,1431),(850,1436),(860,1446),(869,1449),(877,1450)),
        ((877,1450),(884,1456),(898,1456),(908,1461)),
        ((882,1398),(882,1393),(891,1389),(901,1393),(905,1397))):
        xs,zs=zip(*path)
        for z in range(min(zs)-2,max(zs)+3):
            for x in range(min(xs)-2,max(xs)+3):
                d,_=_peach_run(x,z,path)
                if d>1.9 or x>905 and z<1400:
                    continue
                b.set(x,68,z,'andesite' if d<1.35 else 'stone_bricks')
                b.fill(x,69,z,x,73,z,'air')
    for x,z,dirn in ((862,1451,1),(889,1460,-1),(904,1451,-1)):
        b.land(x-1,z-1,x+1,z+1)
        b.set(x,68,z,'grass_block')
        _bank_tree(b,x,68,z,[
            [(0,3,0),(3*dirn,6,0),(5*dirn,7,-2),(3,2,3)],
            [(0,3,0),(-1*dirn,10,1),(3,2,2)]],flower=True)
    # 水岸留弧形岸石，北岸西侧直达近水一级，不截断来水。
    b.water(906,1394,911,1400)
    for x,h in ((906,68),(907,67),(908,66)):
        b.fill(x,61,1395,x,h-1,1399,'stone_bricks')
        b.fill(x,h,1395,x,h,1399,'stone_brick_stairs[facing=west]')
    for x,z,h in ((906,1394,68),(907,1394,67),(906,1400,68),(907,1400,67)):
        b.fill(x,61,z,x,h,z,stone[(x+z)%4])


def _peach_throat(b):
    """资料152第72页的洞尺度，试落在东段，不定清代水位与曲洞全长。"""
    # 只整东口上缘的六格喉口。以水皮 Y66 为零，过梁下缘 Y73。两腋叠石收头，低处仍容回舟。
    for x in range(905,921):
        mid=1428 if x<=907 else 1429 if x<=912 else 1430
        for z in range(mid-4,mid+4):
            seam=(x-905)//4
            if z in (mid-4,mid+3):
                # 错开两侧压缝，用原有的洞檐落脚，不遮南岸望进来的低视线。
                b.set(x,73,z,'tuff')
                b.set(x,72,z,'andesite' if (z<mid)==(seam%2==0) else 'stone')
                if z<mid and b.get(x,71,z) in (None,'air'):
                    b.set(x,71,z,'andesite_slab[type=top]' if x%4 else 'stone')
            else:
                b.set(x,72,z,'air')
                b.set(x,73,z,('andesite','stone','andesite','tuff')[seam])
    # 旁行暗径为游览推拟。只锁定原有木板上的步行净空，不侵入水柱或削平坡脚。
    for z in range(1402,1440):
        for x in range(876,890):
            if (b.get(x,68,z) or '').startswith(('spruce_planks','stripped_spruce_log')):
                for y in (69,70,71):
                    if b.get(x,y,z) in (None,'air'):
                        b.set(x,y,z,'cave_air')


def _peach_lintels(b):
    """桃花洞。仅参遗址横向叠石的做法，除东口按近人记述参校外，不定洞高和各层挑出量。"""
    # 由已有石壳底面往下叠，入口两腋先收、中央留亮，进洞后放开。
    # 东口沿水道的斜唇，北口绕原弯心。Y66–69 全让出，不落桩。
    def ledge(x, z, back, side, north=False):
        if not 0 <= back <= 7 or b.get(x,69,z) not in (None, 'air'):
            return
        old = next((y for y in range(70,77) if b.get(x,y,z) not in (None,'air')), None)
        if old is None:
            return
        reach = 2 if side > 5 else 1 if side > 2 else 0
        # 东口的南帮从船道中心向岸伸出，保持朝西北的视线。
        if not north and z>=1430:
            if z>1436 or x>922:
                return
            reach = min(reach, max(0,z-1434))
        sill = max(70,72 - reach + (1 if back >= 5 else 0))
        if old < sill:
            return
        seam = (2 * x + z) // 7 if north else (z - x // 3) // 5
        joint = (seam + int(back / 3)) % 4
        if joint == 1 and back < 4 and reach and (north or z<1430):
            sill = max(70,sill - 1)
        b.fill(x,sill,z,x,old,z,'tuff')
        b.set(x,old,z,'stone' if joint < 2 else 'andesite')
        # 下面的横石压在暗缝之前，接头错开。避免把两洞口做成齐平拱券。
        if joint in (0,2) or back < 1:
            b.set(x,sill,z,'andesite_slab[type=top]' if joint else 'stone_slab[type=top]')
        elif back < 3:
            b.set(x,sill,z,'andesite')
        if old-sill>1 and back<3:
            face='south' if north else 'west'
            b.set(x,sill+1,z,'andesite_stairs[half=top,facing='+face+']')
    for z in range(1422,1439):
        face = 920 + (z - 1428) * .52
        for x in range(908,927):
            ledge(x,z,face-x,abs(z-1429))
    for x in range(896,917):
        for z in range(1400,1415):
            ledge(x,z,z-x-491,abs(x+z-2315)*.61,True)

    # 洞面外露的青石几层长、几层短。肩部从已有岸坡向回叠，与河床无接触。
    for x0,x1,z,y in ((914,918,1422,71),(917,922,1422,73),
                       (919,925,1422,74),(916,921,1423,75),
                       (918,923,1438,71),(916,921,1437,73)):
        for x in range(x0,x1+1):
            if b.get(x,y,z) in ('air',None) and b.get(x,y,z-1) in ('air',None):
                continue
            b.set(x,y,z,'andesite' if y%2 else 'stone')
            if x in (x0,x1):
                b.set(x,y,z,'stone_slab[type=top]')
    # 水口大石横压，石边用半格出挑。南颊的薄岩退至实岸坡脚，避免垂成一堵整墙。
    for y,x0,z0,length in ((74,919,1425,6),(75,921,1428,5),(74,921,1431,5),
                            (73,922,1434,3),(71,924,1436,3)):
        for j in range(length):
            x=x0+int(j>=3 and y in (74,75))
            z=z0+j
            if b.get(x-1,y,z) not in (None,'air') and b.get(x,y,z) in (None,'air'):
                b.set(x,y,z,'andesite_slab[type=top]' if j%4 else 'stone')
    # 补东口与岸路之间的石趾，石背贴已落地的低岸，避开踏面。
    for x in range(913,918):
        top = (73,72,74,72,71)[x-913]
        b.fill(x,69,1439,x,top,1439,'tuff')
        b.set(x,70,1439,'andesite')
        b.set(x,top,1439,'andesite_slab')
    for x in (916,917):
        b.fill(x,69,1438,x,71,1438,'stone')
    # 北口出水处偏西的层石。临阶的小山嘴与下船踏步保持间隙。
    for x,z,n in ((901,1402,3),(902,1401,3),(903,1400,2),(904,1399,2)):
        for j in range(n):
            b.fill(x-j,71+j,z,x+1,71+j,z,'andesite' if j%2==0 else 'stone')
        b.set(x+1,70,z,'andesite_slab[type=top]')


def _peach_return_walk(b):
    """南北两口旁行是游览推拟。水路和出洞转北有样026-001，不将此径当作旧地道。"""
    # 南口东颊原悬成薄片，向坡下收石。上层挑进两格，南向回望仍见桃林。
    for z,x0,x1,high in ((1438,885,888,74),(1439,884,888,73),(1440,884,887,72),
                         (1441,884,886,71),(1442,885,887,70),(1443,886,887,69)):
        for x in range(x0,x1+1):
            h=high-int(x==x1)
            b.fill(x,68,z,x,h,z,'tuff')
            if h>=70:
                b.set(x,70,z,'stone')
            b.set(x,h,z,'andesite' if z%3 else 'moss_block')
            if x==x0:
                b.set(x-1,h,z,'andesite_slab[type=top]')
    # 并列长横石不取砖券。护住石口两侧的明暗差，沿栈中至少留三格净高。
    for z,l,r,y in ((1440,877,885,73),(1439,877,885,72),(1438,879,886,73),
                    (1403,877,884,73),(1402,879,884,72),(1401,879,883,73)):
        for x in range(l,r+1):
            if y==72 and l+1<x<r-1:
                b.set(x,y,z,'andesite_slab[type=top]')
            else:
                b.set(x,y,z,'stone' if x<l+4 else 'andesite')
            if y==72:
                b.set(x,y+1,z,'tuff')
    for z,x0,x1 in ((1402,877,878),(1401,877,878),(1400,877,878),
                     (1399,877,877),(1403,883,884),(1402,883,884),(1401,884,885)):
        for x in range(x0,x1+1):
            b.fill(x,69,z,x,72,z,'tuff')
            b.set(x,70,z,'andesite')
            b.set(x,72,z,'stone')
    # 护石近地略凸，石缝只沿外脸处理。
    for x,z,h,f in ((883,1439,71,'east'),(883,1440,71,'east'),
                    (878,1440,70,'west'),(878,1441,70,'west'),
                    (878,1402,71,'west'),(878,1401,71,'west'),
                    (883,1402,70,'east'),(883,1403,70,'east')):
        b.set(x,h,z,'andesite_stairs[facing='+f+',half=top]')
    # 北口偏东留齿，局部山皮内收、石版错出，与上方的低枝前后分层。
    for x,z,y in ((880,1401,73),(881,1401,73),(882,1401,73),
                  (883,1400,72),(884,1400,72),(879,1399,71),(879,1398,71)):
        b.set(x,y,z,'andesite_stairs[half=top,facing=south]')
    b.fill(884,69,1396,884,70,1396,'andesite')
    b.set(884,71,1396,'stone_slab')
    for x in range(880,885):
        b.set(x,74,1402,'stone' if x<883 else 'tuff')
    # 曲栈门槛不抬高。灯退进西壁石龛，避免占木栈的折点。
    for x,z in ((881,1437),(879,1410)):
        b.fill(x,69,z,x,70,z,'air')
        b.set(x,68,z,'spruce_planks')
    for x,z in ((880,1436),(876,1410)):
        b.set(x,69,z,'stone')
        b.set(x,70,z,'lantern')
        b.set(x,71,z,'andesite_slab[type=top]')
    for z,l,r in ((1439,879,883),(1430,884,887),(1426,884,887),
                  (1415,879,883),(1405,877,881)):
        for x in range(l,r+1):
            if b.get(x,68,z)=='spruce_planks':
                b.set(x,68,z,'stripped_spruce_log[axis=x]')
    # 北口看水后绕小山嘴，路止于全璧堂原南门外，不穿东院墙。
    bends=((882,1393),(878,1393),(875,1396),(867,1398),(859,1397),
           (853,1398),(846,1400),(840,1399),(836,1399))
    for z in range(1392,1402):
        for x in range(838,883):
            d,_=_peach_run(x,z,bends)
            if d>1.4 or b.get(x,69,z) not in (None,'air'):
                continue
            if b.get(x,68,z) in (None,'air'):
                b.set(x,68,z,'andesite' if d<1.05 else ('tuff' if x%5<2 else 'stone'))
                b.set(x,69,z,'air')
    # 近北岸的平台与溪石齐根，仅补原干岸。南北两口各留一两枝越石临风。
    for x,z in ((902,1396),(903,1397),(904,1398)):
        if b.get(x,68,z) in ('andesite','stone_bricks'):
            b.set(x,67,z,'tuff')
    for x,z,limbs in (
        (886,1444,[[(0,2,-1),(-3,4,-1),(-5,5,0),(3,1,2)],
                   [(0,2,-1),(1,6,-2),(3,2,2)],[(0,2,-1),(3,3,1),(2,1,2)]]),
        (897,1396,[[(-1,2,0),(2,4,1),(5,5,1),(3,1,2)],
                   [(-1,2,0),(-3,7,1),(3,2,2)]]),
        (873,1395,[[(0,3,0),(4,5,1),(7,5,1),(3,1,2)],
                   [(0,3,0),(2,7,-2),(3,2,2)]])):
        _bank_tree(b,x,68,z,limbs,flower=True)
    # 石隙一枝探到洞东口上，树根只落在步道以西的实岸。
    _bank_tree(b,915,74,1439,[
        [(1,2,0),(4,4,-1),(7,4,-2),(3,1,2)],
        [(1,2,0),(3,6,0),(3,2,2)],
        [(1,2,0),(-2,4,1),(2,1,2)]],flower=True)


def _peach_xuan(b):
    """洞南池北轩。据样026-001作三间带前廊，绢本参校山墙、额枋及池边矮栏。"""
    hall(b,925,72,1451,17,9,bays=3,roof='juan',style='study',base=1,h=7,
         overhang=2,interior=False)
    # 明间前后通行，次间隔扇退两格。沿池保留一槽贯通的檐廊。
    for x in (917,922,928,933):
        b.set(x,73,1453,'smooth_stone')
        b.fill(x,74,1453,x,76,1453,'stripped_warped_stem')
    for a in (918,929):
        b.fill(a,73,1455,a+3,76,1455,'air')
        b.fill(a,73,1455,a+3,73,1455,'dark_oak_stairs[facing=south]')
        b.fill(a,73,1453,a+3,73,1453,'spruce_planks')
        b.fill(a,74,1453,a+3,75,1453,'white_stained_glass_pane')
        b.fill(a,76,1453,a+3,76,1453,'dark_oak_fence')
        for x in (a,a+3):
            b.fill(x,74,1453,x,75,1453,'spruce_trapdoor[facing=south,open=true]')
            b.set(x,76,1455,'dark_prismarine_stairs[facing='+
                  ('west' if x==a else 'east')+',half=top]')
        # 室内窗前的木榻及矮几仅为陈设推演。几沿不遮向南视线。
        b.fill(a,73,1452,a+3,73,1452,'spruce_slab')
        b.set(a+1,73,1452,'dark_oak_slab[type=top]')
    for z in (1447,1455):
        b.fill(924,77,z,926,77,z,'dark_prismarine')
    b.fill(917,77,1453,933,77,1453,'dark_oak_log[axis=x]')
    for x in (917,933):
        b.fill(x,74,1448,x,77,1452,'white_terracotta')
        b.set(x,73,1454,'dark_oak_stairs[facing='+('west' if x==917 else 'east')+']')
        b.fill(x,74,1454,x,76,1454,'air')
        b.set(x,77,1454,'dark_prismarine')
        # 卷棚山面补到瓦底，免得顶半砖在两肩及脊下留透缝。
        b.fill(x,79,1448,x,79,1454,'white_terracotta')
        b.fill(x,80,1450,x,80,1452,'white_terracotta')
        # 墀头和顺坡的浅色瓦边，端垄高出屋面半格，两端微挑。
        for z in range(1446,1457):
            edge=x+(-1 if x==917 else 1)
            r=abs(z-1451)
            y=81-max(0,(r-1)//2)
            b.set(edge,y,z,'polished_andesite')
            if r in (0,1,3,5):
                b.set(edge,y+1,z,'polished_andesite_slab')
    # 檐下露枋，窗间留出内观池岸的开间。不按早期复原图加建北抱厦。
    for x in (922,928):
        b.fill(x,77,1448,x,77,1454,'dark_prismarine')
        b.set(x,76,1451,'lantern[hanging=true]')
    for x in (918,932):
        b.set(x,73,1449,'dark_oak_stairs[facing=north,half=top]')
        b.set(x,73,1450,'dark_oak_slab[type=top]')
        b.set(x,73,1451,'dark_oak_stairs[facing=south,half=top]')
        b.set(x,74,1450,'flower_pot')


def _peach_terrace(b):
    """东亭临山，西阶接实，东侧随坡跌落。亭座以下石脚为推定。"""
    # 样026-001在东侧画山脚转折。只补亭下挡土石，不向北推岸。
    for x in range(943,954):
        for z in range(1457,1468):
            for y in range(75,69,-1):
                if b.get(x,y,z) not in (None,'air','grass_block'):
                    break
                outer=x in (943,953) or z in (1457,1467)
                if y==75:
                    stone='stone_bricks'
                elif outer:
                    stone=('tuff','stone','andesite','tuff')[(z//3+x//2+y)%4]
                else:
                    stone='stone'
                b.set(x,y,z,stone)
    # 叠石的横缝分段进退。松根留在东南角，西边仍接原转折石阶。
    for x,z,h in ((950,1456,1),(951,1456,2),(952,1456,2),(953,1456,1),
                  (954,1457,2),(954,1458,3),(954,1459,2),(954,1460,1),
                  (954,1463,1),(954,1464,2),(954,1465,2),(954,1466,1)):
        y=74 if x==950 else 73 if x<=952 else 72
        b.fill(x,y,z,x,y+h-1,z,'tuff' if z%3 else 'andesite')
        b.set(x,y+h,z,'andesite_slab' if (x+z)%3 else 'moss_block')


def _peach_side(b):
    """洞南池西。样026-001西侧矩形中分，保留两间，池侧一敞一窗，不定名。"""
    # 北阶避开洞口原径，东阶转往池北轩。贴坡一侧不外扩台基。
    b.fill(901,68,1463,906,69,1471,'stone')
    b.fill(901,70,1463,906,70,1471,'spruce_planks')
    b.fill(902,68,1461,903,68,1462,'tuff')
    b.fill(902,69,1461,903,69,1461,'andesite_stairs[facing=south]')
    b.fill(902,69,1462,903,69,1462,'andesite')
    b.fill(902,70,1462,903,70,1462,'andesite_stairs[facing=south]')
    b.fill(907,68,1464,908,69,1466,'andesite')
    b.fill(907,70,1464,907,70,1466,'andesite_stairs[facing=west]')
    b.set(908,68,1463,'tuff')
    b.set(908,69,1463,'andesite_stairs[facing=south]')
    # 绢本池西小屋东面有红竖材和深色横档。南山被坡遮住，沿用实墙推拟。
    # 台明外缘束灰边，阶上两处木门槛不改。
    b.fill(901,70,1463,901,70,1471,'andesite')
    b.fill(902,70,1471,906,70,1471,'andesite')
    b.fill(906,70,1467,906,70,1470,'andesite')
    b.set(906,70,1463,'andesite')
    # 北口和东阶按旧路留出，门位未详。
    b.fill(901,71,1463,901,74,1471,'white_terracotta')
    b.fill(901,71,1471,906,74,1471,'white_terracotta')
    b.fill(901,71,1463,901,71,1471,'stone_bricks')
    b.fill(901,71,1471,906,71,1471,'stone_bricks')
    for x in (901,906):
        b.fill(x,74,1463,x,74,1471,'dark_prismarine')
        for z in (1463,1467,1471):
            b.set(x,71,z,'smooth_stone')
            b.fill(x,72,z,x,73,z,'stripped_mangrove_log' if x==906 else 'stripped_dark_oak_log')
    for z in (1463,1467,1471):
        b.fill(901,74,z,906,74,z,'spruce_log[axis=x]')
    b.fill(906,71,1468,906,71,1470,'mangrove_planks')
    b.fill(906,72,1468,906,72,1470,'warped_fence')
    b.fill(906,73,1468,906,73,1470,'white_stained_glass_pane')
    b.fill(902,71,1468,902,71,1470,'spruce_slab')
    b.set(903,73,1467,'lantern[hanging=true]')
    # 绢本十四景：池西小屋顶面浅灰、有白边，没有池北轩和西北亭的两坡山尖。
    # 仅表现低顶轮廓，不能由此确定排水坡度、上人或围栏。实际檐高为推拟。
    b.fill(900,75,1462,907,75,1472,'smooth_quartz')
    b.fill(901,75,1463,906,75,1471,'smooth_stone_slab')
    for z in (1463,1467,1471):
        for x in (900,907):
            b.set(x,74,z,'spruce_slab[type=top]')
    for x in (901,906):
        for z in (1462,1472):
            b.set(x,74,z,'smooth_quartz_slab[type=top]')
    # 向池三柱之间留东阶一间，另一间槛窗，细木分缝和上下透格为意拟。
    for z in (1468,1470):
        b.set(906,73,z,'mangrove_fence')
    for z in (1464,1466,1468,1470):
        b.set(907,74,z,'smooth_quartz_slab[type=top]')


def _peach_pool_foot(b):
    """池西屋贴西南山脚。只收屋后局部余隙，东口沿原坡分两次登岸。"""
    # 样026-001西旁和南侧山石折转。石脚厚度、苔面和错落高度为推拟。
    for x,z,h in ((899,1466,69),(899,1467,70),(900,1467,69),
                  (899,1468,70),(900,1468,70),(899,1469,71),(900,1469,71),
                  (899,1470,70),(900,1470,72),(899,1471,70),(900,1471,71),
                  (899,1472,69),(900,1472,70),(901,1472,70),(902,1472,69),
                  (901,1473,69)):
        b.set(x,68,z,'stone')
        b.fill(x,69,z,x,h,z,'tuff' if (x+z)%3 else 'andesite')
        if (x+z)%4==0:
            b.set(x,h,z,'moss_block')
    # 东阶下原有两处整级，借原草坡半阶相接，中留实踏，北侧仍能绕树。
    for x,y,z in ((910,70,1464),(912,71,1465)):
        b.fill(x,y-1,z,x,y-1,z+1,'tuff')
        b.fill(x,y,z,x,y,z+1,'andesite_stairs[facing=east]')
        b.fill(x+1,y,z,x+1,y,z+1,'andesite')
    b.set(909,69,1465,'tuff')


def _peach_southeast155(b):
    """全璧堂东南山口。样026-001小方框在池西两间屋的西北，另见样1704。"""
    # 绢本前岭间露出双坡小顶。取南北脊，北口让出游览栈道；不据方位挂额。
    # 原路与亭坪等高，东折入石罅。两侧短凳、枋色与屋内通行推拟。
    for x in range(871, 880):
        for z in range(1446, 1455):
            if b.get(x, 68, z) in (None, 'air', 'grass_block'):
                lip = x in (871, 879) or z in (1446, 1454)
                b.set(x, 68, z, 'smooth_stone' if lip else 'stone_bricks')
    b.set(874, 69, 1454, 'air')
    for x in (872, 878):
        for z in (1447, 1453):
            b.set(x, 69, z, 'smooth_stone')
            b.fill(x, 70, z, x, 72, z, 'stripped_dark_oak_log')
            b.set(x, 73, z, 'dark_prismarine')
            b.set(x + (-1 if x == 872 else 1), 73, z, 'spruce_slab[type=top]')
        b.fill(x, 74, 1446, x, 74, 1454, 'spruce_log[axis=z]')
        for z, face in ((1448, 'north'), (1452, 'south')):
            b.set(x, 73, z, 'dark_oak_stairs[half=top,facing='+face+']')
    for z in (1447, 1453):
        b.fill(872, 73, z, 878, 73, z, 'dark_oak_planks')
        b.fill(873, 74, z, 877, 74, z, 'stripped_spruce_log[axis=x]')
        b.fill(873, 75, z, 877, 75, z, 'white_terracotta')
        b.fill(874, 76, z, 876, 76, z, 'white_terracotta')
        b.fill(873, 69, z, 874, 69, z, 'spruce_slab')
    b.fill(872, 74, 1450, 878, 74, 1450, 'dark_oak_log[axis=x]')
    b.set(875, 73, 1450, 'lantern[hanging=true]')
    for z in range(1446, 1455):
        end = z in (1446, 1454)
        for side, face in ((-1, 'east'), (1, 'west')):
            for i, y in enumerate((77, 77, 76, 75, 75, 74)):
                if not i and side == 1:
                    continue
                x = 875 + side*i
                # 阶上山口亭。两坡最外层滴水须咬住里侧檐板，西侧无山石可借。
                if i in (1, 2, 3, 4):
                    b.set(x, y-1, z, 'polished_andesite' if end else 'spruce_planks')
                if i == 5:
                    tile = 'polished_andesite_slab[type=top]' if end else 'deepslate_tile_slab[type=top]'
                elif i in (1, 2, 3):
                    tile = ('polished_andesite' if end else 'deepslate_tile')+'_stairs[facing='+face+']'
                else:
                    tile = 'polished_andesite' if end else 'deepslate_tiles'
                b.set(x, y, z, tile)
        b.set(875, 78, z, 'stone_brick_slab' if not end else 'stone_bricks')
    b.fill(875, 76, 1446, 875, 76, 1454, 'spruce_log[axis=z]')

    # 图132亭东两带石笔斜向东北，池西屋西缘再转南。石脚不挤占旧路和洞栈。
    def shoulder(x0, z0, rows):
        for j, row in enumerate(rows):
            for i, n in enumerate(row):
                if n == '.':
                    continue
                x, z = x0+i, z0+j
                # 山石以片层出露，下部不切开既有丘脚。
                high = 68+int(n)
                for y in range(69, high+1):
                    if b.get(x, y, z) not in (None, 'air', 'grass_block', 'dirt'):
                        continue
                    seam = ((x-z)//4 + y) % 3
                    b.set(x, y, z, ('stone', 'tuff', 'andesite')[seam])
                if b.get(x, high, z) in ('stone', 'andesite', 'tuff') and (x-z)%3:
                    b.set(x, high, z, 'moss_block' if (x+z)%4==0 else 'andesite_slab')
    shoulder(884, 1443, ('...........12', '........23431', '......1345421',
                          '...1234453...', '..234431.....', '12332........', '11...........'))
    shoulder(886, 1451, ('......123441.', '....123454321', '..13445321...', '12332........'))
    shoulder(894, 1459, ('...11.', '..1341', '..3542', '...431', '12453.', '.3432.', '...31.', '...12.'))
    shoulder(902, 1472, ('...12321.', '.12344321', '123321.12', '..1......'))


def _peach_bays168(b):
    """武陵春色。西北山口小亭、池西两间与池东亭南厦分读，不移额。"""
    # 绢本左侧双坡小构的面院一边有木格。边柱内收窄叶，西向仍留中口。
    for z in (1448,1452):
        b.set(872,69,z,'dark_oak_planks')
        b.set(872,70,z,'spruce_fence')
        b.set(872,71,z,'white_stained_glass_pane')
        b.set(872,72,z,'spruce_fence')

    # 西屋与石壁之间的纸面见底，不作接屋长墙。只在西北肩、南转脚补散石。
    for x,z,h in ((899,1463,2),(899,1464,3),(900,1464,1),(900,1465,2),
                  (900,1466,2),(902,1473,2),(903,1472,2),(904,1472,1),
                  (908,1471,1),(909,1471,2),(910,1472,2),(911,1473,2)):
        for y in range(69,69+h):
            if b.get(x,y,z) in (None,'air'):
                b.set(x,y,z,'andesite_slab' if y==68+h and (x+z)%2 else 'tuff')

    # 两处既有踏道接坡。屋东南列缺半踏，亭西下缘两格与坡脚相差一整级。
    b.set(910,69,1466,'tuff')
    b.set(910,70,1466,'andesite_stairs[facing=east]')
    b.fill(942,75,1462,942,75,1463,'stone_brick_stairs[facing=east]')

    # 《圆明园景物记略》东亭南厦。样026-001下方有偏西小框，绢本短檐向西折。
    # 保留原亭与三宽旧阶，补阶腹，在原坡落一段短厦。不开跨山口，不接到西屋。
    for x in range(941,951):
        for z in range(1469,1474):
            bottom=73 if z<=1470 else 72 if z<=1472 else 71
            b.fill(x,bottom,z,x,73,z,'stone_bricks' if x in (941,950) or z==1473 else 'stone')
            b.set(x,74,z,'smooth_stone' if x in (941,950) or z in (1469,1473) else 'spruce_planks')
    for x in range(946,951):
        b.fill(x,74,1468,x,75,1468,'stone_bricks')
        if 947<=x<=949:
            b.set(x,75,1469,'stone_brick_stairs[facing=north]')
        else:
            b.set(x,76,1468,'smooth_stone')
            b.fill(x,77,1468,x,79,1468,'stripped_mangrove_log')
    for x in (941,946,950):
        for z in (1469,1473):
            b.set(x,75,z,'smooth_stone')
            b.fill(x,76,z,x,77,z,'stripped_mangrove_log')
    # 东背墙顺折，仿水粉本一处透窗。南背短墙，北面开向池与亭，檐角避松枝。
    b.fill(950,75,1470,950,77,1472,'white_terracotta')
    b.set(950,76,1471,'warped_fence')
    b.fill(942,75,1473,949,77,1473,'white_terracotta')
    b.fill(942,75,1473,949,75,1473,'stone_bricks')
    b.fill(946,75,1473,946,77,1473,'stripped_mangrove_log')
    b.fill(942,75,1469,945,75,1469,'dark_oak_fence')
    b.fill(941,75,1470,941,75,1472,'spruce_slab')
    b.fill(942,75,1472,945,75,1472,'spruce_slab')
    for x in (941,946,950):
        b.fill(x,78,1469,x,78,1473,'spruce_log[axis=z]')
    b.fill(941,78,1469,946,78,1469,'dark_oak_log[axis=x]')
    b.fill(941,78,1473,950,78,1473,'dark_oak_log[axis=x]')
    # 廊脊由亭檐下起步，折西一段后短收。屋面最高在旧亭檐下。
    for x in range(940,951):
        b.set(x,78,1474,'deepslate_tile_slab[type=top]')
        if x<946:
            b.set(x,78,1468,'deepslate_tile_slab[type=top]')
        for z in range(1469,1474):
            if 946<x<950 and z==1469:
                continue
            tile='polished_andesite' if x==940 else 'deepslate_tile'
            if z in (1469,1473):
                b.set(x,79,z,tile+'_stairs[facing='+('south' if z==1469 else 'north')+']')
            else:
                b.set(x,79,z,'polished_andesite' if x==940 else 'deepslate_tiles')
            if z==1471 and x<950:
                b.set(x,80,z,'stone_brick_slab')
    for z in range(1467,1471):
        for x in range(946,951):
            if x in (946,950):
                b.set(x,80,z,'deepslate_tile_stairs[facing='+('east' if x==946 else 'west')+']')
            else:
                b.set(x,80,z,'deepslate_tiles')
                if x==948 and z<1470:
                    b.set(x,81,z,'stone_brick_slab')
    b.fill(947,79,1469,949,79,1469,'spruce_slab[type=top]')
    b.set(944,78,1471,'lantern[hanging=true]')


def _peach_pool_edges183(b):
    """武陵洞南小池。绢本十四景的西屋直檐、北轩朱栏与台脚分做。"""
    # 池西小屋东檐的浅边连续，灰心较低。只收檐口，不加脊或山廊。
    b.fill(907,74,1463,907,74,1471,'birch_slab[type=top]')
    for z in (1464,1468):
        b.fill(906,74,z,906,74,z+2,'stripped_dark_oak_log[axis=z]')
    # 红竖材间的暗横档。东阶仍可进，背后北口两格对原北阶。
    # 另两格原直坠两级，依柱脚内侧作低护扇，具体位置和色料推拟。
    b.fill(904,71,1463,905,71,1463,'mangrove_fence')
    for z in (1463,1467,1471):
        b.set(906,69,z,'stone_bricks')
        b.set(906,70,z,'polished_andesite')
    b.set(906,71,1464,'mangrove_planks')
    b.set(906,72,1464,'warped_fence')
    b.set(906,73,1464,'mangrove_fence')
    # 北轩明、次三间均见朱栏。原台外沿仍通，两端柱间不置凳，可绕入前廊。
    for lo,hi in ((918,921),(923,927),(929,932)):
        b.fill(lo,73,1455,hi,73,1455,'mangrove_fence')
    for x in (917,933):
        b.set(x,73,1454,'air')
    # 台边浅带下见两根窄脚，对内两檐柱。不外推水池，不把它们当水桩。
    for x in (922,928):
        b.fill(x,70,1455,x,71,1456,'stone_bricks')
        b.set(x,72,1455,'polished_andesite')
        b.set(x,72,1456,'polished_diorite')
    for x in range(917,934):
        if 918<=x<=921 or 929<=x<=932:
            b.set(x,71,1456,'stone_bricks')
            b.set(x,72,1456,'polished_diorite_stairs[facing=north,half=top]')
    # 檐下青蓝横带，卷棚及两端白边沿用。纹样不摹作题额。
    for x in range(918,933):
        if x not in (922,928):
            b.set(x,77,1456,'warped_slab[type=top]')


def peach_hill191(A, low, ox=0, oz=0, book=None):
    """样026-001。小屋背后山石向南折，不延长池岸。仅在地势已定后落格。"""
    from blockstates import sid, string
    edits = {}

    def put(x, y, z, before, new):
        p = x, y, z
        old = int(A[z-oz, y-low, x-ox])
        if old == sid(new):
            return
        if old != sid(before) or p in edits:
            raise ValueError(('洞南池西小屋原格已变', p, string(old)))
        edits[p] = old, int(sid(new))

    # 两坡各有四级整块崖边，仅给露岩加半片。没有史料能逐个定位踏面。
    for x, y, z, material in (
        (893, 69, 1466, 'andesite'), (891, 70, 1467, 'mossy_cobblestone'),
        (889, 71, 1470, 'stone'), (888, 72, 1472, 'andesite'),
        (889, 72, 1473, 'stone'), (892, 71, 1474, 'cobblestone'),
        (894, 70, 1473, 'andesite'), (896, 69, 1472, 'stone')
    ):
        put(x, y, z, 'air', material + '_slab')

    # 西墙外已有两列石，与南山交界处向西南岔出低脚。保留低处透空。
    for x, z, blocks in (
        (898, 1468, ('andesite_slab',)),
        (898, 1469, ('tuff', 'mossy_cobblestone_slab')),
        (898, 1470, ('andesite',)),
        (898, 1471, ('stone_slab',)),
        (899, 1473, ('mossy_cobblestone_slab',)),
        (900, 1473, ('tuff',)),
        (901, 1474, ('andesite_slab',))
    ):
        put(x, 68, z, 'grass_block[snowy=false]', 'tuff' if z % 2 else 'stone')
        for y, block in enumerate(blocks, 69):
            put(x, y, z, 'air', block)
    put(899, 71, 1470, 'air', 'stone_slab')
    put(900, 72, 1471, 'air', 'andesite_slab')
    put(901, 71, 1472, 'air', 'mossy_cobblestone_slab')
    put(902, 70, 1472, 'air', 'stone_slab')

    # 绢本东面红材以北露浅边。压在原北口护扇东端，不越檐落在斜路。
    # 浅色收边与两间交界处的木托均为工艺推拟，不据中分线隔成两室。
    put(905, 71, 1463, 'mangrove_fence[east=true,west=true]', 'birch_planks')
    for y in (72, 73):
        put(905, y, 1463, 'air', 'stripped_birch_log')
    for x in (902, 905):
        put(x, 73, 1467, 'air', 'dark_oak_slab[type=top]')
    # 南转角薄檐。只补原白边之下，不加脊或台上栏。
    for x in range(902, 906):
        put(x, 74, 1472, 'air', 'birch_slab[type=top]')
    for z in (1464, 1465, 1466, 1468, 1469, 1470):
        put(900, 74, z, 'air', 'birch_slab[type=top]')

    for (x, y, z), (old, new) in edits.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(edits)


def _peach_approach(b):
    """桃花洞外东岸，按样026-001的前导水院取三间轩及东南亭。"""
    _peach_side(b)
    # 院子藏在两侧山脚，边坡逐段放缓，不以平地取代整段山体。
    for z in range(1440,1479):
        left = 909 + max(0,1447-z, z-1470)//2
        right = 958 - max(0,1455-z, z-1469)//2
        b.land(left,z,right,z)
        for x in range(left,right+1):
            h = min(7, (x-909)//2 + 1, (z-1440)//2 + 1, (1478-z)//2 + 1, (958-x)//2 + 1)
            h = min(h, 3 + max(0, (x-935)//2))
            if 913 <= x <= 935 and 1445 <= z <= 1467:
                h = 3
            b.set(x,68,z,'dirt')
            if h > 1:
                b.fill(x,69,z,x,67+h,z,'dirt')
            b.set(x,68+h,z,'grass_block')
    # 分两级做临水径。退半阶，由轩背沿溪转到临水处。
    b.fill(918,69,1440,941,69,1440,'andesite_slab')
    # 坡脚先接半阶，坡顶折西抵轩背。山径与山石分别落位，石不压路。
    b.fill(934,69,1441,936,69,1441,'andesite')
    b.fill(934,70,1442,936,70,1442,'andesite_stairs[facing=south]')
    b.fill(934,70,1443,936,70,1443,'andesite')
    b.fill(934,71,1443,936,71,1443,'andesite_stairs[facing=south]')
    b.fill(924,71,1444,936,71,1444,'andesite')
    # 样026-001池南和轩背均有叠石。余地留作环池步道，正中的石块较低。
    for a, c, rx, rz, rise in ((915,1471,5,3,5), (921,1472,5,3,3),
                               (927,1471,4,3,2), (932,1472,5,3,4),
                               (936,1470,3,3,6), (921,1443,6,2,4),
                               (931,1442,6,2,5), (940,1446,3,4,7)):
        for x in range(a-rx,a+rx+1):
            for z in range(c-rz,c+rz+1):
                d = ((x-a)/rx)**2 + ((z-c)/rz)**2
                if d > 1 or (z < 1460 and z > 1444 and x < 937):
                    continue
                if (934 <= x <= 936 and z <= 1444) or (924 <= x <= 936 and z == 1444):
                    continue
                high = 70 + round(rise*(1-d)) + (x//3 + z//2)%2
                for y in range(69,high+1):
                    if b.get(x,y,z) in (None, 'dirt', 'grass_block', 'air'):
                        b.set(x,y,z, ('tuff', 'andesite','mossy_cobblestone')[(x//3+z//2+y//2)%3])
                if b.get(x,high+1,z) is None and (x-z)%3:
                    b.set(x,high,z,'moss_block')
    _peach_xuan(b)
    pavilion(b,948,76,1462,9,sides=4,tile='gray',base=1,h=6)
    # 西面开敞向轩，留下其余三面坐凳。
    for a in (944, 945):
        for c in range(1461, 1464):
            if b.get(a, 77, c) in ('dark_oak_fence', 'spruce_fence', 'spruce_slab'):
                b.set(a, 77, c, 'air')
    # 刻意留出水面以西的登岸通道和轩前小径。东段沿山坡转上亭台。
    for x in range(909,945):
        h = min(7, (x-909)//2 + 1, 3 + max(0,(x-935)//2))
        c = 1458 if x >= 916 else 1458 + (916-x)//2
        b.fill(x,68+h,c-1,x,68+h,c+1,'andesite' if h in (3,7) else 'tuff')
        if x == 909:
            b.fill(x,69,c-1,x,69,c+1,'andesite_stairs[facing=east]')
        elif x in (910,912,936,938,940,942):
            b.fill(x,69+h,c-1,x,69+h,c+1,'andesite_stairs[facing=east]')
    b.fill(924,71,1456,926,71,1457,'smooth_stone')
    b.fill(942,75,1460,943,75,1463,'smooth_stone')
    b.set(943,75,1459,'smooth_stone')
    for z in range(1461,1464):
        b.set(943,76,z,'stone_brick_stairs[facing=east]')
    pool = {(x,z) for z in range(1461,1466) for x in range(918,934)
            if (x-925)**2 + 6*(z-1463)**2 <= 61}
    rim = {(x+i,z+k)for x,z in pool for i,k in ((1,0),(-1,0),(0,1),(0,-1))} - pool
    for x,z in sorted(pool | rim):
        b.set(x,70,z,'stone')
        b.set(x,71,z,'water' if (x,z) in pool else ('tuff' if (x+z)%3 else 'andesite'))
    # 池口留白，两侧借山石和低树收边。
    for x,z,h in ((915,1464,3),(916,1465,2),(931,1467,2),(932,1467,3),
                  (934,1466,2),(935,1466,4),(936,1467,2),(936,1452,3)):
        b.fill(x,71,z,x,71+h,z,'tuff')
        b.set(x,71+h,z,'moss_block' if h==2 else 'andesite')
    # 池南卧石留半级，便于从夹岸小径登石回看池北轩。落脚面位置推拟。
    b.set(923,71,1470,'tuff')
    b.set(923,72,1470,'andesite_slab')
    _peach_terrace(b)
    _peach_pool_foot(b)
    # 叠石、阶下与轩亭基础压实的土层不留草皮。
    for x in range(909, 959):
        for z in range(1440, 1479):
            for y in range(69, 76):
                if b.get(x, y, z) == 'grass_block' and b.get(x, y+1, z) not in (None, 'air'):
                    b.set(x, y, z, 'dirt')
    # 绢本亭东侧高树分层横挑。松柏形态作意，枝下保留望池的视廊。
    _bank_tree(b,954,71,1467,[
        [(1,4,1),(1,11,0),(0,18,-2),(-2,21,-2),(4,2,3)],
        [(1,4,1),(1,11,0),(0,18,-2),(4,19,-4),(4,2,3)],
        [(1,4,1),(1,11,0),(-3,14,2),(-6,15,2),(5,2,3)],
        [(1,4,1),(1,11,0),(4,13,3),(4,2,4)],
        [(1,4,1),(-2,9,4),(-4,10,5),(4,2,3)]], pine=True)
    _bank_tree(b,913,71,1463,[
        [(0,3,0),(3,6,2),(3,2,3)],[(0,3,0),(-2,5,1),(-4,7,3),(3,2,2)]],flower=True)
    _bank_tree(b,933,71,1465,[
        [(0,3,0),(-2,4,-1),(-5,6,-2),(3,2,2)],[(0,3,0),(2,8,1),(3,2,3)]],flower=True)


def _peach_study_ear(b):
    """样026-001东耳两间，后皮与三间北墙对齐，南面止于廊内。"""
    from timber import _Frame,_roof
    # 明确给两间的三根柱。通用殿式取奇数间，会在中柱处留门。
    b.fill(838,69,1110,852,69,1119,'spruce_planks')
    b.fill(852,70,1110,852,74,1119,'white_terracotta')
    b.fill(838,70,1110,838,74,1119,'white_terracotta')
    for z in (1110,1119):
        b.fill(838,70,z,852,70,z,'spruce_planks')
        b.fill(838,71,z,852,72,z,'white_stained_glass_pane')
        b.fill(838,73,z,852,73,z,'spruce_planks')
        b.fill(838,74,z,852,74,z,'spruce_log[axis=x]')
        for x in (838,845,852):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            b.fill(x,74,1110,x,74,1119,'spruce_log[axis=z]')
        for x in (841,849):
            b.fill(x,71,z,x,72,z,'stripped_spruce_log')
    _roof(_Frame(b,845,1114,'s'),75,15,10,1,'gable','gray','service',(-7,0,7))
    b.fill(845,70,1111,845,73,1114,'spruce_planks')
    b.fill(845,70,1118,845,73,1118,'spruce_planks')
    b.fill(845,73,1115,845,73,1117,'stripped_spruce_log[axis=z]')
    b.fill(838,74,1115,852,74,1115,'spruce_log[axis=x]')
    for x in (842,849):
        b.set(x,73,1115,'lantern[hanging=true]')
    b.fill(847,70,1119,849,73,1119,'air')
    b.fill(847,69,1120,849,69,1121,'spruce_planks')
    b.fill(847,69,1122,849,69,1122,'stone_brick_stairs[facing=north]')
    b.fill(839,70,1111,844,72,1111,'bookshelf')
    b.fill(851,70,1112,851,70,1117,'dark_oak_planks')
    b.set(851,71,1116,'lectern[facing=west]')
    b.set(851,71,1113,'flower_pot')


def _peach_west_link(b):
    """图132西廊贴屋。就原廊柱跨接，不延入相邻院落。"""
    b.fill(807,69,1119,812,69,1123,'spruce_planks')
    for z in (1119,1123):
        b.fill(807,74,z,812,74,z,'spruce_log[axis=x]')
        for x in (807,812):
            b.fill(x,70,z,x,73,z,'stripped_spruce_log')
    b.fill(807,74,1119,807,74,1123,'spruce_log[axis=z]')
    b.fill(808,75,1119,811,75,1123,'deepslate_tiles')
    b.fill(808,76,1120,811,76,1122,'deepslate_tiles')
    b.fill(808,77,1121,811,77,1121,'deepslate_tile_slab')
    for z,face in ((1118,'south'),(1124,'north')):
        b.fill(808,75,z,811,75,z,'deepslate_tile_stairs[facing='+face+']')
    b.set(810,73,1119,'lantern[hanging=true]')
    # 西廊南端与原铺路落差一格，留三格宽的上廊踏步。
    b.fill(804,69,1148,806,69,1148,'stone_brick_stairs[facing=north]')


def _peach_study(b):
    """西廊以东。三间前廊、东耳房两间，木本色与竹篱见样式房图档二、绢本十四。"""
    # 三间正房，沿用模型北屋中心。东耳房比正屋窄浅。共同南向，侧门相接。
    hall(b,824,69,1116,25,13,bays=3,style='study',roof='juan',
         base=1,h=7,overhang=2,interior=False)
    _peach_study_ear(b)
    b.fill(835,69,1114,839,69,1116,'spruce_planks')
    b.fill(835,70,1114,839,74,1116,'air')
    b.fill(835,75,1114,839,75,1116,'stripped_spruce_log[axis=x]')
    for z in (1113,1117):
        b.fill(836,70,z,838,74,z,'stripped_spruce_log')
    # 侧门不占中柱，耳房前南偏东留门。廊上横檩下可望竹篱花木。
    b.fill(812,69,1122,836,69,1125,'spruce_planks')
    b.fill(812,70,1123,836,75,1125,'air')
    b.fill(812,76,1125,836,76,1125,'spruce_log[axis=x]')
    for x in (812,820,828,836):
        b.fill(x,70,1125,x,76,1125,'stripped_spruce_log')
        b.fill(x,75,1122,x,75,1125,'spruce_log[axis=z]')
    b.fill(812,77,1122,836,77,1125,'deepslate_tiles')
    b.fill(811,77,1126,837,77,1126,'deepslate_tile_stairs[facing=north]')
    b.fill(812,78,1122,836,78,1123,'deepslate_tile_slab')
    b.fill(822,69,1126,826,69,1126,'stone_brick_stairs[facing=north]')
    b.fill(822,70,1122,826,74,1122,'air')
    b.fill(821,75,1125,827,75,1125,'dark_oak_planks')
    b.plaque(824,75,1126,'桃花塢')
    # 南窗下展卷，北壁分置书格。东西两边可绕开书案，中间对准前廊。
    for x in (815,830):
        b.fill(x,70,1111,x+4,73,1111,'bookshelf')
        b.fill(x,74,1111,x+4,74,1111,'spruce_slab')
        b.fill(x,70,1119,x+4,70,1120,'dark_oak_planks')
        b.set(x+1,71,1119,'lectern[facing=north]')
        b.set(x+3,71,1120,'flower_pot')
        b.set(x+2,70,1117,'spruce_stairs[facing=north]')
    # 图132北面还见一排错开屋身，西三间与东列相接。图签不清，不分配各室的题名。
    hall(b,818,69,1089,21,11,bays=3,style='study',roof='juan',
         base=1,h=6,overhang=2,interior=False)
    hall(b,842,69,1092,23,9,bays=4,style='service',roof='gable',
         base=1,h=6,overhang=1,interior=False)
    # 上下两排之间随廊错进。西房向北望山，东房折向南院。
    b.fill(827,69,1090,832,69,1092,'spruce_planks')
    for z in (1089,1093):
        b.fill(828,70,z,831,74,z,'stripped_spruce_log')
    b.fill(827,70,1090,832,73,1092,'air')
    b.fill(827,74,1090,832,74,1092,'spruce_log[axis=x]')
    b.fill(811,70,1092,814,70,1092,'spruce_slab')
    b.fill(811,70,1086,812,70,1091,'dark_oak_planks')
    b.set(812,71,1087,'flower_pot')
    b.fill(820,70,1085,825,72,1085,'bookshelf')
    for x in (834,846):
        b.fill(x,70,1089,x+3,70,1090,'dark_oak_planks')
        b.fill(x,70,1092,x+3,70,1092,'spruce_slab')
        b.set(x+2,71,1089,'flower_pot')
    # 台阶把两屋内外地坪与回折的廊子接起来。
    for x,z in ((818,1094),(839,1096)):
        b.fill(x-1,70,z,x+1,73,z,'air')
        b.fill(x-1,69,z+1,x+1,69,z+1,'stone_brick_stairs[facing=north]')
        b.fill(x-1,68,z+2,x+1,68,1104,'andesite')
    b.fill(816,68,1099,842,68,1101,'andesite')
    b.fill(803,68,1091,808,68,1093,'andesite')
    _bank_tree(b,826,68,1097,[
        [(0,3,0),(3,6,2),(3,2,2)],[(0,3,0),(-2,8,1),(3,2,2)]],flower=True)
    # 保留瓦当、白墙，替换彩色额枋与红柱为褐色木作。
    for x in range(806,855):
        for z in range(1082,1127):
            for y in range(70,83):
                s=b.get(x,y,z)
                if s and s.startswith(('warped_','stripped_warped_stem','blue_terracotta','stripped_mangrove_log','mangrove_','crimson_',
                                       'cyan_terracotta','cyan_concrete','dark_prismarine','red_terracotta')):
                    if 'warped_stem' in s:
                        b.set(x,y,z,s.replace('warped_stem','spruce_log'))
                    elif 'log' in s:
                        b.set(x,y,z,s.replace('mangrove','spruce'))
                    elif 'stairs' not in s and 'slab' not in s and 'fence' not in s:
                        b.set(x,y,z,'spruce_planks')

    # 竹篱开两口。小畦的土埂包住灌水格，另留穿院、接东廊两条横路。
    for x in (810,847):
        for z in range(1129,1142):
            if z not in (1134,1135,1136):
                b.set(x,69,z,'bamboo_fence')
        for z in (1129,1133,1137,1141):
            b.fill(x,69,z,x,70,z,'stripped_bamboo_block')
    for x in range(811,847):
        if x not in range(822,827):
            b.set(x,69,1141,'bamboo_fence')
    for x,crop in ((815,'carrots[age=7]'),(839,'beetroots[age=3]')):
        b.fill(x-3,67,1131,x+3,68,1139,'rooted_dirt')
        for j in (-2,-1,1,2):
            b.fill(x+j,68,1132,x+j,68,1138,'farmland[moisture=7]')
            b.fill(x+j,69,1132,x+j,69,1138,crop)
        for j in (-1,1):
            b.set(x+j,68,1135,'rooted_dirt')
            b.set(x+j,69,1135,'air')
        b.set(x,68,1135,'water')
    b.fill(822,68,1127,826,68,1144,'andesite')
    b.fill(819,68,1134,835,68,1136,'andesite')
    _bank_tree(b,831,68,1131,[
        [(-1,3,0),(-3,6,2),(-4,7,4),(3,2,3)],
        [(-1,3,0),(2,8,0),(4,10,-1),(3,2,2)],
        [(-1,3,0),(1,11,2),(3,2,3)]], flower=True)
    _bank_tree(b,811,68,1145,[
        [(1,3,0),(2,7,-1),(4,8,-2),(3,2,2)],
        [(1,3,0),(-1,8,1),(3,2,3)]], flower=True)
    # 西廊串联南面各屋。北端横折过耳房后面，避免从正屋中间横穿。
    gallery(b,805,69,1092,805,1147,width=5,tile='gray')
    gallery(b,805,69,1105,855,1105,width=5,tile='gray')
    gallery(b,855,69,1105,855,1121,width=5,tile='gray')
    b.fill(804,68,1149,806,68,1154,'andesite')
    b.fill(807,68,1134,811,68,1136,'andesite')
    # 桃花坞借木本色折廊与院中竹篱相应。止于北组，不越到戏廊。
    for a,c,u,v in ((803,1092,807,1147),(808,1103,855,1107),(853,1108,857,1121)):
        for x in range(a,u+1):
            for z in range(c,v+1):
                if b.get(x,71,z)=='stripped_mangrove_log' and b.get(x,73,z)=='dark_prismarine':
                    b.fill(x,71,z,x,72,z,'stripped_spruce_log')
                    b.set(x,73,z,'dark_oak_planks')
    _peach_west_link(b)
    # 旧侧口正对菜畦，沿土埂两头绕行。廊前半级让开西廊中柱。
    for z in (1134,1136):
        b.set(808,69,z,'andesite_stairs[facing=west]')
    b.fill(843,68,1134,849,68,1136,'andesite')
    b.fill(849,69,1134,849,69,1136,'andesite_stairs[facing=east]')
    for mid in (815,839):
        for z in (1130,1140):
            b.fill(mid-4,68,z,mid+4,68,z,'coarse_dirt')
        for x in (mid-4,mid+4):
            b.fill(x,68,1131,x,68,1139,'coarse_dirt')
            b.fill(x,68,1134,x,68,1136,'andesite')
    for x in (821,827):
        b.fill(x,69,1141,x,70,1141,'stripped_bamboo_block')


def _jade_ear(b, wall_x, side, floor, back):
    """图132。与正身共山墙，减低一层。门窗及铺位推拟。"""
    from timber import _Frame, _roof
    x=wall_x+side*3
    outer=wall_x+side*6
    z=back+3
    if floor==71:
        b.fill(wall_x,69,back,outer,69,back+6,'stone_bricks')
    b.fill(wall_x,floor-1,back,outer,floor-1,back+6,'spruce_planks')
    b.fill(outer,floor,back,outer,floor+4,back+6,'white_terracotta')
    for j in (back,back+6):
        b.fill(wall_x,floor,j,outer,floor+3,j,'spruce_planks')
        b.fill(wall_x,floor+4,j,outer,floor+4,j,'spruce_log[axis=x]')
        for i in (wall_x,outer):
            b.set(i,floor,j,'polished_andesite')
            b.fill(i,floor+1,j,i,floor+4,j,'stripped_spruce_log')
        if j>back:
            b.fill(x-2,floor+1,j,x+2,floor+2,j,'white_stained_glass_pane')
            b.fill(x,floor+1,j,x,floor+2,j,'spruce_planks')
    b.fill(outer,floor+4,back,outer,floor+4,back+6,'spruce_log[axis=z]')
    _roof(_Frame(b,x,z,'s'),floor+5,7,7,1,'gable','gray','service',(-3,3))
    b.fill(wall_x,floor,z-1,wall_x,floor+3,z+1,'air')
    for j in (z-2,z+2):
        b.fill(wall_x,floor,j,wall_x,floor+3,j,'stripped_spruce_log')
    b.fill(wall_x,floor+4,z-2,wall_x,floor+4,z+2,'spruce_log[axis=z]')
    b.fill(x+side,floor,z-2,x+side*2,floor,z+2,'dark_oak_planks')
    b.fill(x+side,floor+1,z-1,x+side*2,floor+1,z+2,'light_gray_carpet')
    b.set(x-side,floor,z-2,'spruce_planks')
    b.set(x-side,floor+1,z-2,'lantern')


def _whole_jade_court(b):
    """全璧堂。样026-001与样1203。北殿两耳、南殿只东出一小间。"""
    from timber import _grid, _hang, _hall as frame_hall, _Frame
    _wall(b, (263,612), (282,612), (282,636), (263,636), (263,612))
    # 五间三进，北殿前廊、中殿前后廊、南殿前廊。北殿两侧耳房避开翼房门口。
    for z,w,d,style,roof,base,h in ((1320,37,15,'study','xie',2,8),
                                    (1356,35,17,'garden','juan',1,7),
                                    (1377,35,13,'study','gable',1,7)):
        hall(b,836,69,z,w,d,bays=5,style=style,roof=roof,base=base,h=h,
             overhang=2,interior=False)
        f=69+base
        for u in _grid(-(w//2),w//2,5)[1:-1]:
            _hang(b,836+u,f+h-3,z)
        for side in (-1,1):
            # 资料152仅称院作居所。靠边设铺与窄几，留空穿行，不给各间分派专门职司。
            x=836+side*10
            b.fill(x-4,f,z-4,x+4,f,z-3,'spruce_planks')
            b.fill(x-4,f+1,z-4,x+4,f+1,z-3,'gray_carpet' if side<0 else 'brown_carpet')
            for i in (x-4,x):
                b.fill(i,f+1,z-4,i+1,f+1,z-4,'spruce_slab')
            b.fill(x-2,f,z+2,x+2,f,z+2,'dark_oak_planks')
            b.set(x+side*2,f+1,z+2,'flower_pot')
            b.set(x-side,f,z+1,'spruce_slab')
    for side in (-1,1):
        _jade_ear(b,836+18*side,side,71,1313)
    _jade_ear(b,853,1,70,1371)
    for x,side in ((804,'e'),(868,'w')):
        hall(b,x,69,1321,31,9,bays=5,style='service',facing=side,
             roof='juan',base=1,h=6,overhang=1)
        dx=1 if side=='e' else -1
        b.fill(x+dx*9,68,1305,x+dx*11,68,1381,'andesite')
        for z in (1321,1356,1377):
            b.fill(x+dx*6,68,z-1,x+dx*14,68,z+1,'andesite')
        b.fill(x+dx*10,68,1386,836,68,1388,'andesite')
        b.fill(x+dx*9,68,1381,x+dx*11,68,1386,'andesite')
        b.fill(x+dx*6,68,1310,x+dx*8,68,1325,'andesite')
    b.fill(860,68,1369,862,68,1380,'andesite')
    b.fill(856,68,1368,861,68,1370,'andesite')
    b.fill(856,68,1379,861,68,1381,'andesite')
    # 样026-001南端三间大门。北墙中只取小口，不再叠第二座门殿。
    frame_hall(_Frame(b,836,1392,'s'),69,21,7,3,1,'xie','gray','palace',1,7,2,False,True)
    b.fill(834,69,1296,838,72,1296,'air')
    for x in (833,839):
        b.fill(x,69,1296,x,72,1296,'dark_oak_log')
    b.fill(833,73,1296,839,73,1296,'dark_oak_log[axis=x]')
    b.fill(832,74,1296,840,74,1296,'deepslate_tiles')
    for z,face in ((1295,'south'),(1297,'north')):
        b.fill(832,74,z,840,74,z,'deepslate_tile_stairs[facing='+face+']')
    b.fill(834,68,1292,838,68,1302,'andesite')


def _hengchun_seats(b):
    """样026-6-1。前檐为定线，金柱内净深据两丈校，内柱偏前。"""
    x = 804
    cols = (-18, -11, -4, 4, 11, 18)
    hall(b, x, 69, 1192, 37, 21, bays=5, style='garden', roof='juan',
         base=2, h=8, overhang=2, interior=False)
    b.fill(786, 71, 1182, 822, 77, 1202, 'air')
    b.fill(786, 70, 1182, 822, 70, 1202, 'spruce_planks')
    post = 'stripped_spruce_log'
    glass = 'white_stained_glass_pane'
    for i in cols:
        a = x+i
        for z in (1182, 1185, 1199, 1202):
            b.fill(a, 71, z, a, 77, z, post)
        b.fill(a, 77, 1182, a, 77, 1202, 'dark_oak_log[axis=z]')
    for i in (-4, 4, 11):
        b.fill(x+i, 71, 1193, x+i, 76, 1193, post)
    for z in (1182, 1185, 1193, 1199, 1202):
        b.fill(786, 76, z, 822, 76, z, 'dark_oak_log[axis=x]')
    for a in (786, 822):
        b.fill(a, 71, 1183, a, 75, 1201, 'white_terracotta')
        b.fill(a, 71, 1200, a, 74, 1201, 'air')
        for z in (1185, 1199):
            b.fill(a, 71, z, a, 76, z, post)
        b.fill(a, 76, 1182, a, 76, 1202, 'dark_oak_log[axis=z]')
    for z in (1182, 1202):
        b.fill(786, 77, z, 822, 77, z, 'dark_oak_log[axis=x]')
    # 东山墙小门与东梢西缝的可闭门，取两门俱开的一刻。
    b.fill(822, 71, 1183, 822, 74, 1184, 'air')
    b.fill(815, 75, 1183, 815, 75, 1184, 'dark_oak_log[axis=z]')
    b.fill(823, 70, 1182, 823, 70, 1185, 'smooth_stone')
    for j in (0, 1):
        b.fill(824+j, 69, 1183, 824+j, 70-j, 1184, 'stone_bricks')
        b.fill(824+j, 70-j, 1183, 824+j, 70-j, 1184, 'stone_brick_stairs[facing=west]')

    # 明间前后门。临台三处开扇，另两间留窗。檐步均在室内。
    for z in (1182, 1202):
        for i in range(-17, 18):
            if i in cols:
                continue
            a = x+i
            b.set(a, 75, z, 'spruce_fence')
            if abs(i) <= 2:
                continue
            if abs(i) == 3:
                b.fill(a, 71, z, a, 74, z, 'spruce_planks')
                b.fill(a, 72, z, a, 73, z, 'spruce_fence')
            elif z == 1202 and i > 4:
                b.set(a, 71, z, 'spruce_slab')
            else:
                b.set(a, 71, z, 'dark_oak_planks')
                b.fill(a, 72, z, a, 74, z, post if i in (-15, -8, 8, 15) else glass)
    for i in (-15, -8, 8, 15):
        for z in (1186, 1198):
            b.set(x+i, 76, z, 'dark_oak_log[axis=x]')
            b.set(x+i, 75, z, 'lantern[hanging=true]')

    # 西次间板墙前的碧纱橱，西梢栏杆罩、沿西墙折炕，北廊端另隔小间。
    b.fill(800, 71, 1185, 800, 75, 1199, 'dark_oak_planks')
    for z in range(1186,1199):
        # 板墙外另有装饰性碧纱橱，按四片槛框收边。青色只借方块表纱，不定材质。
        b.set(799,71,z,'spruce_planks')
        upright = (z-1186)%3 == 0
        b.fill(799,72,z,799,74,z,post if upright else 'cyan_stained_glass_pane')
        b.set(799,75,z,'dark_oak_log[axis=z]')
        if not upright:
            b.set(798,71,z,'spruce_trapdoor[open=true,facing=west]')
            b.set(798,75,z,'dark_oak_stairs[half=top,facing=east]')
    # 折炕两臂内侧与栏杆罩立柱同线。图59复尺开口约7.7格。
    b.fill(793,75,1186,793,75,1198,'dark_oak_log[axis=z]')
    for z,d,face in ((1188,1,'north'),(1196,-1,'south')):
        b.fill(793,71,z,793,74,z,post)
        b.fill(793,71,z-2*d,793,71,z-d,'dark_oak_planks')
        b.fill(793,72,z-2*d,793,74,z-d,'spruce_fence')
        b.set(793,74,z+d,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(793,74,z+2*d,'spruce_slab[type=top]')
    for a,z,c,v in ((787,1186,789,1198),(790,1186,792,1188),(790,1196,792,1198)):
        b.fill(a,71,z,c,71,v,'bricks')
        b.fill(a,72,z,c,72,v,'brown_carpet')
    b.fill(789,72,1189,789,72,1195,'orange_carpet')
    b.fill(787, 71, 1185, 792, 75, 1185, 'spruce_planks')
    b.fill(788, 73, 1185, 791, 74, 1185, 'spruce_fence')
    b.fill(793, 74, 1183, 793, 75, 1184, 'spruce_planks')
    b.fill(793, 71, 1183, 793, 73, 1183, 'spruce_planks')

    # 明间内柱的裙墙槛窗。东次间前段两侧隔墙，原图东窗投影约2.5格，西面从文取同式。
    for i in range(-3,4):
        b.set(x+i,71,1193,'dark_oak_planks')
        b.fill(x+i,72,1193,x+i,74,1193,'spruce_fence' if abs(i)==2 else glass)
        b.set(x+i,75,1193,'dark_oak_log[axis=x]')
    for a in (808,815):
        b.fill(a,71,1193,a,75,1193,post)
        b.fill(a,71,1194,a,75,1198,'spruce_planks')
        b.fill(a,71,1195,a,71,1197,'dark_oak_log[axis=z]')
        b.fill(a,72,1195,a,73,1197,glass)
        b.fill(a,74,1195,a,74,1197,'spruce_fence')
        b.fill(a,75,1194,a,75,1198,'dark_oak_log[axis=z]')
    # 东次间后段，东临宝座床，西通明间。飞罩下沿悬空，保持通行。
    b.fill(815,71,1186,815,72,1192,'dark_oak_planks')
    b.fill(815,73,1186,815,74,1192,glass)
    for z in (1186,1189,1192):
        b.fill(815,73,z,815,74,z,'spruce_fence')
    for a in (808,815):
        b.fill(a,75,1186,a,75,1192,'dark_oak_log[axis=z]')
    for z,d,face in ((1186,1,'north'),(1192,-1,'south')):
        b.set(808,74,z,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(808,74,z+d,'spruce_slab[type=top]')
        b.set(808,73,z,'spruce_fence')
        b.set(814,72,z,'spruce_slab')
        b.set(814,71,z,'dark_oak_planks')
    # 两列门框。东梢西缝留开门，两扇朝北廊步收起。正面两席之间不直接贯通。
    for z,f in ((1183,'south'),(1184,'north')):
        b.fill(815,71,z,815,74,z,'spruce_trapdoor[facing='+f+',open=true]')
        b.fill(822,71,z,822,74,z,'dark_oak_trapdoor[facing='+f+',open=true]')
    b.fill(808,75,1200,808,75,1201,'dark_oak_log[axis=z]')
    b.fill(815,71,1200,815,75,1201,'spruce_planks')
    # 内柱间的短折线只示床背，两侧留缝，不据此封死整间。
    b.fill(810,71,1193,813,72,1193,'dark_oak_planks')
    b.fill(811,72,1193,812,72,1193,'spruce_trapdoor[open=true,facing=north]')
    # 东梢八方罩与后金柱间嵌扇，收扇留中路。
    b.fill(816, 75, 1193, 821, 75, 1193, 'dark_oak_log[axis=x]')
    for a, side in ((816,'west'), (821,'east')):
        b.fill(a, 71, 1193, a, 75, 1193, 'dark_oak_log')
        t = a+(1 if a==816 else -1)
        b.set(t, 74, 1193, f'dark_oak_stairs[half=top,facing={side}]')
        b.set(t, 71, 1193, f'dark_oak_stairs[facing={side}]')
        b.fill(a, 71, 1185, a, 74, 1185, 'spruce_planks')
        b.fill(a, 72, 1184, a, 73, 1184, 'spruce_trapdoor[facing=north,open=true]')
    b.fill(816, 75, 1185, 821, 75, 1185, 'spruce_planks')

    # 东次前高低床、后宝座床，东梢前檐低床。半格踏脚为游览补设。
    for a,z,c,v,tint in ((810,1194,813,1196,'red'), (813,1187,814,1191,'orange')):
        b.fill(a, 71, z, c, 71, v, 'dark_oak_planks')
        b.fill(a, 72, z, c, 72, v, tint+'_carpet')
    b.fill(810, 71, 1197, 813, 71, 1198, 'spruce_slab')
    b.fill(812, 71, 1188, 812, 71, 1190, 'dark_oak_slab')
    b.fill(817, 71, 1199, 820, 71, 1200, 'spruce_slab')
    # 明间观座居内柱以南。图中另一小框在槛窗以北，形如凹字，只示低木框，未定用途。
    b.fill(803,71,1191,805,71,1192,'spruce_slab')
    for a in (803,805):
        b.fill(a,71,1191,a,71,1192,'dark_oak_planks')
        b.set(a,72,1192,'spruce_slab')
    b.set(804,71,1192,'dark_oak_planks')
    b.fill(803,71,1194,805,72,1194,'dark_oak_planks')
    b.set(804,72,1194,'yellow_terracotta')
    b.set(804,73,1194,'bamboo_mosaic')
    b.set(804,71,1195,'dark_oak_planks')
    b.set(804,72,1195,'yellow_carpet')
    b.fill(803,71,1196,805,71,1196,'spruce_slab')
    for a,d,face in ((803,-1,'west'),(805,1,'east')):
        b.set(a,73,1194,'dark_oak_stairs[facing='+('east' if d<0 else 'west')+']')
        b.set(a,71,1195,'dark_oak_planks')
        b.set(a,72,1195,'dark_oak_stairs[facing=north]')
        b.fill(a+d,71,1194,a+d,71,1195,'dark_oak_trapdoor[open=true,facing='+face+']')
    # 游览补光，灯在内梁两端，离开明间中央视线。
    for a in (801,807):
        b.set(a,76,1199,'dark_oak_log[axis=x]')
        b.set(a,75,1199,'lantern[hanging=true]')
    # 明间前檐四扇，按全开时收在柱旁。图中可数分段，未画实际折向。
    for a,d,face in ((801,1,'east'),(807,-1,'west')):
        b.set(a,71,1203,'spruce_planks')
        b.fill(a,72,1203,a,73,1203,'spruce_fence')
        b.set(a,74,1203,'spruce_planks')
        b.fill(a+d,71,1203,a+d,74,1203,'spruce_trapdoor[open=true,facing='+face+']')
        b.set(a,75,1203,'dark_oak_slab[type=top]')
    _tablet(b, x, 77, 1202, '恆春堂')
    b.fill(802, 77, 1203, 803, 77, 1203, 'air')
    b.fill(805, 77, 1203, 806, 77, 1203, 'air')


def _hengchun_back(b):
    """五间双卷，梯脚在明间偏西。两卷勾连处留通行净高。"""
    for z in (1244, 1253):
        hall(b, 804, 69, z, 37, 11, bays=5, style='study', roof='gable',
             base=2, h=10, overhang=1, interior=False)
    b.fill(786, 70, 1239, 822, 70, 1259, 'spruce_planks')
    b.fill(786, 71, 1239, 822, 78, 1258, 'air')
    cols = (786, 793, 800, 808, 815, 822)
    for z in (1239, 1248, 1257):
        b.fill(786, 79, z, 822, 79, z, 'spruce_log[axis=x]')
        for a in cols:
            b.fill(a, 71, z, a, 78, z, 'stripped_spruce_log')
    for a in cols:
        b.fill(a, 78, 1239, a, 78, 1258, 'spruce_log[axis=z]')
    for a in (786, 822):
        b.fill(a, 71, 1241, a, 77, 1257, 'white_terracotta')
        b.fill(a, 71, 1248, a, 78, 1248, 'stripped_spruce_log')
        b.fill(a, 71, 1241, a, 71, 1257, 'stone_bricks')
    # 后檐明间开门，梢间后退一步。临台两梢开窗，侧口循前廊进出。
    for a in range(787, 822):
        if a in cols:
            continue
        edge = abs(a-804)>11
        z = 1256 if edge else 1258
        if abs(a-804)>2:
            b.fill(a, 71, z, a, 77, z, 'spruce_planks')
            if not edge and abs(a-804) in (6, 7, 9, 10):
                b.fill(a, 72, z, a, 75, z, 'white_stained_glass_pane')
        if edge:
            b.fill(a, 71, 1239, a, 77, 1239, 'spruce_planks')
            if abs(a-804) in (13, 14, 15, 16):
                b.fill(a, 72, 1239, a, 75, 1239, 'white_stained_glass_pane')
        elif abs(a-804) in (10, 11):
            b.fill(a, 71, 1239, a, 77, 1239, 'spruce_planks')
    for a in (793, 815):
        b.fill(a, 71, 1256, a, 77, 1258, 'stripped_spruce_log')
    for a in (800,808):
        b.fill(a, 71, 1258, a, 78, 1258, 'stripped_spruce_log')
    for a in (786,822):
        b.set(a, 77, 1240, 'spruce_log[axis=z]')
        b.fill(a, 71, 1258, a, 77, 1258, 'stripped_spruce_log')
    for z in (1239,1256,1258):
        b.fill(786, 78, z, 822, 78, z, 'spruce_log[axis=x]')
    # 中缝南北有横隔，内转梯门留在南卷。步数和梯栏据楼板高差推拟。
    for a in (800, 808):
        b.fill(a, 71, 1240, a, 78, 1247, 'spruce_planks')
        b.fill(a, 71, 1243, a, 79, 1243, 'stripped_spruce_log')
        b.fill(a, 71, 1244, a, 75, 1245, 'air')
    b.fill(801, 71, 1243, 807, 78, 1243, 'spruce_planks')
    b.fill(803, 71, 1243, 805, 75, 1243, 'air')
    for a in (789, 797, 811, 819):
        for z in (1244, 1252):
            b.fill(a-3, 78, z, a+3, 78, z, 'spruce_log[axis=x]')
            b.set(a, 77, z, 'lantern[hanging=true]')
    for a in (787, 816):
        b.fill(a, 71, 1255, a+5, 71, 1255, 'dark_oak_slab')
    for j in range(10):
        c, y = 1255-j, 71+j
        b.fill(801, 71, c, 802, y, c, 'spruce_planks')
        b.fill(801, y, c, 802, y, c, 'spruce_stairs[facing=north]')
        b.fill(801, y+1, c, 802, y+3, c, 'air')
        b.fill(803, 71, c, 803, y, c, 'spruce_planks')
        b.set(803, y+1, c, 'spruce_fence')
        if j >= 5:
            b.fill(800, y, c, 800, y+1, c, 'spruce_planks')


def _immortal_music(b):
    """样026-6-1及《数字再现圆明园》所引样026-4-1至026-6-2。"""
    _hengchun_back(b)
    x,z = 804,1230
    hall(b,x,69,z,19,19,bays=3,style='garden',roof='hip',
         facing='n',base=2,h=10,overhang=3,interior=False)
    # 台明二尺八寸，下出三尺六寸。旧模型堂前和台前都带阶，台前图不见阶。
    b.fill(793,69,1218,815,78,1238,'air')
    b.fill(793,69,1219,815,70,1238,'stone_bricks')
    b.fill(794,70,1220,814,70,1238,'spruce_planks')
    # 不让通用台基背阶穿进扮戏房的前卷。
    b.fill(795,69,1239,813,69,1242,'stone_bricks')
    b.fill(795,70,1239,813,70,1242,'spruce_planks')
    b.fill(793,71,1219,815,71,1219,'mangrove_fence')
    for a in (793,815):
        b.fill(a,71,1219,a,71,1238,'mangrove_fence')
        for c in (1219,1226,1234,1238):
            b.set(a,71,c,'stripped_mangrove_log')
    # 下檐各面显三间，明间十三尺、次间七尺五寸，柱头承抹角梁。
    for d in (-1,1):
        for t in (-9,-4,4,9):
            for a,c in ((x+t,z+d*9),(x+d*9,z+t)):
                b.set(a,71,c,'polished_andesite')
                b.fill(a,72,c,a,79,c,'stripped_mangrove_log')
                b.set(a,78,c,'dark_prismarine')
        b.fill(x+d*9,79,z-9,x+d*9,79,z+9,'dark_oak_log[axis=z]')
        b.fill(x-9,79,z+d*9,x+9,79,z+d*9,'dark_oak_log[axis=x]')
        for r in (-1,1):
            for j in range(6):
                a,c=x+(9-j)*d,z+(4+j)*r
                b.set(a,79,c,'stripped_spruce_log[axis=x]')
                if j<5:
                    b.set(a,79,c+r,'stripped_spruce_log[axis=z]')
                if j in (2,3):
                    b.set(a,78,c,'dark_oak_slab[type=top]')
        for k in (-4,4):
            for j,face in ((-1,'east'),(1,'west')):
                b.set(x+k+j,78,z+9*d,f'dark_oak_stairs[half=top,facing={face}]')
    # 后隔扇分中缝与两侧上下场门。图中有横线，装修与启闭方向推拟。
    b.fill(796,71,1239,812,77,1239,'mangrove_planks')
    for a in (798,810):
        b.fill(a-1,71,1239,a+1,76,1239,'air')
    for a in (796,800,808,812):
        b.fill(a,71,1239,a,78,1239,'stripped_dark_oak_log')
    for a in range(801,808):
        b.fill(a,72,1239,a,76,1239,'dark_oak_log' if a%2==0 else 'spruce_planks')
        b.set(a,77,1239,'spruce_fence')
    b.fill(796,78,1239,812,78,1239,'dark_oak_log[axis=x]')
    # 固定井盖作标识，不推定绞关。上檐承柱取抹角梁中段，柱高八尺五寸。
    hall(b,x,80,z,13,13,bays=3,style='garden',roof='xie',
         facing='n',base=1,h=6,overhang=2,interior=False)
    b.fill(797,79,1223,811,80,1237,'spruce_planks')
    b.fill(798,81,1224,810,84,1236,'air')
    for u,v in ((-1,0),(1,0),(0,-1),(0,1)):
        for t in range(-6,7):
            a,c=x+6*u+v*t,z+6*v+u*t
            if abs(t) in (2,6):
                b.fill(a,81,c,a,85,c,'stripped_mangrove_log')
            else:
                b.set(a,81,c,'mangrove_fence' if v<0 else 'mangrove_planks')
                if v>=0:
                    b.fill(a,82,c,a,84,c,'spruce_fence' if abs(t)==4 else 'white_stained_glass_pane')
    b.fill(803,80,1229,805,80,1231,'dark_oak_planks')
    b.fill(803,79,1229,805,79,1231,'oak_trapdoor[half=top]')
    b.fill(803,70,1229,805,70,1231,'dark_oak_planks')
    for d in (-1,1):
        b.fill(x-2,78,z+2*d,x+2,78,z+2*d,'dark_prismarine')
        b.fill(x+2*d,78,z-2,x+2*d,78,z+2,'dark_prismarine')
        for k in (-1,1):
            b.set(x+4*d,78,z+4*k,'lantern[hanging=true]')
    # 空中短廊在两坡之间。楼梯北端偏西，廊在台后转正。
    b.fill(800,80,1236,806,80,1245,'dark_oak_planks')
    b.fill(801,81,1236,805,84,1245,'air')
    b.fill(800,85,1236,806,85,1246,'spruce_planks')
    for a in range(800,807):
        off=abs(a-803)
        roof='deepslate_tile_slab' if off==3 else 'deepslate_tiles'
        b.fill(a,86,1238,a,86,1246,roof)
        if off<=1:
            b.fill(a,87,1238,a,87,1246,'polished_deepslate' if not off else 'deepslate_tile_slab')
    for a in (800,806):
        b.fill(a,81,1237,a,84,1245,'air')
        b.fill(a,81,1237,a,82,1245,'spruce_fence')
        for c in (1237,1241,1245):
            b.fill(a,81,c,a,85,c,'stripped_spruce_log')
    # 双卷间压低梯首的罩面。逐格让出斜行净空，封住为通梯剔去的瓦面。
    for c in (1246,1247,1248,1249):
        cap=85-(c-1246)
        for a in (800,803):
            b.fill(a,81,c,a,cap,c,'spruce_planks')
        b.fill(800,cap,c,803,cap,c,'deepslate_tiles')
        b.fill(800,cap+1,c,803,cap+1,c,'deepslate_tile_slab')
    b.fill(804,81,1246,806,84,1246,'spruce_planks')
    b.fill(804,82,1246,805,83,1246,'spruce_fence')
    for c in (1238,1243):
        b.set(803,84,c,'lantern[hanging=true]')
    for a in (800,808):
        b.fill(a,81,1236,a,84,1236,'stripped_mangrove_log')


def _play_cloister(b):
    """台与堂间净列七步间，端头各转一短步，翼廊不伸出院外。"""
    x = 804
    posts = (1202,1207,1212,1218,1223,1228,1234,1239)
    for d in (-1,1):
        near,far = x+20*d,x+23*d
        aisle = x+21*d
        # 廊脊在两列柱中点。收檐到山柱外，不能让边瓦咬进堂角柱。
        b.fill(near,69,1199,far,69,1242,'stone_bricks')
        b.fill(near,70,1199,far,74,1242,'air')
        for t in (19,20,21,22,23,24):
            e = x+t*d
            lip = t in (19,24)
            b.fill(e,75,1199,e,75,1242,'deepslate_tile_slab' if lip else 'deepslate_tiles')
            if t in (21,22):
                b.fill(e,76,1199,e,76,1242,'deepslate_tile_slab')
        for a in (near,far):
            b.fill(a,74,1199,a,74,1242,'dark_oak_log[axis=z]')
            for c in (1199,*posts,1242):
                b.set(a,70,c,'polished_andesite')
                b.fill(a,71,c,a,73,c,'stripped_mangrove_log')
                b.set(a,73,c,'dark_prismarine')
                b.fill(near,74,c,far,74,c,'dark_oak_log[axis=x]')
        for c in (1204,1215,1226,1237):
            b.set(aisle,74,c,'dark_oak_log[axis=x]')
            b.set(aisle,73,c,'lantern[hanging=true]')
        # 廊端借两山内收，横檩不压低门道。
        for c in (1199,1239):
            b.fill(x+19*d,69,c,near,69,c+3,'stone_bricks')
            b.fill(x+18*d,70,c+1,near,74,c+2,'air')
            b.fill(x+18*d,70,c+1,x+18*d,70,c+2,'spruce_planks')
            b.fill(x+19*d,70,c+1,x+19*d,70,c+2,
                   'stone_brick_stairs[facing='+('east' if d<0 else 'west')+']')
            b.fill(x+19*d,74,c,near,74,c+3,'dark_oak_log[axis=x]')
            b.fill(x+19*d,75,c,near,75,c+3,'deepslate_tiles')
            for k in (c,c+3):
                b.fill(x+18*d,71,k,near,73,k,'stripped_spruce_log')
        # 上下廊步只占柱间，不作历史踏跺尺寸。
        b.fill(x+19*d,69,1214,x+19*d,69,1216,
               'stone_brick_stairs[facing='+('west' if d<0 else 'east')+']')
        b.fill(x+21*d,69,1243,x+22*d,69,1243,'stone_brick_stairs[facing=north]')

    _hengchun_north_return(b)
    # 东段墙口和北折廊错开两格，仍容穿入桃花坞的原路。
    wall(b,822,69,1187,829,1187,height=4)
    wall(b,829,69,1187,829,1186,height=4)
    b.fill(824,68,1183,836,68,1185,'andesite')
    b.fill(834,68,1184,836,68,1246,'andesite')
    b.fill(825,68,1244,836,68,1246,'andesite')
    b.fill(785,68,1214,823,68,1216,'andesite')


def _peach_court_stones(b):
    # 样026-001。恒春堂西北坡脚的碎石，绕开北门正路。只拟石隙，图无喷泉。
    for x, z, top, axis in ((790,1179,3,0),(792,1178,6,1),(793,1176,4,0),
                            (795,1175,2,0),(789,1177,4,-1),(787,1178,2,0)):
        b.fill(x-1,68,z-1,x+1,68,z+1,'mossy_cobblestone')
        for j in range(top):
            a = x+(axis if j>=top-2 else 0)
            b.fill(min(x,a),69+j,z,max(x,a),69+j,z,
                   'andesite' if j==top-1 else 'tuff')
            if j+2<top:
                b.fill(x-1,69+j,z+1,x+1,69+j,z+1,'cobblestone' if j%2 else 'andesite')
        b.set(x+axis,69+top,z,'cobblestone_slab')
    for x,z in ((788,1180),(789,1181),(791,1180),(794,1179),(795,1178),(796,1177)):
        b.set(x,68,z,'mossy_cobblestone')
        b.set(x,69,z,'mossy_cobblestone_slab')
    b.fill(790,69,1176,791,70,1176,'mossy_cobblestone')
    b.set(790,71,1176,'andesite_slab')
    b.set(793,69,1179,'tuff')
    b.set(793,70,1179,'mossy_cobblestone_slab')


def _hengchun_north_return(b):
    """样026-6-1，堂身北缘比后檐柱再出约二格。两端内折，中央留踏跺。"""
    for lo,hi in ((785,800),(808,823)):
        b.fill(lo,69,1180,hi,69,1180,'stone_bricks')
        b.fill(lo,70,1180,hi,70,1180,'smooth_stone')
    # 明间后檐画四扇。用每侧两片收至边框，一片朝外折，保留中间通路。
    for x,face in ((801,'east'),(807,'west')):
        b.set(x,71,1181,'spruce_planks')
        b.fill(x,72,1181,x,73,1181,'spruce_trapdoor[facing='+face+',open=true]')
        b.set(x,74,1181,'spruce_slab[type=top]')
        b.set(x,75,1181,'dark_oak_stairs[facing='+face+',half=top]')
    b.fill(801,76,1181,807,76,1181,'spruce_log[axis=x]')
    b.fill(802,75,1181,806,75,1181,'spruce_slab[type=top]')
    # 图132旧亭已不见于样1203。东北墙角改直，短折伸到东山墙外。
    # 取旧西廊为锚，北段跨四十格。靠西一门便于穿行，门位与作法待考。
    wall(b,829,69,1167,829,1181,height=4)
    wall(b,807,69,1167,817,1167,height=4)
    wall(b,821,69,1167,847,1167,height=4)
    wall(b,847,69,1167,847,1147,height=4)
    for x in (817,821):
        b.set(x,69,1167,'polished_andesite')
        b.fill(x,70,1167,x,72,1167,'stripped_spruce_log')
    b.fill(817,73,1167,821,73,1167,'dark_oak_log[axis=x]')
    b.fill(817,74,1167,821,74,1167,'deepslate_tiles')
    for z,face in ((1166,'south'),(1168,'north')):
        b.fill(817,74,z,821,74,z,'deepslate_tile_stairs[facing='+face+']')
    b.fill(817,75,1167,821,75,1167,'deepslate_tile_slab')
    b.fill(818,68,1158,820,68,1178,'andesite')
    b.fill(818,68,1176,827,68,1178,'andesite')
    b.fill(826,68,1176,828,68,1184,'andesite')
    b.fill(808,68,1157,820,68,1159,'andesite')


def _peach_west_return(b):
    """样026-001 桃花坞西廊以西。北横屋东西向，南直屋的东廊与西廊接续。
    依图取柱中、两侧窄间和两屋转向。不以黄签旁的模糊文字命名。
    """
    post = 'stripped_spruce_log'

    def rooms(across,axes,depth):
        # u 沿面阔，v 沿进深；北屋向南，南屋向东。两侧各留一带窄廊。
        def put(u,y,v,U,Y,V,state):
            if across:
                b.fill(u,y,v,U,Y,V,state)
            else:
                b.fill(v,y,u,V,Y,U,state)
        a,c = axes[0],axes[-1]
        l,i,j,r = depth
        beam = 'spruce_log[axis='+('x' if across else 'z')+']'
        tie = 'dark_oak_log[axis='+('z' if across else 'x')+']'
        put(a,69,l,c,69,r,'stone_bricks')
        put(a+1,69,i+1,c-1,69,j-1,'spruce_planks')
        if across:
            # 贴山西南角，裙墙外低于天然坡顶的廊步显式留空。
            put(780,70,1140,784,71,1148,'cave_air')
        for v in depth:
            put(a,75,v,c,75,v,beam)
        for u in axes:
            put(u,74,l,u,74,r,tie)
            for v in depth:
                put(u,70,v,u,70,v,'polished_andesite')
                put(u,71,v,u,74,v,post)
        # 两山收实，外廊不断。室内仅标开间，中央前后均可穿。
        for u in (a,c):
            put(u,70,i+1,u,74,j-1,'white_terracotta')
            put(u,72,i+2,u,73,j-2,'spruce_fence')
            put(u,75,i,u,75,j,tie)
        for v in (i,j):
            for m,n in zip(axes,axes[1:]):
                put(m+1,74,v,n-1,74,v,beam)
                for u in range(m+1,n):
                    if m==axes[1] and m+2<=u<=n-2:
                        continue
                    put(u,70,v,u,70,v,'spruce_planks')
                    edge = u in (m+1,n-1)
                    put(u,71,v,u,72,v,post if edge else 'light_gray_stained_glass_pane')
                    put(u,73,v,u,73,v,'spruce_fence')
        # 素木短梁承灰瓦卷脊，两坡收至双檩。依北组画意处理，上架无尺寸。
        for v in range(l-1,r+2):
            d = min(v-l,r-v)
            y = 76 + (d+1)//2
            tile = 'deepslate_tiles' if d%2==0 else 'deepslate_tile_slab'
            put(a-1,y,v,c+1,y,v,tile)
            if d>=1:
                put(a-1,y-1,v,c+1,y-1,v,beam if d in (1,3,5) else 'deepslate_tiles')
            if d>=3:
                for u in (a,c):
                    put(u,76,v,u,y-2,v,'white_terracotta')
                # 山墙内退半檩，不使抹灰露在瓦面。
                put(a-1,y-1,v,c+1,y-1,v,beam if d%2==0 else 'deepslate_tiles')
        for u in axes:
            put(u,75,l-1,u,75,r+1,tie)
        for u in (axes[1],axes[2]):
            put(u,73,(i+j)//2,u,73,(i+j)//2,'lantern[hanging=true]')

    rooms(True,(781,786,791,797),(1135,1137,1146,1148))
    # 横屋左右两窄间和东去短廊。西山一带倚坡收实。
    for x in (779,799):
        b.fill(x,69,1135,x+1 if x==779 else x-1,69,1148,'stone_bricks')
        b.fill(x,70,1135,x,75,1148,'white_terracotta')
        for z in (1135,1137,1146,1148):
            b.fill(x,70,z,x,75,z,post)
            b.fill(x,74,z,781 if x==779 else 797,74,z,'spruce_log[axis=x]')
        b.fill(x,72,1140,x,73,1143,'spruce_fence')
        for z in range(1134,1150):
            d = min(z-1135,1148-z)
            y = 76+(d+1)//2
            b.fill(x,75,z,x,y-1,z,'spruce_log[axis=z]')
            b.set(x,y,z,'deepslate_tiles' if d%2==0 else 'deepslate_tile_slab')
            if d>=2:
                b.fill(x+1 if x==779 else x-1,76,z,x+1 if x==779 else x-1,y-1,z,'spruce_log[axis=x]')
    for x in (781,797,799):
        b.fill(x,70,1141,x,73,1143,'air')
        b.fill(x,74,1141,x,74,1143,'dark_oak_log[axis=z]')
    b.fill(800,69,1137,802,69,1146,'stone_bricks')
    for z in (1137,1141,1146):
        b.fill(799,74,z,803,74,z,'spruce_log[axis=x]')
    b.fill(800,75,1137,802,75,1146,'deepslate_tiles')
    b.fill(800,76,1138,802,76,1145,'deepslate_tile_slab')
    b.fill(800,77,1141,802,77,1142,'deepslate_tile_slab')
    b.fill(800,76,1141,802,76,1142,'deepslate_tiles')
    b.set(801,73,1141,'lantern[hanging=true]')
    b.fill(787,69,1149,790,69,1149,'stone_brick_stairs[facing=north]')

    rooms(False,(1150,1156,1162,1168),(794,796,803,807))
    # 东列通廊。保持原北路两级低鞍，旧廊柱间用低檩过渡。
    b.fill(803,69,1150,807,69,1151,'air')
    for x in (803,807):
        b.fill(x,69,1150,x,70,1151,'polished_andesite')
        b.fill(x,74,1148,x,74,1149,'spruce_log[axis=z]')
    b.fill(804,69,1152,806,69,1152,'stone_brick_stairs[facing=south]')
    b.fill(804,69,1168,806,69,1168,'stone_brick_stairs[facing=north]')
    b.fill(808,69,1157,808,69,1159,'stone_brick_stairs[facing=west]')
    b.fill(803,75,1148,807,75,1149,'deepslate_tiles')
    b.fill(804,76,1148,806,76,1149,'deepslate_tile_slab')
    b.fill(797,69,1169,801,69,1169,'stone_brick_stairs[facing=north]')
    b.fill(798,70,1168,800,73,1168,'air')
    b.fill(798,74,1168,800,74,1168,'dark_oak_log[axis=x]')

    # 北组有书屋而未核各室用途。只在两处窗下拟靠几，通间不设固定围隔。
    b.fill(798,70,1151,800,70,1151,'spruce_slab[type=top]')
    for x in (797,801):
        b.set(x,70,1151,'dark_oak_planks')
    b.set(799,70,1153,'spruce_slab')
    b.fill(797,70,1164,797,70,1166,'spruce_slab')
    b.set(795,70,1145,'dark_oak_planks')
    b.fill(793,70,1145,794,70,1145,'spruce_slab[type=top]')
    b.set(792,70,1145,'dark_oak_planks')
    b.set(793,70,1143,'spruce_slab')
    # 柱旁折叶，低灯只照上廊台阶。两处灯的年代和原位未详。
    for x,side in ((787,'east'),(790,'west')):
        b.fill(x,71,1147,x,72,1147,'spruce_trapdoor[facing='+side+',open=true]')
    for z,side in ((1157,'south'),(1161,'north')):
        b.fill(802,71,z,802,72,z,'spruce_trapdoor[facing='+side+',open=true]')
    for x,z in ((791,1147),(806,1156),(806,1162)):
        b.set(x,73,z,'lantern[hanging=true]')


def _hengchun_east_return157(b):
    """恒春堂东山外。样1203的双线北折止于横墙，东院小框另在墙中。"""
    # 图59东梢后金柱间嵌扇，向两侧收。补棂心和上楣，不占北面门扇与过道。
    for x in (816,821):
        b.fill(x,72,1185,x,73,1185,'spruce_fence')
        b.set(x,74,1185,'dark_oak_planks')
    b.fill(817,74,1185,820,74,1185,'spruce_slab[type=top]')

    # 保留原东山踏跺和两条旧路。按贴墙廊解释晚图窄折，柱距、瓦脊推拟。
    # 北端只收到墙下，不复设方亭，不穿墙通往东院门。
    b.fill(826,68,1168,828,68,1175,'andesite')
    b.fill(825,73,1167,828,73,1167,'dark_oak_log[axis=x]')
    b.fill(829,73,1167,829,73,1181,'dark_oak_log[axis=z]')
    for z in (1169,1175,1181,1186):
        b.set(825,69,z,'polished_andesite')
        b.fill(825,70,z,825,73,z,'stripped_spruce_log')
        b.set(829,73,z,'dark_oak_log')
        b.fill(825,74,z,829,74,z,'spruce_log[axis=x]')
        for x,face in ((826,'west'),(828,'east')):
            b.set(x,73,z,'spruce_stairs[facing='+face+',half=top]')
    b.fill(825,74,1167,829,74,1167,'spruce_log[axis=x]')
    b.fill(825,74,1167,825,74,1181,'dark_oak_log[axis=z]')
    b.fill(829,74,1167,829,74,1186,'dark_oak_log[axis=z]')
    for z in (1181,1186):
        b.fill(823,74,z,828,74,z,'dark_oak_log[axis=x]')
    # 横腿搭接东山，纵腿西面开敞，墙头原有灰瓦仍露在东面。
    b.fill(825,75,1167,829,75,1186,'deepslate_tiles')
    b.fill(823,75,1181,824,75,1186,'deepslate_tiles')
    b.fill(824,75,1167,824,75,1179,'deepslate_tile_stairs[facing=east]')
    b.fill(830,75,1167,830,75,1186,'deepslate_tile_stairs[facing=west]')
    b.fill(823,75,1180,824,75,1180,'deepslate_tile_stairs[facing=south]')
    b.fill(823,75,1187,830,75,1187,'deepslate_tile_stairs[facing=north]')
    b.fill(826,76,1168,828,76,1185,'deepslate_tile_slab')
    b.fill(823,76,1182,828,76,1185,'deepslate_tile_slab')
    b.fill(827,76,1167,827,76,1184,'polished_deepslate')
    b.fill(823,76,1184,827,76,1184,'polished_deepslate')


def _peach_east_turn(b):
    """样026-001与1203东界小记。按一道院门解释，方亭旧址仍空。"""
    # 北面原横路穿到竹篱端，保留三格。中段小框与南折角并不相连。
    wall(b,847,69,1145,847,1147,height=4)
    b.fill(847,69,1156,847,73,1158,'air')
    # 剔除旧墙瓦沿，门头两面露出木枋。
    for x in (846,848):
        b.fill(x,72,1156,x,72,1158,'air')
    for z,face in ((1155,'north'),(1159,'south')):
        b.set(847,69,z,'polished_andesite')
        b.fill(847,70,z,847,72,z,'stripped_spruce_log')
        for x in (846,848):
            b.set(x,72,z,'spruce_stairs[facing='+face+',half=top]')
            b.set(x,73,z,'spruce_log[axis=x]')
    b.fill(847,73,1155,847,73,1159,'dark_oak_log[axis=z]')
    b.fill(847,74,1154,847,74,1160,'deepslate_tiles')
    b.fill(847,75,1154,847,75,1160,'deepslate_tile_slab')
    for x,face in ((846,'east'),(848,'west')):
        b.fill(x,73,1156,x,73,1158,'spruce_slab[type=top]')
        b.fill(x,74,1154,x,74,1160,'deepslate_tile_stairs[facing='+face+']')
    # 廊心三列仍同高。两侧踏步在原台口以内，不侵竹篱外纵路。
    for x,face in ((850,'east'),(854,'west')):
        b.fill(x,69,1156,x,69,1158,'stone_brick_stairs[facing='+face+']')
    # 以既有廊、东房穿口和桥头为锚。碎石小径及转向均为游戏接路。
    for x in (*range(821,850),*range(855,885)):
        dz = (1 if 828<=x<=836 else -1 if 862<=x<=867 else 0)
        for i in (-1,0,1):
            z=1157+dz+i
            stone='andesite' if not i or (x+3*i)%11 in (1,2,6) else 'coarse_dirt'
            if i and ((822<x<845 and (x+2*i)%13 in (0,1,8)) or (857<=x<=880 and (x-i)%9==1)):
                continue
            if 845<=x<=849 or x>=883 or x<=822:
                stone='polished_andesite' if x==847 else 'andesite'
            b.set(x,68,z,stone)
    # 桥东背水登岸，在东汊与外河间的干地转北。西止于桥桩以东。
    for z in range(1146,1162):
        l,r=(945,950) if z>=1159 else (948,950) if z>=1156 else (949,951)
        for x in range(l,r+1):
            edge=x in (l,r) or z==1161
            stone='andesite' if not edge or x==945 else ('tuff' if (x+z)%3 else 'coarse_dirt')
            b.set(x,68,z,stone)
    for x,z in ((947,1158),(948,1154),(948,1155),(951,1156),(951,1157),(947,1162)):
        b.set(x,68,z,'moss_block' if x<950 else 'coarse_dirt')
    _hengchun_east_return157(b)


def _bay_foot125(b):
    """武陵东湾。样1704与1203两岸各有小记，西横东近方，不连桥。"""
    from timber import _Frame, _roof

    # 西岸。样026-001图内东汊北岸山趾横框有两宽格，东边窄收。石笔分在框前和东北。
    # 旧桥落脚和旧路终点(949,69,1145)留原位，利用退进处安南踏口。
    b.land(941,1132,955,1141)
    b.land(948,1142,950,1144)
    b.fill(941,69,1132,955,69,1140,'stone_bricks')
    b.fill(941,69,1140,955,69,1140,'polished_andesite')
    b.fill(942,69,1133,951,69,1139,'spruce_planks')
    b.fill(942,70,1133,954,74,1139,'air')
    # 主屋与东边窄檐共覆，窄格不另题名。南面一格槛窗、一格敞口。
    for z in (1133,1139):
        b.fill(942,70,z,952,73,z,'white_terracotta')
        b.fill(942,70,z,952,70,z,'stone_bricks')
        b.fill(943,71,z,946,71,z,'stripped_spruce_log[axis=x]')
        b.fill(943,72,z,946,73,z,'light_gray_stained_glass_pane')
        b.fill(943,74,z,954,74,z,'dark_oak_log[axis=x]')
        for x in (942,947,952,955):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            b.set(x,74,z+(-1 if z==1133 else 1),'spruce_stairs[half=top,facing='+('south' if z==1133 else 'north')+']')
            b.fill(x,75,1132,x,75,1140,'dark_oak_log[axis=z]')
    for x in (942,952):
        b.fill(x,70,1134,x,73,1138,'light_gray_terracotta')
        b.fill(x,70,1134,x,70,1138,'stone_bricks')
        b.fill(x,74,1133,x,74,1139,'stripped_spruce_log[axis=z]')
    b.fill(948,70,1139,950,73,1139,'air')
    b.fill(951,70,1139,951,73,1139,'spruce_planks')
    b.fill(952,70,1135,952,73,1137,'air')
    b.fill(948,72,1133,951,73,1133,'light_gray_stained_glass_pane')
    b.fill(948,71,1133,951,71,1133,'stripped_spruce_log[axis=x]')
    b.fill(943,70,1134,943,70,1138,'spruce_stairs[facing=west]')
    b.fill(955,70,1134,955,70,1138,'spruce_fence')
    b.fill(955,74,1133,955,74,1139,'stripped_oak_log[axis=z]')
    for z in (1133,1139):
        b.fill(942,75,z,955,75,z,'stripped_spruce_log[axis=x]')
        # 直棂借窄木件意示，玻璃仅为透光。檐柱间留出通净宽三格的南口。
        b.fill(944,72,z,944,73,z,'spruce_fence')
        if z==1133:
            b.fill(950,72,z,950,73,z,'spruce_fence')
        for x,face in ((943,'west'),(946,'east'),(948,'west'),(951,'east')):
            b.set(x,74,z+(-1 if z==1133 else 1),'dark_oak_stairs[facing='+face+',half=top]')
    for z in (1134,1138):
        b.set(952,72,z,'stripped_spruce_log')
        b.set(952,73,z,'stripped_spruce_log')
        b.set(952,71,z,'stripped_spruce_log')
        b.set(955,73,z,'spruce_stairs[half=top,facing='+('north' if z==1134 else 'south')+']')
    b.fill(942,75,1136,955,75,1136,'stripped_spruce_log[axis=x]')
    for x in (945,950):
        b.set(x,74,1136,'lantern[hanging=true]')
    _roof(_Frame(b,948,1136,'s'),76,15,7,1,'gable','gray','service',[-6,-1,4,7])
    for x in (948,949,950,953,954):
        b.set(x,69,1141,'stone_brick_stairs[facing=north]')
        b.set(x,68,1142,'polished_andesite')
    b.fill(948,68,1143,950,68,1144,'andesite')
    b.fill(953,68,1143,954,68,1146,'andesite')
    b.set(952,68,1146,'andesite')
    # 前石两丛，后石一丛。石顶错开，阶下到旧桥头的空隙全留。
    for x,z,h in ((940,1141,1),(941,1142,2),(942,1142,3),(942,1143,1),
                  (943,1142,2),(943,1141,1),(944,1142,1),(945,1143,2),
                  (945,1142,1),(946,1143,1),(951,1142,1),(952,1142,2),
                  (952,1143,1),(955,1142,2),(956,1142,1),(956,1141,3),
                  (957,1141,1),(956,1140,2),(955,1131,2),(954,1131,1),
                  (953,1130,2),(954,1130,3),(955,1130,1)):
        b.set(x,68,z,'andesite')
        for k in range(h):
            b.set(x,69+k,z,('tuff','stone','andesite','cobblestone')[(x+z+k)%4])
        if (x+2*z)%3==0:
            b.set(x,69+h,z,'andesite_slab')

    # 东岸。588卷首309号框在背山朝水的凹口，按样1704近方轮廓作开敞小构。
    # 两面依阶而入，向水留低坐槛。柱距、色彩、攒尖与亭前山径均推拟。
    x,z=1095,1243
    pavilion(b,x,69,z,size=11,sides=4,tile='gray',base=2,h=7)
    for side in (-1,1):
        for i in (-4,-3,-2,2,3,4):
            b.set(x+4*side,71,z+i,'spruce_stairs[facing='+('east' if side>0 else 'west')+']')
        b.fill(x+side*5,72,z-4,x+side*5,72,z+4,'dark_oak_slab')
        for dz in (-5,5):
            # 角柱侧向空檐的木撑。
            b.set(x+side*4,75,z+dz,'spruce_stairs[facing='+('east' if side>0 else 'west')+',half=top]')
            b.set(x+side*5,75,z+(4 if dz>0 else -4),'spruce_stairs[facing='+('south' if dz>0 else 'north')+',half=top]')
    for dz in (-5,5):
        for dx in (-3,3):
            b.set(x+dx,75,z+dz,'lantern[hanging=true]')
    for dx in (-1,0,1):
        for dz in (-9,9):
            b.set(x+dx,68,z+dz,'andesite')
    # 西侧顺山嘴回到南踏口，山后不穿路，水边不设桥桩和直立驳墙。
    for j,l,r in ((1234,1091,1094),(1235,1088,1091),(1236,1087,1089),
                  (1237,1086,1087),(1244,1085,1086),(1248,1085,1086),
                  (1249,1086,1087),(1250,1087,1088),(1251,1088,1091),
                  (1252,1091,1094)):
        b.fill(l,68,j,r,68,j,'andesite')
    for j in range(1238,1249):
        b.set(1086,68,j,'coarse_dirt' if j in (1238,1241,1245,1247) else 'andesite')
    b.fill(1080,68,1244,1085,68,1244,'andesite')
    b.fill(1077,68,1243,1080,68,1243,'coarse_dirt')
    b.fill(1095,68,1253,1095,68,1255,'coarse_dirt')


def _peach_valley(b):
    _land(b, 263, 612, 282, 637)
    _land(b, 258, 578, 273, 611)
    _land(b, 262, 563, 288, 578)
    _path(b, (273, 645), (273, 615), (265, 609), (265, 574), (283, 574))
    _path(b, (270, 583), (282, 582), (290, 577))
    _whole_jade_court(b)
    _immortal_music(b)
    _hengchun_seats(b)
    _play_cloister(b)
    _peach_court_stones(b)
    # 北组桃花坞、三合小院、东出溪口。
    _peach_study(b)
    _peach_west_return(b)
    _hall(b, 283, 562, 21, 11, 3, 'garden', roof='juan')
    _hall(b, 282, 571, 31, 15, 5, 'garden', levels=2)
    _hall(b, 287, 577, 17, 11, 3, 'study', 'w', roof='gable')
    _path(b, (265,574), (270,574))
    _col(b, (277, 571), (277, 581), (286, 581))
    _gate(b, 290, 578, 'e')
    _water(b, 294, 574, 298, 583)
    _water(b, 296, 581, 300, 588)
    _water(b, 298, 585, 302, 590)
    _bridge(b, 292, 578, 300, 578, 5, 1)
    _path(b, (290, 578), (292, 578))
    _rock(b, 288, 588, 7, 221)
    _rock(b, 280, 604, 9, 222)
    _rock(b, 260, 616, 6, 223)
    # 东侧溪流转北。西侧山径与水道分行，洞窗处相望。
    _peach_pass(b)
    _peach_saddle(b)
    # 保留未移栽树的方位与种子。新房、叠石及步道重合处另作取舍。
    for u,v,seed in ((261,570,220),(278,562,223),(289,566,224),(255,588,225),
                     (255,601,226),(276,588,227),(281,590,228),(284,596,229),
                     (278,607,230),(260,627,232),(266,640,233),(280,640,234),
                     (283,634,235),(269,623,236),(277,623,237),(272,610,238)):
        _peach(b,u,v,seed)
    _peach_approach(b)
    _peach_lintels(b)
    _peach_throat(b)
    _peach_return_walk(b)
    _peach_southeast155(b)
    _peach_bays168(b)
    _peach_pool_edges183(b)
    _peach_east_turn(b)
    _bay_foot125(b)
    _point(b, '武陵春色', 273, 641)


def _stone_boat(b, u, v):
    """样 027-1 中横向水上建筑。石身西收，两折舱端，廊自南来。"""
    x, z = P(u, v)
    b.water(x - 26, z - 7, x + 26, z + 7)
    for i in range(-25, 26):
        r = min(6, 1 + (25 + i) // 2, 28 - i)
        b.fill(x + i, 61, z - r, x + i, 68, z + r, 'smooth_sandstone')
        b.fill(x + i, 68, z - r, x + i, 68, z + r, 'smooth_stone')
        for sign in (-1, 1):
            b.set(x + i, 69, z + sign * r, 'diorite_wall')
    hall(
        b,
        x + 7,
        69,
        z,
        33,
        9,
        bays=5,
        roof='juan',
        style='study',
        facing='s',
        base=1,
        h=7,
        overhang=2,
        interior=False,
    )
    b.fill(x - 10, 70, z - 1, x - 8, 73, z + 1, 'air')
# 舫西首削角。水面与水下保旧，临水两边用三皮挑石收为短折线。
    b.water(x - 27, z - 5, x - 26, z + 5)
    for i in range(10):
        a = x - 25 + i
        r = 1 + i // 2
        for y in range(66, 69):
            q = min(6, r + y - 65, 4 + i // 2)
            for s in (-1, 1):
                for j in range(r + 1, q + 1):
                    b.set(a, y, z + s * j, 'smooth_stone' if y == 68 else 'smooth_sandstone')
                if y == 68:
                    b.set(a, 69, z + s*r, 'air')
                    b.set(a, 69, z + s*q, 'diorite_wall')
    for j in (-1, 1):
        for d in (2, 4):
            b.set(x - 25 + d, 69, z + j*(3 + d//2), 'diorite_wall')
        b.set(x + 24, 69, z + j*3, 'diorite_wall')
        b.set(x + 22, 69, z + j*5, 'diorite_wall')
    b.fill(x - 25, 69, z - 3, x - 25, 69, z + 3, 'diorite_wall')
    # 样027-1舫西内框两折，样1203西段仍有分线。仅转译轮廓，不给各段定用途。
    # 西半敞开，南北看水，近西接廊处留开口。模型门槛沿用旧高。
    for i in range(-19, -9):
        a = x + i
        q = min(4, 1 + i + 19)
        b.fill(a, 68, z - q, a, 68, z + q, 'spruce_planks')
        for s in (-1, 1):
            c = z + s*q
            if i in (-19, -16, -12):
                b.fill(a, 69, c, a, 73, c, 'stripped_dark_oak_log')
            elif i < -16 or s < 0:
                b.set(a, 69, c, 'dark_oak_fence')
            if i < -16:
                b.set(a+1, 69, c, 'dark_oak_fence')
            b.set(a, 74, c, 'dark_oak_log[axis=x]')
            if i < -16:
                b.set(a + 1, 74, c, 'dark_oak_log[axis=z]')
        if i in (-19, -16, -12):
            b.fill(a, 74, z - q, a, 74, z + q, 'dark_oak_log[axis=z]')
    for i in range(-20, -9):
        a = x + i
        q = min(5, i + 22)
        for j in range(-q, q+1):
            k = min(q - abs(j), i + 20, 4)
            h = 75 + k // 2
            b.set(a, h, z + j, 'deepslate_tiles' if k % 2 else 'deepslate_tile_slab')
            if k >= 2 and k % 2 == 0:
                b.set(a, h - 1, z + j, 'deepslate_tiles')
    b.fill(x-15, 74, z, x-13, 74, z, 'dark_oak_log[axis=x]')
    b.set(x-14, 73, z, 'lantern[hanging=true]')
    # 舷边不下水。撤掉通用房屋生成的两路悬阶，舱侧改作临水长窗。
    for s in (-1, 1):
        b.fill(x+4, 69, z+s*6, x+10, 69, z+s*6, 'diorite_wall')
        b.fill(x+4, 70, z+s*4, x+10, 70, z+s*4, 'dark_oak_planks')
        for i in (5, 9):
            b.fill(x+i, 71, z+s*4, x+i, 73, z+s*4, 'stripped_spruce_log')
    b.fill(x+25, 69, z-2, x+25, 69, z+2, 'diorite_wall')
    b.fill(x - 16, 69, z + 6, x - 12, 69, z + 6, 'air')


def _shenxiu_seats(b):
    """样027-11-1西次间。真假门夹座，北炕与西梢宝座床不混为一处。"""
    # 炕身只在正中三间，沿窗后缘压窄靠板，留出其南的两条场路。
    b.fill(1035,71,767,1053,71,768,'smooth_sandstone')
    b.fill(1035,72,767,1053,72,768,'yellow_carpet')
    for x0,x1 in ((1035,1040),(1042,1046),(1048,1053)):
        b.fill(x0,72,767,x1,72,767,'mangrove_slab')
    # 图上的西座只往看席挑出约两格。北开真门，南做同高假门，方向沿用旧推定。
    b.fill(1034,71,767,1034,76,777,'stripped_spruce_wood')
    b.fill(1034,77,767,1034,77,777,'dark_oak_log[axis=z]')
    for z in (769,774):
        b.fill(1034,71,z,1034,73,z+2,'stripped_dark_oak_log')
        b.fill(1034,74,z,1034,74,z+2,'stripped_mangrove_log[axis=z]')
        b.fill(1034,75,z,1034,75,z+2,'warped_fence')
    b.fill(1034,71,769,1034,73,770,'air')
    b.fill(1034,71,775,1034,73,776,'mangrove_planks')
    b.fill(1035,71,775,1035,73,776,'spruce_trapdoor[facing=east,open=true]')
    b.fill(1034,72,772,1034,75,774,'red_terracotta')
    b.fill(1034,73,773,1034,74,773,'yellow_terracotta')
    b.fill(1035,71,772,1036,71,774,'dark_oak_planks')
    b.fill(1035,72,772,1035,72,774,'birch_stairs[facing=west]')
    for z in (772,774):
        b.set(1036,72,z,'spruce_slab')
    b.set(1036,72,773,'yellow_carpet')
    # 两端灯只作看清内檐的补光。真假门均不装题字或活动构件。
    for z in (770,776):
        b.set(1036,76,z,'stripped_spruce_log[axis=x]')
        b.fill(1034,77,z,1036,77,z,'stripped_spruce_log[axis=x]')
        b.set(1036,75,z,'lantern[hanging=true]')


def _shenxiu_backstage139(b):
    """只补样027-11-1后抱厦东梢。底样与贴样分层，保留天幕两场门与既有梯步。"""
    post = 'stripped_dark_oak_log'
    beam = 'stripped_dark_oak_log[axis=x]'
    # 梯前圆窗两边的短框。东门到梯脚，西门收入高步下，非并排两梯。
    for x, face in ((1056, 'east'), (1060, 'west')):
        b.set(x, 73, 769, 'dark_oak_stairs[half=top,facing=' + face + ']')
    b.fill(1056, 71, 767, 1056, 72, 768, 'air')
    b.fill(1056, 73, 767, 1056, 73, 768, 'dark_oak_log[axis=z]')
    # 床北、南两线在背道处均见小框，作短门楣，不安门扇。小廊西口弧笔只收上牙。
    for z in (771, 774):
        b.fill(1059, 71, z, 1059, 73, z, post)
        b.fill(1060, 74, z, 1061, 74, z, beam)
        b.set(1055, 73, z, 'dark_oak_stairs[half=top,facing=west]')
        for x, face in ((1060, 'west'), (1061, 'east')):
            b.set(x, 73, z, 'spruce_stairs[half=top,facing=' + face + ']')
        # 底样方点收在床角。下床侧板不照搬楼上八方罩旁的两扇方窗。
        b.fill(1058, 72, z, 1058, 73, z, 'spruce_planks')
        b.fill(1057, 74, z, 1059, 74, z, beam)
    for z in (772, 773):
        b.set(1056, 71, z, 'dark_oak_stairs[facing=east,half=top]')
        b.set(1056, 73, z, 'dark_oak_slab[type=top]')
        b.set(1059, 72, z, 'stripped_birch_wood')
        b.set(1059, 73, z, 'stripped_spruce_log[axis=z]')
    # 贴样北窗内梯眼见折线和方点。东南两边推作低栏，西头两格出梯。
    # 护板只占梯眼这侧的十六分之三格，板南仍能横走到东北小格。
    b.fill(1057, 75, 769, 1059, 75, 769, 'mangrove_trapdoor[facing=south,open=true]')
    b.set(1060, 75, 768, 'mangrove_trapdoor[facing=east,open=true]')
    b.set(1060, 75, 767, post)
    b.fill(1057, 74, 769, 1060, 74, 769, beam)
    b.fill(1060, 74, 767, 1060, 74, 768, 'stripped_dark_oak_log[axis=z]')
    # 上床靠东窗。依下层窗棂续两亮，在楼面收槛，不另凿东门。
    b.fill(1062, 75, 771, 1062, 75, 773, 'warped_planks')
    b.set(1062, 76, 772, 'stripped_warped_stem')
    for z in (771, 773):
        b.set(1062, 76, z, 'white_stained_glass_pane')
    # 低靠、床沿、罩口斜角和灯位属造型取舍。梁下原灯压住床面，改挂侧枋。
    b.set(1060, 77, 772, 'air')
    for z in (772, 773):
        b.set(1059, 75, z, 'dark_oak_stairs[half=top,facing=east]')
        b.set(1061, 76, z, 'warped_stairs[facing=east]')
        b.set(1057, 77, z, 'spruce_slab[type=top]')
    for z, face in ((771, 'south'), (774, 'north')):
        b.set(1057, 76, z, 'dark_oak_trapdoor[half=bottom,open=true,facing=' + face + ']')
        b.set(1060, 76, z, 'dark_oak_slab')
        b.set(1061, 76, z, 'dark_oak_slab')
        b.fill(1058, 78, z, 1061, 78, z, beam)
    b.set(1058, 77, 774, 'lantern[hanging=true]')


def _shenxiu_wings(b):
    """后抱厦东梢。图54底样的梯隔、下层床后夹道和贴样的楼上小廊。"""
    panel='stripped_spruce_wood'
    light='white_stained_glass_pane'
    b.fill(1055,74,767,1061,74,776,'spruce_planks')
    # 梯前一处圆光窗，两端分别进小门。两门净地与下层床后的夹道都避开场门。
    b.fill(1057,71,769,1059,73,769,panel)
    b.fill(1057,72,769,1059,72,769,'light_blue_stained_glass')
    b.fill(1058,71,769,1058,73,769,'light_blue_stained_glass')
    for i,face in ((1057,'west'),(1059,'east')):
        for h,half in ((71,'bottom'),(73,'top')):
            b.set(i,h,769,'spruce_stairs[half='+half+',facing='+face+']')
    for x in (1055,1061):
        b.set(x,73,769,'dark_oak_stairs[half=top,facing='+('west' if x==1055 else 'east')+']')
    for k in range(4):
        i=1059-k
        b.fill(i,71,767,i,71+k,768,'dark_oak_planks')
        b.fill(i,71+k,767,i,71+k,768,'spruce_stairs[facing=west]')
        if k<3:
            b.fill(i,72+k,767,i,74,768,'air')
    # 圆光罩床与背板。床后留两格净道，不将两侧短线解释为满架书。
    b.fill(1056,71,771,1059,71,774,'dark_oak_planks')
    b.fill(1057,72,772,1058,72,773,'green_carpet')
    b.fill(1059,72,771,1059,73,774,panel)
    for z,face in ((771,'north'),(774,'south')):
        b.fill(1056,72,z,1058,73,z,panel)
        b.set(1058,72,z,light)
        b.set(1056,72,z,'dark_oak_stairs[facing='+face+']')
        b.set(1056,73,z,'dark_oak_stairs[half=top,facing='+face+']')
    # 东南小门通廊，墙内一线保留回身。门位据局部详记，总述另称对外无门。
    b.fill(1055,71,777,1061,76,777,panel)
    b.fill(1056,72,777,1060,73,777,light)
    # 借楼板下的空位支两盏灯。两盏均不在场门内，位置只为暗处游览。
    for x in (1055,1061):
        b.set(x,73,773,'lantern[hanging=true]')
    # 贴样上层。床移东，开八方罩，两侧方窗。天幕与罩间可穿两道削角小门。
    for z in (770,775):
        b.fill(1057,75,z,1061,77,z,panel)
        # 贴样两侧各一短窗，紧靠八方罩，两方点落在窗东。断面和木色推拟。
        b.fill(1057,75,z,1057,77,z,'stripped_dark_oak_log')
        b.set(1058,76,z,light)
        b.fill(1059,75,z,1059,77,z,'stripped_spruce_log')
        b.fill(1057,77,z,1059,77,z,'stripped_dark_oak_log[axis=x]')
        b.set(1055,77,z,'dark_oak_stairs[half=top,facing=west]')
        b.set(1056,77,z,'dark_oak_stairs[half=top,facing=east]')
    b.fill(1059,75,771,1061,75,774,'dark_oak_planks')
    b.fill(1059,76,771,1061,76,774,'green_carpet')
    b.fill(1061,76,772,1061,76,773,'cyan_wool')
    for z,face in ((771,'north'),(774,'south')):
        b.set(1057,75,z,'spruce_stairs[facing='+face+']')
        b.set(1057,77,z,'spruce_stairs[facing='+face+',half=top]')
        b.set(1057,76,z,'air')
    b.fill(1057,78,770,1057,78,775,'stripped_dark_oak_log[axis=z]')
    b.fill(1057,77,772,1057,77,773,'air')
    b.set(1060,78,772,'stripped_dark_oak_log[axis=x]')
    b.set(1060,77,772,'lantern[hanging=true]')
    for z in (769,776):
        b.fill(1054,78,z,1056,78,z,'stripped_dark_oak_log[axis=x]')
        b.set(1056,77,z,'lantern[hanging=true]')


def _shenxiu_screens168(b):
    """样027-11-1底样。只收西座板墙和东梢床后至小门，不动两道场门、罩口与台面。"""
    sill = 'stripped_dark_oak_log[axis=z]'
    stile = 'stripped_dark_oak_log'
    lintel = 'stripped_mangrove_log[axis=z]'
    # 西缝的两竖框夹座。北通南闭仍属旧拟。共用同宽的门楣，两亮均止于竖边。
    for z in (769, 775):
        b.fill(1034,70,z,1034,70,z+1,sill)
        for j in (z-1,z+2):
            b.fill(1034,71,j,1034,75,j,stile)
        b.fill(1034,74,z-1,1034,74,z+2,lintel)
    # 夹座板心，靠背与扶手不动。假门仍有实板封背，只在看席一面用深木区分门心。
    b.fill(1034,73,772,1034,73,773,'yellow_terracotta')
    b.set(1034,74,773,'red_terracotta')
    b.fill(1034,76,768,1034,76,777,sill)
    for z in (775,776):
        b.set(1035,72,z,'dark_oak_trapdoor[open=true,facing=east]')

    # 两短框下的平木限。收去原通用铺地横穿南小间的一段，床后窄道两头不立扇。
    for z in (771,774):
        b.fill(1060,70,z,1061,70,z,'stripped_spruce_log[axis=x]')
    b.fill(1055,70,776,1061,70,776,'stone_bricks')
    # 东南小门在东山。接原红柱，槛不抬高。上层板壁顶的通缝分两段收至原横梁、红柱。
    b.fill(1062,70,775,1062,70,776,sill)
    b.fill(1062,72,774,1062,75,774,stile)
    b.fill(1062,74,774,1062,74,776,sill)
    b.set(1056,77,777,'dark_oak_log[axis=x]')
    b.fill(1058,77,777,1061,77,777,'dark_oak_log[axis=x]')
    # 沿用旧内隔采光口。上下合槛、当中收一挺，分格与色材为复原处理。
    b.fill(1055,74,777,1061,74,777,'stripped_dark_oak_log[axis=x]')
    b.fill(1056,71,777,1060,71,777,'dark_oak_planks')
    b.fill(1058,72,777,1058,73,777,'stripped_warped_stem')


def _shenxiu_theatre(b):
    """同一地坪内，以东次间的两缝分别立栏杆罩和天幕。样027-11-1，图54。"""
    # 与前卷接缝处保留原金柱和支摘窗。撤旧山墙在室内的悬边，通梁另接。
    for x in range(1034,1062):
        for z in range(767,777):
            for y in range(71,77):
                if b.get(x,y,z) is not None:
                    b.set(x,y,z,'air')
    b.fill(1035,70,769,1053,70,776,'smooth_stone')
    _shenxiu_seats(b)
    _shenxiu_wings(b)
    _shenxiu_backstage139(b)
    zbeam='stripped_dark_oak_log[axis=z]'
    # 两端大框与中部两处短垂头对应图中的四点。栏形取横罩，北、南各留边路。
    b.fill(1047,77,767,1047,77,778,zbeam)
    b.fill(1047,70,769,1047,70,777,zbeam)
    b.fill(1047,76,772,1047,76,774,'warped_fence')
    for z,d,face in ((769,1,'north'),(777,-1,'south')):
        b.fill(1047,71,z,1047,76,z,'stripped_mangrove_log')
        b.set(1047,71,z,'dark_oak_planks')
        b.set(1047,75,z,'dark_prismarine')
        b.fill(1047,76,z,1047,76,z+2*d,'warped_fence')
        b.set(1047,76,z+2*d,'stripped_mangrove_log')
        b.set(1047,75,z+2*d,'mangrove_fence')
        b.set(1047,70,z+2*d,'dark_oak_planks')
        b.set(1047,75,z+d,'spruce_stairs[half=top,facing='+face+']')
        b.fill(1048,77,z,1053,77,z,'stripped_dark_oak_log[axis=x]')
        b.fill(1048,76,z,1053,76,z,'dark_oak_fence')
        b.set(1050,76,z,'stripped_dark_oak_log[axis=x]')
        b.set(1050,75,z,'lantern[hanging=true]')
    # 东缝夹两门，天幕素面。上下场方向无定证。场门上方各留圆光，削角包边。
    b.fill(1054,71,767,1054,77,777,'stripped_dark_oak_log')
    b.fill(1054,71,772,1054,73,774,'smooth_sandstone')
    b.fill(1054,71,773,1054,73,773,'white_terracotta')
    b.fill(1054,74,769,1054,74,777,'stripped_mangrove_log[axis=z]')
    b.fill(1054,74,772,1054,74,774,'dark_prismarine')
    b.fill(1054,75,772,1054,77,774,'stripped_spruce_wood')
    b.fill(1054,78,768,1054,78,777,zbeam)
    for center,d in ((770,1),(776,-1)):
        b.fill(1054,71,center,1054,73,center+d,'air')
        b.set(1054,73,center,'dark_oak_stairs[half=top,facing='+('north' if d==1 else 'south')+']')
        b.fill(1054,75,center,1054,77,center,'light_blue_stained_glass')
        b.fill(1054,76,center-1,1054,76,center+1,'light_blue_stained_glass')
        for side,face in ((-1,'north'),(1,'south')):
            b.set(1054,75,center+side,'spruce_stairs[facing='+face+']')
            b.set(1054,77,center+side,'spruce_stairs[half=top,facing='+face+']')


def _rear_playhouse(b, x, z):
    """样027-11-1底、贴样。后抱厦东为戏、西为看。两梢的楼面各自独立。"""
    def put(i, h, j, block):
        b.set(x + i, h, z + j, block)

    def box(i, h, j, u, k, v, block):
        b.fill(x + i, h, z + j, x + u, k, z + v, block)

    post = 'stripped_dark_oak_log'
    beam = 'stripped_dark_oak_log[axis=z]'
    wood = 'dark_oak_planks'
    panel = 'stripped_spruce_wood'
    light = 'white_stained_glass_pane'
    grille = 'warped_fence'

    # 去重合的步檐槛墙，保留上面的梁枋。三间后用支摘窗隔断，侧边入内。
    box(-10, 71, -13, 10, 75, -13, 'air')
    box(-10, 70, -13, 10, 70, -11, 'smooth_stone')
    box(-4, 71, -9, 4, 71, -9, wood)
    for i in range(-4, 5):
        box(i, 72, -9, i, 76, -9, post if i in (-4, 4) else light)
        if -4 < i < 4:
            put(i, 74, -9, 'spruce_planks')
            put(i, 76, -9, grille)
    # 东梢与看席在三卷接合后由 _shenxiu_theatre 一起安设。
    # 图54西梢底样。西靠的长框与南面小梯房相接，北半歇息处不横压真门。
    # 上层南窗下一线仍封槛，北隔扇夹方窗，楼边与梯井各自收头。
    box(-17, 74, -17, -11, 74, -13, 'spruce_planks')
    box(-17, 71, -21, -16, 71, -19, wood)
    box(-17, 72, -21, -17, 72, -19, 'spruce_stairs[facing=west]')
    box(-16, 72, -21, -16, 72, -19, 'green_carpet')
    box(-17, 71, -18, -15, 74, -18, panel)
    box(-17, 75, -18, -15, 76, -18, 'dark_oak_fence')
    box(-17, 74, -18, -15, 74, -18, 'stripped_dark_oak_log[axis=x]')
    box(-14, 71, -17, -14, 73, -15, panel)
    put(-14, 72, -16, light)
    box(-17, 71, -13, -11, 73, -13, wood)
    box(-14, 71, -13, -13, 73, -13, 'air')
    for i in (-15, -12):
        box(i, 72, -13, i, 73, -13, light)
        put(i, 74, -13, 'stripped_mangrove_log[axis=x]')
    # 底样西侧短梯横向密线，贴样梯口作转角。以北上两踏、转西两踏表意。
    # 转台在北端，顶步向南出。四级和单列宽是方块取舍，不把短线数当原级数。
    box(-17, 71, -17, -15, 72, -17, wood)
    box(-17, 73, -17, -15, 74, -17, 'air')
    box(-15, 72, -16, -15, 74, -15, 'air')
    put(-15, 71, -15, 'spruce_stairs[facing=north]')
    put(-15, 71, -16, wood)
    put(-15, 72, -16, 'spruce_stairs[facing=north]')
    put(-16, 73, -17, 'spruce_stairs[facing=west]')
    put(-17, 73, -17, wood)
    put(-17, 74, -17, 'spruce_stairs[facing=west]')
    box(-16, 75, -16, -16, 75, -15, 'dark_oak_fence')
    box(-14, 75, -16, -14, 75, -15, 'dark_oak_fence')
    box(-14, 75, -17, -11, 77, -17, panel)
    box(-14, 75, -17, -13, 76, -17, grille)
    put(-12, 76, -17, light)
    put(-14, 76, -17, light)
    box(-17, 75, -13, -11, 75, -13, wood)
    box(-17, 76, -13, -11, 76, -13, light)
    # 梁下与梯侧各补一灯供夜行，不据此还原原灯数和灯式。
    put(-16, 77, -16, 'lantern[hanging=true]')
    put(-16, 73, -15, 'lantern[hanging=true]')
    put(-11, 76, -20, 'lantern[hanging=true]')


def _shenxiulou(b, x, z):
    """正宇东两间。图54第三张贴样用三面楼板围出通高空间。"""
    def put(i, h, j, block):
        b.set(x + i, h, z + j, block)

    def box(i, h, j, u, k, v, block):
        b.fill(x + i, h, z + j, x + u, k, z + v, block)

    wood = 'dark_oak_planks'
    board = 'stripped_spruce_wood'
    post = 'stripped_dark_oak_log'
    rail = 'dark_oak_fence'
    glass = 'white_stained_glass_pane'
    screen = 'green_stained_glass_pane'
    # 槛窗八扇。沿用原山面柱位，槛墙、腰枋及上部采光分层。
    for j in range(-7, 8):
        if j % 2:
            put(36, 72, j, wood)
            box(36, 73, j, 36, 74, j, glass)
            put(36, 75, j, 'stripped_dark_oak_log[axis=z]')
            box(36, 76, j, 36, 77, j, glass)
        elif j not in (-4, 0, 4):
            box(36, 72, j, 36, 77, j, post)
    # 西缝下层前后板墙、中列碧纱。留南端与正宇东次间相通。
    box(20, 71, -8, 20, 78, 7, board)
    for j in (-8, -4, 2, 7):
        box(20, 71, j, 20, 78, j, post)
    box(20, 71, 4, 20, 73, 5, 'air')
    box(20, 71, -3, 20, 71, 1, wood)
    box(20, 72, -3, 20, 73, 1, screen)
    box(20, 74, -3, 20, 74, 1, 'warped_fence')
    box(20, 75, -8, 20, 75, 7, 'stripped_dark_oak_log[axis=z]')
    # 楼下东缝作二门、槛窗与板壁。前后两个歇坐处均另留通室。
    box(28, 71, -8, 28, 74, 7, board)
    for j in (-6, 4):
        box(28, 71, j, 28, 73, j + 1, 'air')
    box(28, 72, -3, 28, 73, 1, glass)
    for j in (-4, 2):
        box(23, 71, j, 27, 74, j, wood)
        box(24, 72, j, 26, 73, j, screen if j == -4 else glass)
        box(23 if j == -4 else 21, 74, j, 27, 74, j, 'stripped_dark_oak_log[axis=x]')
        box(29, 71, j, 35, 74, j, board)
        # 尽间南北两道罩分间，沿东侧留窄过道。
        box(32, 71, j, 34, 73, j, 'air')
        for i, face in ((32, 'west'), (34, 'east')):
            put(i, 73, j, 'dark_oak_stairs[facing=' + face + ',half=top]')
        box(30, 72, j, 30, 73, j, glass)
    box(24, 71, -8, 26, 71, -6, wood)
    box(24, 72, -8, 26, 72, -6, 'green_carpet')
    box(24, 72, -8, 26, 72, -8, 'spruce_stairs[facing=north]')
    box(29, 71, -2, 30, 71, 0, wood)
    box(29, 72, -2, 30, 72, 0, 'cyan_carpet')
    box(31, 71, -3, 31, 74, 1, post)
    box(31, 71, -2, 31, 73, 0, 'air')
    for j, face in ((-2, 'north'), (0, 'south')):
        put(31, 71, j, 'spruce_stairs[facing=' + face + ']')
        put(31, 73, j, 'spruce_stairs[facing=' + face + ',half=top]')

    # 楼板只伸至通高处的北、东、南三面，栏外留一整间视深。
    for j, end in ((-8, -4), (2, 7)):
        box(21, 75, j, 35, 75, end, 'spruce_planks')
    box(27, 75, -3, 35, 75, 1, 'spruce_planks')
    for j in (-4, 2):
        box(21, 75, j, 27, 75, j, 'stripped_dark_oak_log[axis=x]')
        box(21, 76, j, 27, 76, j, rail)
        box(21, 78, j, 28, 78, j, 'stripped_dark_oak_log[axis=x]')
        for i in (23, 27):
            box(i, 71, j, i, 77, j, 'stripped_mangrove_log')
            put(i, 75, j, 'stripped_dark_oak_log[axis=x]')
    box(27, 75, -3, 27, 75, 1, 'stripped_dark_oak_log[axis=z]')
    box(27, 76, -3, 27, 76, 1, rail)
    # 贴样北端梯位在宝座床西。人在台阶上方有足够净空，顶步向东横出。
    for k in range(5):
        j = -4 - k
        box(21, 71, j, 22, 71 + k, j, wood)
        box(21, 71 + k, j, 22, 71 + k, j, 'spruce_stairs[facing=north]')
        if 0 < k < 4:
            box(21, 72 + k, j, 22, 75, j, 'air')
    box(23, 76, -6, 23, 76, -5, rail)
    # 底样北端所画小隔间、南端两道短隔，与中段靠西的床分开。
    # 东尽间北隔窄于南面，过道由板墙南口折入。两隔之间仍能到东山槛窗。
    # 底样尽间北道有弧线，南道无。圆光罩下添两弧脚，中口让行，南道留直口。
    for i, face in ((32, 'west'), (34, 'east')):
        put(i, 71, -4, 'dark_oak_stairs[facing=' + face + ']')
        put(i, 73, 2, 'air')
    box(31, 71, -8, 31, 74, -6, board)
    put(31, 72, -6, glass)
    put(31, 74, -5, 'stripped_dark_oak_log[axis=z]')
    box(32, 71, -8, 35, 71, -7, wood)
    box(32, 72, -8, 35, 72, -8, 'spruce_stairs[facing=north]')
    box(32, 72, -7, 35, 72, -7, 'green_carpet')
    for i in (32, 35):
        box(i, 71, -6, i, 73, -6, post)
        put(i, 72, -6, glass)
    box(32, 74, -6, 35, 74, -6, 'stripped_dark_oak_log[axis=x]')
    for i,face in ((33,'west'), (34,'east')):
        put(i, 73, -6, 'spruce_stairs[half=top,facing=' + face + ']')
    box(31, 71, 4, 31, 74, 5, board)
    box(31, 74, 3, 31, 74, 6, 'stripped_dark_oak_log[axis=z]')
    # 贴样楼上，北、南两排方点与临空的两排对应。上部用短柱和梁，西头避让梯眼。
    # 梯西侧仍贴墙，梯宽放至两格。楼上临空三面连走，栏外不铺楼板。
    for j in (-6, 4):
        box(23, 78, j, 30, 78, j, 'stripped_dark_oak_log[axis=x]')
        for i in (23,26,28,30):
            box(i, 76, j, i, 77, j, post)
            put(i, 75, j, 'stripped_dark_oak_log[axis=x]')
        box(30, 78, min(j,0), 30, 78, max(j,0), 'stripped_dark_oak_log[axis=z]')
    for j in (-4,2):
        box(28, 78, j, 35, 78, j, 'stripped_dark_oak_log[axis=x]')
        put(30, 76, j, post)
        put(30, 77, j, post)
    # 折入北侧的两床。照图上较大的三处围合放坐床，小格和圆点不逐个当床。
    box(24, 76, -8, 26, 76, -8, wood)
    box(24, 77, -8, 26, 77, -8, 'spruce_stairs[facing=north]')
    box(25, 76, -7, 26, 76, -7, wood)
    box(25, 77, -7, 26, 77, -7, 'green_carpet')
    put(25, 76, -6, wood)
    put(25, 77, -6, glass)
    box(27, 76, -8, 27, 77, -7, board)
    box(27, 78, -8, 27, 78, -6, 'stripped_dark_oak_log[axis=z]')
    box(32, 76, -8, 32, 78, -6, board)
    put(32, 77, -6, glass)
    box(33, 76, -8, 35, 76, -7, wood)
    box(33, 77, -8, 35, 77, -8, 'spruce_stairs[facing=north]')
    box(33, 77, -7, 35, 77, -7, 'cyan_carpet')
    box(33, 78, -6, 35, 78, -6, 'stripped_dark_oak_log[axis=x]')
    # 东缘三段。移床隔东一格，北、南各留方亮，西侧宽道贯通。
    for j in (-4, 2):
        box(32, 76, j, 35, 77, j, board)
        box(33, 77, j, 34, 77, j, glass)
    for j in (-3, 1):
        box(32, 76, j, 32, 78, j, post)
    box(32, 78, -3, 32, 78, 1, 'stripped_dark_oak_log[axis=z]')
    for j, face in ((-2,'north'),(0,'south')):
        put(32, 78, j, 'spruce_stairs[half=top,facing=' + face + ']')
    box(34, 76, -3, 35, 76, 1, wood)
    box(34, 77, -3, 35, 77, 1, 'green_carpet')
    box(35, 77, -2, 35, 77, 0, 'cyan_wool')
    # 贴样东墙居中有两段弧笔，只在原槛窗上部表现弧棂，不认作出门。
    box(36, 76, -3, 36, 76, 1, 'warped_planks')
    box(36, 77, -3, 36, 78, 1, glass)
    box(36, 77, -1, 36, 78, -1, 'stripped_warped_stem')
    for j,face in ((-3,'north'), (1,'south')):
        put(36, 77, j, 'warped_stairs[facing=' + face + ']')
        put(36, 78, j, 'warped_stairs[half=top,facing=' + face + ']')
    # 东南贴样小矩形与图194低案相应。尺度和器用留拟。
    box(32, 76, 6, 34, 76, 6, 'dark_oak_slab[type=top]')
    for i in (32,34):
        put(i, 76, 6, wood)
    for j in (-5, 3):
        put(28, 78, j, 'lantern[hanging=true]')
    for i, j in ((25, 4), (33, -6)):
        put(i, 74, j, 'lantern[hanging=true]')
    box(35, 78, 2, 35, 78, 5, 'stripped_dark_oak_log[axis=z]')
    put(35, 77, 5, 'lantern[hanging=true]')
    # 据乾隆十二年裱作引文知有塔及其后板墙。位置从图194和图54释读，
    # 仅以素色小塔示意上下两层相通的高度，层数、样式、晚期存否均待考。
    box(23, 71, -2, 25, 71, 0, 'dark_oak_planks')
    box(23, 72, -2, 25, 72, 0, 'smooth_quartz_slab')
    box(24, 72, -1, 24, 76, -1, 'chiseled_quartz_block')
    for i, j, face in ((23, -1, 'east'), (25, -1, 'west'), (24, -2, 'south'), (24, 0, 'north')):
        put(i, 72, j, 'quartz_stairs[facing=' + face + ']')
        put(i, 74, j, 'smooth_quartz_stairs[facing=' + face + ']')
    put(24, 75, -1, 'cut_sandstone')
    put(24, 77, -1, 'sandstone_wall')
    put(24, 78, -1, 'birch_fence')


def _shenxiu_rest(b, x, z):
    """西梢、尽两间。图54北面两床同靠后檐，外窗与床之间隔出过道。"""
    def box(i, h, j, u, k, v, block):
        b.fill(x + i, h, z + j, x + u, k, z + v, block)

    # 东缝碧纱橱六扇。屏背靠南北板墙，中部留过口。
    box(-20, 71, -8, -20, 77, 7, 'stripped_spruce_wood')
    box(-20, 71, -3, -20, 75, 2, 'air')
    for j in (-3, -2, 1, 2):
        box(-20, 71, j, -20, 71, j, 'dark_oak_planks')
        box(-20, 72, j, -20, 75, j, 'green_stained_glass_pane')
    box(-20, 76, -3, -20, 76, 2, 'warped_fence')
    for j in (-6, 5):
        box(-20, 71, j - 1, -20, 71, j + 1, 'dark_oak_planks')
        box(-20, 72, j - 1, -20, 74, j + 1, 'white_terracotta')
    # 两床之间隔断，后方与外窗之间留两格。方窗外的回道不堵死。
    box(-28, 71, -8, -28, 76, -4, 'stripped_dark_oak_log')
    box(-35, 71, -4, -21, 76, -4, 'dark_oak_planks')
    for i in (-32, -24):
        box(i - 2, 71, -6, i + 2, 75, -6, 'stripped_spruce_wood')
        box(i - 1, 73, -6, i + 1, 74, -6, 'white_stained_glass_pane')
        box(i - 2, 71, -5, i + 2, 71, -4, 'dark_oak_planks')
        box(i - 1, 72, -5, i + 1, 72, -5, 'spruce_stairs[facing=north]')
        box(i - 2, 72, -4, i + 2, 75, -4, 'air')
        box(i - 1, 72, -4, i + 1, 72, -4, 'green_carpet')
        for d in (-2, 2):
            box(i + d, 72, -5, i + d, 75, -4, 'stripped_dark_oak_log')
        box(i - 2, 75, -4, i + 2, 75, -4, 'stripped_mangrove_log[axis=x]')
        box(i - 1, 76, -4, i + 1, 76, -4, 'warped_fence')
        for d, face in ((-1, 'west'), (1, 'east')):
            b.set(x + i + d, 74, z - 4, 'spruce_stairs[half=top,facing=' + face + ']')
    for i in (-35, -21):
        box(i, 71, -4, i, 74, -4, 'air')
    # 前部的落地罩透空，沿西山墙与东侧两段可穿行。
    for i in (-35, -28, -21):
        box(i, 71, 3, i, 76, 3, 'stripped_dark_oak_log')
    box(-35, 76, 3, -21, 76, 3, 'stripped_dark_oak_log[axis=x]')
    # 檐下补光，不据此推定原有灯数。
    for i in (-32, -24):
        b.set(x + i, 75, z + 2, 'stripped_dark_oak_log[axis=z]')
        b.set(x + i, 76, z + 2, 'stripped_dark_oak_log[axis=z]')
        b.set(x + i, 74, z + 2, 'lantern[hanging=true]')
    for i in (-34, -27):
        box(i, 75, 3, i + 5, 75, 3, 'dark_oak_fence')
        for d, face in ((0, 'west'), (5, 'east')):
            b.set(x + i + d, 74, z + 3, 'spruce_stairs[facing=' + face + ',half=top]')


def _puji_approach(b):
    """样1196黄绿水色南北相接，样027-1两条横线过水。短房前西岸经桥通东岸。"""
    # 以短房前原路和东岸原路为两端，按图收束水口。堍岸坡面和铺路是推拟。
    for z in range(966, 1016):
        r = min(1145, 1130 + z - 966, 1145 - max(0, z - 1004) ** 2 // 6)
        l = 1103 + abs(z - 982) // 3 + max(0, z - 1003) ** 2 // 9
        edge = min(68, 66 + max(0, 971 - z))
        if z > 977:
            r -= max(0, 3 - abs(z - 990) // 2)
        for j in range(3):
            if l + 2 * j <= r - j:
                b.land(l + 2 * j, z, r - j, z, min(68, edge + j, 66 + 1015 - z))
    # 桥头垒石间露土坡，东堍随东岸来路逐行放宽，避免留下旧桥的独立挑头。
    for z in range(993, 1006):
        gap = abs(1000 - z)
        b.land(1163 + gap // 5, z, 1172 + (z - 993) // 2, z, 66)
        b.land(1164 + gap // 4, z, 1171 + (z - 993) // 2, z, 67)
        if gap <= 5:
            b.land(1165, z, 1170 + (z - 993) // 2, z)
    for x, s in ((1145, -1), (1163, 1)):
        for j in range(-5, 6):
            t = abs(j)
            h = 68 - max(0, t - 3)
            b.fill(x, 61, 1000 + j, x, h, 1000 + j, 'stone_bricks' if t <= 3 else 'andesite')
            if t <= 3:
                b.set(x, 68, 1000 + j, 'polished_andesite')
            else:
                b.fill(x + s, 64, 1000 + j, x + s, h + 1, 1000 + j, 'tuff')
    # 样1196西堍一侧有赭色地带。两段相接的低脊示意山势，峰高无实测。
    for i in range(27):
        x, z = 1115 + i // 3 - max(0, 3 - abs(i - 8) // 2), 1000 - i
        w = min(5, i // 2 + 1, (27 - i) // 2 + 1, 1125 - x)
        for dx in range(-w, w + 1):
            k = 69 + min(4, max(abs(i - 11) // 2, 1), i // 3, (26 - i) // 2, w - abs(dx))
            b.fill(x + dx, 67, z, x + dx, k - 1, z, 'dirt')
            b.set(x + dx, k, z, 'grass_block' if dx != -w or i % 4 else 'tuff')
    b.land(1126, 963, 1130, 976)
    b.land(1126, 997, 1145, 1003)
    b.land(1163, 997, 1167, 1003)
    b.water(1146, 982, 1162, 1007)
    _path(b, (346, 529), (346, 538), (350, 538), width=3)
    # 两岸路均续至原有节点，亭南的岔路只接短房。
    b.fill(1165, 68, 999, 1173, 68, 1001, 'stone_bricks')
    b.fill(1166, 68, 1000, 1172, 68, 1000, 'andesite')
    b.fill(1171, 68, 1001, 1173, 68, 1003, 'stone_bricks')
    b.fill(1172, 68, 1001, 1172, 68, 1003, 'andesite')
    _bridge(b, 350, 538, 355, 538, 7, 1)
    # 两孔南北通水，令随机荷叶避开孔内及其前后。不额外开凿河道。
    for a in (1148, 1157):
        b.fill(a, 66, 987, a + 3, 66, 1007, 'cave_air')
    b.fill(1139, 68, 983, 1141, 68, 985, 'grass_block')
    for x in (1143, 1165):
        b.fill(x, 68, 998, x, 68, 1002, 'smooth_stone')
    # 短房前的岸路向南至桥，东绕至亭，留一小段低坡。
    b.land(1135, 967, 1137, 969, 67)
    b.fill(1135, 67, 967, 1137, 67, 969, 'grass_block')
    b.fill(1135, 68, 966, 1137, 68, 966, 'stone_brick_stairs[facing=north]')
    b.fill(1135, 68, 965, 1137, 68, 965, 'andesite')
    b.fill(1139, 68, 959, 1141, 68, 963, 'andesite')
    # 窄路在短房以东转北，接原有小亭路。
    b.fill(1157, 68, 952, 1165, 68, 954, 'stone_bricks')
    b.fill(1156, 68, 953, 1164, 68, 953, 'andesite')
    b.fill(1156, 68, 954, 1158, 68, 957, 'andesite')
    b.fill(1155, 68, 954, 1155, 68, 957, 'stone_bricks')



def _lotus_gallery(b):
    """图53楼后六柱点及东折廊。柱径、遮檐、近舫略宽处作法依图意补。"""
    b.fill(1024, 69, 954, 1064, 69, 957, 'spruce_planks')
    b.fill(1024, 69, 954, 1064, 69, 954, 'dark_oak_log[axis=x]')
    b.fill(1024, 70, 954, 1064, 70, 954, 'dark_oak_fence')
    b.fill(1024, 70, 955, 1024, 70, 957, 'dark_oak_fence')
    b.fill(1024, 74, 954, 1064, 74, 954, 'dark_oak_log[axis=x]')
    for x in (1024, 1032, 1039, 1049, 1056, 1064):
        b.fill(x, 61, 954, x, 68, 954, 'stripped_spruce_log')
        b.set(x, 70, 954, 'smooth_stone')
        b.fill(x, 71, 954, x, 73, 954, 'stripped_mangrove_log')
        b.fill(x, 74, 955, x, 74, 957, 'dark_oak_log[axis=z]')
    for z in range(953, 958):
        b.fill(1023, 75 + (z - 953) // 2, z, 1064, 75 + (z - 953) // 2, z,
               'deepslate_tile_slab' if z % 2 else 'deepslate_tiles')
    # 东耳房偏南，通船的廊走其北侧。保留梢间内的旧折梯。
    gallery(b, 1064, 69, 956, 1092, 956, width=5)
    for x in (1064, 1070, 1075, 1081, 1086):
        for z in (954, 958):
            if b.get(x, 70, z) == 'smooth_stone':
                b.fill(x, 61, z, x, 68, z, 'stripped_spruce_log')
    for x in range(1065, 1090):
        if b.get(x, 70, 954) in (None, 'air'):
            b.set(x, 70, 954, 'dark_oak_fence')
        if b.get(x, 70, 958) in (None, 'air'):
            b.set(x, 70, 958, 'dark_oak_fence')
    for x in (1028, 1044, 1060):
        b.set(x, 74, 955, 'dark_oak_log[axis=x]')
        b.set(x, 73, 955, 'lantern[hanging=true]')
    # 楼前至殿后的短路沿岸西折，不直铺过水湾。
    b.fill(1035, 68, 972, 1045, 68, 973, 'andesite')
    b.fill(1035, 68, 974, 1036, 68, 986, 'andesite')
    b.fill(1018, 68, 986, 1036, 68, 987, 'andesite')
    # 转角廊原有平台比岸高一级。舫南矩框稍宽于来廊，不定用途。
    b.fill(1095, 69, 962, 1095, 69, 964, 'stone_brick_stairs[facing=west]')
    b.fill(1089, 69, 940, 1095, 69, 945, 'spruce_planks')
    for x in (1089, 1095):
        b.fill(x, 70, 940, x, 70, 945, 'dark_oak_fence')
        b.fill(x, 74, 940, x, 74, 945, 'dark_oak_log[axis=z]')
        b.fill(x, 75, 940, x, 75, 945, 'deepslate_tiles')
        b.fill(x + (1 if x == 1095 else -1), 75, 940,
               x + (1 if x == 1095 else -1), 75, 945, 'deepslate_tile_slab')
        for z in (940, 945):
            b.fill(x, 70, z, x, 74, z, 'stripped_mangrove_log')
    b.fill(1091, 69, 939, 1093, 69, 939, 'stone_brick_stairs[facing=south]')
    b.fill(1095, 69, 929, 1095, 69, 931, 'stone_brick_stairs[facing=east]')
    for z in (928, 932):
        b.fill(1097, 70, z, 1097, 74, z, 'stripped_dark_oak_log')
    b.fill(1097, 74, 929, 1097, 74, 931, 'dark_oak_log[axis=z]')
    b.fill(1090, 68, 936, 1094, 68, 938, 'smooth_stone')


def _lianxi_bank141(b):
    """样027-1丁字殿东、舫东四出亭北都有岸石。顺原水线压脚，石形、踏级推排。"""
    # 西岸。东出一室的石边在 X935，沿正面嵌石，南北两端仍露土，留住北面登阶。
    # X936 起是水，石脚贴内岸下至水面一层，不从下方垫起水床。
    for z in range(840, 866):
        cap = 68 if 846 <= z <= 858 else (66, 67, 67, 65, 66, 67)[z % 6]
        for y in range(65, cap + 1):
            k = (z // 2 + (y - 65) * 3 + (z % 3 if y == 66 else 0)) % 7
            stone = ('tuff', 'andesite', 'tuff', 'stone', 'stone', 'andesite', 'cobblestone')[k]
            if y == 65 and z % 5 in (0, 1):
                stone = 'mossy_cobblestone'
            elif y == 68 and z in (846, 848, 856, 858):
                stone = 'smooth_stone'
            b.set(935, y, z, stone)
    # 南山穿口原窗的最上一格夹在门柱与额枋之间。接齐西门柱，门心仍宽三格。
    b.set(918, 74, 864, 'stripped_spruce_log')

    # 东岸。三格山径在 Z932 截止，向北逐排放至原有五格宽阶。保留草坡两侧。
    for z, r in ((931, 1), (930, 1), (929, 2)):
        for dx in range(-r, r + 1):
            face = 'andesite' if dx == 0 else 'stone_bricks'
            b.set(1172 + dx, 68, z, 'polished_andesite' if z == 929 else face)

    # 四出亭北侧的碎石从西南向东北包转。以下各行只在旧陆岸上，随坡入泥。
    # 硬石沉脚处至 Y64，贴水面的一侧仍为水。两处低石仅半格，非登舟踏跺。
    for z, x0, tops in (
        (907, 1176, '666'),
        (908, 1172, '7hh7777'),
        (909, 1169, '77h788887'),
        (910, 1166, '77888888887'),
        (911, 1163, '67778.888888'),
        (912, 1161, '677677'),
        (913, 1160, '6777.7'),
        (914, 1159, '66.7'),
    ):
        for dx, c in enumerate(tops):
            if c == '.':
                continue
            x = x0 + dx
            hi = 68 if c == 'h' else 60 + int(c)
            for y in range(64 if hi == 68 else 65, hi + 1):
                k = (x * 3 + z + y * 2 + x * z % 5) % 7
                face = ('stone', 'tuff', 'cobblestone', 'andesite', 'tuff', 'stone', 'andesite')[k]
                if y <= 66 and k in (0, 2):
                    face = 'mossy_cobblestone'
                if y == 68 and z == 911 and 1170 <= x <= 1174:
                    face = 'andesite'
                if c == 'h' and y == hi:
                    face = 'andesite_slab'
                b.set(x, y, z, face)


def _lotus_east_pavilion(b):
    """样027-1、1704、1203舫东四出小亭。平面取末图，攒尖接披檐和槛杆推拟。"""
    x, z = P(357, 518)
    for i in range(-10, 11):
        for j in range(-10, 11):
            u, v = x + i, z + j
            a, c = sorted((abs(i), abs(j)))
            # 中方半宽五格，四面中轴向外出三至四格。南北阶收在最外一格内。
            if c <= 5 or (c <= 9 and a <= 3 and abs(j) < 9):
                edge = c == 9 or a == 3 and c > 5 or a > 3 and c == 5
                if abs(j) == 8 and abs(i) < 3:
                    b.set(u, 69, v, 'stone_brick_stairs[facing=' + ('north' if j > 0 else 'south') + ']')
                else:
                    b.set(u, 69, v, 'polished_andesite' if edge else 'stone_bricks')
                # 两侧倚栏向水，南北留一线穿亭。柱网和座栏不能以图上墨线根数定。
                end = 8 if abs(j) == c else 9
                if a == 3 and 5 < c < end or a < 3 and abs(i) == 9:
                    b.set(u, 70, v, 'dark_oak_fence')
                if c == 5 and a == 4:
                    b.set(u, 70, v, 'dark_oak_slab')
                if (c == 5 and a in (3, 5)) or (a == 3 and c == end):
                    b.set(u, 70, v, 'smooth_stone')
                    b.fill(u, 71, v, u, 74, v, 'stripped_mangrove_log')
                    b.set(u, 75, v, 'dark_oak_planks')
                if (c == 5 or a == 3 and c >= 5 or c == end):
                    along_x = abs(j) == c if c in (5, end) else abs(i) == c
                    b.set(u, 75, v, 'dark_oak_log[axis=' + ('x' if along_x else 'z') + ']')
            # 四坡互相叠接，落脊末端另压一层薄瓦。
            if c <= 6 or a <= 4:
                rise = max(6 - c, min(4 - a, 10 - c, 2))
                y = 76 + rise // 2
                b.set(u, y, v, 'deepslate_tiles' if rise % 2 else 'deepslate_tile_slab')
                if c == 10 or c == 6 and a > 3 or a == 4 and c > 6:
                    b.set(u, 75, v, 'dark_oak_slab[type=top]')
                if rise >= 2 and rise % 2 == 0:
                    b.set(u, y - 1, v, 'deepslate_tiles')
                if a == c <= 5:
                    b.set(u, y, v, 'polished_blackstone_bricks')
    for i in (-1, 1):
        for j in (-1, 1):
            # 角梁与檐枋相接，开敞四角便于回望。
            b.fill(x + 4*i, 75, z + 4*j, x + 4*i, 75, z + 5*j, 'dark_oak_log[axis=z]')
            b.set(x + 4*i, 74, z + 4*j, 'lantern[hanging=true]')
    b.set(x, 80, z, 'polished_blackstone_brick_wall')
    b.set(x, 81, z, 'polished_blackstone_slab')


def _lotus_east_rooms(b):
    """样1203沿岸独立三格。取墨线中心距五、六、五，前后檐相隔八格。"""
    _hall(b,349,526,17,9,3,'service',roof='juan',o=1,interior=False)
    # 图未见庑接或北阶。北口改槛窗，面南入室、内隔透棂及挂灯皆属推拟。
    b.fill(1138,69,946,1142,69,946,'air')
    b.fill(1138,70,948,1142,70,948,'stone_bricks')
    b.fill(1138,71,948,1142,72,948,'white_stained_glass_pane')
    b.fill(1138,73,948,1142,73,948,'stripped_spruce_log[axis=x]')
    for x in (1137,1143):
        for z in (949,955):
            b.set(x,70,z,'spruce_planks')
            b.fill(x,71,z,x,72,z,'spruce_fence')
        for z in (950,954):
            b.fill(x,70,z,x,73,z,'stripped_spruce_log')
        b.fill(x,73,949,x,73,955,'dark_oak_log[axis=z]')
        b.fill(x,69,951,x,69,953,'dark_oak_log[axis=z]')
    for x in (1132,1144):
        for z in (948,956):
            b.fill(x+1,71,z,x+4,72,z,'white_stained_glass_pane')
            b.fill(x+1,73,z,x+4,73,z,'stripped_spruce_log[axis=x]')
        beam = x+2 if x==1132 else x+3
        b.fill(beam,74,948,beam,74,956,'dark_oak_log[axis=z]')
        b.set(beam,73,952,'lantern[hanging=true]')
    b.fill(1138,69,956,1142,69,956,'dark_oak_log[axis=x]')
    # 明间门楣上收一格，院外旧视线穿过门口。
    b.fill(1138,73,956,1142,73,956,'air')
    b.fill(1138,74,956,1142,74,956,'dark_oak_log[axis=x]')


def _bank_stones126(b, courses):
    """叠石间留出图上的点径。层数、孔隙及石色推拟，根脚只落在岸内。"""
    for x, z, rows in courses:
        for dz, row in enumerate(rows):
            for dx, level in enumerate(row):
                if level == '.':
                    continue
                u, v = x + dx, z + dz
                h = int(level)
                for k in range(1, h+1):
                    n = (u*3 + v*7 + k*11 + (u*v)%7) % 13
                    stone = 'tuff' if n < 5 else 'andesite' if n < 9 else 'stone'
                    if k == 1 and n > 9:
                        stone = 'mossy_cobblestone'
                    elif k == h and n in (0, 7, 11):
                        stone = 'andesite_slab' if n else 'cobblestone_slab'
                    b.set(u, 68+k, v, stone)


def _altar_rock_path126(b):
    """样020-2。西抱厦阶南、点径东头另有一无注方框，不定亭井。"""
    for x in range(593, 600):
        for z in range(990, 995):
            edge = x in (593,599) or z in (990,994)
            b.set(x, 68, z, 'stone_bricks' if edge else 'stone')
            b.set(x, 69, z, 'andesite_slab' if edge else 'stone_slab')
    # 西缘夹径接折台前旧石。方框北、东为散石，回头处不并作墙体。
    _bank_stones126(b, (
        (591,986,('.121.12..','124323421','.232.231.','..1....1.')),
        (600,986,('...121..','..23431.','..343521','..21242.','...1321.')),
        (601,991,('.231..','143221','253431','13221.','.121..')),
        (598,997,('..12.1231','123223421','..11232..')),
        (590,997,('..121..','1233211','.121...')),
    ))
    # 方台东南的断续点径，借原坡脚一块露石过半级。南侧仍是草坡，勿截成直阶。
    b.set(606,69,997,'andesite_slab')
    b.fill(607,69,997,608,69,997,'stone')
    b.set(608,69,998,'andesite')
    # 局部叠石也会触发通用的退坡。按旧坡的 69 层草沿保留日天琳宇原脚位。
    for z,lo,hi in ((999,608,619),(1000,607,620),(1001,605,620),
                    (1002,604,618),(1003,602,616),(1004,601,609)):
        b.land(lo,z,hi,z,69)
    # 东侧方中一点约当旧地标三格方石，保留其石面和净口。


def _lotus_rock_foot126(b):
    """样1203石舫南岸的孤方记与三间东山石簇。不开新汊，不替方记定名。"""
    # 旧坡顶在 Y71。石框随脊，收脚照原坡分带，留坡南原路及西侧临水缝。
    for h, rows in (
        (69, ((947,1109,1116),(948,1106,1118),(949,1104,1120),
              (950,1103,1121),(951,1102,1121),(952,1102,1122),
              (953,1102,1120),(954,1102,1116),(955,1103,1116),
              (956,1104,1116),(957,1105,1116),(958,1107,1114))),
        (70, ((949,1109,1116),(950,1106,1118),(951,1104,1118),
              (952,1104,1119),(953,1103,1116),(954,1104,1114),
              (955,1105,1114),(956,1107,1114),(957,1109,1113))),
        (71, ((951,1108,1115),(952,1106,1114),(953,1106,1113),
              (954,1108,1113))),
    ):
        for z,l,r in rows:
            b.fill(l,h-1,z,r,h-1,z,'dirt')
            b.fill(l,h,z,r,h,z,'grass_block')
    for x in range(1109,1114):
        for z in range(953,958):
            edge = x in (1109,1113) or z in (953,957)
            b.set(x,70,z,'stone')
            b.set(x,71,z,'polished_andesite' if edge else 'stone_bricks')
    for z in (954,955,956):
        for x,h in ((1114,71),(1115,70),(1116,69)):
            b.fill(x,68,z,x,h-1,z,'andesite')
            b.set(x,h,z,'andesite_stairs[facing=west]')
    _bank_stones126(b, (
        (1153,940,('....12.','..12331','..2532.','.1342..','12321..','.121...')),
        (1151,946,('..121..','123321.','.245321','..23421','...231.')),
        (1153,952,('.121..','134321','..232.','...1..')),
    ))


def _narrow_shore126(b):
    """样1081西缘点径穿三间，样1196、1203仍有分格。与南岸互妙楼隔河。"""
    # 三间等分。两山敞口，过石径可从任一端入，南面不挡看水。
    for x in range(1245,1264):
        for z in range(1012,1019):
            edge = z in (1012,1018) or x in (1245,1263)
            b.set(x,68,z,'stone_bricks')
            b.set(x,69,z,'polished_andesite' if edge else 'spruce_planks')
    for x, face in ((1244,'east'), (1264,'west')):
        for z in range(1014,1017):
            b.set(x,69,z,'stone_brick_stairs[facing='+face+']')
    for x in (1245,1251,1257,1263):
        for z in (1012,1018):
            b.set(x,70,z,'smooth_sandstone')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            b.set(x,75,z,'dark_prismarine')
            b.fill(x,76,z-1,x,76,z+1,'dark_oak_log[axis=z]')
        b.fill(x,75,1013,x,75,1017,'stripped_spruce_log[axis=z]')
        for z in (1014,1016):
            b.set(x,76,z,'spruce_planks')
        b.fill(x,77,1014,x,77,1016,'dark_oak_log[axis=z]')
    for z in (1012,1018):
        b.fill(1244,74,z,1264,74,z,'dark_oak_log[axis=x]')
        b.fill(1244,75,z,1264,75,z,'stripped_spruce_log[axis=x]')
        for x in (1248,1254,1260):
            # 仅北面外间设低槛疏棂。南留通景长空，倚坐处看对岸。
            if z == 1012 and x != 1254:
                b.fill(x-2,70,z,x+2,70,z,'spruce_planks')
                b.fill(x-2,71,z,x+2,73,z,'spruce_fence')
            else:
                b.fill(x-2,70,z,x+2,70,z,'dark_oak_fence')
                if z == 1018 and x != 1254:
                    b.fill(x-2,70,z-1,x+2,70,z-1,'spruce_slab')
            for i in (x-2,x+2):
                b.set(i,73,z,'dark_oak_stairs[half=top,facing='+('west' if i<x else 'east')+']')
    for x in (1251,1257):
        b.set(x,74,1015,'lantern[hanging=true]')
    # 两山开口上用木板封梢，横脊向东西。悬山、卷檐深浅均为转译。
    for x in (1245,1263):
        b.fill(x,76,1013,x,76,1017,'spruce_planks')
        b.fill(x,77,1014,x,77,1016,'stripped_spruce_log[axis=z]')
    for z in range(1010,1021):
        d = abs(z-1015)
        y = 78-d//2
        if d in (1,3):
            b.fill(1244,y-1,z,1264,y-1,z,'stripped_spruce_log[axis=x]')
        b.fill(1244,y,z,1264,y,z,'deepslate_tile_slab' if d%2 else 'deepslate_tiles')
        if d >= 4:
            b.fill(1244,75,z,1264,75,z,'dark_oak_slab[type=top]')
            if d == 5:
                for x in range(1245,1264,3):
                    b.set(x,75,z,'stripped_spruce_log[axis=z]')
    b.fill(1244,77,1015,1264,77,1015,'dark_oak_log[axis=x]')
    b.fill(1244,79,1015,1264,79,1015,'polished_blackstone_slab')
    for x in (1244,1264):
        b.set(x,79,1015,'polished_blackstone_bricks')
    # 山石依图分前后带夹行。两端收窄，北根随势上升，南缘避开路和河。
    _bank_stones126(b, (
        (1226,1010,('...121.','1223431','..2321.','...1...')),
        (1233,1008,('..121....','.234321..','124554211','.1343321.','..21221..')),
        (1240,1006,('....121..','..123441.','123434531','.23554432','123343211','..2121...')),
        (1250,1005,('...211..','.1234321','12565431','24345642','.3245421','..23231.','..11.1..')),
        (1258,1007,('..122..','1234431','1345531','1233432','..12321')),
        (1266,1005,('..121....','12345421.','.13345321','...123321','....121..')),
        (1230,1017,('..121..','1223321','.121...')),
        (1238,1017,('.12321','123432','.1211.')),
        (1263,1019,('11','21')),
    ))
    # 点线穿向东山，两端以原有山脚路出入。旧路路面保持原材与高差。
    for z,x0,x1 in ((1014,1230,1244),(1015,1229,1244),(1016,1228,1244),
                    (1014,1264,1265),(1015,1264,1265),(1016,1264,1265)):
        for x in range(x0,x1+1):
            b.set(x,68,z,'andesite' if (x+z)%5 else 'stone')
    for z in range(1017,1021):
        b.fill(1227,68,z,1229,68,z,'stone')


def _lotus_temple_wing(b, east):
    """庙厢。咸丰末样为三间，按样027-1取内外两行柱。内檐、侧口与后栏为推拟。"""
    a = 1048 if east else 984
    s = -1 if east else 1
    f = a + 5*s
    # 东厢北有较宽矩框，西厢北廊则依内侧柱。两厢南廊都接院侧步檐。
    gallery(b, a if east else f, 69, 996, a if east else f, 1008, width=5 if east else 3)
    gallery(b, f, 69, 1030, f, 1036, width=3)
    gallery(b, f, 69, 1036, 1033 if east else 999, 1036, width=3)
    hall(b, a, 69, 1019, 21, 13, bays=3, style='temple', facing='w' if east else 'e',
         roof='juan', base=1, h=8, overhang=1, interior=False)
    # 前后步檐各占三格柱距。背檐的内排枋柱与院内一排相对，后槛不设下阶。
    for z in range(1009, 1030):
        for h in range(70, 76):
            b.set(a-3*s, h, z, b.get(a+3*s, h, z) or 'air')
            if 1009 < z < 1029 and z not in (1015, 1023):
                b.set(a-6*s, h, z, 'dark_oak_fence' if h == 70 else 'air')
        if z in (1009, 1029):
            b.fill(a-4*s, 70, z, a-5*s, 74, z, 'air')
            b.fill(a-4*s, 70, z, a-5*s, 70, z, 'dark_oak_fence')
        if 1016 <= z <= 1022:
            b.set(a-8*s, 69, z, 'air')
    for z in (1015, 1023):
        b.set(a, 76, z, 'dark_oak_log[axis=x]')
        b.set(a, 75, z, 'lantern[hanging=true]')
    if east:
        b.fill(a-1, 70, 1009, a+1, 73, 1009, 'air')
        b.fill(a-1, 74, 1009, a+1, 74, 1009, 'dark_oak_log[axis=x]')


def _flowers_five(b):
    """样027-1五间正殿。两厢侧廊收在南步檐两端，木主、原匾和南北踏跺均依旧位。"""
    from timber import _Frame, _brackets, _roof
    # 西廊接旧西路，沿厢前柱线北行后向东折。东廊保留较宽的北口，转角内另通前檐。
    gallery(b, 984, 69, 996, 989, 996, width=3)
    gallery(b, 989, 69, 1003, 998, 1003, width=3)
    gallery(b, 1034, 69, 1003, 1048, 1003, width=3)
    gallery(b, 1034, 69, 996, 1048, 996, width=5)
    # 东端转折是两段较深的矩框。外口接东庑，西口只抵山檐下。
    for z in (996, 1003):
        b.fill(1042, 70, z, 1048, 73, z, 'air')
    for x in (1043, 1048):
        b.fill(x, 70, 1000, x, 73, 1006, 'air')
    # 样027-1东山外大框的南沿与前檐内线齐。把东西两披之间的窄缝收净。
    b.fill(1035, 69, 999, 1046, 69, 1001, 'stone_bricks')
    b.fill(1035, 75, 999, 1042, 75, 1001, 'deepslate_tiles')
    for x in (1036,1041):
        b.fill(x, 74, 998, x, 74, 1002, 'dark_oak_log[axis=z]')
    for x in (1042, 1046):
        b.fill(x, 74, 998, x, 74, 1002, 'dark_oak_log[axis=z]')
        b.fill(x, 70, 1000, x, 73, 1000, 'stripped_mangrove_log')
    b.fill(1042, 75, 998, 1046, 75, 1002, 'deepslate_tiles')
    b.fill(1043, 76, 998, 1045, 76, 1002, 'deepslate_tile_slab')
    b.fill(1043, 69, 1004, 1045, 69, 1008, 'stone_bricks')
    b.fill(1043, 74, 1004, 1046, 74, 1008, 'dark_oak_log[axis=z]')
    b.fill(1043, 75, 1004, 1046, 75, 1008, 'deepslate_tiles')
    # 图上横线止于东西两山，绝不在正殿内贯做一列廊瓦。
    t = _Frame(b, 1016, 996, 's')
    cols = (-16,-10,-4,4,10,16)
    t.f(-18,69,-8,18,69,8,'smooth_stone')
    t.f(-17,69,-7,17,69,7,'polished_andesite')
    t.f(-16,69,-6,16,69,5,'stone_bricks')
    # 阶口嵌进步檐，踏面与旧的两条穿堂步线同标高。中心额枋不动。
    for v,side in ((-8,'south'),(8,'north')):
        t.f(-3,69,v,3,69,v,'stone_brick_stairs[facing='+side+']')
        t.f(-3,69,7*v//8,3,69,7*v//8,'dark_oak_log[axis=x]')
    for u in (-16,16):
        t.f(u,70,-5,u,76,4,'white_terracotta')
        t.f(u,70,-5,u,70,4,'stone_bricks')
        t.f(u,75,-5,u,76,4,'dark_oak_log[axis=z]')
        t.f(u,71,-2,u,73,1,'light_gray_stained_glass_pane')
        t.f(u,71,-1,u,73,-1,'stripped_spruce_log')
    for u in (-18,18):
        t.f(u,76,-8,u,76,8,'dark_oak_log[axis=z]')
        for v in (-8,-5,2,8):
            t.s(u,70,v,'smooth_sandstone')
            t.f(u,71,v,u,75,v,'stripped_mangrove_log')
    for v in (-8,-6,5,8):
        t.f(-16,75,v,16,75,v,'blue_terracotta')
        t.f(-18,76,v,18,76,v,'dark_oak_log[axis=x]')
        for u in cols:
            t.s(u,70,v,'smooth_sandstone')
            t.f(u,71,v,u,75,v,'stripped_mangrove_log')
            t.f(u,76,-8,u,76,8,'dark_oak_log[axis=z]')
        if abs(v)==8:
            _brackets(t,cols,v,1 if v>0 else -1,70,77,'garden',2)
            continue
        t.f(-16,74,v,16,74,v,'dark_oak_log[axis=x]')
        for a,c in zip(cols,cols[1:]):
            if a<0<c:
                continue
            t.f(a+1,70,v,c-1,70,v,'mangrove_planks')
            t.f(a+1,71,v,c-1,73,v,'white_stained_glass_pane')
            t.f((a+c)//2,71,v,(a+c)//2,73,v,'spruce_planks')
            t.f(a+1,73,v,c-1,73,v,'stripped_spruce_log[axis=x]')
    # 正面额枋靠内，最外枋抬高一格，额前不横压。
    t.f(-3,75,8,3,75,8,'air')
    t.f(-3,76,6,3,76,6,'dark_oak_log[axis=x]')
    for u in (-10,-4,4,10):
        t.f(u,75,-6,u,75,5,'dark_oak_log[axis=z]')
        if abs(u)==10:
            t.s(u,74,0,'lantern[hanging=true]')
    _roof(t,77,37,17,2,'juan','gray','garden',cols)
    # 留清两山向院的廊口。由侧廊直入前步檐，再折向明间。
    for x in (998,1034):
        b.fill(x,70,1002,x,74,1003,'air')
        b.fill(x,75,1001,x,75,1004,'dark_oak_log[axis=z]')



def _lotus_outer_pair(b):
    """样1196、1704、1203。日天琳宇东垣之外画两条东西向窄跨，分在岸边小屋南北。"""
    # 桥面、桩制、引路与岸石取游戏内可行做法。两端顺实际河槽，不把西岸厢房当桥台。
    _bridge(b,270,515,279.5,515,5,1)
    _bridge(b,268.5,535.5,278.5,535.5,5,1)
    def gravel(points,hard=False):
        paved=set()
        for (x,z),(X,Z)in zip(points,points[1:]):
            n=max(abs(x-X),abs(z-Z))
            for i in range(n+1):
                u=round(x+(X-x)*i/n)
                v=round(z+(Z-z)*i/n)
                for j in (-1,0,1):
                    a=u+(j if abs(X-x)<abs(Z-z)else 0)
                    k=v+(0 if abs(X-x)<abs(Z-z)else j)
                    assert not (824<=a<=862 and 906<=k<=910)
                    assert not (818<=a<=858 and 988<=k<=992)
                    if (a,k)in paved and j:continue
                    old=b.get(a,68,k)
                    assert not old or old in ('air','stone_bricks','andesite','polished_andesite','stone','gravel','grass_block','smooth_stone','dirt','packed_mud','coarse_dirt'),(a,k,old)
                    if old not in ('stone_bricks','polished_andesite','smooth_stone'):
                        v0=(a*29+k*47+a*k*17)%13
                        full=('smooth_stone'if not j else'andesite'if v0%4 else'stone')
                        soft=('gravel'if v0<4 else'packed_mud'if v0<7 else'coarse_dirt'if v0<11 else'andesite')
                        b.set(a,68,k,full if hard else soft)
                    paved.add((a,k))
    # 东岸循冈脚行至北引板，再向东南转，走南山外的石径进两屋之间。
    gravel([(863,908),(873,908),(881,910),(890,910),(894,916),(900,919),(911,919),(914,917)],True)
    gravel([(859,990),(863,990),(865,986),(866,972),(867,956),(868,940),(869,931),(866,919),(866,910)])
    # 东垣外不凿墙。小路沿外坡绕过三神殿之南，接南垣东侧原门外。
    gravel([(823,908),(816,908),(813,914),(812,931),(808,947),(807,957),(811,973),(810,983),(810,990)])
    gravel([(817,990),(809,990),(798,997),(785,998),(774,997),(764,997),(758,996),(758,994)],True)
    for x,z in ((823,908),(863,908),(817,990),(859,990)):
        b.fill(x,68,z-1,x,68,z+1,'polished_andesite')

def _lotus_west_bank(b):
    """样027-1丁字殿以南。两组三格错山，南端小廊转东。屋名不逐座分派。"""
    from timber import _Frame, _roof
    beamx='dark_oak_log[axis=x]'
    beamz='dark_oak_log[axis=z]'
    def posts(x,z):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,74,z,'stripped_mangrove_log')
    def stud(x,z):
        b.fill(x,70,z,x,74,z,'stripped_spruce_log')
    def lamp(x,z):
        b.set(x,74,z,beamx)
        b.set(x,73,z,'lantern[hanging=true]')

    # 殿南一线没有廊宽。两山间留露天石道，两边便阶并非实测。
    b.set(923,75,864,'deepslate_tile_slab')
    b.fill(919,69,865,921,69,875,'smooth_stone')
    for x,face in ((918,'east'),(922,'west')):
        b.fill(x,69,868,x,69,872,'stone_brick_stairs[facing='+face+']')
        for a,c in ((865,867),(873,875)):
            b.fill(x,69,a,x,69,c,'polished_andesite')
            b.fill(x,70,a,x,70,c,'stone_brick_slab')

    # 照两排身宽、东步檐和南北横分的比例。屋内半隔、窗下案榻仅示读书。
    for x,z in ((914,876),(919,896)):
        b.fill(x,69,z,x+10,69,z+20,'stone_bricks')
        b.fill(x+1,69,z+1,x+6,69,z+19,'spruce_planks')
        b.fill(x+8,69,z+1,x+9,69,z+19,'smooth_stone')
        for k in (z,z+20):
            b.fill(x,70,k,x+7,74,k,'white_terracotta')
            b.fill(x,70,k,x+7,70,k,'stone_bricks')
        for d in (0,6,14,20):
            k=z+d
            for i in (x,x+7,x+10):
                posts(i,k)
            b.fill(x,75,k,x+10,75,k,beamx)
            if d in (6,14):
                b.fill(x+1,70,k,x+2,71,k,'spruce_planks')
                b.fill(x+1,72,k,x+2,73,k,'spruce_fence')
                stud(x+3,k)
                b.fill(x+1,74,k,x+6,74,k,beamx)
        for i in (x,x+7,x+10):
            b.fill(i,75,z,i,75,z+20,beamz)
        for i in (x,x+7):
            for d in (3,10,17):
                k=z+d
                w=3 if d==10 else 2
                b.fill(i,74,k-w,i,74,k+w,beamz)
                if d==10:
                    for j in (-3,3):
                        stud(i,k+j)
                        b.fill(i,71,k+j,i,73,k+j,'spruce_fence')
                        b.set(i,70,k+j,'spruce_planks')
                    continue
                b.fill(i,70,k-2,i,70,k+2,'mangrove_planks')
                b.fill(i,71,k-2,i,73,k+2,'white_stained_glass_pane')
                for j in (-2,0,2):
                    b.fill(i,71,k+j,i,73,k+j,'stripped_spruce_log')
                if i==x+7:
                    b.fill(x+10,70,k-2,x+10,70,k+2,'dark_oak_slab')
                    lamp(x+8,k)
        for i,face in ((x-1,'east'),(x+11,'west')):
            b.fill(i,69,z+8,i,69,z+12,'stone_brick_stairs[facing='+face+']')
        for k in (z+3,z+17):
            b.fill(x+1,70,k-1,x+1,70,k+1,'spruce_slab')
        b.fill(x+2,70,z+2,x+4,70,z+2,'dark_oak_planks')
        b.set(x+3,71,z+2,'flower_pot')
        b.fill(x+1,70,z+19,x+2,71,z+19,'bookshelf')
        b.set(x+2,70,z+16,'dark_oak_stairs[facing=west]')
        b.fill(x,75,z+10,x+10,75,z+10,beamx)
        lamp(x+4,z+10)
        _roof(_Frame(b,x+5,z+10,'e'),76,21,11,1,'juan','gray','study',(-10,-4,4,10))

    # 南山与北山只重叠半身。借重叠段通行，两道东檐各自收头。
    for z,l,r in ((876,919,921),(896,920,923)):
        b.fill(l,70,z,r,73,z,'air')
        b.fill(l-1,74,z,r+1,74,z,beamx)
        for i in (l-1,r+1):
            stud(i,z)
    # 错山门东柱兼北排东檐尾柱。
    posts(924,896)
    b.fill(919,70,896,919,74,896,'stripped_spruce_log')
    b.fill(922,70,916,925,73,916,'white_terracotta')
    b.fill(922,71,916,924,72,916,'light_gray_stained_glass_pane')
    stud(925,916)

    # 图53南面折廊。短边沿东步檐往南，长边四分接向东边的小屋。
    def link(x,z,a,c,axes):
        horiz=(a-x>c-z)
        b.fill(x,69,z,a,69,c,'smooth_stone')
        for k in axes:
            if horiz:
                b.fill(k,74,z,k,74,c,beamz)
                for j in (z,c):posts(k,j)
            else:
                b.fill(x,74,k,a,74,k,beamx)
                for i in (x,a):posts(i,k)
        for i in range(-1,5):
            mat='deepslate_tile_slab' if i in (-1,4) else 'deepslate_tiles'
            y=76 if i in (1,2) else 75
            if horiz:
                b.fill(x,y,z+i,a,y,z+i,mat)
                if i in (0,3):b.fill(x,74,z+i,a,74,z+i,beamx)
            else:
                b.fill(x+i,y,z,x+i,y,c,mat)
                if i in (0,3):b.fill(x+i,74,z,x+i,74,c,beamz)
    link(926,917,929,932,(921,925,929,932))
    link(926,929,942,932,(926,930,934,938,942))
    b.fill(927,70,929,928,73,929,'air')
    b.fill(929,70,930,929,73,931,'air')
    b.fill(926,70,917,926,70,928,'dark_oak_slab')
    b.fill(929,70,917,929,70,928,'dark_oak_slab')
    for x in (926,929):
        for z in (921,925):b.set(x,70,z,'smooth_stone')
    for i in range(927,942):
        if i%4!=2:b.set(i,70,932,'dark_oak_slab')
        if i>=931 and i%4!=2:b.set(i,70,929,'dark_oak_slab')
    lamp(934,931)

    # 折角横屋及西面短翼。横屋内两格，北、东、南沿有窄带，东南再短折。
    link(953,943,956,952,(943,948,952))
    # 西翼南北两格，南门入。转短廊时不必穿过它。
    b.fill(934,69,937,942,69,951,'stone_bricks')
    b.fill(935,69,938,941,69,950,'spruce_planks')
    for z in (937,951):
        b.fill(934,70,z,942,74,z,'white_terracotta')
        b.fill(934,75,z,942,75,z,beamx)
    for x in (934,942):
        b.fill(x,70,938,x,74,950,'white_terracotta')
        b.fill(x,75,937,x,75,951,beamz)
        for z in (937,944,951):posts(x,z)
        for z in (941,947):
            b.fill(x,71,z-1,x,72,z+1,'white_stained_glass_pane')
            b.fill(x,71,z,x,72,z,'stripped_spruce_log')
    b.fill(937,70,951,939,73,951,'air')
    b.fill(937,69,952,939,69,952,'stone_brick_stairs[facing=north]')
    for x in (936,940):stud(x,951)
    b.fill(937,74,951,939,74,951,beamx)
    b.fill(934,75,944,942,75,944,beamx)
    lamp(938,944)
    _roof(_Frame(b,938,944,'e'),76,15,9,1,'gable','gray','service',(-7,0,7))
    # 靠北三格窄进接折廊，屋身前后皆留转身处。
    b.fill(939,68,929,956,68,932,'stone_bricks')
    b.fill(942,69,929,956,69,943,'polished_andesite')
    b.fill(943,69,933,952,69,939,'spruce_planks')
    for x in (942,953):
        b.fill(x,70,932,x,75,940,'white_terracotta')
        b.fill(x,70,932,x,70,940,'stone_bricks')
    for x in (942,948,953,956):
        for z in (929,932,940,943):
            posts(x,z)
            b.set(x,75,z,'stripped_mangrove_log')
        b.fill(x,76,929,x,76,943,beamz)
    for z in (929,932,940,943):
        b.fill(942,76,z,956,76,z,beamx)
        if z in (929,943):
            b.fill(943,70,z,947,70,z,'dark_oak_fence')
            b.fill(949,70,z,952,70,z,'dark_oak_fence')
        else:
            b.fill(943,75,z,952,75,z,beamx)
            b.fill(949,70,z,952,70,z,'mangrove_planks')
            b.fill(949,71,z,952,74,z,'white_stained_glass_pane')
            b.fill(951,71,z,951,74,z,'stripped_spruce_log')
            for x in (943,947):stud(x,z)
    b.fill(953,70,935,953,73,937,'air')
    b.fill(942,70,938,942,73,939,'air')
    b.fill(956,70,933,956,70,939,'dark_oak_slab')
    for x in (945,951):
        b.fill(x,75,932,x,75,940,beamz)
        lamp(x,936)
    _roof(_Frame(b,949,936,'s'),77,15,15,1,'juan','gray','garden',(-7,-1,4,7))
    # 水边散叠低石，只包现状陆面，不改航道，图样未给驳岸高度和石材。
    for i,j in ((941,928),(942,928),(945,928),(946,928),(950,928),(952,928),(953,928),(956,928)):
        b.fill(i,67,j,i,68,j,'tuff' if i%2 else 'andesite')
        if i in (941,946,953):b.set(i,69,j,'stone_brick_slab')
    # 图53西折短廊接北檐。转过三间与两格的落差，往楼的一段晚图线弱，露天收口。
    link(957,950,960,958,(950,954,958))
    link(957,955,976,958,(957,961,966,971,976))
    b.fill(958,70,950,959,73,957,'air')
    b.fill(957,70,951,960,73,951,'air')
    b.fill(960,70,956,976,73,957,'air')
    b.fill(974,70,958,978,73,958,'air')
    b.fill(976,69,958,978,69,958,'stone_bricks')
    b.fill(977,69,957,978,69,957,'stone_brick_stairs[facing=south]')
    b.fill(977,74,958,978,74,958,beamx)
    for z in (955,958):
        for x in range(962,974):
            if x not in (966,971):b.set(x,70,z,'dark_oak_slab')
    # 东两间的北槛退后，北檐下可转入。穿山口、窗下案和临岸门为游走推排。
    b.fill(988,69,961,1001,69,969,'stone_bricks')
    b.fill(988,69,964,1000,69,968,'spruce_planks')
    for i in (987,994,1001):
        b.fill(i,74,961,i,74,969,beamz)
        for z in (961,963,969):posts(i,z)
    for z in (961,963,969):
        b.fill(987,74,z,1001,74,z,beamx)
    for i in (987,1001):
        b.fill(i,70,964,i,73,968,'white_terracotta')
        b.fill(i,70,964,i,73,966,'air')
        stud(i,967)
        b.fill(i,73,964,i,73,966,beamz)
    for i in (990,997):
        b.fill(i-2,70,969,i+3,70,969,'spruce_planks')
        b.fill(i-2,71,969,i+3,73,969,'white_stained_glass_pane')
        for x in (i-2,i,i+3):stud(x,969)
    b.fill(995,70,963,1000,70,963,'spruce_planks')
    b.fill(995,71,963,1000,73,963,'white_stained_glass_pane')
    stud(998,963)
    b.fill(988,70,961,993,70,961,'dark_oak_slab')
    b.fill(995,70,961,1000,70,961,'dark_oak_slab')
    b.fill(990,70,968,992,70,968,'dark_oak_slab')
    lamp(994,966)
    _roof(_Frame(b,994,965,'s'),75,15,9,1,'juan','gray','service',(-7,0,7))
    # 两间东口和香远西耳之间就地设阶，不让来自西岸的游廊贯穿两屋。
    b.fill(1002,68,963,1008,68,966,'andesite')
    b.fill(1002,69,964,1002,69,966,'stone_brick_stairs[facing=west]')
    b.fill(1009,69,963,1009,69,965,'stone_brick_stairs[facing=east]')

    # 在既有干岸收坡，两处半级供原站位上岸。岸石仅示园石，不设码头。
    b.fill(939,67,904,939,67,906,'andesite')
    b.fill(937,68,904,937,68,906,'stone_bricks')
    for x,z,n in ((935,866,4),(935,873,3),(935,879,5),
                  (937,891,3),(937,896,4),(937,912,5),(937,919,3)):
        for j in range(z,z+n):
            b.fill(x,65,j,x,67,j,'tuff' if j%3 else 'andesite')
            b.set(x,68,j,('andesite','mossy_cobblestone','tuff','stone')[j%4])
            if j==z+1:b.set(x,69,j,'andesite_slab')


def _lianxi_side_courts146(b):
    """样027-1书屋南面两小院，样1203仍见南界、隔墙和廊南短房。不逐屋分额。"""
    from timber import _Frame, _roof
    # 横屋身西山落中隔。西墙贴旧翼山角，南墙向东收于原廊柱列。
    # 山侧墙帽循坡分级，腰下砌到 Y69，避免自动退坡后悬墙。
    def panel(x, z, foot):
        b.fill(x, 69, z, x, foot, z, 'stone_bricks')
        b.fill(x, foot+1, z, x, foot+3, z, 'white_terracotta')
        b.set(x, foot+4, z, 'deepslate_tiles')
        b.set(x, foot+5, z, 'deepslate_tile_slab')

    for z in range(952, 994):
        panel(941, z, 69 + (z >= 958) + (z >= 964) + (z >= 973))

    for x in range(942, 982):
        if 970 <= x <= 974:
            continue
        panel(x, 993, 72 if x < 955 else 71 if x <= 975 else 70 if x <= 977 else 69)
    for z in range(971, 993):
        if not 978 <= z <= 982:
            panel(964, z, 69 + (z >= 974) + (z >= 978))
    # 原三间台沿下收口。山墙檐托不截，西跨间只由内墙小口出入。
    b.fill(964, 70, 970, 965, 72, 970, 'white_terracotta')
    b.set(964, 73, 970, 'deepslate_tiles')
    b.set(964, 74, 970, 'deepslate_tile_slab')
    b.set(982, 70, 993, 'smooth_stone')
    b.fill(982, 71, 993, 982, 73, 993, 'stripped_mangrove_log')
    # 样027-1隔墙有弧笔，南口有矩框。弧笔不硬解为圆洞，门楣、净宽从简。
    for z in (978, 982):
        b.fill(964, 69, z, 964, 71, z, 'stone_bricks')
        b.fill(964, 72, z, 964, 74, z, 'stripped_spruce_log')
    b.fill(964, 75, 978, 964, 75, 982, 'dark_oak_log[axis=z]')
    b.fill(964, 76, 978, 964, 76, 982, 'deepslate_tile_slab')
    for x in (970, 974):
        b.fill(x, 69, 993, x, 72, 993, 'stone_bricks')
        b.fill(x, 73, 993, x, 75, 993, 'stripped_spruce_log')
    b.fill(970, 76, 993, 974, 76, 993, 'dark_oak_log[axis=x]')
    for z in (992, 994):
        b.fill(969, 76, z, 975, 76, z, 'deepslate_tile_slab')
    b.fill(969, 77, 993, 975, 77, 993, 'deepslate_tiles')
    b.fill(970, 78, 993, 974, 78, 993, 'deepslate_tile_slab')

    # 依原山口标高。厅南下一级，进院拾级南行，过中门往西再高一级。
    # 摄影位与旧游线均不借新阶。阶数、石料、铺法属通行推排。
    def strip(x, z, u, v, h, mat='andesite'):
        if h > 69:
            b.fill(x, 69, z, u, h-1, v, 'dirt')
        b.fill(x, h, z, u, h, v, mat)
        b.fill(x, h+1, z, u, h+3, v, 'air')
    strip(972, 972, 974, 974, 68, 'coarse_dirt')
    for z, end, h in ((975, 977, 69), (978, 983, 70), (984, 996, 71)):
        x = 972 if z < 984 else 971
        strip(x, z, x+2, z, h, 'andesite_stairs[facing=south]')
        strip(x, z+1, x+2, end, h, 'coarse_dirt')
    strip(971, 992, 973, 994, 71, 'polished_andesite')
    strip(964, 979, 974, 981, 70)
    strip(963, 979, 963, 981, 71, 'andesite_stairs[facing=west]')
    strip(959, 979, 962, 981, 71, 'coarse_dirt')
    strip(975, 979, 975, 981, 70, 'andesite_stairs[facing=west]')
    strip(976, 979, 976, 981, 69)
    strip(977, 979, 977, 981, 69, 'andesite_stairs[facing=west]')
    strip(978, 979, 980, 981, 68, 'coarse_dirt')
    strip(981, 979, 981, 981, 69, 'stone_brick_stairs[facing=east]')

    # 南口外沿既有坡折东下至廊下。只改两格宽落脚，不平整门外整坡。
    strip(974, 994, 974, 995, 71, 'andesite_stairs[facing=west]')
    strip(975, 994, 975, 995, 70)
    strip(976, 994, 976, 995, 70, 'andesite_stairs[facing=west]')
    strip(977, 994, 977, 995, 69)
    strip(978, 994, 978, 995, 69, 'andesite_stairs[facing=west]')
    strip(979, 994, 980, 995, 68, 'coarse_dirt')
    strip(981, 994, 981, 995, 69, 'stone_brick_stairs[facing=east]')

    # 新构筑物四周会自动退坡。保留原有高路下的两层坡肩，最外沿回到土面。
    # 不动西院腹地和墙外山脊。边界处少量格位的收分由旧坡推排。
    def shoulder(x, z, u, v, h):
        if h == 70:
            b.fill(x, 69, z, u, 69, v, 'dirt')
        b.fill(x, h, z, u, h, v, 'grass_block')
    shoulder(957, 979, 957, 981, 69)
    shoulder(958, 979, 958, 981, 70)
    for z, outer in ((978, 977), (982, 983)):
        shoulder(958, z, 958, z, 69)
        shoulder(959, z, 963, z, 70)
        shoulder(959, outer, 963, outer, 69)
        shoulder(965, z, 971, z, 69)
        shoulder(975, z, 975, z, 69)
    shoulder(971, 983, 971, 983, 70)
    shoulder(970, 983, 970, 983, 69)
    shoulder(975, 983, 975, 983, 69)
    for z, end in ((984, 992), (994, 996)):
        shoulder(969, z, 969, end, 69)
        shoulder(970, z, 970, end, 70)
    shoulder(974, 984, 974, 992, 70)
    shoulder(975, 984, 975, 992, 69)
    shoulder(974, 996, 974, 996, 70)
    shoulder(975, 996, 976, 996, 69)
    shoulder(970, 997, 970, 997, 69)
    shoulder(971, 997, 973, 997, 70)
    shoulder(974, 997, 974, 997, 69)
    shoulder(971, 998, 973, 998, 69)

    # 贴旧廊东沿的横向两格。前一窄带留檐下，向北开，西口借原廊。
    # 廊中心 X984 自南至北保留，屋面西端只抵廊边，不拆原廊瓦。
    b.fill(987, 69, 985, 996, 69, 993, 'stone_bricks')
    b.fill(989, 69, 989, 995, 69, 992, 'spruce_planks')
    b.fill(989, 69, 984, 991, 69, 984, 'stone_brick_stairs[facing=south]')
    for x in (988, 992, 996):
        for z in (986, 988, 993):
            b.set(x, 70, z, 'smooth_stone')
            b.fill(x, 71, z, x, 74, z, 'stripped_spruce_log')
        b.fill(x, 75, 986, x, 75, 993, 'dark_oak_log[axis=z]')
    for x in (988, 996):
        b.fill(x, 70, 989, x, 70, 992, 'stone_bricks')
        b.fill(x, 71, 989, x, 74, 992, 'white_terracotta')
    for z in (986, 988, 993):
        b.fill(988, 75, z, 996, 75, z, 'dark_oak_log[axis=x]')
    for l, r in ((989, 991), (993, 995)):
        b.fill(l, 70, 993, r, 70, 993, 'stone_bricks')
        b.fill(l, 71, 993, r, 74, 993, 'white_terracotta')
        b.fill(l, 74, 988, r, 74, 988, 'spruce_planks')
    b.fill(993, 70, 988, 995, 70, 988, 'spruce_planks')
    b.fill(993, 71, 988, 995, 73, 988, 'spruce_fence')
    b.fill(993, 70, 992, 995, 70, 992, 'spruce_slab')
    b.fill(992, 70, 991, 992, 73, 991, 'stripped_spruce_log')
    b.fill(992, 70, 992, 992, 73, 992, 'spruce_planks')
    b.fill(992, 74, 989, 992, 74, 992, 'dark_oak_log[axis=z]')
    _roof(_Frame(b, 992, 989, 's'), 76, 9, 8, 0, 'gable', 'gray', 'service', (-4, 0, 4))


def _moon_east(b):
    """池水共心月同明。样027-1，折平面临池一面是宽格夹两窄带，进深保留岸脚。"""
    from timber import _Frame, _roof
    # 正屋南北向，向东横出一室。两屋进深总数受东岸和西侧小屋约束。
    # 清理殿内南北轴线，南山以外接西岸露天石道。
    b.fill(917,69,848,923,76,863,'air')
    hall(b,919,69,852,25,13,bays=3,style='garden',facing='e',
         roof='xie',base=1,overhang=2,interior=False)
    b.fill(924,69,846,935,69,858,'polished_andesite')
    b.fill(925,69,848,933,69,856,'spruce_planks')
    b.fill(922,70,849,925,74,855,'air')
    # 两条窄带通侧面，步口避开正对水面的边沿。
    for z in (846,848,856,858):
        b.fill(925,74,z,935,74,z,'dark_oak_log[axis=x]')
        for x in (925,927,933,935):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
            b.fill(x,75,846,x,75,858,'dark_oak_log[axis=z]')
    for z in (848,856):
        b.fill(928,70,z,932,70,z,'mangrove_planks')
        b.fill(928,71,z,932,72,z,'light_gray_stained_glass_pane')
        b.fill(930,71,z,930,72,z,'stripped_spruce_log')
        b.fill(928,73,z,932,73,z,'stripped_spruce_log[axis=x]')
    # 岸线在 X935 外，不把阶搭在空水上。东沿低槛只示临水开敞。
    for z in (846,858):
        b.fill(928,70,z,932,70,z,'dark_oak_fence')
    b.fill(935,70,847,935,70,857,'dark_oak_fence')
    b.fill(935,74,846,935,74,858,'dark_oak_log[axis=z]')
    b.fill(933,74,848,933,74,856,'dark_oak_log[axis=z]')
    for z in (848,856):
        b.set(935,70,z,'smooth_stone')
    for x in (927,933):
        b.set(x,74,852,'lantern[hanging=true]')
    # 西侧通堂，东间两梢只取半扇，横檩压在丁字交接处。
    for a,c in ((849,850),(854,855)):
        b.fill(933,70,a,933,70,c,'spruce_planks')
        b.fill(933,71,a,933,73,c,'light_gray_stained_glass_pane')
    b.fill(933,73,849,933,73,855,'stripped_spruce_log[axis=z]')
    _roof(_Frame(b,930,852,'s'),76,11,13,1,'juan','gray','garden',(-5,-3,3,5))
    # 南山通口仍取旧宽，屋外露天，殿内不叠低屋面。
    b.fill(919,70,864,921,73,864,'air')
    b.fill(919,74,864,921,74,864,'dark_oak_log[axis=x]')
    for x in (918,922):
        b.fill(x,70,864,x,73,864,'stripped_spruce_log')


def _flower_court(b):
    """汇万总春之庙。样027-1与样1203均绘两厢及三面廊，庙东另有普济桥。"""
    _lotus_temple_wing(b, False)
    _lotus_temple_wing(b, True)
    _flowers_five(b)
    # 样027-1南门五开间，门两侧折回接厢廊。中三间逐一对水阶。
    gate(b, 1016, 69, 1040, w=31, d=13)
    for x in (1010, 1016, 1022):
        for z, side in ((1032, 'south'), (1048, 'north')):
            b.fill(x - 2, 69, z, x + 2, 69, z, 'stone_brick_stairs[facing=' + side + ']')
        for z in (1034, 1046):
            b.fill(x - 2, 74, z, x + 2, 74, z, 'stripped_mangrove_log[axis=x]')
            for i in (-2, 2):
                b.fill(x + i, 70, z, x + i, 73, z, 'mangrove_planks')
    for x in (1013, 1019):
        for z in (1034, 1046):
            b.set(x, 70, z, 'smooth_stone')
            b.fill(x, 71, z, x, 75, z, 'stripped_mangrove_log')
        b.set(x, 69, 1032, 'polished_andesite')
    # 下脚收成驳岸，同水阶相接。向水一面不留悬空墙脚。
    for x in range(1000, 1033):
        b.fill(x, 61, 1045, x, 68, 1047, 'stone_bricks')
        b.set(x, 68, 1047, 'polished_andesite')
    # 两侧接廊留出通行口。
    for x in (1001, 1031):
        b.fill(x, 70, 1035, x, 73, 1037, 'air')
        b.fill(x, 74, 1035, x, 74, 1037, 'dark_oak_log[axis=z]')
        b.fill(x, 70, 1038, x, 74, 1038, 'stripped_mangrove_log')
        side = x + (-1 if x < 1016 else 1)
        b.fill(side, 74, 1034, side, 74, 1038, 'dark_oak_log[axis=z]')
    a, c = P(318, 537)
    _tablet(b, a, 75, c + 6, '蕃育群芳')
    # 只示木主和案，不拟神号。中庭图上有长方形轮廓，用低花台表示。
    b.fill(a - 4, 70, c - 4, a + 4, 70, c - 3, 'dark_oak_planks')
    b.fill(a - 3, 71, c - 4, a + 3, 73, c - 4, 'red_terracotta')
    b.fill(a, 71, c - 4, a, 73, c - 4, 'stripped_dark_oak_log')
    for s in (-1, 1):
        b.set(a + s * 3, 71, c - 3, 'potted_oxeye_daisy')
    b.fill(a - 7, 69, c + 16, a + 7, 69, c + 24, 'stone_bricks')
    b.fill(a - 6, 69, c + 17, a + 6, 69, c + 23, 'grass_block')
    for i in (-7, 7):
        for j in (16, 24):
            b.set(a + i, 69, c + j, 'chiseled_stone_bricks')
    for j, flower in enumerate(('allium', 'azure_bluet', 'pink_tulip', 'oxeye_daisy')):
        b.set(a - 3 + j * 2, 70, c + 20, flower)
    # 样1203石舫东岸的小亭、短房，桥向另校样1196。其北早期方水院已撤。
    _lotus_east_rooms(b)
    _path(b, (338, 529), (349, 529), (355, 526.5), width=3)
    _path(b, (355, 526.5), (355, 523), (357, 521), width=3)
    _puji_approach(b)
    _path(b, (357, 539), (358, 539), width=3)


def _yunxiang_west(b):
    """样027-1的方室、四段廊。绢本与水粉本同见攒尖、红窗、灰瓦廊。"""
    x, z = 992, 728
    red = 'stripped_mangrove_log'
    stone = 'smooth_stone'
    beam = 'dark_oak_log[axis=x]'
    tie = 'dark_oak_log[axis=z]'
    # 左右、前后套方，沿用通楼的旧灯线。小室正中不安置无据藏书和案头器。
    b.fill(x-8,69,z-8,x+8,69,z+8,stone)
    b.fill(x-5,69,z-5,x+5,69,z+5,'spruce_planks')
    for i in (-1,1):
        a,c=x+7*i,z+7*i
        b.fill(a,75,z-7,a,75,z+7,tie)
        b.fill(x-7,75,c,x+7,75,c,beam)
        for k in (-1,1):
            b.set(a,70,z+7*k,'polished_andesite')
            b.fill(a,71,z+7*k,a,74,z+7*k,red)
            b.set(a-i,74,z+7*k,'warped_stairs[half=top,facing='+('east' if i==1 else 'west')+']')
            b.set(a,74,z+6*k,'warped_stairs[half=top,facing='+('south' if k==1 else 'north')+']')
        for j in range(-5,6):
            for dx,dz in ((i,0),(0,i)):
                X,Z=x+5*dx+j*abs(dz),z+5*dz+j*abs(dx)
                b.set(X,75,Z,tie if dx else beam)
                if abs(j)==5:
                    b.fill(X,70,Z,X,74,Z,red)
                elif (dx==1 or dz==1) and abs(j)<=1:
                    # 东口接夹廊，南口通院，门扇收在两侧。具体开度未详。
                    b.set(X,74,Z,'mangrove_fence')
                elif abs(j)==2:
                    b.fill(X,70,Z,X,74,Z,red)
                else:
                    b.set(X,70,Z,'mangrove_planks')
                    b.fill(X,71,Z,X,73,Z,'mangrove_fence' if j%2==0 else 'white_stained_glass_pane')
                    b.set(X,74,Z,'warped_fence')
    b.fill(990,69,737,994,69,737,'stone_brick_stairs[facing=north]')
    for a in (989,995):
        for c in (722,734):
            b.set(a,75,c,tie)
            b.set(a,74,c,'warped_planks')
            b.set(a,73,c,'lantern[hanging=true]')
        b.fill(a,75,724,a,75,732,tie)
        b.set(a,74,728,'lantern[hanging=true]')
    # 卷棚改作一顶四面攒尖，角脊挑起，近檐缓、近顶陡。顶饰只借轮廓。
    for i in range(-9,10):
        for j in range(-9,10):
            d,e=sorted((abs(i),abs(j)))
            a,c=x+i,z+j
            if e<=7:
                b.set(a,76,c,'dark_oak_planks' if d==e or not d else 'spruce_planks')
            rise=(14,12,10,8,6,4,3,2,1,0)[e]+max(0,d-7)
            y=76+rise//2
            if e>=8:
                b.fill(a,75,c,a,max(75,y-1),c,'dark_prismarine' if e==8 else 'polished_deepslate')
            elif y>=78:
                b.fill(a,77,c,a,y-1,c,'dark_oak_planks' if d==e else 'deepslate_tiles')
            if d==e:
                top='polished_deepslate' if rise%2 else 'polished_deepslate_slab'
            else:
                top='deepslate_tiles' if rise%2 else 'deepslate_tile_slab'
            b.set(a,y,c,top)
    b.set(x,83,z,'polished_andesite')
    b.set(x,84,z,'diorite_wall')
    b.set(x,85,z,'polished_andesite_slab')
    # 细廊四段，每段五格，旧侧廊在东端升一格。两侧柱间看北山。
    b.fill(999,69,726,1018,69,730,'stone_bricks')
    b.fill(999,69,727,1018,69,729,'polished_andesite')
    for c in (726,730):
        b.fill(999,74,c,1019,74,c,beam)
        for a in (999,1004,1009,1014,1019):
            h=70 if a<1019 else 71
            b.set(a,h,c,stone)
            b.fill(a,h+1,c,a,73,c,red)
            b.set(a,74,c,'warped_planks')
            for k in (-1,1):
                if 999<a+k<1019:
                    b.set(a+k,73,c,'warped_stairs[half=top,facing='+('west' if k>0 else 'east')+']')
    for c in range(725,732):
        d=abs(c-728)
        b.fill(1002,75,c,1019,75,c,beam if d<3 else 'polished_deepslate_slab')
        if d<3:
            b.fill(1001,76,c,1019,76,c,'deepslate_tile_slab' if d==2 else 'deepslate_tiles')
    b.fill(1001,77,728,1019,77,728,'polished_deepslate_slab')
    for a in (1007,1013):
        b.fill(a,74,727,a,74,729,tie)
        b.set(a,73,728,'lantern[hanging=true]')


def _yunxiang_side(b):
    """北卷东山短接两段。两样分缝和晚图外框可对，室用、窗户及南侧廊的开合待考。"""
    red='stripped_mangrove_log'
    stone='smooth_stone'
    beam='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    # X1068 接原东廊。按两间短面处理，南沿小条带作步檐，开向西廊与南面。
    b.fill(1070,69,726,1079,69,736,'stone_bricks')
    b.fill(1069,70,726,1079,70,736,stone)
    b.fill(1069,70,728,1077,70,732,'spruce_planks')
    for c in (727,733,735):
        for a in (1068,1073,1078):
            b.set(a,71,c,stone)
            b.fill(a,72,c,a,74,c,red)
            b.set(a,75,c,'warped_planks')
            b.fill(a,76,727,a,76,735,tie)
        b.fill(1069,75,c,1077,75,c,beam)
    for a in (1069,1070,1071,1072,1074,1075,1076,1077):
        b.set(a,71,727,'stone_bricks')
        b.fill(a,72,727,a,74,727,'white_terracotta')
        if a in (1070,1071,1075,1076):
            b.fill(a,73,727,a,74,727,'white_stained_glass_pane')
        if a<1073:
            b.set(a,74,733,'mangrove_fence')
        else:
            b.set(a,71,733,'mangrove_planks')
            b.fill(a,72,733,a,73,733,'white_stained_glass_pane' if a%2 else 'mangrove_fence')
            b.set(a,74,733,'warped_fence')
    b.fill(1078,71,728,1078,71,732,'stone_bricks')
    b.fill(1078,72,728,1078,74,732,'white_terracotta')
    b.fill(1078,75,728,1078,75,732,tie)
    b.fill(1078,72,729,1078,73,731,'mangrove_fence')
    # 檐口略低于北卷，不高过山面。用灰瓦、小卷棚表小屋，未见晚期剖面。
    for c in range(725,738):
        d=abs(c-731)
        y=76+(6-d)//2
        b.fill(1069,76,c,1079,y,c,'deepslate_tiles')
        b.fill(1069,y,c,1079,y,c,'deepslate_tile_slab' if d%2==0 else 'deepslate_tiles')
        if 726<=c<=736:
            b.set(1079,y,c,'polished_deepslate_slab' if d%2==0 else 'polished_deepslate')
    for a in (1071,1076):
        b.set(a,75,730,tie)
        b.set(a,74,730,'lantern[hanging=true]')
    for n in (1,2):
        b.fill(1070,69,736+n,1072,71-n,736+n,'stone_bricks')
        b.fill(1070,71-n,736+n,1072,71-n,736+n,'stone_brick_stairs[facing=north]')


def _yunxiang_ridge(b):
    """样027-1 后山西高东低，样1196 仍有起伏。两坡间空出背路，不据早本复置山亭。"""
    # 用几段相交的脊线逼近图内山脚。石主要露于西坡的下段与背水一面。
    rises = ((989,698,11,10,7.4), (997,700,10,7,5.5), (984,706,7,7,4.3),
             (1006,700,7,5,2.6), (1016,699,9,5,2.1), (1028,700,12,5,3.2),
             (1041,699,10,5,4.4), (1052,700,10,4,2.9), (1061,701,6,3,1.9),
             # 方室西南另有一舌小阜，室前及通廊柱间随地势留空。
             (975,735,6,10,3.4), (979,741,7,7,4.7), (984,745,6,5,3.2),
             (1003,744,5,4,1.9), (1010,747,5,5,2.7))
    outcrops = ((981,701,4,3,4), (982,708,3,4,3), (992,705,4,3,4),
                (1001,696,3,3,4), (1025,702,3,2,2), (1046,702,4,2,3),
                (984,741,3,3,3), (979,745,3,4,4), (1005,743,4,2,3),
                (1011,746,3,3,4))
    def mound(a, c, rx, rz, h):
        return h*(1-((x-a)/rx)**2-((z-c)/rz)**2)
    tops = {}
    for x in range(969,1068):
        for z in range(688,752):
            soil = max(mound(*s) for s in rises)
            rock = max(mound(*s) for s in outcrops)
            height = int(max(soil,rock)+0.25+((x*13+z*7+x*z)%13)*0.043)
            if height < 1:
                continue
            y = tops[x,z] = 68+height
            face = rock>=soil-0.15
            for j in range(69,y+1):
                if face:
                    stone = ('andesite','stone','tuff','stone','andesite','tuff')
                    m = stone[(x//2+z//2+j//3)%6]
                elif j<y:
                    m = 'dirt'
                else:
                    m = 'moss_block' if (x+z*2)%9<2 else 'grass_block'
                b.set(x,j,z,m)
    # 绢本有松木掩映，借四株欹干表现层次，株数、树位与山高均属推定。
    for a,c,limbs in (
        (979,740,[[(0,3,0),(-2,6,1),(4,1,2)],[(0,3,0),(3,4,1),(3,1,2)]]),
        (987,696,[[(0,3,0),(-2,6,0),(-2,9,1),(4,1,3)],
                  [(0,3,0),(3,5,-1),(3,1,3)],[(0,3,0),(-4,4,1),(3,1,2)]]),
        (999,701,[[(1,4,0),(3,7,-1),(3,1,3)],[(1,4,0),(-2,5,1),(3,1,2)]]),
        (1038,699,[[(-1,4,0),(0,7,0),(4,1,3)],[(-1,4,0),(-4,5,1),(3,1,2)]]),
    ):
        _bank_tree(b,a,tops[a,c],c,limbs,pine=True)


def _yunxiang_return(b):
    """图53后殿，五间房身两山带廊。知过堂在南，不把后添一卷拆成隔院。"""
    # 最外两条柱间留作侧廊。内壁靠第二道柱，夹廊西通小室。
    for x0,x1,side in ((1020,1027,-1),(1068,1061,1)):
        lo,hi=sorted((x0,x1))
        b.fill(lo,71,720,hi,75,735,'air')
        b.fill(lo,70,720,hi,70,735,'smooth_stone')
        b.fill(x1,71,720,x1,71,735,'stone_bricks')
        b.fill(x1,72,720,x1,75,735,'white_terracotta')
        for z in (720,724,732,735):
            for x in (x0,x1):
                b.set(x,71,z,'smooth_stone')
                b.fill(x,72,z,x,75,z,'stripped_warped_stem')
        b.fill(x1,73,725,x1,74,731,'white_stained_glass_pane')
        for z in (726,728,730):
            b.fill(x1,73,z,x1,74,z,'spruce_fence')
        if side < 0:
            b.fill(x1,71,727,x1,74,729,'air')
            b.fill(x1,75,727,x1,75,729,'spruce_log[axis=z]')
            b.fill(1018,70,727,1018,70,729,'stone_brick_stairs[facing=east]')
        for z in (720,735):
            b.fill(lo,75,z,hi,75,z,'spruce_log[axis=x]')
    # 中线贯通，合檐处保留一列隔扇。南卷内不挂无原件可校的《知过论》。
    b.fill(1028,71,738,1060,75,738,'air')
    b.fill(1028,70,736,1060,70,739,'spruce_planks')
    for x in (1033,1040,1048,1055):
        b.set(x,71,738,'smooth_stone')
        b.fill(x,72,738,x,75,738,'stripped_warped_stem')
    for x in (1036,1052):
        b.fill(x,75,739,x,76,739,'spruce_log[axis=z]')
        b.set(x,74,739,'lantern[hanging=true]')


def _shenxiu_gallery(b):
    """慎修思永后卷三面廊。样027-11-1 及六尺廊深，分段参考图193。"""
    # 北五间内檐与台内柱位不变，后檐与两山分别出四格，廊心留连续三格。
    red = 'stripped_mangrove_log'
    xbeam = 'dark_oak_log[axis=x]'
    zbeam = 'dark_oak_log[axis=z]'
    paint = 'warped_planks'
    tile = 'deepslate_tiles'
    slate = 'deepslate_tile_slab'
    stone = 'smooth_stone'
    axes = (1022, 1026, 1034, 1041, 1047, 1054, 1062, 1066)
    def column(x, z):
        b.set(x,71,z,'smooth_sandstone')
        b.fill(x,72,z,x,76,z,red)
        b.set(x,77,z,paint)
    b.fill(1021,69,762,1067,69,776,'stone_bricks')
    b.fill(1021,70,762,1067,70,765,stone)
    b.fill(1021,70,762,1067,70,762,'polished_andesite')
    # 后檐明间下阶，不把铺心上方的槛窗开作门。踏心和垂带取图193的宽窄比。
    for dz in (1,2):
        b.fill(1041,69,762-dz,1047,71-dz,762-dz,'stone_bricks')
        b.fill(1041,71-dz,762-dz,1047,71-dz,762-dz,'stone_brick_stairs[facing=south]')
        for i in (1040,1048):
            b.fill(i,69,762-dz,i,71-dz,762-dz,'polished_andesite')
    for z in range(762,766):
        for x in range(1042,1047):
            b.set(x,70,z,'polished_diorite' if (x+z)%2 else 'smooth_stone')
    # 红柱与里缝对位，梁端出挑。后卷脊高沿既有歇山顶，转角两坡按退步交圈。
    b.fill(1022,78,762,1066,78,762,xbeam)
    b.fill(1022,77,762,1066,77,762,paint)
    for x in axes:
        column(x,762)
        b.fill(x,78,761,x,78,766,zbeam)
        b.set(x,77,761,'warped_stairs[half=top,facing=south]')
        b.set(x,77,763,'dark_oak_stairs[half=top,facing=north]')
    for side in (-1,1):
        x = 1044 + 22 * side
        a = x - 4 * side
        face = 'east' if side < 0 else 'west'
        b.fill(x+side,70,766,a+side,70,776,stone)
        b.fill(x+side,70,762,x+side,70,776,'polished_andesite')
        b.fill(x,78,762,x,78,777,zbeam)
        b.fill(x,77,762,x,77,776,paint)
        for z in (762,766,773):
            column(x,z)
            b.fill(x+side,78,z,a,78,z,xbeam)
            b.set(x+side,77,z,'warped_stairs[half=top,facing='+face+']')
            if z>762:
                b.set(x-side,77,z,'dark_oak_stairs[half=top,facing='+('west' if side<0 else 'east')+']')
        # 两山短墙止于正宇北檐。东南一门按图54底样，西山不配造。
        b.fill(a,71,775,a,76,777,'white_terracotta')
        b.fill(a,71,775,a,71,777,'stone_bricks')
        b.fill(a,71,777,a,76,777,red)
        if side==1:
            b.fill(a,71,775,a,73,776,'air')
            b.fill(a,74,775,a,74,776,zbeam)
            b.fill(a,75,775,a,75,776,'warped_fence')
            b.set(a,73,775,'dark_oak_stairs[half=top,facing=north]')
            b.set(a,73,776,'dark_oak_stairs[half=top,facing=south]')
        # 为夜行给两个转角各留一盏灯，非实录灯位。
        b.fill(x-2*side,77,763,x-2*side,78,763,'dark_oak_log')
        b.set(x-2*side,76,763,'lantern[hanging=true]')
    for x in range(1020,1069):
        for z in range(760,777):
            # 从北、东西墙线取较大外伸量，檐口下不残留通用瓦块。
            dx = abs(x-1044)-18
            dz = 766-z
            d = max(dx,dz)
            if d<1:
                continue
            h = 79 if d<=3 else 78
            if d>=4 and z<774:
                for y in (79,80):
                    if b.get(x,y,z):
                        b.set(x,y,z,'air')
            cap = (dx==dz or (min(dx,dz)>=4 and d==6))
            if d<=3 and b.get(x,78,z) not in (xbeam,zbeam,'dark_oak_log'):
                b.set(x,78,z,tile)
            if d==6:
                b.set(x,78,z,tile if cap else slate)
            elif d==5:
                b.set(x,78,z,tile)
            elif d==4:
                b.set(x,79,z,slate)
            else:
                b.set(x,h,z,slate if d==3 else tile)
            if cap:
                b.set(x,h,z,'polished_deepslate')
                b.set(x,h+1,z,'polished_deepslate_slab')


def _shenxiu_porch(b):
    """样027-11-1与《查工册》对读。前卷五开间敞厅，后台外侧围廊。"""
    red = 'stripped_mangrove_log'
    beam = 'dark_oak_log[axis=x]'
    tie = 'dark_oak_log[axis=z]'
    paint = 'warped_planks'
    stone = 'smooth_stone'
    # 前卷原有两重槛窗，是常式殿身围护。五间敞厅只在正宇面保留门窗。
    b.fill(1028,71,800,1060,76,814,'air')
    b.fill(1028,70,800,1060,70,815,'stone_bricks')
    b.fill(1028,71,815,1060,76,815,'air')
    for x in (1028,1034,1041,1047,1054,1060):
        b.set(x,71,815,stone)
        b.fill(x,72,815,x,76,815,red)
        b.fill(x,77,800,x,77,814,tie)
        b.set(x,76,814,paint)
        b.set(x,76,813,'dark_oak_stairs[half=top,facing=south]')
    # 绢本正面阶与东侧阶，西侧同留步口。两山敞开，压枋仍承原屋顶。
    for side,face in ((-1,'east'),(1,'west')):
        x=1044+16*side
        b.fill(x,76,800,x,76,814,paint)
        b.fill(x,77,800,x,77,814,tie)
        for z in (801,808):
            b.set(x,71,z,stone)
            b.fill(x,72,z,x,75,z,red)
        for i in (1,2):
            a=x+i*side
            b.fill(a,69,809,a,71-i,813,'stone_bricks')
            b.fill(a,71-i,809,a,71-i,813,'stone_brick_stairs[facing='+face+']')
    # 清代外檐记红柱绿装修。压板下留足五间净口，保留中央原匾、檐柱与梁架。
    for x in (1030,1037,1051,1058):
        b.fill(x,76,815,x+1,76,815,'warped_fence')
    for x in (1034,1054):
        b.set(x,76,804,paint)
        b.set(x,75,804,'lantern[hanging=true]')
    _shenxiu_gallery(b)
    # 样027-11-1正宇南面里三间，次间四分。沿用丈尺册所记红柱绿装修，保留明间通口。
    # 暖色通窗改为槛上四格，扇心与设色深浅推拟。
    for x in (1032, 1050):
        b.fill(x,72,796,x+6,72,796,'warped_planks')
        for k in (1,3,5):
            b.fill(x+k,73,796,x+k,75,796,'stripped_warped_stem')
        b.fill(x,76,796,x+6,76,796,'warped_planks')
        b.fill(x,77,796,x+6,77,796,'warped_fence')
    # 样027-11-1底样和贴样均有明间四分。边扇留在槛线上，中扇向里转。
    # 开向、腰档和上格为示意。收扇止于794，793仍可横穿，前卷不添门。
    for side in (-1,1):
        x = 1044 + 3*side
        for u,z in ((x+side,796),(x,796),(x,795),(x,794)):
            b.set(u,71,z,paint)
            b.set(u,72,z,'stripped_warped_stem[axis=x]' if z==796 else 'stripped_warped_stem[axis=z]')
            b.fill(u,73,z,u,74,z,'warped_fence' if z==795 or u!=x else 'stripped_warped_stem')
            b.set(u,75,z,paint)
    b.fill(1040,76,796,1048,76,796,'stripped_warped_stem[axis=x]')
    b.fill(1040,77,796,1048,77,796,'warped_fence')

    # 北檐五间连续槛窗，无新门。北炕原位留通高采光。
    for lo,hi in ((1026,1034),(1034,1041),(1041,1047),(1047,1054),(1054,1062)):
        for x in range(lo+1,hi):
            b.set(x,72,766,paint)
            # 图54北边各间两处分线，取三分点。扇内格心不另定式。
            r = round((hi-lo)/3)
            b.fill(x,73,766,x,75,766,'stripped_warped_stem' if x in (lo+r,hi-r) else 'white_stained_glass_pane')
            b.set(x,76,766,'warped_fence')
    # 三间支摘窗。在原明间窗两侧各加一段活动窗意，内侧各留两格通戏场。
    for lo,hi in ((1032,1034),(1054,1056)):
        b.fill(lo,71,779,hi,71,779,'dark_oak_planks')
        b.fill(lo,72,779,hi,76,779,'white_stained_glass_pane')
        b.fill(lo,74,779,hi,74,779,'spruce_planks')
        b.fill(lo,76,779,hi,76,779,'warped_fence')
    _shenxiu_theatre(b)
    _shenxiu_screens168(b)
    # 天花下旧亭重合的短柱头，改用横向通梁承接东西梢架，梁下仍见双圆光。
    b.fill(1026,78,772,1053,78,772,beam)
    b.fill(1055,78,772,1062,78,772,beam)
    # 依图54正宇宝座三面踏跺与两旁一对插屏，屏芯从素。踏跺与后围屏仍在原地。
    for sign in (-1,1):
        i=1044+sign*8
        for z in (785,789):
            b.fill(i-1,71,z,i+1,71,z,'dark_oak_slab')
            b.fill(i,71,z,i,75,z,'stripped_spruce_log')
        b.fill(i,75,785,i,75,789,tie)
        b.fill(i,72,786,i,74,788,'smooth_sandstone')
        b.fill(i,71,786,i,71,788,'dark_oak_planks')
    b.fill(1041,77,784,1047,77,784,beam)
    b.fill(1043,72,786,1045,72,786,'birch_stairs[facing=north]')
    b.fill(1043,72,787,1045,72,787,'birch_slab')
    for i in (1042,1046):
        b.fill(i,72,786,i,72,787,'dark_oak_planks')
        b.set(i,73,786,'dark_oak_slab')
        b.set(i,75,785,'yellow_terracotta')


def _shuiyun_screen(b):
    """绢本二十三，东面三处朱棂圆光在栏后。槛下灰白，南段露方窗。"""
    red = 'mangrove_fence'
    post = 'stripped_mangrove_log'
    # 东边廊深四格。内线留两处通行，门宽及室内隔扇开度为通行推定。
    b.fill(998,70,811,998,74,829,'white_terracotta')
    b.fill(998,70,811,998,70,829,'polished_andesite')
    b.fill(998,74,811,998,74,829,'dark_oak_log[axis=z]')
    for z in (818,822,823):
        b.fill(998,70,z,998,73,z,'air')
    for z in (814,824,829):
        b.fill(998,70,z,998,74,z,post)
    for z in (812,816,820):
        b.fill(998,72,z-1,998,72,z+1,red)
        b.fill(998,71,z,998,73,z,red)
        for offset,d in ((-1,'north'),(1,'south')):
            for y,half in ((71,'bottom'),(73,'top')):
                b.set(998,y,z+offset,'smooth_quartz_stairs[facing='+d+',half='+half+']')
    b.fill(998,72,825,998,73,828,red)
    # 临院侧仅低栏和柱。北面青柱，南段木色，中间浅墩落在灰脚上。
    b.fill(1002,70,811,1002,73,829,'air')
    b.fill(1002,70,811,1002,70,821,red)
    b.fill(1002,70,825,1002,70,829,red)
    for z in (811,814,816,818,821,825,829):
        b.set(1002,70,z,'polished_andesite')
        pole = 'stripped_warped_stem' if z<818 else 'stripped_spruce_log'
        if z in (814,816,821,825):
            pole = 'warped_fence' if z<818 else 'spruce_fence'
        b.fill(1002,71,z,1002,74,z,'smooth_quartz' if z==818 else pole)
    b.fill(1002,74,819,1002,74,829,'dark_oak_log[axis=z]')
    # 入廊口折向南段。石阶形制与高差为游戏取整，避开花台。
    b.fill(1004,69,822,1004,69,824,'stone_brick_stairs[facing=west]')


def _shuiyun_return181(b):
    """水云轩。东面窗棂退在圆洞后，北转廊外角方接，西北旧折墙内收透格。"""
    # 绢本第二十三景。圆光为墙上开口，朱棂在口内，外柱为又一层。
    # 木柱及阶的位置按画意取整。保留既有里口 Z818、822–823。
    for c in (812,816,820):
        b.fill(997,70,c-1,997,70,c+1,'polished_andesite')
        b.fill(997,71,c-1,997,73,c+1,'mangrove_fence')
        b.fill(997,74,c-1,997,74,c+1,'dark_oak_log[axis=z]')
        # 四角之间接浅色窄边。铁材只取薄片，非史料所指窗扇。
        b.set(998,72,c,'air')
        b.set(998,72,c-1,'iron_trapdoor[open=true,facing=south]')
        b.set(998,72,c+1,'iron_trapdoor[open=true,facing=north]')
        b.set(998,71,c,'iron_trapdoor[half=bottom]')
        b.set(998,73,c,'iron_trapdoor[half=top]')
    # 次圆背后隔扇端头接木框，不用正宇的圆光窗槽数替算小轩。
    b.fill(996,71,816,996,73,816,'green_stained_glass_pane')
    b.fill(997,70,814,997,74,814,'stripped_mangrove_log')
    b.set(1002,70,814,'mangrove_fence')
    b.fill(1002,71,814,1002,73,814,'air')
    b.set(1002,74,814,'warped_planks')
    b.set(1002,70,813,'polished_andesite')
    b.fill(1002,71,813,1002,74,813,'warped_fence')
    b.set(1002,71,818,'stone_bricks')
    # 样027-1，北端转角是整方，以下三格等分。廊心、旧檐口及接殿石级不移。
    beam='dark_oak_log[axis=x]'
    b.fill(998,69,797,999,69,798,'stone_bricks')
    for x in range(997,1000):
        for z in range(796,799):
            b.set(x,75,z,'deepslate_tile_slab' if x==997 or z==796 else 'deepslate_tiles')
    b.set(999,76,798,'deepslate_tile_slab')
    b.fill(998,74,797,1005,74,797,beam)
    b.fill(998,74,797,998,74,810,'dark_oak_log[axis=z]')
    b.fill(1002,74,797,1002,74,810,'dark_oak_log[axis=z]')
    for x,z in ((1000,797),(998,799),(998,802),(998,805),(1002,805)):
        b.fill(x,70,z,x,73,z,'air')
    # 归并折角横枋和旧撑。灯留原位，以横梁另承。
    for x,z in ((1000,798),(999,799),(1001,799),(999,802),(999,805),(1001,805)):
        b.set(x,73,z,'air')
    b.fill(999,74,802,1001,74,802,'air')
    for z in (801,804,807):
        b.fill(999,74,z,1001,74,z,beam)
        for x,d in ((999,'west'),(1001,'east')):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+d+']')
    for x,z in ((998,797),(1002,797),(998,801),(1002,801),(998,804),(1002,804),(998,807),(1002,807)):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,72,z,'stripped_mangrove_log')
        b.set(x,73,z,'dark_prismarine')
    # 绢本轩西北枝下有青格，上缘起坡。只在两图共见的退墙横段表现，不增门屋。
    for x in range(968,981):
        b.set(x,72,798,'air')
        b.set(x,72,800,'air')
        b.fill(x,70,799,x,73,799,'stripped_warped_stem' if x%4==0 else 'warped_fence')
        b.set(x,74,799,'warped_planks')
        n=abs(x-974)
        if n<=3:
            b.set(x,75,799,'warped_fence')
        slope='warped_stairs[facing='+('east' if x<974 else 'west')+']'
        b.set(x,75+(n<=3),799,'warped_slab' if n in (6,3) else
              slope if n in (5,2) else 'warped_planks')


def _shuiyun(b):
    """绢本二十三与样027-1、样1203。小轩三间向东，曲廊从东北角出。"""
    post = 'stripped_mangrove_log'
    red = 'mangrove_fence'
    stone = 'smooth_stone'
    panel = 'white_terracotta'
    glass = 'white_stained_glass_pane'
    # 南北柱列，东西各留一条边廊。南山墙的两扇小方窗见绢本。
    b.fill(981, 69, 809, 1003, 69, 831, stone)
    b.fill(982, 69, 810, 1002, 69, 830, 'stone_bricks')
    for z in (810,830):
        b.fill(982,70,z,1002,70,z,'polished_andesite')
        b.fill(982,71,z,1002,74,z,panel)
        b.fill(982,75,z,1002,75,z,'dark_oak_log[axis=x]')
        for center in (987,997):
            b.fill(center-1,72,z,center+1,73,z,glass)
            b.fill(center,72,z,center,73,z,red)
            b.fill(center-1,71,z,center+1,71,z,'spruce_planks')
            b.fill(center-1,74,z,center+1,74,z,'spruce_planks')
    # 两侧廊架与西隔扇。东面两排分内墙与外栏。
    for x in (982,985,998,1002):
        b.fill(x,75,811,x,75,829,'dark_oak_log[axis=z]')
        b.fill(x,74,811,x,74,829,'warped_planks')
        if x in (998,1002):
            continue
        if x == 985:
            b.fill(x,70,811,x,70,829,'spruce_planks')
            b.fill(x,71,811,x,73,829,glass)
            for z in (813,820,827):
                b.fill(x,71,z,x,73,z,red)
        else:
            b.fill(x,70,811,x,70,829,red)
        for z in (811,816,824,829):
            b.set(x,70,z,'andesite')
            b.fill(x,71,z,x,74,z,post)
    _shuiyun_screen(b)
    # 图55光绪修样仅供比照。三间之间各隔一缝，正中让出过口，不照抄修缮清单。
    for z in (816,824):
        b.fill(986,75,z,997,75,z,'dark_oak_log[axis=x]')
        b.fill(986,74,z,997,74,z,'dark_oak_fence')
        for x in (986,987,988,989,994,995,996,997):
            b.set(x,70,z,'dark_oak_planks')
            b.fill(x,71,z,x,73,z,'green_stained_glass_pane' if x%2 else 'warped_fence')
        for x in (989,994):
            b.fill(x,70,z,x,74,z,'stripped_spruce_log')
    # 北室小案、南室临窗坐板均为示意。帘扇位置及室内设色从简。
    for x in (989,993):
        b.fill(x,70,812,x,70,813,'dark_oak_planks')
    b.fill(990,70,812,992,70,813,'dark_oak_slab[type=top]')
    b.fill(988,70,828,995,70,829,'spruce_slab')
    for z in (813,827):
        b.fill(995,74,z,995,75,z,'stripped_spruce_log')
        b.set(995,73,z,'lantern[hanging=true]')
    # 不安屋脊。栏内素面，未见上屋梯位。
    b.fill(981,76,809,1003,76,831,'smooth_stone')
    b.fill(982,77,810,1002,77,830,'smooth_stone')
    for x in (982,1002):
        b.fill(x,78,810,x,78,830,red)
    for z in (810,830):
        b.fill(982,78,z,1002,78,z,red)
    for i in range(0,21,5):
        for x,z in ((982+i,810),(982+i,830),(982,810+i),(1002,810+i)):
            if i in (0,20):
                b.set(x,78,z,post)
                b.set(x,79,z,'smooth_stone_slab')
    # 西北退角院墙与相邻短房，绢本枝下可见格扇轮廓。
    wall(b,966,69,790,966,799,height=4)
    wall(b,966,69,799,982,799,height=4)
    wall(b,982,69,799,982,810,height=4)
    for x in range(969,981):
        if x%4:
            b.fill(x,70,799,x,72,799,'warped_fence')
    # 依图53从小轩东北角接向正殿西南步廊。换级在侧廊末端。
    gallery(b,1000,69,810,1000,799)
    gallery(b,1000,69,799,1005,799)
    b.fill(999,70,809,1001,74,811,'air')
    b.fill(999,75,810,1001,75,810,'dark_oak_log[axis=x]')
    b.fill(1005,69,798,1007,69,800,stone)
    b.fill(1006,70,798,1006,70,800,'stone_brick_stairs[facing=east]')
    b.fill(1005,75,797,1007,75,801,'deepslate_tiles')
    b.fill(1005,76,799,1007,76,799,'polished_deepslate')
    # 浅石围台在南墙与池岸之间。绢本所画奇石花木只取疏密和高低。
    b.fill(985,69,833,999,69,839,'smooth_stone_slab')
    b.fill(986,69,834,998,69,838,'grass_block')
    for x in (985,999):
        for z in (833,839):
            b.set(x,69,z,'smooth_stone')
            b.set(x,70,z,'smooth_stone_slab')
    for x,z,h in ((986,836,70),(987,835,71),(987,836,72),(988,835,71),(989,836,70),(990,837,70),
                  (995,835,70),(996,836,71),(997,836,70),(997,837,70)):
        b.fill(x,70,z,x,h,z,'andesite' if x%2 else 'tuff')
    for x,z,h in ((987,835,72),(986,836,71),(989,836,71),(997,836,71),(996,836,72)):
        b.set(x,h,z,'mossy_cobblestone_slab')
    for x,z,f in ((987,837,'red_tulip'),(990,835,'white_tulip'),(991,835,'pink_tulip'),
                  (994,838,'allium'),(996,837,'fern'),(997,834,'red_tulip'),
                  (995,837,'pink_tulip'),(986,834,'fern'),(989,838,'fern')):
        b.set(x,70,z,f)
    # 绢本二十三，花台正面三片浅色栏心。旧台边与南路标高不变，长边约十四格。
    # 侧面两片之间取低半级，让登临处可返院内，非清代台阶实录。北、西背面借南、东做法。
    for z in (833,839):
        for x in range(985,1000):
            b.set(x,69,z,'smooth_quartz')
        for x in (985,990,994,999):
            b.set(x,70,z,'smooth_quartz_slab')
        for x in (989,995):
            b.set(x,70,z,'air')
        for i,j in ((986,988),(991,993),(996,998)):
            b.fill(i,69,z,j,69,z,'polished_diorite')
    for x,face in ((985,'east'),(999,'west')):
        for z in (834,835,837,838):
            b.set(x,69,z,'smooth_quartz_stairs[half=top,facing='+face+']')
        b.set(x,69,836,'smooth_quartz_slab' if x==999 else 'polished_diorite')
        for z in (835,837):
            b.set(x,70,z,'smooth_quartz_slab')
    # 小轩南墙双窗摹绢本朱棂、灰框。平顶南面两段红栏中见一处浅色分柱。
    for c in (987,997):
        for h in (71,74):
            b.fill(c-1,h,830,c+1,h,830,'polished_andesite')
        for x in (c-2,c+2):
            b.fill(x,72,830,x,73,830,'polished_andesite')
        b.fill(c-1,72,830,c+1,73,830,red)
    b.fill(982,75,830,1002,75,830,'oxidized_cut_copper')
    b.fill(982,75,831,1002,75,831,'smooth_quartz_slab[type=top]')
    b.fill(982,76,831,1002,76,831,'polished_diorite')
    b.set(992,78,830,'smooth_quartz')
    for z in (816,824):
        b.set(1002,78,z,'smooth_quartz')
    # 南岸沿旧坡落两级，保留自然水线。只是踏石，未据此安设码头。
    for x,z,y in ((983,849,68),(984,849,68),(985,849,68),
                  (983,853,67),(984,853,67),(985,853,67)):
        b.set(x,y,z,'andesite_stairs[facing=north]')
        b.set(x,y-1,z,'andesite')
    for x,z in ((981,855),(982,856),(983,856),(984,856),(985,856),(986,855)):
        b.set(x,66,z,'andesite' if x%2 else 'mossy_cobblestone')
        b.set(x,65,z,'tuff')


def _lianxi_returns150(b):
    """样027-1西岸横屋东带与样1203殿东南方框外的退岸，两处均不复旧院通廊。"""
    # 横屋东两间以东另有窄带，背景样图跨到楼西耳的两条廊至晚图看不清。
    # 只收一进披檐。靠山一列仍是原阶，外檐柱随阶下降一格，不在两屋间封门。
    xbeam = 'dark_oak_log[axis=x]'
    zbeam = 'dark_oak_log[axis=z]'
    for z in range(961,970):
        for x in range(1002,1005):
            if not 963 <= z <= 966:
                b.set(x,68,z,'polished_andesite' if z in (961,969) else 'andesite')
        b.set(1003,74,z,zbeam)
        b.set(1004,73,z,zbeam)
    for z in (961,963,967,969):
        b.set(1004,69,z,'smooth_stone')
        b.fill(1004,70,z,1004,72,z,'stripped_mangrove_log')
        b.fill(1002,73,z,1004,73,z,xbeam)
        b.set(1005,73,z,'dark_oak_stairs[half=top,facing=west]')
    for z in range(960,971):
        b.set(1002,74,z,zbeam)
        b.set(1003,75,z,'deepslate_tile_slab')
        b.set(1004,74,z,'deepslate_tiles')
        b.set(1005,74,z,'deepslate_tile_slab')
    # 南北通走，不堵穿山，南梢一段坐槛。夹道中线在 X1005。
    b.set(1004,69,968,'dark_oak_slab')
    b.set(1003,72,968,'lantern[hanging=true]')
    b.set(1003,73,968,xbeam)
    b.set(1004,73,968,xbeam)

    # 咸丰末样及故宫河道全图，折栏东有岸肩，南绕方台收窄。
    # 就一格水深的浅床叠石，不动深槽与荷叶。各横排从 X1092 向东，
    # 0 齐水，1 露一格，2 露两格，3 收到台外沿以下。段间留几处低凹。
    rows = (
        (810, ('0','1','10','20','1','10','11','210','210','20')),
        (820, ('210','210','221','210','110','210','21','210','210','2110')),
        (830, ('2210','3210','221','211','210','2210','3210','321','310','320')),
        (840, ('321','2210','2110','211','110','21','10','0')),
    )
    rock = ('tuff','andesite','stone','mossy_cobblestone','andesite','tuff','stone')
    for first,section in rows:
        for z,profile in enumerate(section,first):
            for x,depth in enumerate(profile,1092):
                top = 65 + int(depth)
                for y in range(65,top+1):
                    mat = rock[(x*3 + y*2 + z + z//3) % len(rock)]
                    if y==top and top>=67 and x==1092 and z%5 in (1,2):
                        mat = 'moss_block'
                    b.set(x,y,z,mat)
    for x,z,y in ((1092,815,67),(1093,817,67),(1092,824,67),(1093,828,67),
                  (1094,830,67),(1093,835,68),(1092,842,68),(1093,844,67)):
        b.set(x,y,z,'andesite_slab')


def _lianxi_east_rail(b):
    """样1203殿东南转角和方框。石栏与花台据光绪样027-4比照，栏距、做法留拟。"""
    # 咸丰图正宇中线至方台中心约43格。横出一小段再转南，方台东侧贴岸。
    stone = 'smooth_stone'
    rail = 'andesite_wall'
    cap = 'smooth_stone_slab'
    for x,z,X,Z in ((1082,796,1089,800),(1085,801,1089,835),(1083,836,1091,844)):
        b.fill(x,67,z,X,68,Z,'stone_bricks')
        b.fill(x,69,z,X,69,Z,stone)
    b.fill(1083,69,797,1088,69,799,'polished_andesite')
    b.fill(1086,69,800,1088,69,835,'polished_andesite')
    b.fill(1082,70,797,1082,70,799,'stone_brick_stairs[facing=west]')
    # 内、外两道栏分别转角。长栏南端的两个望柱同时作方台的入口柱。
    b.fill(1082,70,796,1089,70,796,rail)
    b.fill(1082,70,800,1085,70,800,rail)
    b.fill(1085,70,800,1085,70,835,rail)
    b.fill(1089,70,796,1089,70,835,rail)
    def pier(x,z):
        b.set(x,70,z,stone)
        b.set(x,71,z,cap)
    # 样027-4为后出修样。样1203仅定折向和方框，栏段取修样相对疏密。
    # 外横栏三段、内横栏两段。南行外十内九，交角疏，近台略密。
    for x in (1082,1084,1086,1089):
        pier(x,796)
    for x in (1082,1083,1085):
        pier(x,800)
    for z in (802,806,810,814,818,821,825,829,832):
        pier(1089,z)
    for z in (805,810,814,818,821,825,828,832):
        pier(1085,z)
    for x in (1083,1091):
        b.fill(x,70,836,x,70,844,rail)
    for z in (836,844):
        b.fill(1083,70,z,1091,70,z,rail)
    b.fill(1086,70,836,1088,70,836,'air')
    # 北口沿用三格，另三边近等分。东边台身循原岸包脚，台外不打桩。
    for i in (0,3,5,8):
        pier(1083,836+i)
        pier(1091,836+i)
        pier(1083+i,844)
    for x in (1085,1089):
        pier(x,836)
    for z in range(796,846):
        b.set(1091,66,z,'tuff' if z%5 in (0,1) else 'andesite')
        if 836 <= z <= 844:
            b.set(1091,68,z,'polished_andesite')
        elif z in (796,798,799,805,809,810,811,817,823,824,829,832,834,835,845):
            b.set(1091,67,z,'mossy_cobblestone' if z%3 else 'tuff')
    # 样1203方框南侧仍有一弧岸，最南处偏方框中线以西。样027-1只参照石脚。
    # 以旧岸为根，向西南渐低。附陆石脚止于已有莲叶前，右手水湾不补平。
    for x,z,k in ((1073,849,'andesite'),(1074,850,'tuff'),(1075,852,'andesite'),
                  (1077,847,'mossy_cobblestone'),(1081,847,'andesite'),(1082,847,'tuff'),
                  (1085,847,'stone'),(1086,847,'tuff'),(1089,847,'mossy_cobblestone')):
        b.set(x,66,z,k)
    # 各排的两端止在水皮或略出水。下层接自然池底，不做整片砌台。
    for z,left,right,lo,hi in ((848,1079,1090,1081,1089),(849,1080,1088,1081,1087),
                               (850,1080,1085,1080,1085),(851,1081,1085,1082,1085),
                               (852,1081,1085,1082,1084),(853,1082,1084,1082,1083),
                               (854,1083,1084,1083,1083)):
        for x in range(left,right+1):
            # 留现有苇根贴水的浅口。
            if x==1088 and z==848:
                continue
            if z>=853:
                b.set(x,64,z,'andesite' if x==1083 else 'stone')
            b.set(x,65,z,'tuff' if (x-z)%3 else 'andesite')
            if lo<=x<=hi:
                b.set(x,66,z,('andesite','stone','tuff','mossy_cobblestone')[(x+z//2)%4])
    for x,z in ((1081,848),(1082,848),(1084,849),(1085,849),(1087,848),(1083,852)):
        b.set(x,67,z,'andesite_slab')
    # 新石脚会改变近地植被净距。两处旧苇根下临浅水，沿第51版保留原高。
    for x,z,top in ((1071,849,68),(1088,847,67)):
        b.set(x,65,z,'coarse_dirt')
        b.fill(x,66,z,x,top,z,'sugar_cane')
    # 光绪图平面作花台，原图北沿的横线连续。为看清岸、台关系保留游览口。
    # 降低中间花圃，减少一个整台的错觉。原植被与高度不详。
    b.fill(1085,69,838,1089,69,842,'polished_andesite')
    b.fill(1086,69,839,1088,69,841,'grass_block')
    for x,z,plant in ((1086,839,'fern'),(1087,839,'white_tulip'),(1087,840,'pink_tulip'),
                      (1088,841,'allium'),(1086,841,'red_tulip')):
        b.set(x,70,z,plant)


def _altar_channel(b):
    """天神坛所在长岛西头。晚图将坛墙外的水面与南北两条水道分开。
    以样1196校水陆，以1203校西北曲口、岛东折回。坡度和整数宽度为推排。
    """
    # 现状未切开的地峡。水道西通武陵春色东汊，东入田字房前湖。
    for x in range(1150,1234):
        u=(x-1150)/83
        c=1248+round(5*u*u-3*min(u*3,1))
        r=8+round(3*abs(u-.55))
        b.water(x,c-r,x,c+r)
    # 北侧岸线下有小湾。东侧山嘴向北出挑，分出坛院东口和北隔水两条短跨。
    seq=((1308,1310,1318),(1310,1306,1321),(1313,1302,1323),(1316,1300,1325),
         (1323,1300,1327),(1329,1296,1328),(1335,1293,1331),(1342,1291,1334),
         (1348,1288,1341),(1352,1287,1346),(1357,1282,1352),(1361,1281,1358))
    for (z0,x0,r0),(z1,x1,r1) in zip(seq,seq[1:]):
        for z in range(z0,z1):
            t=(z-z0)/(z1-z0)
            left,right=round(x0+t*(x1-x0)),round(r0+t*(r1-r0))
            for i in range(3):
                d=i*2
                if left+d<=right-d and z>=1308+d:
                    b.land(left+d,z,right-d,z,66+i)
    # 殿西及坛墙外原有的山势保留。山口缓向坛墙收脚。
    b.land(1190,1286,1257,1309)
    b.land(1200,1309,1257,1325)
    b.land(1218,1324,1256,1328)
    # 明堂南面的地面向西舒展。山脊中段和临北岸的浅沟不打平。
    for x in range(1256,1271):
        b.land(x,1317,x,1322)
    for z in range(1312,1350):
        b.land(1311,z,1317,z)
    # 东来步路在墙外折南，不在东墙另开门。
    for x in range(1227,1260):
        for z in range(1326,1329):
            b.set(x,68,z,'andesite'if (x*3+z)%7 else 'gravel')
    for z in range(1318,1328):
        b.fill(1258,68,z,1260,68,z,'andesite')
    for x in range(1259,1315):
        if x<1271 or x>1305:
            b.fill(x,68,1318,x,68,1320,'andesite' if x%5 else 'stone')
    for z in range(1312,1349):
        b.fill(1313,68,z,1315,68,z,'andesite'if z%7 else 'gravel')


def _tian_shen_tan(b):
    """样1704与1203围墙内三间。1196为简写，西南角以两份细图为准。
    只落三间殿与南面入口。殿宇色彩、柱高、短门和供案均作推拟，不补匾名神像。
    """
    # 北、西两墙在折回处相接，不以矩形抹去西南缺角。
    joints=((1225,1322),(1203,1322),(1203,1309),(1192,1309),
            (1192,1288),(1254,1288),(1254,1322),(1233,1322))
    for (ax,az),(cx,cz) in zip(joints,joints[1:]):
        wall(b,ax,69,az,cx,cz,height=5,color='red',tile='gray')
    for x,z in joints[1:-1]:
        b.fill(x,69,z,x,69,z,'polished_andesite')
        b.fill(x,70,z,x,72,z,'red_terracotta')
    # 南墙中段门屋。两山短墙接住围墙，山面收于瓦下，门扇傍内侧留中路。
    b.fill(1225,68,1319,1233,68,1325,'stone_bricks')
    for x in (1225,1233):
        b.fill(x,69,1321,x,73,1323,'red_terracotta')
        b.fill(x,69,1321,x,69,1323,'stone_bricks')
    for x in (1226,1232):
        b.fill(x,69,1322,x,69,1322,'polished_andesite')
        b.fill(x,70,1322,x,73,1322,'stripped_mangrove_log')
        b.fill(x,70,1320,x,72,1321,'mangrove_planks')
        b.fill(x,69,1320,x,69,1321,'polished_andesite')
        b.set(x,71,1321,'stripped_dark_oak_log[axis=z]')
    b.fill(1227,68,1320,1231,68,1324,'polished_andesite')
    b.fill(1225,73,1322,1233,73,1322,'dark_prismarine')
    for z in (1320,1324):
        b.fill(1224,74,z,1234,74,z,'dark_oak_log[axis=x]')
        b.fill(1224,75,z,1234,75,z,'deepslate_tile_stairs[facing='+('south'if z<1322 else'north')+']')
    b.fill(1225,74,1321,1233,74,1323,'spruce_planks')
    b.fill(1224,75,1321,1234,75,1323,'deepslate_tiles')
    b.fill(1224,76,1322,1234,76,1322,'polished_deepslate_slab')
    for x in (1225,1233):
        b.fill(x,74,1319,x,74,1325,'dark_oak_log[axis=z]')
        b.set(x,75,1319,'deepslate_tile_slab')
        b.set(x,75,1325,'deepslate_tile_slab')
    for x in (1224,1234):
        b.set(x,76,1322,'polished_deepslate')
        b.set(x,77,1322,'deepslate_brick_slab')
    for x in (1226,1232):
        b.set(x,73,1324,'lantern[hanging=true]')
    # 殿在院落北部略偏东，南面三间。院心留空，仅用引道衔接门与阶。
    b.fill(1228,68,1305,1230,68,1319,'smooth_stone')
    for x in (1227,1231):
        b.fill(x,68,1305,x,68,1319,'andesite')
    hall(b,1229,69,1298,19,11,bays=3,style='temple',tile='gray',roof='ying',
         base=2,h=8,overhang=2,interior=False)
    # 后壁正中留木板，不把殿堂当成可穿过的过道。
    b.fill(1227,71,1293,1231,74,1293,'mangrove_planks')
    b.fill(1227,75,1293,1231,75,1293,'dark_prismarine')
    # 小型木案，神位保持素面。西、东次间不补传说中的陪祀对象。
    b.fill(1226,71,1295,1232,71,1295,'dark_oak_planks')
    b.fill(1228,72,1295,1230,72,1295,'stripped_spruce_log[axis=x]')
    b.fill(1229,73,1295,1229,74,1295,'stripped_dark_oak_log')
    b.set(1229,75,1295,'dark_oak_slab')
    for x in (1227,1231):
        b.set(x,72,1295,'lantern')
        b.set(x,71,1297,'dark_oak_fence')
    b.fill(1227,72,1297,1231,72,1297,'dark_oak_slab[type=top]')
    b.set(1229,73,1297,'flower_pot')
    for x in (1228,1230):
        b.set(x,73,1297,'red_candle[candles=2,lit=true]')
    for x in (1224,1234):
        b.fill(x-1,71,1296,x+1,71,1296,'spruce_planks')
        b.set(x,72,1296,'potted_bamboo')
    for x in (1226,1229,1232):
        b.set(x,71,1299,'brown_carpet')
    for x in (1212,1244):
        b.fill(x-2,68,1311,x+2,68,1311,'andesite')


def _rice_crossings(b):
    """样1081两处过水口另见样1196、1203。南接长岛与坛墙的两处取自后两图。
    背景水位和岸线由总装输出反查。柱列、桥面、颜色和高差并无详样。
    """
    def span(north,c,l,r,tide,paint):
        def at(v,y,u,block):
            x,z=(c+u,v) if north else (v,c+u)
            b.set(x,y,z,block)
        beam='z' if north else 'x'
        cross='x' if north else 'z'
        # 只保护原水道。避免模型把桥板投影当成路基。
        for u,(lo,hi) in enumerate(tide,-4):
            if north:b.water(c+u,lo,c+u,hi)
            else:b.water(lo,c+u,hi,c+u)
        # 立脚只占两侧，水中留通道。木梁另用横枋托住，两端歇在干岸。
        p,q=l+4,r-4
        for v in (p,q):
            for u in (-2,2):
                for y in range(62,69):
                    at(v,y,u,'stripped_spruce_log')
            for u in range(-2,3):
                at(v,68,u,'stripped_dark_oak_log[axis='+cross+']')
            for u in (-2,2):
                for step in (-1,1):
                    cf=('north' if step==1 else 'south')if north else('west'if step==1 else'east')
                    at(v+step,68,u,'spruce_stairs[half=top,facing='+cf+']')
        for v in range(l-3,r+4):
            dist=min(v-l,r-v)
            low=dist<0
            end=dist==-3
            face=('south'if v<l else'north')if north else('east'if v<l else'west')
            for u in range(-2,3):
                outside=abs(u)==2
                if low:
                    for y in range(65,69):
                        at(v,y,u,'polished_andesite' if y==68 else 'stone_bricks')
                if not low:
                    if u in (-2,0,2) or dist==0:
                        at(v,69,u,'stripped_spruce_log[axis='+(cross if dist==0 else beam)+']')
                else:
                    at(v,69,u,'stone_bricks' if outside else 'stone_brick_stairs[facing='+face+']' if end else 'smooth_stone')
                if outside:
                    at(v,70,u,'polished_andesite' if low else 'stripped_spruce_log[axis='+beam+']')
                    post=end or dist in (0,4) or (dist>6 and (v-p)%5==0 and q-v>2)
                    if low:
                        at(v,70,u,('stripped_'+paint+'_log') if end else paint+'_fence')
                        if end:at(v,71,u,paint+'_slab')
                        # 上段柱脚高出一级，低栏末端续到高栏标高。
                        if dist==-1:at(v,71,u,paint+'_fence')
                    else:
                        at(v,71,u,'stripped_'+paint+'_log' if post else paint+'_fence')
                        if post:at(v,72,u,paint+'_slab')
                else:
                    if dist>=0:at(v,70,u,'spruce_planks'if v in (p,q)else 'oak_planks')
                    elif dist==-1:at(v,70,u,'oak_stairs[facing='+face+']')
        # 每个踏口自桥头向岸上接至现有平地。
        for u in (-1,0,1):
            for step,run in ((-1,l),(1,r)):
                for j in (4,5,6):
                    at(run+j*step,68,u,'smooth_stone'if j==4 else'andesite')
    # 右侧稻香亭东北，北接丰乐轩西坡。
    span(True,1321,1042,1063,[(1042,h)for h in (1061,1061,1061,1061,1062,1062,1063,1063,1063)],'spruce')
    # 两座错开小殿之东，北田的横埂正对东山麓的短跨。
    span(False,1170,1679,1699,[(1680,1699)]*3+[(1679,1699)]+[(1679,1698)]*5,'dark_oak')
    # 田字房西南过水到长岛西头。桥南再转西，过东汊入天神坛。
    span(True,1314,1287,1307,[(1287,1307)]*6+[(1288,1307)]*3,'mangrove')
    span(False,1319,1276,1299,[(1276,1299)]*9,'spruce')


def _field_southeast(b):
    """田字房东南水口，通坐石临流西岸。样1196水色止于斜口，样1704和1203皆有此线。
    与东面的直桥分开，北头贴近田畦。桥宽、起拱及栏色是地形与通行推拟。
    """
    # 逐列保留基线的两道水边，不让斜向桥板的外轮廓在水下生土。
    edge=((1211,1235),(1211,1235),(1211,1234),(1210,1234),(1210,1233),
          (1209,1233),(1209,1232),(1208,1231),(1208,1231),(1207,1230),
          (1207,1230),(1206,1229),(1206,1229),(1205,1228),(1205,1228),
          (1204,1227),(1204,1226),(1203,1225),(1202,1225),(1201,1224),
          (1200,1223),(1198,1223),(1196,1222),(1194,1221),(1191,1221),
          (1188,1220),(1185,1220),(1179,1219),(1177,1219))
    for x,(lo,hi) in enumerate(edge,1650):b.water(x,max(lo,1196),x,min(hi,1238))
    def center(z):return 1655+min(18,max(0,round((z-1203)*2/3)))
    for z in range(1196,1239):
        c=center(z)
        st=min(z-1203,1230-z)
        face='south' if z<1216 else 'north'
        if st<-2:
            b.fill(c-2,68,z,c+2,68,z,'andesite'if st<-4 else 'polished_andesite')
            continue
        if st<2:
            b.fill(c-3,66,z,c+3,68,z,'stone_bricks')
        for x in range(c-2,c+3):
            if st==-2:b.set(x,69,z,'stone_brick_stairs[facing='+face+']')
            elif st==-1:b.set(x,69,z,'polished_andesite')
            elif st==0:
                b.set(x,69,z,'polished_andesite')
                b.set(x,70,z,'oak_stairs[facing='+face+']')
            else:
                b.set(x,70,z,'spruce_planks'if z in (1211,1222)else 'oak_planks')
                if abs(x-c)<=1 or st<=2:b.set(x,69,z,'stripped_spruce_log[axis=z]')
        if z in (1211,1222):
            for s in (-1,1):
                b.fill(c+3*s,62,z,c+3*s,68,z,'stripped_dark_oak_log')
            b.fill(c-3,68,z,c+3,68,z,'stripped_spruce_log[axis=x]')
            b.fill(c-3,69,z,c+3,69,z,'stripped_dark_oak_log[axis=x]')
        # 每次错移补外肘。栏下顺梁连续，接触的是面，不取对角作连接。
        for s in (-1,1):
            x=c+3*s
            turn=0<=st and center(z+s)!=c
            for j in range(1+int(turn)):
                u=x+j*s
                if st<0:
                    b.set(u,69,z,'polished_andesite')
                    b.set(u,70,z,'stripped_dark_oak_log' if st==-2 else'dark_oak_fence')
                    if st==-2:b.set(u,71,z,'dark_oak_slab')
                    if st==-1:b.set(u,71,z,'dark_oak_fence')
                else:
                    b.set(u,69,z,'stripped_spruce_log[axis='+('x'if j else'z')+']')
                    b.set(u,70,z,'stripped_dark_oak_log[axis=z]')
                    post=not j and z in (1203,1207,1211,1216,1222,1226,1230)
                    b.set(u,71,z,'stripped_dark_oak_log'if post else'dark_oak_fence')
                    if post:b.set(u,72,z,'dark_oak_slab')


def _peach_north_channel(b):
    """花神庙西南，桃花坞东北。样026-001北缘、027-1南缘，合看1704与1203。
    宽取庙门面阔约六分之一。短木跨、石岸、栏枋均为推拟。保留庙门正中的登舟石阶。
    """
    # 护住原河水。水下不砌墩，桥枕落在两端原有旱岸上。
    C=979
    b.water(C-4,1045,C+4,1057)
    for z,step,side in ((1044,-1,'south'),(1058,1,'north')):
        # 梁枕以下一顺一丁，外两肩以石脚收进草坡。
        for j in (0,1,2):
            a=z+j*step
            b.fill(C-2,65+j//2,a,C+2,67,a,'stone_bricks')
            b.fill(C-2,68,a,C+2,68,a,'polished_andesite' if not j else 'andesite')
            for x in (C-2,C+2):
                b.set(x,67,a,'andesite' if j==1 else 'polished_andesite')
        a=z+3*step
        b.fill(C-2,66,a,C+2,68,a,'stone_bricks')
        b.fill(C-1,69,a,C+1,69,a,'stone_brick_stairs[facing='+side+']')
        for x in (C-2,C+2):
            b.set(x,69,a,'polished_andesite')
            b.set(x,70,a,'stone_brick_slab')
        for dist in (4,5):
            a=z+dist*step
            b.fill(C-1,68,a,C+1,68,a,'andesite' if dist==5 else 'smooth_stone')
    # 低梁下留连续两格净空，中缝和外侧各置顺木。牛腿退入岸端。
    for x in (C-2,C,C+2):
        b.fill(x,68,1045,x,68,1057,'stripped_spruce_log[axis=z]')
    for z in (1045,1046,1056,1057):
        for x in (C-2,C+2):
            b.set(x,67,z,'spruce_stairs[half=top,facing='+('north' if z<1051 else 'south')+']')
    for z in range(1042,1061):
        end=z in (1042,1060)
        if end:b.fill(C-2,68,z,C+2,68,z,'stripped_oak_log[axis=x]')
        b.fill(C-1,69,z,C+1,69,z,'spruce_planks' if end else 'oak_planks')
        for x in (C-2,C+2):
            b.set(x,69,z,'stripped_spruce_log[axis=z]')
            post=end or z in (1046,1051,1056)
            b.set(x,70,z,'stripped_mangrove_log' if post else 'mangrove_fence')
            if post:b.set(x,71,z,'mangrove_slab')
    # 引路落在实测六十九格标高的岸线上。西接山坡、北侧转入庙外侧路。
    # 027-1西廊外侧开间已敞开，顺廊脚落一踏到岸路。台阶只放在原柱间。
    for x in range(C-1,994):
        for z in (1039,1040):
            b.set(x,68,z,'andesite' if (x+z)%5 else 'gravel')
    for x in range(990,994):
        b.set(x,68,1038,'andesite')
        b.set(x,69,1038,'stone_brick_stairs[facing=north]')
    for z in (1036,1037,1038):
        b.fill(C-1,68,z,C+1,68,z,'andesite')
    for i in range(1,8):
        for z in (1062,1063):
            b.set(C-i,68,z,'andesite' if (i+z)%4 else 'gravel')


def _lianxi_northwest(b):
    """样027-1西北陆桥，样1704、1203比岸。朱栏与双脚取绢本早景。"""
    # 石岸围岛，北回入东水口，南端就现有西汊接合。只给水域，床高随地形。
    bends = ((916,809,6),(920,793,6),(937,772,8),(944,750,10),
             (946,738,9),(944,721,9),(944,711,8),(946,693,9),(949,684,9),
             (961,675,9),(977,671,9),(988,666,10),(1015,663,10),
             (1047,662,9),(1066,664,10),(1091,667,9),(1105,671,8),
             (1127,682,7))
    rows = {}
    for (x,z,r),(u,v,s) in zip(bends,bends[1:]):
        n = max(abs(u-x),abs(v-z))
        for k in range(n+1):
            a = round(x+(u-x)*k/n)
            c = round(z+(v-z)*k/n)
            h = r+(s-r)*k/n
            for dz in range(-int(h),int(h)+1):
                d = int(sqrt(h*h-dz*dz))
                rows.setdefault(c+dz,[]).append((a-d,a+d))
    for z,runs in sorted(rows.items()):
        left,right = sorted(runs)[0]
        for x,u in sorted(runs)[1:]:
            if x>right+1:
                b.water(left,z,right,z)
                left=x
            right=max(right,u)
        b.water(left,z,right,z)

    # 两头折向，中板直通。绢本朱栏止于横木，水中两对脚，各以一道枨联结。
    # 中段收为三板，开度、厚度和高差为推拟。两旁不置灯，不作活动机关。
    for x in (941,951):
        b.fill(x,68,691,x,68,695,'stripped_spruce_log[axis=z]')
        b.fill(x,66,692,x,66,694,'oak_slab[type=top]')
        for z in (691,695):
            b.fill(x,62,z,x,68,z,'stripped_oak_log')
    for z in (692,693,694):
        b.fill(942,69,z,950,69,z,'stripped_oak_log[axis=x]' if z!=693 else 'oak_planks')
    for end,step,direction in ((936,1,'east'),(956,-1,'west')):
        for k in range(6):
            x=end+step*k
            z=693-step*(2-k//2)
            for side in (-2,2):
                b.set(x,69,z+side,'stripped_spruce_log[axis=x]')
                b.set(x,70,z+side,'stripped_mangrove_log' if k in (0,5) else 'mangrove_fence')
            b.fill(x,69,z-1,x,69,z+1,'oak_planks')
            if k==0:
                b.fill(x,64,z-3,x,68,z+3,'andesite')
                b.fill(x-step,66,z-3,x-step,68,z+3,'stone_bricks')
                b.fill(x-step,69,z-1,x-step,69,z+1,'oak_stairs[facing='+direction+']')
                for side in (-2,2):
                    b.set(x-step,69,z+side,'polished_andesite')
            elif k<5:
                for side in (-2,2):
                    b.set(x,68,z+side,'spruce_slab[type=top]')
        # 折角沿外缘补短栏，内缘留通行口。横板与侧梁同高。
        for x,z in ((end+2*step,693-4*step),(end+step,693+step),
                    (end+4*step,693-3*step),(end+3*step,693+2*step)):
            b.set(x,69,z,'spruce_planks')
            b.set(x,70,z,'mangrove_fence')
    # 样027-1：两岸收至端横木。只在折板投影内将岸脚退到既有石台。
    # 抵消地形生成时对低桥板的填土；不削 Z688、698 的岸坡，不加桩。
    for x, z in ((937, 689), (955, 692)):
        b.water(x, z, x, z + 5)
    # 绢本两端红栏下可见厚边，中板薄。两次错折处下衬半格，收回既有横枋。
    for x,z in ((938,689), (937,694), (940,690), (939,695),
                (954,697), (955,692), (952,696), (953,691)):
        b.set(x,68,z,'spruce_slab[type=top]')
    # 桥口石驳与背山小径只取方位，落脚时接西方室以南原平地。
    for x,z,d in ((936,691,-1),(956,695,1)):
        b.land(x+d,z-3,x+5*d,z+3)
        for i in range(2,6):
            for j in range(-2,3):
                b.set(x+i*d,68,z+j,'andesite' if abs(j)==2 else 'smooth_stone')
        for side in (-1,1):
            for k,h in enumerate((68,68,67,67,66)):
                a=x+d*(k//3)
                b.fill(a,64,z+side*(k+4),a,h,z+side*(k+4),'tuff' if k%2 else 'andesite')
    # 东北角石脚连到岸，不在驳石背后留单格水窝。
    b.fill(957,64,689,957,67,689,'tuff')
    for a,c,u,v in ((916,690,930,692),(962,694,969,696),(968,697,970,715),
                    (954,704,956,706),
                    (965,714,967,716),(963,715,965,750),(964,750,991,752)):
        b.land(a,c,u,v)
        for x in range(a,u+1):
            for z in range(c,v+1):
                b.set(x,68,z,'andesite' if (x+z)%5 else 'stone')

    # 样027-1桥南两岸随弯叠石，东岸留一块平石供回望，石级不作河埠。
    for zs,edge,side in ((695,(936,936,935,935,935,935,935,934,934,934,934,934,934),-1),
                         (699,(954,954,954,954,953,953,953,953,953,953,952,952),1)):
        for j,x in enumerate(edge):
            z=zs+j
            if b.get(x,66,z):
                continue
            h=(67,67,68,67,66,67,67,66,66,67,67,68,67)[j]
            b.fill(x,64,z,x,h,z,('tuff','andesite','stone','mossy_cobblestone')[j%4])
            if j in (1,4,7,10):
                b.set(x,h+1,z,'andesite_slab' if j%2 else 'mossy_cobblestone_slab')
            if h<=67 and not b.get(x+side,68,z):
                b.fill(x+side,66,z,x+side,68,z,'tuff' if j%3 else 'andesite')
    b.land(957,704,968,706)
    for x in range(957,968):
        b.set(x,68,705,'andesite' if x%3 else 'stone')

    _shuiyun_return181(b)


def _lianxi_bank_levels(b):
    """沿冻结地形原来的两条等高线锁定干岸。防止补土逐段淹没相邻的低滩。"""
    # 从花台南沿向东，一行一段，先取上坡，再取其南面低一格的岸脚。
    for z,(lo,hi) in enumerate(((989,995),(988,998),(986,1002),(987,1005),
                                (987,1008),(987,1010),(988,1013),(986,1016),
                                (995,1018),(998,1029),(1002,1029),(1005,1029),
                                (1007,1029),(1010,1029)),849):
        b.land(lo,z,hi,z,67)
    b.land(1023,854,1028,857,67)
    b.land(1029,854,1030,854,67)
    for z,(lo,hi) in enumerate(((1031,1038),(1028,1039),(1027,1040),(1026,1040),
                                (1025,1040),(1025,1040),(1025,1040),(1024,1041),
                                (1024,1031),(1024,1029)),844):
        b.land(lo,z,hi,z,67)
    b.land(1032,848,1038,848,66)
    for z,(lo,hi) in enumerate(((990,994),(990,997),(990,1001),(989,1003),
                                (995,1006),(998,1009),(1002,1012),(1005,1014),
                                (1007,1017),(1010,1023),(1013,1029),(1015,1029),
                                (1018,1029),(1024,1029)),853):
        b.land(lo,z,hi,z,66)
    b.land(1026,859,1026,859,66)
    b.land(1026,860,1027,860,66)
    b.land(1026,861,1029,862,66)
    b.land(1029,860,1029,860,66)
    # 大写 Y67，小写 Y66，点号为跳过。
    # 地形一旦锁高，地表会改为一片草皮。保留原来露出的块石、苔斑。
    material={'a':'andesite','s':'stone','t':'tuff','m':'moss_block','o':'cobblestone','c':'mossy_cobblestone'}
    material.update({'g':'gravel','d':'coarse_dirt'})
    for z,(x,faces) in enumerate((
        (1029,'ASS'),(1028,'CTG.....A...D'),(1028,'TT..A'),(1031,'DGAD.....G'),
        (987,'SOTATTAM'),(987,'OMTsttttACT'),(987,'A.Aoaact.ttTATT'),
        (988,'STmoo.asmmmtasMMS'),(988,'Tasttscst.ast.tcMTSS'),
        (995,'o..sa.mmattsTTM..................T'),(998,'o.ssat.tm.cmSOA................T'),
        (1002,'st....tssomTTS'),(1009,'st.amoSAS'),(1008,'mt...sattsSCTT......m'),
        (1010,'saamoc.sosao.....a'),(1014,'oa.csmam'),(1016,'mst.........t'),
        (1018,'cmmt..a.a.m'),(1026,'t')),848):
        for dx,code in enumerate(faces):
            if code!='.':
                b.set(x+dx,67 if code.isupper() else 66,z,material[code.lower()])
    # 标高约束会排除自动岸树。仍用原树种、根点、树形编号，略去侵入路面的下垂梢。
    from grove import tree
    from blockstates import string
    for x,y,z,k,n in ((998,66,856,0,2),(1005,67,856,2,2),(1019,66,863,2,3)):
        for dx,dy,dz,i in zip(*tree(k,n)):
            bx,by,bz=x+int(dx),y+int(dy),z+int(dz)
            state=string(i)
            if by<70 and 'leaves' in state:
                continue
            other=b.get(bx,by,bz)
            if other is None or 'leaves' in other:
                b.set(bx,by,bz,state)


def _east_ridge125(b):
    """濂溪东岸。样027-1右沿东北小坳为八边，样1203仍有独立圈记。"""
    # 与南面的三间短屋之间留山。八边平面循图，柱高、攒尖、石阶和栏槛推拟。
    pavilion(b,1225,69,739,size=9,sides=8,tile='gray',base=1,h=6)
    for dx in (-1,0,1):
        for z in (732,746):
            b.set(1225+dx,68,z,'andesite')
    # 山跟外沿有断续石笔。以露石收脚，保留西岸原坡与水线，不连成墙。
    for x,z,h in ((1217,733,1),(1216,733,2),(1215,734,1),(1216,734,1),
                  (1216,737,1),(1217,738,2),(1217,739,1),(1218,741,1),
                  (1218,742,2),(1219,742,2),(1220,743,1)):
        b.set(x,68,z,'andesite')
        b.set(x,69,z,'tuff' if (x+z)%2 else 'stone')
        if h==2:
            b.set(x,70,z,'andesite_slab' if z%2 else 'andesite')
    b.fill(1221,68,732,1223,68,732,'coarse_dirt')
    b.fill(1220,68,733,1221,68,733,'andesite')
    b.fill(1219,68,733,1219,68,739,'coarse_dirt')
    b.fill(1225,68,747,1227,68,747,'coarse_dirt')


def _yunxiang_precinct173(b):
    # 样027-1南卷双线，谢满禄旧照的外柱、两端窄间及后退槛墙。
    # 仍用原台、南阶、匾托和中路。两侧从前廊折回接卷处，五间内槽另立。
    posts = (1026,1029,1034,1040,1048,1054,1059,1062)
    def pillar(x,z):
        b.set(x,71,z,'smooth_stone')
        b.fill(x,72,z,x,75,z,'stripped_warped_stem')
        b.set(x,76,z,'dark_prismarine')
    b.fill(1026,71,746,1062,75,746,'air')
    for x,back in ((1026,1029),(1062,1059)):
        b.fill(x,71,739,x,75,746,'air')
        b.fill(x,76,739,x,76,746,'dark_prismarine')
        pillar(x,742)
        b.fill(x+(1 if x==1026 else -1),71,738,x+(1 if x==1026 else -1),75,738,'air')
        b.fill(back,71,739,back,71,743,'stone_bricks')
        b.fill(back,72,739,back,76,743,'white_terracotta')
        b.fill(back,77,741,back,77,743,'spruce_log[axis=z]')
        pillar(back,738)
        pillar(back,742)
    for x in range(1026,1063):
        if x in posts:
            pillar(x,747)
        elif x not in (1033,1055) and not 1041<=x<=1047:
            b.set(x,76,747,'dark_oak_fence')
        if not 1041<=x<=1047 and x not in (1027,1032,1039,1049,1056,1061):
            b.set(x,77,747,'dark_prismarine' if x in posts else 'dark_oak_planks')
        if not 1029<=x<=1059:
            continue
        b.set(x,77,744,'spruce_log[axis=x]')
        b.set(x,76,744,'dark_prismarine')
        if x in posts:
            pillar(x,744)
        elif not 1041<=x<=1047:
            b.set(x,71,744,'stone_bricks')
            b.set(x,72,744,'spruce_planks')
            b.fill(x,73,744,x,74,744,'white_stained_glass_pane')
            b.set(x,75,744,'dark_oak_fence')

    # 岛上另一座。样027-1六棱，样1203、书00005462在方室西北石间另留圈。
    # 取西坡南肩避松枝。台下随坡薄收，南坡一线沿石递降，未据此另开院门。
    x,z = 985,705
    for j,half in enumerate((2,3,3,4,3,3,2),-3):
        for i in range(-half,half+1):
            a,c = x+i,z+j
            core='smooth_stone' if abs(i)==half or abs(j)==3 else 'spruce_planks'
            if (j>=0 and (i>=2 or i<=-3)) or (j<0 and i<=-2):
                b.set(a,72,c,'andesite')
            if i==-4 or (i<0 and j<0):
                b.set(a,71,c,'stone')
            b.set(a,73,c,core)
            if j<0:
                b.set(a,74,c,'air')
            if abs(j)==3 or abs(i)==half:
                b.set(a,79,c,'dark_prismarine')
                b.set(a,78,c,'dark_oak_fence')
    for i in (-3,3):
        for j in (-3,0,3):
            b.set(x+i,79,z+j,'dark_prismarine')
    for i,j in ((-4,0),(-2,-3),(2,-3),(4,0),(2,3),(-2,3)):
        b.set(x+i,74,z+j,'smooth_stone')
        b.fill(x+i,75,z+j,x+i,78,z+j,'stripped_mangrove_log')
        b.set(x+i,79,z+j,'warped_planks')
    for j in range(-4,5):
        for i in range(-5,6):
            d = max(5*abs(j),4*abs(i)+2*abs(j))
            if d>21:
                continue
            y = 80+sum(d<=r for r in (14,9,5,0))
            ridge = j==0 or abs(2*abs(i)-abs(j))<=1
            b.set(x+i,y,z+j,'polished_deepslate' if ridge else 'deepslate_tiles')
            if y>80:
                b.set(x+i,y-1,z+j,'deepslate_tiles' if y>=83 else 'dark_oak_planks')
            if d>=20 and ridge:
                b.set(x+i,y+1,z+j,'polished_deepslate_slab')
    b.set(x,85,z,'stone_brick_wall')
    b.set(985,72,709,'andesite')
    for j in range(5):
        b.set(985,73-j,709+j,'andesite_stairs[facing=north]')

    # 北汊外岸山坳方框（样027-1），与岛内六边、下游八边均分开。
    # 早绢本给四柱、低攒尖及石笋轮廓。北口就坡，南面石级止于干岸。
    X,Z = 1146,681
    for x in range(X-4,X+5):
        for z in range(Z-4,Z+4):
            rim = x in (X-4,X+4) or z in (Z-4,Z+3)
            b.set(x,71,z,'smooth_stone' if rim else 'polished_andesite')
            if z<=680 and x>=1148:
                b.set(x,72,z,'air')
            for y in range(68,71):
                if y>=70 or (y==69 and z>=681) or (y==68 and z>=683):
                    b.set(x,y,z,'stone_bricks' if rim and y==70 else 'andesite')
    for x in range(X-3,X+4):
        b.fill(x,68,685,x,69,685,'andesite')
        b.set(x,70,685,'smooth_stone')
        for z,g in ((686,70),(687,69),(688,68)):
            if abs(x-X)<=1:
                b.fill(x,67,z,x,g-1,z,'andesite')
                b.set(x,g,z,'stone_brick_stairs[facing=north]')
            elif abs(x-X)==2 and z<688:
                b.fill(x,67,z,x,g,z,'tuff')
        if abs(x-X)<=1:
            b.set(x,71,685,'stone_brick_stairs[facing=north]')
        elif abs(x-X)==2:
            b.set(x,71,685,'smooth_stone_slab[type=bottom]')
    # 最末踏步的落脚点仍在旱岸，顺原有肩石向东转，不伸向河中。
    for x in (1145,1146,1147):
        b.set(x,67,689,'tuff' if x!=1146 else 'andesite')
    for dx in (-3,3):
        for dz in (-3,3):
            x,z = X+dx,Z+dz
            b.set(x,72,z,'smooth_stone')
            b.fill(x,73,z,x,76,z,'stripped_warped_stem')
            b.set(x,77,z,'dark_prismarine')
    for i in range(-3,4):
        for d in (-3,3):
            for x,z in ((X+i,Z+d),(X+d,Z+i)):
                if abs(i)<3:
                    b.set(x,76,z,'dark_oak_fence')
                    b.set(x,77,z,'spruce_planks')
                if abs(i)==2:
                    b.set(x,75,z,'dark_oak_slab[type=top]')
    for i in range(-5,6):
        for j in range(-5,6):
            d = max(abs(i),abs(j))
            x,z = X+i,Z+j
            h = 78+(5-d)//2+max(0,2-d)
            if d<2:
                b.set(x,h-1,z,'deepslate_tiles')
            if abs(i)==abs(j):
                b.set(x,h,z,'polished_deepslate')
                if d in (4,5):
                    b.set(x,h+1,z,'deepslate_tile_slab[type=bottom]')
            else:
                b.set(x,h,z,'deepslate_tiles' if d%2==0 else 'deepslate_tile_slab[type=bottom]')
    b.set(X,83,Z,'polished_blackstone')
    b.set(X,84,Z,'stone_brick_wall')
    for x,z,foot,cap,skin in (
            (1140,682,68,72,'tuff'),(1141,683,68,74,'andesite'),
            (1141,684,67,71,'stone'),(1142,685,67,70,'tuff'),
            (1140,684,67,69,'mossy_cobblestone'),(1143,686,67,69,'stone'),
            (1151,681,72,75,'tuff'),(1152,681,72,78,'andesite'),
            (1152,680,73,76,'stone'),(1153,681,73,74,'tuff'),
            (1153,683,72,76,'stone'),(1152,683,71,74,'tuff'),
            (1151,684,71,73,'andesite'),(1150,685,70,72,'tuff'),
            (1150,686,69,70,'stone'),(1149,687,69,69,'mossy_cobblestone'),
            (1141,685,67,68,'mossy_cobblestone'),(1142,686,67,68,'andesite'),
            (1143,687,67,67,'tuff'),(1149,685,70,71,'andesite'),
            (1148,688,68,68,'mossy_cobblestone'),
            (1141,682,68,73,'andesite'),(1151,682,72,73,'stone'),
            (1153,682,72,75,'tuff'),(1150,684,71,72,'mossy_cobblestone')):
        b.fill(x,foot,z,x,cap,z,skin)
        if cap-foot>=3:
            b.set(x,cap+1,z,'andesite_slab[type=bottom]')


def yunxiang173(A,low,book=None,ox=0,oz=0):
    # 小亭在合成山坡上就地落脚，避免把整片地势改为自动补岸。
    from voxel import B
    import numpy as np
    from blockstates import sid,NAME
    from connections import repair
    b=B()
    _yunxiang_precinct173(b)
    foot=sorted({(x+dx,y+dy,z+dz) for x,y,z in b.blocks
                 for dx,dy,dz in ((0,0,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0))})
    x,y,z=(np.array(foot,dtype='i4')-(ox,low,oz)).T
    old=A[z,y,x].copy()
    for (i,j,k),material in b.blocks.items():
        prev=NAME[int(A[k-oz,j-low,i-ox])]
        if prev=='water' or 'sign' in prev:
            raise ValueError(('濂溪北殿与北汊原格待核',i,j,k,prev))
        A[k-oz,j-low,i-ox]=sid(material)
    repair(A,x,y,z)
    new=A[z,y,x]
    ids=np.flatnonzero(new!=old)
    if book is not None:
        book.extend([*foot[n],int(old[n]),int(new[n])] for n in ids)
    return len(ids)


def _lianxi_court135(b):
    """两卷间的透花曲墙与后廊。样027-1、1203定势，旧照仅参照幸存部分。"""
    # 曲墙自北房台边起，弯出抱厦，分别收在正宇西北、东北角柱。
    # 三面台明顶已有包边，墙在边石上起。两弯按各自平面转折，不镜像。
    west = ((1020,739),(1020,741),(1019,741),(1019,744),(1018,744),
            (1018,746),(1017,746),(1017,748),(1016,748),(1016,750),
            (1015,750),(1015,756),(1014,756),(1014,758),(1013,758),
            (1013,760),(1012,760),(1012,761),(1011,761),(1011,763),
            (1010,763),(1010,765),(1009,765),(1009,768),(1008,768),(1008,775))
    east = ((1073,736),(1073,740),(1074,740),(1074,744),(1075,744),
            (1075,747),(1076,747),(1076,750),(1077,750),(1077,752),
            (1078,752),(1078,755),(1079,755),(1079,758),(1080,758),
            (1080,762),(1081,762),(1081,770),(1080,770),(1080,776))
    # 知过堂旧照两端见透花，其余段、分档与材料从简。门取西壁小框，北让至原径。
    for line, joints in ((west,(744,751,755,761,767,773)), (east,(741,747,753,760,766,772))):
        for (x,z),(u,v) in zip(line,line[1:]):
            for i in range(min(x,u),max(x,u)+1):
                for j in range(z,v+1):
                    if i==1015 and 752<=j<=754:
                        continue
                    if (i,j) not in (line[0],east[-1]):
                        b.set(i,69,j,'stone_bricks')
                        b.set(i,70,j,'smooth_sandstone' if j in joints else 'spruce_fence')
                    b.fill(i,71,j,i,72,j,'smooth_sandstone' if j in joints else 'spruce_fence')
                    b.set(i,73,j,'polished_andesite_slab')
    # 西端止在既有台明北脸。上以短枋收至角柱，下留通廊边石原有的一格净宽。
    b.fill(1008,70,775,1008,73,775,'polished_andesite')
    b.fill(1008,74,775,1008,74,776,'dark_oak_log[axis=z]')
    b.fill(1008,75,775,1008,75,776,'deepslate_tile_slab')
    # 门为墙上素口。两侧石抱框、上楣和短披，底下三格保留原地面。
    for z in (751,755):
        b.fill(1015,70,z,1015,72,z,'polished_andesite')
    b.fill(1015,73,751,1015,73,755,'dark_oak_log[axis=z]')
    b.fill(1015,74,751,1015,74,755,'deepslate_tile_slab')
    for i in (1014,1016):
        b.fill(i,73,751,i,73,755,'deepslate_tile_stairs[facing='+('east' if i==1014 else 'west')+']')
    # 588文件57图3。后檐柱间挂落和短牙，彩画只收色带，不添匾字。
    axes = (1022,1026,1034,1041,1047,1054,1062,1066)
    for x,u in zip(axes,axes[1:]):
        b.fill(x+1,76,762,u-1,76,762,'dark_oak_fence')
        for i,face in ((x+1,'west'),(u-1,'east')):
            b.set(i,75,762,'dark_oak_stairs[half=top,facing='+face+']')
            b.set(i,77,762,'dark_prismarine')
        if u-x>=6:
            b.fill(x+2,77,762,u-2,77,762,'stripped_spruce_log[axis=x]')
    # 朝南看，照右阶帮外三孔。留暗底，以铁栏代镂花石，明间槛窗仍不穿门。
    b.fill(1029,69,762,1039,69,762,'smooth_stone')
    for x in (1031,1035,1039):
        b.set(x,69,763,'polished_blackstone')
        b.set(x,69,762,'iron_bars')


def _lianxi(b):
    _east_ridge125(b)
    # 中心岛正宇九间，前后抱厦。按样1203，不取样027-1早期东南环廊。
    _land(b, 308, 467, 336, 494)
    _path(b, (325, 469), (325, 498))
    _path(b, (305, 482), (316, 482))
    _hall(b, 325, 470, 49, 21, 7, 'study', roof='xie', base=2)
    # 云香清胜南出知过堂。卷2页99，乾隆后期加建，咸丰图仍清晰可辨。
    _hall(b, 325, 473.5, 37, 9, 5, 'study', roof='juan', base=2, h=8, interior=False)
    a, c = P(325, 473.5)
    _tablet(b, a, 77, c + 4, '知過堂')
    b.fill(a - 2, 71, c - 7, a + 2, 75, c + 4, 'air')
    b.fill(a - 2, 70, c - 7, a + 2, 70, c + 4, 'spruce_planks')
    for i in (-11, 11):
        b.fill(a + i - 3, 71, c + 1, a + i + 3, 71, c + 1, 'dark_oak_planks')
        b.set(a + i, 72, c + 1, 'lectern[facing=north]')
    _yunxiang_west(b)
    _hall(b, 325, 481, 37, 13, 5, 'garden', roof='xie', base=2, interior=False)
    _hall(b, 325, 490, 33, 15, 5, 'garden', roof='xie', base=2, interior=False)
    _hall(b, 325, 485, 73, 23, 9, 'garden', roof='xie', base=2, h=10, o=3, interior=False)
    x, z = P(325, 485)
    # 样027-11-1。前抱厦开敞，后抱厦朝北封槛窗，从正殿两旁入内。
    for i in range(-15, 16):
        if i not in (-10, -3, 3, 10):
            b.fill(x + i, 71, z + 26, x + i, 76, z + 27, 'air')
            b.fill(x + i, 71, z - 22, x + i, 72, z - 22, 'dark_oak_planks')
            b.fill(x + i, 73, z - 22, x + i, 76, z - 22, 'gray_stained_glass_pane')
        else:
            b.fill(x + i, 71, z + 27, x + i, 77, z + 27, 'stripped_mangrove_log')
            b.fill(x + i, 71, z - 22, x + i, 77, z - 22, 'stripped_mangrove_log')
    b.fill(x - 3, 71, z + 4, x + 3, 76, z + 25, 'air')
    _tablet(b, x, 77, z + 27, '慎修思永')
    b.fill(x - 4, 71, z - 4, x + 4, 71, z + 1, 'dark_oak_planks')
    b.fill(x - 1, 72, z - 2, x + 1, 72, z - 2, 'dark_oak_stairs[facing=north]')
    b.fill(x - 2, 72, z - 4, x + 2, 76, z - 4, 'red_terracotta')
    b.fill(x - 1, 73, z - 4, x + 1, 75, z - 4, 'yellow_terracotta')
    b.fill(x - 1, 71, z + 2, x + 1, 71, z + 2, 'dark_oak_stairs[facing=north]')
    for s in (-1, 1):
        # 里三间与两侧用碧纱橱相隔，南端留过口。十扇取十个窄格。
        for k in range(-7, 3):
            a = x + 13 * s
            b.set(a, 71, z + k, 'mangrove_planks')
            b.fill(a, 72, z + k, a, 76, z + k, 'green_stained_glass_pane' if k % 2 else 'warped_fence')
            b.set(a, 77, z + k, 'warped_planks')
        b.fill(x + 5 * s, 71, z - 2, x + 5 * s, 71, z, 'dark_oak_stairs[facing=' + ('west' if s > 0 else 'east') + ']')
        b.fill(x + 3 * s, 72, z - 4, x + 3 * s, 76, z - 3, 'stripped_mangrove_log')
        b.fill(x + 4 * s, 72, z - 3, x + 4 * s, 76, z - 2, 'red_terracotta')
        b.fill(x + 7 * s, 71, z - 17, x + 9 * s, 75, z - 6, 'air')
        b.fill(x + 8 * s, 71, z - 2, x + 8 * s, 71, z + 1, 'dark_oak_planks')
        b.fill(x + 8 * s, 72, z - 2, x + 8 * s, 74, z + 1, 'white_terracotta')
        b.fill(x + s * 10, 71, z - 6, x + s * 10, 71, z + 1, 'dark_oak_planks')
        b.set(x + s * 10, 72, z - 1, 'potted_bamboo')
        b.set(x + s * 10, 72, z - 5, 'lantern')
    _rear_playhouse(b, x, z)
    _shenxiulou(b, x, z)
    _shenxiu_rest(b, x, z)
    _hall(b, 307, 484, 39, 13, 5, 'study', roof='juan')
    _yunxiang_return(b)
    _yunxiang_side(b)
    _yunxiang_ridge(b)
    _shenxiu_porch(b)
    _shuiyun(b)
    _path(b, (325, 498), (325, 502))
    _piles(b, 322, 501, 328, 505)
    # 样1203撤东院后，前岸以南见开水。既有台板仅供参观，留十二桩。
    # 桩外及南沿须显式退土，含地基算法会再向外加的两格。池底随池生成。
    for a,c,u,k in ((1031,855,1031,868),(1030,859,1030,868),
                    (1030,869,1041,869),(1032,870,1042,870),
                    (1057,854,1057,865),(1058,855,1058,865),
                    (1057,866,1058,868),(1042,869,1058,869),
                    (1043,870,1057,870),(1038,871,1057,871)):
        b.water(a,c,u,k)
    # 第51版两条步线在 Z869 共用一段脚面。收边与台板齐平，短挑木回接原桩。
    # 这里没有登岸石阶的图据，也不将参观木沿当作旧水院遗构。
    b.fill(1040,68,869,1055,68,869,'dark_oak_log[axis=x]')
    for x in (1040,1047,1054):
        b.fill(x,67,868,x,67,869,'dark_oak_log[axis=z]')
    # 西面仍接陆地的石岸到此为止。
    for a,c,u,k in ((1030,855,1030,858),(1031,853,1031,854)):
        for i in range(a,u+1):
            for j in range(c,k+1):
                b.set(i,66,j,'andesite' if (i+j)%3 else 'tuff')
                b.set(i,67,j,'stone' if (i+j)%5 else 'andesite')
    # 样1203与样027-1在殿前西侧留出退岸，石脚循此转北。只在旧岸顺势分级。
    # 两处露石取半级以接上径，无明确登船石阶。水台、下桩和台西水缝原样。
    _lianxi_bank_levels(b)
    b.set(1029, 67, 860, 'andesite_stairs[facing=north]')
    b.set(1030, 68, 854, 'andesite_stairs[facing=east]')
    b.set(1029, 67, 859, 'tuff')
    b.set(1028, 67, 860, 'mossy_cobblestone')
    b.set(1029, 66, 861, 'stone')

    _lianxi_east_rail(b)
    _water(b, 337, 486, 357, 504)
    _water(b, 333, 500, 337, 504)
    _water(b, 329, 503, 336, 507)
    # 南岸山门两侧是回廊围成的小院，西岸曲廊通水榭，东端接石舫。
    _land(b, 309, 533, 326, 548)
    _land(b, 289, 498, 297.75, 524)
    _path(b, (318, 550), (318, 538), (326, 534))
    _flower_court(b)
    _col(b, (310, 537), (310, 529))
    # 清走南北廊伸入东梢间的屋顶和柱脚，再起横屋。
    b.fill(981,69,964,987,77,969,"air")
    _col(b, (333.75, 529), (337, 529), (337, 523))
    _piles(b, 337 - 0.75, 522, 337 + 0.75, 529)
    _stone_boat(b, 340.5, 520.5)
    # 样027-1画楼身五间及两侧小室，样1203仍见两端略退后的耳房。
    _hall(b, 325, 529, 41, 13, 5, 'garden', roof='juan', levels=2)
    _tablet(b, P(325, 529)[0], 82, P(325, 529)[1] + 6, '香遠益清')
# 样027-1中耳房南面比楼身南檐外出约两格，样1203仍见错落。
    # 保留楼内原梯。外山门接旧廊，正面分作两间，不用通用正中楼门。
    for a, side in ((1016, -1), (1072, 1)):
        hall(b, a, 69, 967, 13, 11, bays=2, style='service', roof='juan',
             base=1, overhang=1, interior=False)
        b.fill(a+6*side, 70, 963, a+7*side, 73, 965, 'air')
        b.fill(a+6*side, 73, 963, a+6*side, 73, 965, 'dark_oak_log[axis=z]')
        for c in (962, 972):
            for i in (-6, 0, 6):
                b.fill(a+i, 61, c, a+i, 68, c, 'stripped_spruce_log')
                b.set(a+i, 70, c, 'smooth_stone')
                b.fill(a+i, 71, c, a+i, 73, c, 'stripped_spruce_log')
            for i in (-3, 3):
                b.fill(a+i-2, 70, c, a+i+2, 70, c, 'stone_bricks')
                b.fill(a+i-2, 71, c, a+i+2, 72, c, 'spruce_planks')
                b.fill(a+i-1, 71, c, a+i+1, 72, c, 'white_stained_glass_pane')
                b.fill(a+i-2, 73, c, a+i+2, 73, c, 'dark_oak_log[axis=x]')
        b.fill(a, 74, 962, a, 74, 972, 'dark_oak_log[axis=z]')
        # 两端从折廊进，不另从水上设踏跺。
        for c in (960, 974):
            b.fill(a-3, 69, c, a+3, 69, c, 'air')
    # 承旧岸的双凹。小室南出后，避免铺地掩掉两侧水沿。
    for l, r, edge in ((1063, 1071, 974), (1067, 1069, 973),
                       (1072, 1075, 975), (1076, 1081, 974), (1080, 1081, 973)):
        b.water(l, edge, r, 975)
    # 临水柱位打桩到底，桩间过水。
    x, z = P(325, 529)
    for a in range(x - 35, x + 36):
        for c in range(z - 6, z + 7):
            if (b.get(a, 71, c) or '').startswith('stripped_') and b.get(a, 69, c) == 'stone_bricks':
                b.fill(a, 61, c, a, 68, c, 'stripped_spruce_log')
    _lotus_gallery(b)
    _hall(b, 308, 529, 23, 11, 3, 'service', roof='gable')
    _moon_east(b)
    _hall(b, 289.75, 501, 15, 7, 3, 'service', 'e', 'gable', o=1)
    _river_houses124(b)
    _lotus_west_bank(b)
    _lianxi_side_courts146(b)
    _lotus_east_pavilion(b)
    _lianxi_bank141(b)
    _water(b, 286, 490, 300, 494)
    _water(b, 298, 492, 300, 509)
    _bridge(b, 296, 496, 296, 488, 5, 1)
    _path(b, (296, 488), (303, 486))
    _lotus_rock_foot126(b)
    _narrow_shore126(b)
    # 样1203两岸之间无横堤。接通东水院旧址与外池间水域边界残下的孤土。
    # 只指明水域，水底随全园深度场过渡，保留东岸和北汊分水岸。
    b.water(1173,833,1173,853)
    b.water(1174,837,1174,852)
    b.water(1175,842,1175,847)
    # 西汊已有通行桥，非样027-1西北入岛桥。顺两岸原路接南堍，不改桥眼。
    for x in (927,928,929):
        b.fill(x,67,833,x,67,838,'stone')
        b.fill(x,68,833,x,68,838,'andesite' if x==928 else 'stone')
        b.set(x,68,839,'polished_andesite')
    # 南岸短径避开檐柱，接东步檐原留的窄口。一步在门外，不削门槛。
    for x in (927,928,929):
        b.fill(x,68,840,x,68,842,'andesite' if x==928 else 'stone')
    b.fill(930,68,842,934,68,842,'andesite')
    b.fill(934,68,843,934,68,845,'stone')
    b.set(934,69,845,'stone_brick_stairs[facing=south]')
    _lotus_outer_pair(b)
    # 样1203南门直临水面。这里只是水路上岸的石阶，不架向湖心的断桥。
    x, z = P(318, 550)
    _water(b, 316, 550.5, 320, 554)
    # 三路踏跺各阔五格。下端齐水，坡面上显式退土，防园路复埋第二步。
    for t in range(9):
        y = 69 - (t + 1) // 2
        if y < 68:
            b.fill(x - 9, y + 1, z + t, x + 9, 68, z + t, 'cave_air')
        for i in (-6, 0, 6):
            b.fill(x + i - 2, 61, z + t, x + i + 2, y - 1, z + t, 'stone_bricks')
            tread = 'stone_brick_stairs[facing=north]' if t % 2 == 0 and t < 8 else 'smooth_stone'
            b.fill(x + i - 2, y, z + t, x + i + 2, y, z + t, tread)
        for i in (-9, -3, 3, 9):
            b.fill(x + i, 61, z + t, x + i, y, z + t, 'polished_andesite')
            if t % 2 or t == 8:
                b.set(x + i, y + 1, z + t, 'smooth_stone_slab' if t != 8 else 'polished_andesite')
    for i, rect in enumerate(
        (
            (300, 506, 315, 519),
            (317, 511, 330, 525),
            (349, 504, 363, 512),
            (360, 479, 371, 502),
            (348, 470, 358, 482),
            (341, 490, 351, 498),
        )
    ):
        _lotus(b, *rect, 460 + i)
    _point(b, '濂溪乐处', 325, 497)
    _lianxi_northwest(b)
    _lianxi_returns150(b)
    _lianxi_court135(b)
    _peach_north_channel(b)


def _anyou_walks(b):
    """安佑门两翼。只在北区随墙门的南面、空墙脚和阶前补作，门道原宽不动。"""
    for side in (-1, 1):
        g = 340 + 60 * side
        # 绢本十七与图咏折页。灰脚分带，上沿低于门垛饰心。避开门座与安佑门。
        for lo, hi in ((23, 53), (67, 96)):
            a, c = 340 + lo * side, 340 + hi * side
            b.fill(a, 69, 609, c, 69, 609, 'stone_bricks')
            b.fill(a, 70, 609, c, 70, 609, 'polished_andesite_slab')

        # 南向两垛各三格。浅座、暖地青心、横枋。用背向阶块保留原窗格的连接。
        for sign in (-1, 1):
            jamb = g + 2 * sign
            core = g + 3 * sign
            edge = g + 4 * sign
            b.fill(jamb, 70, 612, edge, 70, 612, 'quartz_bricks')
            b.set(jamb, 71, 612, 'cut_sandstone')
            b.set(jamb, 72, 612, 'smooth_sandstone')
            b.set(core, 71, 612, 'prismarine_bricks')
            b.set(edge, 71, 612, 'cut_red_sandstone')
            b.set(core, 72, 612, 'dark_prismarine_stairs[facing=south]')
            b.set(edge, 72, 612, 'red_sandstone_stairs[facing=south]')
            b.set(core, 73, 612, 'red_sandstone_stairs[facing=south,half=top]')
            b.set(edge, 73, 612, 'sandstone_stairs[facing=south,half=top]')
            b.fill(core, 74, 612, edge, 74, 612, 'prismarine_bricks')
            # 绢本朱扉为合扇。游览取两扇向内敞靠，贴原墙退入门内，门钉不按格放大。
            b.fill(jamb, 70, 607, jamb, 72, 607, 'mangrove_planks')
            b.fill(jamb, 73, 606, jamb, 73, 607, 'stripped_mangrove_log[axis=z]')
        b.fill(g - 1, 74, 612, g + 1, 74, 612, 'dark_prismarine')
        # 门外接井，门内折向燎亭和配殿。只接准底能辨的踏口，地面分缝推拟。
        # 保留桥头三格原路，以及 Z585..591、545..551 两道原横铺。
        def landing(a, z1, c, z2):
            b.fill(g + side * a, 68, z1, g + side * c, 68, z2, 'andesite')

        landing(2, 620, 24, 622)
        landing(-1, 592, 1, 602)
        landing(2, 598, 16, 600)
        landing(3, 552, 5, 584)
        landing(6, 565, 10, 567)
        for i in range(-3, 4):
            b.set(g + 10 * side, 68, 566 + i, 'smooth_stone')
        for i in range(-1, 2):
            b.set(g + 24 * side, 68, 621 + i, 'smooth_stone')
            b.set(g + 16 * side, 68, 599 + i, 'smooth_stone')
            b.set(g + i, 68, 602, 'smooth_stone')


def build(b):
    _temple(b)
    _peach_valley(b)
    _orchid(b)
    _farm(b)
    _stream(b)
    _theatre(b)
    _lotus_garden(b)
    _market(b)
    _city(b)
    _library(b)
    _water_fan(b)
    _lianxi(b)
    _sun(b)
    _anyou_walks(b)
    _altar_channel(b)
    _tian_shen_tan(b)
    _rice_crossings(b)
    _field_southeast(b)

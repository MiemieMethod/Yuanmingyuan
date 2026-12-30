"""R159  方河东两跨下游。只接既有合流后的两岸，不接远河，不移夹地。"""
from math import sin, cos, hypot, floor

# X，北侧、南侧最后一格水。书00005462 的两跨间距与夹地鼻端为控制，
# 近段按图宽，东段参照图71、图72收窄偏北。末尾浅滩属模型截取。
RIM = (
    (5242, 743, 784), (5246, 743, 785), (5254, 743, 787),
    (5265, 745, 788), (5278, 745, 787), (5290, 744, 787),
    (5306, 746, 789), (5320, 747, 789), (5338, 748, 788),
    (5352, 749, 787), (5365, 749, 785), (5378, 748, 781),
    (5390, 748, 776), (5401, 748, 772), (5410, 749, 766),
    (5416, 749, 762), (5421, 750, 757), (5424, 751, 754),
    (5425, 752, 753),
)
# 原根 X/Y/Z、干岸新根、整树（枝叶含方块状态）格数。仅避让河身。
TREES = (
    (5243, 67, 771, 5253, 68, 807, 458),
    (5292, 66, 749, 5291, 65, 723, 463),
    (5295, 66, 766, 5301, 66, 806, 617),
    (5313, 64, 754, 5312, 64, 725, 458),
)


def edges(x):
    for (x0, a, b), (x1, c, d) in zip(RIM, RIM[1:]):
        if x0 <= x <= x1:
            t = (x-x0)/(x1-x0)
            return round(a+(c-a)*t), round(b+(d-b)*t)
    raise ValueError(x)


def _grain(x, z):
    # 同一纹理以三五格为一组，间有零砾，避免整块铺底和均匀彩点。
    return (x//6 + z//5 + round(2*sin(z*.18+x*.12)) + int((5*x+3*z)%13 == 0)) % 10


def _depth(x, z, n, s):
    side = min(z-n, s-z)
    reach = min(x-5236, 5425-x)
    a = 3 + round(1.3*sin(x*.22) + .8*cos(z*.37))
    b = 11 + round(1.7*cos(x*.18) + 1.3*sin(z*.29))
    return 1 + int(side >= a and reach >= 1) + int(
        side >= b and reach >= 10 + abs(z-764)//2 + round(1.5*cos(z*.4)))


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import NAME, sid, WATER, AIR

    if (ox > 5235 or oz > 714 or low > 61 or ox+A.shape[2] <= 5443
            or oz+A.shape[0] <= 814 or low+A.shape[1] <= 90):
        raise ValueError('东口窗口不完整')
    plan = {}

    def cell(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def at(x, y, z):
        return plan.get((x, y, z), cell(x, y, z))

    def put(x, y, z, k):
        if cell(x, y, z) != k:
            plan[x, y, z] = k
        else:
            plan.pop((x, y, z), None)

    natural = {sid(k) for k in (
        'stone', 'dirt', 'grass_block', 'coarse_dirt', 'tuff', 'andesite',
        'gravel', 'clay', 'sand', 'moss_block', 'cobblestone', 'mossy_cobblestone')}
    grass = sid('grass_block')
    dirt = sid('dirt')
    herb = {sid(k) for k in (
        'grass', 'fern', 'lily_of_the_valley', 'white_tulip', 'blue_orchid',
        'poppy', 'dandelion', 'oxeye_daisy')}
    bed = tuple(map(sid, ('clay', 'clay', 'gravel', 'gravel', 'sand',
                          'clay', 'gravel', 'sand', 'clay', 'stone')))
    toe = tuple(map(sid, ('gravel', 'gravel', 'clay', 'clay', 'sand',
                          'sand', 'gravel', 'coarse_dirt', 'coarse_dirt', 'moss_block')))
    if not all(cell(x, 65, 765) == WATER for x in range(5235, 5242)):
        raise ValueError('合流口上游有变')
    if cell(5242, 65, 765) == WATER:
        if (all(NAME[cell(u, v, w)].endswith('_log') for _, _, _, u, v, w, _ in TREES)
                and all(cell(x, 65, z) == WATER for x, n, s in RIM for z in (n, (n+s)//2, s))):
            return 0
        raise ValueError('东口已有其他水面')

    for x, y, z, u, v, w, total in TREES:
        tree = {}
        if not NAME[cell(x, y, z)].endswith('_log') or cell(u, v-1, w) != grass:
            raise ValueError(('东口根位有变', x, z, u, w))
        for i in range(-7, 8):
            for j in range(-7, 8):
                for h in range(23):
                    k = cell(x+i, y+h, z+j)
                    if NAME[k].endswith(('_wood', '_log', '_leaves')):
                        tree[i, h, j] = k
        if len(tree) != total:
            raise ValueError(('东口树冠有变', x, z, len(tree)))
        for (i, h, j), k in tree.items():
            if at(u+i, v+h, w+j) not in herb | {AIR}:
                raise ValueError(('东口移树相交', u+i, v+h, w+j))
            put(x+i, y+h, z+j, AIR)
            put(u+i, v+h, w+j, k)

    # 圆转原河口最后两列的岸尖。保留原甘蔗脚（5241,65,784）。
    for x, zz in ((5240, (738, 739, 740, 741, 742, 786)), (5241, (742, 743, 744, 745, 746, 782, 783))):
        for z in zz:
            if not all(cell(x, y, z) in natural for y in (64, 65, 66)) or cell(x, 67, z) != AIR:
                raise ValueError(('原口岸尖有变', x, z))
            put(x, 64, z, bed[_grain(x, z)])
            put(x, 65, z, WATER)
            put(x, 66, z, AIR)

    for x, zz in ((5240, (737, 787, 788, 789)), (5241, (738, 739, 740, 741, 785, 786))):
        for z in zz:
            if not all(cell(x, y, z) in natural for y in (65, 66)) or cell(x, 67, z) != AIR:
                raise ValueError(('原口滩肩有变', x, z))
            put(x, 65, z, toe[_grain(x, z)])
            put(x, 66, z, AIR)

    # 已有近岸水面、荷叶与水草全留。仅把汇后浅脊的中缝下接一层。
    for x in range(5237, 5242):
        for z in range(748, 780):
            if (_depth(x, z, 746, 782) >= 2 and cell(x, 65, z) == WATER
                    and cell(x, 64, z) != WATER):
                if not all(cell(x, y, z) in natural for y in (63, 64)):
                    raise ValueError(('合流口石脚有变', x, z))
                put(x, 64, z, WATER)
                put(x, 63, z, bed[_grain(x, z)])

    # 缓坡只落在两翼，外坡保留原地的高处。东端圆转，覆沙收浅后以草土接干地。
    for x in range(5242, 5443):
        n, s = edges(min(x, 5425))
        for z in range(n-17, s+18):
            d = hypot(max(0, x-5425), max(n-z, z-s, 0))
            if d > 17:
                continue
            old = next((y for y in range(69, 60, -1) if at(x, y, z) in natural), None)
            if old is None:
                raise ValueError(('口外未见原土', x, z))
            wet = d == 0
            g = _grain(x, z)
            if wet:
                h = 65 - _depth(x, z, n, s)
                cap = bed[g]
            else:
                side = -1 if z < n else 1
                wave = sin(x*.12+side) + .54*cos(.27*x+side*1.4) + .4*sin(z*.33)
                # 左右错开的水际滩、土脊及坡尾。靠汇口缓接原来高出水面三格的地段。
                width = 1 if wave < -.48 else 3 if side > 0 and wave > .61 else 2
                if d <= width or (x > 5425 and d <= 4):
                    h = 65
                elif d <= 6 + wave and x < 5427:
                    h = 66
                elif d <= 10 + wave:
                    h = min(67, max(65, old))
                elif d <= 14 + wave:
                    h = max(64, old)
                else:
                    continue
                # 留出近滩原树根窝，外坡随现地回落。
                for i, j in ((5355, 738), (5376, 736), (5396, 735), (5397, 726),
                             (5387, 790), (5431, 747), (5443, 764)):
                    h = min(h, old + floor(hypot(i-x, j-z)/2.5))
                if h == old and d > width:
                    continue
                cap = grass
                if (d <= width and (d < width or g < 6)) or (x > 5425 and d <= 4):
                    cap = toe[g]
            if not all(at(x, y, z) in natural for y in range(min(h, old), old+1)):
                raise ValueError(('东口床土有变', x, z))
            for y in range(old+1, max(old+1, h, 65)+1):
                if at(x, y, z) not in herb | {AIR}:
                    raise ValueError(('东口上有构件', x, y, z, NAME[at(x, y, z)]))
            plant = at(x, old+1, z)
            for y in range(min(old, h), max(old+1, h, 65)+1):
                k = dirt if y < h else cap if y == h else WATER if wet and y <= 65 else AIR
                put(x, y, z, k)
            if plant in herb and cap == grass:
                if at(x, h+1, z) not in herb | {AIR}:
                    raise ValueError(('草皮上有构件', x, z))
                put(x, h+1, z, plant)

    # 在土脊已有一格高差处嵌一块低露石，非档案石阶。对岸不加桥。
    if (at(5253, 67, 737) != grass or at(5253, 66, 738) != grass
            or at(5253, 67, 738) != AIR):
        raise ValueError('北岸露石处有变')
    put(5253, 66, 738, sid('andesite'))
    put(5253, 67, 738, sid('andesite_slab[type=bottom,waterlogged=false]'))

    # 原草花随土皮回到同侧岸坡。只用已有空草面，不盖原植被。
    for (x, y, z), block in list(plan.items()):
        k = cell(x, y, z)
        if k not in herb or x < 5242 or x > 5425:
            continue
        if any(at(x, j, z) == k for j in range(64, 70)):
            continue
        n, s = edges(x)
        sign = -1 if z*2 < n+s else 1
        for step in range(18):
            d = 4 + (step + (3*z + 7*x)) % 18
            w = (n if sign < 0 else s) + sign*d
            v = next((j for j in range(69, 62, -1) if at(x, j, w) == grass), None)
            if v and at(x, v+1, w) == AIR and at(x, v+2, w) == AIR:
                put(x, v+1, w, k)
                break
        else:
            raise ValueError(('岸坡无空草格', x, z))

    for (x, y, z), block in plan.items():
        A[z-oz, y-low, x-ox] = block
        if book is not None:
            book.append([x, y, z, int(block)])
    return len(plan)

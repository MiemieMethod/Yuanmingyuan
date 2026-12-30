"""西北门桥以南的外河西岸。样1203、书00005462及图71、73。
只做本岸三个西向水头和浅滩。西边相对的水股超出地图，不开通、不设闸。
"""

# 中心Z，X3..7处水头向北、向南各伸几格，X2两侧高肩转折距中线的距离。
# X0与X1是连续的干脊。尺寸依晚图口宽及现有河岸收缩，不推作水工丈尺。
MOUTHS = (
    (650, (3, 5, 6, 7, 10), (4, 6, 6, 8, 10), (15, 14)),
    (735, (3, 5, 5, 6, 8), (4, 5, 6, 7, 10), (13, 15)),
    (1625, (2, 3, 4, 5, 8), (2, 4, 4, 5, 7), (12, 13)),
)


def _bank():
    """产出 X、Z、地表顶格、材质、覆水或露石。"""
    rock = ('tuff', 'andesite', 'gravel', 'coarse_dirt', 'moss_block')
    shoal = ('gravel', 'clay', 'gravel', 'sand', 'andesite', 'clay')
    for mid, north, south, shoulder in MOUTHS:
        # 水嘴背后留下干脚，两翼错开，用半格露石接回高岸。
        for z in range(mid-shoulder[0], mid+shoulder[1]+1):
            u = z-mid
            cover = 'andesite_slab' if u in (-shoulder[0], shoulder[1]) else None
            k = ('grass_block', 'coarse_dirt', 'moss_block', 'grass_block', 'grass_block')
            yield 2, z, 66, k[(z//3+z//7) % len(k)], cover
        for i, (n, s) in enumerate(zip(north, south)):
            x = 3+i
            for u in range(-n, s+1):
                z = mid+u
                # 一层浅水，底铺泥沙碎砾，不碰X8开始的主河和原岸外的水草。
                yield x, z, 64, shoal[(x*5+z+z//4) % len(shoal)], 'water'
            for side, radius in ((-1, n), (1, s)):
                # 两肩由西向东放开。水线后露出一至四格低滩，外侧接原岸。
                toe = (1, 2, 2, 4, 4)[i]
                for step in range(1, toe+1):
                    z = mid+side*(radius+step)
                    k = ('gravel', 'andesite', 'coarse_dirt', 'clay', 'gravel', 'tuff')
                    # G1887 两处干石原比相邻两面都矮整格，另两面临水。
                    # 只起半格自然露头，北取安山岩，南取苔石。非桥、路或闸。
                    tip = None
                    if mid == 1625 and x == 3 and step == 1:
                        tip = 'andesite_slab' if side < 0 else 'mossy_cobblestone_slab'
                    yield x, z, 65, k[(x+z//2+z//7) % len(k)], tip
                if x == 3:
                    for step in range(2, 12):
                        z = mid+side*(radius+step)
                        cover = 'mossy_cobblestone_slab' if step == 11 else None
                        yield x, z, 66, rock[(z//2+z//7+x) % len(rock)], cover
                elif x == 5:
                    # 原石岸到低滩的半级，非史料所载踏跺。
                    yield x, mid+side*(radius+toe+1), 65, 'andesite', 'andesite_slab'


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """在地表成形后调用。先验再写，允许重复调用，返回变化格数。"""
    if sid is None:
        from blockstates import sid
    if not (ox <= 1 and ox+A.shape[2] > 8 and low <= 63 and low+A.shape[1] > 68
            and oz <= 630 and oz+A.shape[0] > 1645):
        raise ValueError('西垣外河核验窗不全')

    def cell(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    air, water, grass = sid('air'), sid('water'), sid('grass_block')
    natural = {sid(k) for k in ('stone', 'andesite', 'coarse_dirt', 'dirt', 'grass_block',
               'tuff', 'cobblestone', 'mossy_cobblestone', 'moss_block', 'gravel')}
    herb = {sid(k) for k in ('grass', 'fern', 'dandelion', 'poppy', 'lily_of_the_valley',
                              'white_tulip', 'blue_orchid', 'oxeye_daisy')}
    plan = {}
    for x, z, top, name, cap in _bank():
        new = {y: air for y in range(top+1, 69)}
        new[top] = sid(name)
        if cap:
            new[top+1] = sid(cap)
        if cell(8, 65, z) != water:
            raise ValueError(('原河水位有变', z))
        if all(cell(x, y, z) == block for y, block in new.items()):
            continue
        # 也接受 studyL 已成形的这两列。只认原石上三层净空。
        if (x == 3 and z in (1622, 1628) and cell(x, 65, z) == new[65]
                and all(cell(x, y, z) == air for y in (66, 67, 68))):
            plan[x, 66, z] = new[66]
            continue
        old = 67 if x <= 3 else 66
        if (cell(x, 63, z) not in natural
                or not all(cell(x, y, z) in natural for y in range(64, old+1))
                or cell(x, old+1, z) not in herb | {air}
                or (old == 66 and cell(x, 68, z) != air)):
            raise ValueError(('西岸水陆或构件有变', x, z))
        plant = cell(x, old+1, z)
        if plant in herb:
            # 保留下滩位置的草花，近移到同侧高岸空草格。
            for dz in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5):
                place = (1, 68, z+dz)
                if (place not in plan and cell(*place) == air and
                        cell(1, 67, z+dz) == grass):
                    plan[place] = plant
                    break
            else:
                raise ValueError(('西岸无空草格', x, z))
        for y, block in new.items():
            if cell(x, y, z) != block:
                plan[x, y, z] = block

    for (x, y, z), block in plan.items():
        A[z-oz, y-low, x-ox] = block
        if book is not None:
            book.append([x, y, z, int(block)])
    return len(plan)

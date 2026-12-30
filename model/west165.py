"""谐奇趣西楼前。只续两冈间的弯路并收坡，不改西夹道、角楼短墙或水工。
在楼、岸、地形与植被已落定后调用一次。局部复核可传格网西北原点。
"""

# 第一段已在 zones/europe.py 的 cage_bank_close 中。续线以地形夹口和墙内侧为限。
# (终止 z, 该段中线 x)。最南数行是接向旧石地的推拟收口。
RUNS = ((693, 3426), (699, 3425), (706, 3424), (713, 3423), (716, 3422),
        (719, 3421), (722, 3420), (725, 3419), (728, 3418), (732, 3417),
        (745, 3416), (747, 3417), (748, 3418), (749, 3419), (750, 3422))

# 每行 z、首 x、从西向东的石面相对平地半格数。两处只续原坡脚。
WEST = ((690,3423,'21'), (691,3422,'32'), (692,3422,'21'),
        (693,3421,'31'), (694,3418,'3321'), (695,3415,'122211'),
        (696,3416,'111'))
SPUR = ((717,3427,'12'), (718,3426,'13'), (719,3426,'2'),
        (720,3425,'13'), (721,3425,'12'), (722,3425,'232'),
        (723,3425,'2343'), (724,3425,'34543'), (725,3425,'35543'),
        (726,3425,'24432'), (727,3425,'23432'), (728,3425,'12421'),
        (729,3425,'1232'), (730,3425,'1221'), (731,3425,'121'),
        (732,3425,'11'))


def center():
    z = 690
    for end, x in RUNS:
        while z <= end:
            yield x, z
            z += 1


def plan():
    edits = {}
    # 原弯路以安山岩作心，西浅东黄。两排搭接使拐角有连续净宽。
    prev = 3426
    for x, z in center():
        for u in range(min(x, prev)-1, max(x, prev)+2):
            if (u,z) == (3423,712):  # 保留 G1713 登记点原垫石
                continue
            m = 'andesite' if min(x,prev) <= u <= max(x,prev) else (
                'smooth_sandstone' if u < x else 'cut_sandstone')
            edits[u,68,z] = m
        prev = x

    # 直线方砖底在长冈下原本延伸到 X3423，顺山脚逐行退回。保留西角楼前坪及横向旧线。
    # 以实格长冈的西缘为界。自 Z690 至 Z734 逐排给出退铺终点。
    stop_x = (32,32,32,31,30,29,28,27,27,28,
              28,28,28,27,27,27,27,28,28,27,
              26,26,26,26,27,28,28,28,27,26,
              26,26,27,28,29,29,29,29,29,28,
              28,27,26,25,24)
    for z, offset in enumerate(stop_x,690):
        for x in range(3423,3401+offset):
            if (x,z) != (3423,712) and (x,68,z) not in edits:
                edits[x,68,z] = 'moss_block' if (2*x+z)%7 == 0 else 'grass_block'

    for z, start, row in WEST+SPUR:
        for x, height in enumerate(row, start):
            h = int(height)
            edits[x,68,z] = 'dirt' if h >= 2 else 'moss_block'
            for j in range(1,h//2+1):
                layer = (x+z//3+2*j)%7
                m = ('tuff','andesite','andesite','stone','mossy_cobblestone',
                     'tuff','stone')[layer]
                if j*2 == h and layer in (0,1):
                    m = 'grass_block' if layer else 'moss_block'
                edits[x,68+j,z] = m
            if h%2:
                edits[x,69+h//2,z] = ('andesite_slab','stone_slab',
                                       'mossy_cobblestone_slab')[(x+z//2)%3]
    return edits


def apply(A,low,ox=0,oz=0,book=None):
    from blockstates import sid, NAME
    if not (ox<=3415 and oz<=689 and ox+A.shape[2]>3432 and oz+A.shape[0]>750
            and low<=67 and low+A.shape[1]>73):
        raise ValueError('未载入西冈与楼南弯路')
    def orig(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    if orig(3426,68,689)!=sid('andesite') or orig(3423,68,712)!=sid('cut_sandstone'):
        raise ValueError('楼前弯路或西冈站位变化')
    writes = []
    for (x,y,z),m in plan().items():
        before = orig(x,y,z)
        old_floor = ('grass_block' if x<3423 else
                     'polished_diorite' if x==3425 else 'cut_sandstone')
        if (orig(x,68,z)!=sid(old_floor) or NAME[orig(x,67,z)] in ('air','water')
                or any(orig(x,k,z) for k in range(69,74))):
            raise ValueError(('西冈旧坡脚或铺地变化',x,z))
        after = int(sid(m))
        if after != before:
            writes.append((x,y,z,after))
    for x,y,z,k in writes:
        A[z-oz,y-low,x-ox] = k
    if book is not None:
        book.extend(writes)
    return len(writes)

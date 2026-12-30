"""藻园东池南湾的西南短汊。只在 studyK 旧铺地内接回短水，不接直汊与外河。

晚图定南湾、房脚和短汊的关系。旧路交水处保留中面，盖下做法、
深浅和岸石为模型取舍。水端止在现有亭基东北，不题作自远轩。
"""

# 自西向东逐列。北缘 Z、浅床材料、小洼第一格（从零起）与长度。
# 水面为 Y65，若有小洼，仅新水格降一层。X229 以东原湿床不重铺。
_TAIL = (
    (2429, 's', -1, 0),  # 209
    (2429, 'gca', -1, 0),
    (2429, 'scgt', -1, 0),
    (2429, 'tagc', -1, 0),
    (2430, 'gscg', 2, 1),
    (2430, 'cgsgt', 1, 2),
    (2430, 'agccg', 2, 1),
    (2430, 'gcgs', -1, 0),
    (2430, 'scga', -1, 0),  # 217..221 是保留的旧路
    (2430, 'gacs', -1, 0),
    (2430, 'scgg', -1, 0),
    (2430, 'gccs', -1, 0),
    (2430, 'scga', -1, 0),
    (2429, 'agccs', 2, 1),
    (2429, 'gcgsg', 1, 2),
    (2428, 'sgcgca', 2, 2),
    (2428, 'gscgct', 1, 2),
    (2428, 'agcgs', 2, 1),
    (2427, 'tcgsg', -1, 0),
    (2427, 'gsgcc', -1, 0),
)


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """在完整局部或总装数组落块。先核旧格，冲突不落。"""
    from blockstates import NAME

    if sid is None:
        from blockstates import sid

    if not (
        ox <= 207
        and ox + A.shape[2] > 234
        and oz <= 2409
        and oz + A.shape[0] > 2436
        and low <= 63
        and low + A.shape[1] > 69
    ):
        raise ValueError('短汊检查范围未取全')
    mats = dict(s='stone', g='gravel', a='andesite', t='tuff', c='clay', b='cobblestone')
    plan = {}

    def state(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    def check(x, y, z, *allowed):
        n = NAME[state(x, y, z)]
        if n not in allowed:
            raise ValueError(('藻园南池汊岸有异', x, y, z, n))

    def put(x, y, z, dest, *src):
        check(x, y, z, dest.partition('[')[0], *src)
        target = sid(dest)
        if state(x, y, z) != target:
            plan[x, y, z] = int(target)

    for z in range(2427, 2432):
        check(229, 65, z, 'water')
    check(209, 69, 2431, 'smooth_stone')
    check(211, 69, 2434, 'smooth_stone')
    check(222, 69, 2424, 'stone_brick_stairs')
    wet = set()
    for x, (z0, soil, pit, depth) in enumerate(_TAIL, 209):
        for j, code in enumerate(soil):
            z = z0 + j
            wet.add((x, z))
            if x in (217, 221):
                check(x, 69, z, 'air', 'smooth_stone_slab')
            else:
                check(x, 69, z, 'air')
            extra = int(pit <= j < pit + depth)
            put(x, 64 - extra, z, mats[code], 'dirt')
            if extra:
                put(x, 64, z, 'water', 'dirt')
            put(x, 65, z, 'water', 'dirt')
            put(x, 66, z, 'air', 'dirt')
            if 217 <= x <= 221:
                # 不挪原道面。两端各一根横枋跨四格，水中无柱。
                check(x, 68, z, *(['andesite', 'smooth_stone'] if x in (217, 221) else ['andesite']))
                under = 'polished_andesite_slab[type=top]' if x in (217, 221) else 'air'
                put(x, 67, z, under, 'dirt')
            else:
                put(x, 67, z, 'air', 'dirt', 'grass_block', 'tuff', 'stone')
                put(x, 68, z, 'air', 'stone_bricks', 'andesite', 'grass_block', 'tuff', 'moss_block')

    # 只处理面水的干脚。旧亭、柱基及三间屋南阶不移位。
    shores = {(x + i, z + j) for x, z in wet for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1))}
    for x, z in sorted(shores - wet):
        if x == 229:
            continue
        if 217 <= x <= 221 and z in (2429, 2434):
            for y in (65, 66, 67):
                put(x, y, z, 'polished_andesite' if y == 67 else 'stone_bricks', 'dirt')
            continue
        # 保持曲岸粗石咬合，个别露石上伸，至草岸或旧铺底收住。
        j = (x * 3 + z * 5) % 11
        put(x, 65, z, mats['ttagssbagat'[j]], 'dirt')
        put(x, 66, z, mats['sattabbtsat'[j]], 'dirt')
        if x < 228:
            put(x, 67, z, mats['asbsttastba'[j]], 'dirt')

    # 沿旧铺中部留下三列净路，原面下为无墩短盖。只收原路两边的低沿。
    for x in (217, 221):
        for z in range(2429, 2435):
            put(x, 68, z, 'smooth_stone', 'andesite')
            put(x, 69, z, 'stone_brick_slab' if z in (2429, 2434) else 'smooth_stone_slab', 'air')

    # 两处开敞汊岸只在路边起伏。靠旧亭与旧屋保有干脚，不整削一排。
    rim = {
        'A': 'andesite',
        'G': 'grass_block',
        'M': 'moss_block',
        'R': 'gravel',
        'T': 'tuff',
        'B': 'mossy_cobblestone',
        'a': 'andesite_slab',
        's': 'stone_slab',
        'b': 'cobblestone_slab',
        '.': 'air',
    }
    for x0, z, line in (
        (208, 2428, 'TMaGGRGBa'),
        (208, 2429, 'b'),
        (213, 2429, 'b..T'),
        (209, 2430, 'A'),
        (211, 2433, 'T'),
        (212, 2433, 'a'),
        (212, 2434, 'b.'),
        (216, 2434, 'a'),
        (212, 2435, 'A.aMT'),
        (213, 2436, 'TMGR'),
        (222, 2428, 'TB'),
        (224, 2427, 'RaT'),
        (222, 2434, 'Ta.a'),
        (226, 2433, 'aM'),
        (226, 2434, 'TG'),
        (227, 2432, '.'),
        (227, 2426, 'R'),
    ):
        for j, code in enumerate(line):
            x = x0 + j
            if (x, z) in wet:
                raise ValueError(('侵入短汊', x, z))
            check(x, 69, z, 'air')
            put(x, 68, z, rim[code], 'andesite', 'stone_bricks', 'grass_block')
            if code in 'abs.' and (x, z) not in shores:
                put(x, 67, z, 'tuff' if code == '.' else 'andesite', 'dirt')

    # 北檐踏岸的外脸及下口。保留原六墩、窄缝和墩间所有水列。
    for x in (207, 212, 217, 222, 227, 232):
        check(x, 65, 2412, 'stone_bricks')
    for x, z in ((222, 2410), (231, 2411), (233, 2411)):
        check(x, 65, z, 'water')
    for z, xx in ((2410, (219, 220, 221, 223, 224, 230)), (2411, (222, 230, 232)), (2412, (233, 234))):
        for x in xx:
            check(x, 66, z, 'stone_bricks')
            put(x, 65, z, 'stone' if x % 3 else 'andesite', 'dirt')
    for x in range(208, 231):
        if x % 5 == 2 or x == 230:
            continue
        check(x, 65, 2412, 'water')
        put(x, 65, 2411, 'andesite' if x % 3 else 'stone', 'dirt')
        put(x, 66, 2411, 'stone_bricks', 'dirt')
        put(x, 67, 2411, 'tuff' if x % 3 else 'andesite', 'dirt')

        if x not in (211, 213, 220):
            check(x, 69, 2411, 'smooth_stone')
            put(x, 68, 2411, 'polished_andesite', 'grass_block')

    # 旧低矶两次整级，垫两处半石。不改矶下旧水线、原有卵石及圆亭基座。
    check(228, 67, 2435, 'cobblestone')
    check(230, 66, 2435, 'stone')
    put(227, 67, 2435, 'tuff', 'dirt')
    put(227, 68, 2435, 'andesite_slab', 'grass_block')
    put(230, 67, 2435, 'andesite_slab', 'air')

    for (x, y, z), k in plan.items():
        A[z - oz, y - low, x - ox] = k
        if book is not None:
            book.append([x, y, z, k])
    return len(plan)

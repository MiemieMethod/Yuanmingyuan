"""G495. 在 berth178 之后处理坞内实格，不给地形工序增加临水构件。"""


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string, WATER
    patch = {}

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def put(x, y, z, expected, state):
        key = x, y, z
        old, new = get(*key), sid(state)
        if old == new:
            return
        if key in patch or old != sid(expected):
            raise ValueError(('坞内御舟', key, string(old), expected))
        patch[key] = old, new

    # 样1196的卧水槽。西北长舟底为Y64，原泥砂顶Y63贴住前半船底。
    # 清至水下第三层，边缘收窄，坞口自然深处即止。只移本列原有表泥，
    # 若已是水或下层已有非土表皮则保留。Y64以上岸脚、桩列、船壳不动。
    def wet(z, start, stop):
        for x in range(start, stop+1):
            bed = get(x, 63, z)
            if bed == WATER:
                continue
            if (string(bed) not in ('sand', 'gravel', 'dirt', 'clay', 'stone')
                    or get(x, 64, z) not in (WATER, sid('spruce_planks'))
                    or string(get(x, 62, z)) not in ('dirt', 'gravel', 'sand', 'stone', 'clay')):
                raise ValueError(('坞下托底或桩脚改变', x, z))
            if get(x, 62, z) == sid('dirt'):
                put(x, 62, z, 'dirt', string(bed))
            put(x, 63, z, string(bed), 'water')

    for z, start in enumerate((2552, 2550, 2547, 2546, 2544, 2544, 2544,
                               2546, 2547, 2550, 2552), 503):
        wet(z, start, 2616)
    wet(502, 2559, 2571)
    wet(514, 2556, 2567)
    wet(514, 2585, 2601)
    wet(514, 2604, 2614)  # 口南侧的浅舌。向南错一格接深水，止于坞口。
    wet(549, 2553, 2555)  # 西南敞舟北舷亦有两格抵泥

    for s, facing in ((-1, 'north'), (1, 'south')):
        # 六月景长舟的朱舱明格。保留中腰、原窗梃与沿舷栏。
        for x in (2561, 2566, 2571):
            for y in (68, 70):
                put(x, y, 508+s*4, 'white_terracotta',
                    'white_stained_glass_pane[east=true,west=true]')
        # 宝座船立样的柱间角撑只借收头，原朱舱仍一层，两端开敞。
        for x in (2560, 2575):
            put(x, 70, 508+s, 'air', 'mangrove_stairs[half=top,facing='+facing+']')
        # 短舟侧窗，借绢本上下分格。上段薄木花格、下段仍透原窗。
        for x in range(2768, 2775):
            put(x, 70, 508+s*4, 'air', 'stripped_spruce_log[axis=x]')
        for x in (2768, 2769, 2773, 2774):
            put(x, 69, 508+s*4, 'air', 'oak_trapdoor[open=true,half=top,facing='+facing+']')

    # 四宜书屋近舟小篷有弧度。沿原西端两柱接横枋，篷心高于篷缘半格。
    for z in range(506, 511):
        put(2763, 70, z, 'air', 'stripped_spruce_log[axis=z]')
    for x in (2763, 2764, 2765):
        for z in range(507, 510):
            put(x, 71, z, 'oak_slab', 'oak_planks')

    for (x, y, z), (old, new) in patch.items():
        A[z-oz, y-low, x-ox] = new
        if book is not None:
            book.append([x, y, z, old, new])
    return len(patch)

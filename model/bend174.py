"""紫碧南溪横墙过书院北界。样036-1壁南窄框只起低座，不开墙。"""


def plan():
    blocks = {}
    slab = 'deepslate_tile_slab'
    for x in range(733, 897):
        # 在原北垣东山的挑檐下相接。X749 起岗，越过 X789..792 低坳时加深座脚。
        foot = 69 if x < 749 else 70
        for y in range(68, foot):
            blocks[x, y, 399] = 'tuff' if x % 3 == 1 else 'andesite'
        blocks[x, foot, 399] = 'stone_bricks'
        for y in (foot + 1, foot + 2):
            blocks[x, y, 399] = 'white_terracotta'
        blocks[x, foot + 3, 399] = 'deepslate_tiles'
        blocks[x, foot + 4, 399] = slab
        for z in (398, 400):
            blocks[x, foot + 3, z] = slab
    # 原岗顶余三列可绕行，下一坡落到实格支水。只收本岸，不横过水或圬实水口。
    blocks[896, 70, 399] = 'polished_andesite'
    # 按北院两山换算，框宽约三格、出一格。保留同线墙身，石色及高度为推拟。
    for x in (746, 747, 748):
        blocks[x, 68, 400] = 'polished_andesite'
        blocks[x, 69, 400] = 'andesite_slab'
    # 墙南北分开后，北侧原有的上坡需落回本侧。仅在墙脚错高处接一块半露的座石。
    blocks[749, 68, 398] = 'andesite'
    blocks[749, 69, 398] = 'andesite_slab'
    return blocks


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import NAME, sid, string
    rows = []
    for (x, y, z), material in plan().items():
        before = int(A[z-oz, y-low, x-ox])
        after = int(sid(material))
        if before == after:
            continue
        old = NAME[before]
        ok = old in ('air', 'grass', 'fern', 'dandelion', 'spruce_leaves', 'oak_leaves')
        if y <= 69:
            ok = old in ('air', 'grass_block', 'moss_block', 'coarse_dirt', 'dirt', 'fern', 'grass')
        if (x, y, z) == (733, 72, 399):
            ok = old == 'deepslate_tile_slab'
        if not ok:
            raise ValueError(('书院北墙东续需复核', x, y, z, string(before), material))
        rows.append([x, y, z, before, after])
    for x, y, z, _, v in rows:
        A[z-oz, y-low, x-ox] = v
    if book is not None:
        book.extend(rows)
    return len(rows)

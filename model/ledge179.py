"""丰乐轩南水亭和长洲西岸。图形见绢本第二十二景，位置回核样1081、1203。
只换实台立面与洲上已有土肩的外皮。踏石依模型现坡推拟，不加过汊桥。
"""


def plan():
    cells = {}

    def put(x, y, z, old, new):
        assert (x, y, z) not in cells
        cells[x, y, z] = old, new

    # 南面为转角的短格、三间折廊和一方室。绢本露连续灰裙；
    # 蓝枋到端头抬高，矮窗下的暖色台边较端室薄一层。沿原格保留角柱与榫位。
    for x in range(1406, 1431):
        post = x in (1406, 1410, 1414, 1418, 1422, 1430)
        put(x, 70, 1022, 'smooth_stone' if post else 'dark_oak_planks',
            'polished_andesite' if post else 'stone_bricks')
        if 1406 < x < 1421 and not post:
            put(x, 69, 1023, 'smooth_stone_slab', 'cut_sandstone_slab')
    for x in (1422, 1430):
        for y in range(71, 76):
            put(x, y, 1022, 'stripped_mangrove_log', 'stripped_warped_stem')

    # 方室正面上格随高檐入枋，中央竖梃分两扇组。东面三格支窗照旧。
    for x in range(1423, 1430):
        put(x, 74, 1022, 'warped_planks', 'stripped_warped_stem[axis=x]')
        pane = '[east=true,west=true]'
        if x == 1426:
            for y in (71, 72):
                put(x, y, 1022, 'brown_stained_glass_pane'+pane, 'stripped_spruce_log')
            put(x, 73, 1022, 'dark_oak_fence'+pane, 'stripped_spruce_log')
        else:
            put(x, 73, 1022, 'mangrove_fence'+pane,
                ('yellow' if x % 2 else 'brown')+'_stained_glass_pane'+pane)
    # 绢本的灰裙和青框转到东面。保留原支窗与正对观景点的开口。
    for z in range(1014, 1022):
        if z == 1014:
            put(1430, 70, z, 'smooth_stone', 'polished_andesite')
            for y in range(71, 76):
                put(1430, y, z, 'stripped_mangrove_log', 'stripped_warped_stem')
        else:
            put(1430, 70, z, 'dark_oak_planks', 'stone_bricks')

    # 拉出高低檐下的青色收边，端头出挑木原样穿过。
    for x in range(1406, 1422):
        put(x, 74, 1023, 'warped_slab[type=top]', 'dark_prismarine_slab[type=top]')
    for x in (1423, 1424, 1425, 1427, 1428, 1429):
        put(x, 75, 1023, 'warped_slab[type=top]', 'dark_prismarine_slab[type=top]')

    # 洲西砌岸原止于三间南山 Z985，延至现状转角。水位与泥床保持。
    # Y65 均为原土，Y64 仍是床。Z986 接已有半板，Z993 再降一级。
    grass = 'grass_block[snowy=false]'
    for z in range(986, 1014):
        put(1441, 65, z, 'dirt', 'andesite')
        if z <= 993:
            put(1441, 66, z, 'dirt', 'stone_bricks')
            cap = 'stone_bricks' if z == 986 else 'polished_andesite'
            if z == 993:
                cap = 'polished_andesite_stairs[facing=north]'
            put(1441, 67, z, {986:'dirt', 991:'gravel'}.get(z, grass), cap)
        else:
            before = {994:'moss_block', 1003:'moss_block', 1009:'gravel'}
            put(1441, 66, z, before.get(z, grass), 'polished_andesite')
    # 向东错一格转岸，西南角内补一格靠背，保持面接。南岸两端用半踏，
    # 收在 G345 原站以西。不伸入西汊，不将整片低洲抬成高台。
    for x in (1442, 1443):
        put(x, 65, 1013, 'dirt', 'andesite')
    put(1442, 66, 1013, grass, 'polished_andesite')
    for x in range(1443, 1449):
        put(x, 65, 1014, 'dirt', 'andesite')
        put(x, 66, 1014, 'dirt', 'stone_bricks')
        cap = {1443:'polished_andesite_stairs[facing=south]',
               1448:'polished_andesite_stairs[facing=west]'}.get(x, 'polished_andesite')
        put(x, 67, 1014, {1446:'gravel',1447:'tuff'}.get(x,grass), cap)
    return cells


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string
    changed = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(sid(material))
        if old == new:
            continue
        if old != sid(expected):
            raise ValueError(('丰乐轩台窗或长洲岸脚状态改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

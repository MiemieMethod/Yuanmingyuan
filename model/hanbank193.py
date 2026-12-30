"""安澜园西南水口。独立末段实格补丁，构架推拟，绝不回灌地形或生成新水线。"""


def plan():
    cells = {}
    grass = 'grass_block[snowy=false]'
    step = 'andesite_slab[type=bottom,waterlogged=false]'
    wood = 'spruce_planks'
    polished = 'polished_andesite'
    end = 'smooth_stone'
    xbeam = 'dark_oak_log[axis=x]'
    zbeam = 'dark_oak_log[axis=z]'
    post = 'stripped_spruce_log[axis=y]'
    tile = 'deepslate_tiles'
    lip = 'deepslate_tile_slab[type=bottom,waterlogged=false]'

    def put(x, y, z, new, base='air'):
        key = (x, y, z)
        assert key not in cells and y > 65
        cells[key] = (base, new)

    # 敞厅南檐原有两处敞口。保持檐内地板、栏柱、旧题与挑台原样。
    # 紧接木边外下半级，东口踏面向西延两格，绕开东汊低沿。
    for x in (2414, 2415, 2421, 2422, 2423, 2424):
        put(x, 69, 527, step)
    for x in (2423, 2424):
        put(x, 68, 528, 'andesite')

    # 043-1、1370、1203 的西肩小框。柱距、敞口和短凳均为推拟。
    # 逐列咬住旧地，不挤占 X2424 起的水面。高肩仅换地表，不扫坡。
    levels = ((68, 68, 67, 67, 67), (68, 68, 68, 67, 67),
              (69, 69, 68, 68, 67), (69, 69, 69, 68, 67),
              (69, 69, 69, 68, 67))
    for z, row in enumerate(levels, 530):
        for x, ground in enumerate(row, 2416):
            rim = x in (2416, 2420) or z in (530, 534)
            for y in range(ground, 69):
                lower = 'tuff' if y == 67 and (x + z) % 2 else 'andesite'
                put(x, y, z, lower if rim else 'dirt', grass if y == ground else 'air')
            put(x, 69, z, polished if rim else wood, grass if ground == 69 else 'air')

    # 两面分进出。北踏下补齐东低西高的两列，不动西坡花草。
    for x in (2418, 2419):
        put(x, 68, 529, 'andesite')
    for x in (2417, 2418, 2419):
        put(x, 69, 529, step)
    for z in (531, 532, 533):
        put(2415, 69, z, step)

    # 东南临坡留低坐槛。柱根承于整石，短托与上枋逐面相接。
    for z in (531, 532, 533):
        put(2420, 70, z, zbeam)
    for x in (2417, 2418, 2419):
        put(x, 70, 534, xbeam)
    for x in (2416, 2420):
        for z in (530, 534):
            put(x, 70, z, end)
            for y in (71, 72, 73):
                put(x, y, z, post)
            put(x + (1 if x == 2416 else -1), 73, z, xbeam)
            put(x, 73, z + (1 if z == 530 else -1), zbeam)
    for x in range(2416, 2421):
        for z in (530, 534):
            put(x, 74, z, xbeam)
    for z in range(531, 534):
        for x in (2416, 2418, 2420):
            put(x, 74, z, zbeam)

    # 四隅收檐，半瓦只用在实瓦外缘，不以半瓦托柱。南树叶层原位不动。
    for x in range(2415, 2422):
        for z in range(529, 536):
            u, v = abs(x - 2418), abs(z - 532)
            r = max(u, v)
            if u + v <= 4:
                put(x, 75, z, tile if r <= 2 else lip)
            if r <= 1:
                put(x, 76, z, tile)
            elif r == 2 and u + v == 2:
                put(x, 76, z, lip)
            if u + v == 1:
                put(x, 77, z, lip)
    put(2418, 77, 532, 'polished_deepslate')
    put(2418, 78, 532, lip)
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(resolve(material))
        if old == new:
            continue
        if old != resolve(expected):
            raise ValueError(('敞厅南肩原格不合', x, y, z, old, expected))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)

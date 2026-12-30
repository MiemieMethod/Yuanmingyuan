"""R144 松风萝月夹岸横屋南水坞。分区叠合后接入，保留穿堂及原山路。

样097-2、086-4、故宫书00005462、图版3共证东向袋形水面。
南北分格与西折取平面，覆瓦、柱脚、低窗与贴坡石踏为推拟。
"""


def apply(A, low, ox=0, oz=0):
    from blockstates import sid, NAME

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def put(x, y, z, block):
        A[z-oz, y-low, x-ox] = sid(block)

    def post(x, z, first, last, material):
        for y in range(first, last+1):
            put(x, y, z, material)

    west, end, centre = 3098, 3126, 2233
    rows = (2226, 2229, 2237, 2240)
    frames = (3101, 3106, 3111, 3116, 3121, end)
    longbeam = 'dark_oak_log[axis=x]'
    tie = 'dark_oak_log[axis=z]'
    joist = 'stripped_spruce_log[axis=z]'
    deck = 'spruce_planks'
    foot = 'polished_andesite'
    # 限定只切自然坡地；合稿若已有新作，在动笔前即报出冲突位置。
    natural = set(('air water grass_block grass fern stone andesite tuff moss_block dirt '
                   'coarse_dirt sand gravel clay sugar_cane dandelion lily_of_the_valley '
                   'lily_pad oxeye_daisy').split())
    for z in range(2225, 2242):
        for x in range(3090 if z in (2238, 2239) else 3097, 3128):
            for y in range(62, 81):
                block = NAME[get(x, y, z)]
                if block not in natural and (x, y, z, block) != (3090, 68, 2239, 'stone_bricks'):
                    raise ValueError(('复核松风萝月南坞与现物', x, y, z, block))
    # 北岸旧树伸枝在梁上方。仅取坞轮廓，保留坞外山面、乔木、老水面与莲叶。
    for x in range(west, end+1):
        for z in range(2226, 2241):
            post(x, z, 70, 78, 'air')
            d = abs(z-centre)
            if x > frames[0] and d < 4:
                if NAME[get(x, 65, z)] != 'water':
                    floor = 63 if d >= 3 or x < 3104 else 62
                    put(x, floor, z, ('clay', 'gravel', 'dirt')[(x+2*z) % 3])
                    post(x, z, floor+1, 65, 'water')
                if NAME[get(x, 66, z)] != 'lily_pad':
                    put(x, 66, z, 'air')
                post(x, z, 67, 69, 'air')
                continue
            # 背西靠实，临水内缘立岸到地面收低。东梢水上用桩，不排实墙。
            if x == frames[0] and d < 4:
                post(x, z, 63, 67, 'stone_bricks')
                put(x, 68, z, foot)
            elif d == 4 and x > frames[0] and x <= 3120:
                post(x, z, 63, 67, 'stone_bricks')
                put(x, 68, z, foot)
            for h in (66, 67):
                if NAME[get(x, h, z)] in ('grass', 'fern', 'sugar_cane', 'dandelion', 'oxeye_daisy', 'lily_of_the_valley'):
                    put(x, h, z, 'air')
            if z in rows:
                put(x, 68, z, longbeam)
            if x in frames or x == west:
                put(x, 68, z, joist)
            put(x, 69, z, longbeam if z in rows else tie if x in (west, 3101) else deck)
    # 西折回廊。水口不设横桥、门槛或闸挡。回廊中段加柱只在西头。
    for x in (west,) + frames:
        for z in rows + ((2231, 2235) if x == west else ()):
            post(x, z, 64, 67, 'andesite')
            put(x, 68, z, foot)
            put(x, 70, z, foot)
            post(x, z, 71, 74, 'stripped_spruce_log')
        for z in range(2225, 2242):
            put(x, 75, z, tie)
        for z in (2230, 2236):
            put(x, 74, z, 'dark_oak_stairs[half=top,facing=' +
                ('north' if z < centre else 'south') + ']')
        for z in (2228, 2238):
            put(x, 74, z, joist)
            if x in (3101, 3111, 3121):
                put(x, 73, z, 'lantern[hanging=true]')
    for x in range(west, end+1):
        for z in rows:
            put(x, 74, z, longbeam)
        if x in frames or x == west:
            continue
        for z in (2226, 2240):
            put(x, 70, z, deck)
            put(x, 71, z, longbeam)
            put(x, 72, z, 'spruce_fence')
            put(x, 73, z, deck)
    for z in range(2226, 2241):
        put(west, 74, z, tie)
        if z not in (2238, 2239) and z not in rows + (2231, 2235):
            post(west, z, 70, 71, deck)
            put(west, 72, z, 'spruce_fence')
            put(west, 73, z, deck)
    # 一脊两坡，端架下通水。檐口挑一，树枝不削。
    for z in range(2225, 2242):
        d = abs(z-centre)
        y = 79 - (d+1)//2
        for x in range(west-1, end+2):
            if d in (0, 4, 8):
                put(x, y-1, z, longbeam)
            if x in (west, end):
                post(x, z, 76, y-1, deck if d % 3 else tie)
            if x in frames and d in (0, 4):
                post(x, z, 76, y-1, 'stripped_spruce_log')
            put(x, y, z, 'deepslate_tiles' if d%2 or not d else 'deepslate_tile_slab')
            if not d:
                put(x, 80, z, 'deepslate_brick_slab')
    # 西南口向坡脚收一级，石踏落在既有小径东侧；屋北旧墙及正屋原样。
    for z in (2238, 2239):
        for x in range(3090 if z == 2238 else 3091, 3098):
            y = 68 if x < 3095 else 69
            post(x, z, y+1, 72, 'air')
            put(x, y, z, 'polished_andesite_stairs[facing=east]' if x == 3095 else foot)
    return {'water_axis': [3102, 65, centre, end], 'bays': len(frames)-1}

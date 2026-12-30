"""安澜园折栈翼房北接一间。样1704图19，折墙东、翼房北的短框。
以借檐开放间处理，开口方向、柱网、材料及阶数为推拟。原北窗、折墙、栈水不动。
"""
NAME = '安澜园折栈翼房北接一间'
PANES = [('north', NAME, 2432, 465)]

NAMES = {
    0: 'air',
    6: 'andesite',
    7: 'polished_andesite',
    9: 'grass_block[snowy=false]',
    11: 'coarse_dirt',
    148: 'dark_oak_log[axis=x]',
    150: 'dark_oak_log[axis=z]',
    163: 'stripped_spruce_log[axis=y]',
    6538: 'stone_bricks',
    7140: 'stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]',
    10324: 'dark_prismarine',
    23274: 'deepslate_tiles',
    23358: 'deepslate_tile_slab[type=bottom,waterlogged=false]',
}


def plan():
    out = {}
    def put(x,y,z,s,previous=0):
        assert (x,y,z) not in out and s != previous
        out[x,y,z] = NAMES[previous], NAMES[s]

    # 门外沿用旧路石脚。东沿近散石只顺原地表，不改变西南水口及栈下桩。
    for x in range(2428,2436):
        for z in range(463,469):
            if x >= 2434 and z in (465,466):
                continue
            rim = x in (2428,2435) or z in (463,468)
            put(x,68,z,7 if rim or x==2432 else 6,11 if (x,z)==(2435,468) else 9)
    for x in (2431,2432,2433):
        for z in (461,462):
            put(x,68,z,7 if x==2432 else 6,9)
        put(x,69,468,7140)
    # 旧明间阶西头一格凹坑与另两面石脚相差一整格。原草顶仍在下层。
    put(2437,68,467,7)

    # 四柱下落实础。南排不压旧窗和穿廊。柱头深色垫木与短枋面接。
    for x in (2428,2435):
        for z in (463,468):
            put(x,69,z,6538)
            for y in range(70,73):
                put(x,y,z,163)
        for z in range(464,468):
            put(x,73,z,150)
    for z in (463,468):
        for x in range(2428,2436):
            put(x,73,z,148)
        for x in (2429,2434):
            put(x,72,z,10324)

    # 高边在旧北檐下，低边朝院。每级瓦下补足一层，不在上下半瓦间留缝。
    for x in range(2428,2437):
        put(x,74,462,23358)
        put(x,74,463,23274)
        put(x,74,464,148)
        put(x,75,464,23358)
        put(x,75,465,23274)
        put(x,75,466,148)
        put(x,76,466,23358)
        put(x,76,467,23274)
        put(x,76,468,23274)
    for x in (2428,2430,2433,2435):
        for z in (465,466,467,468):
            put(x,74,z,150)
        for z in (467,468):
            put(x,75,z,150)
    return out


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        if not (0 <= z-oz < A.shape[0] and 0 <= y-low < A.shape[1] and 0 <= x-ox < A.shape[2]):
            raise IndexError((x,y,z))
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('安澜园折栈翼房北接间原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

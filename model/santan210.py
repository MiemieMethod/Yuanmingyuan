"""三潭印月。只合南岸卷棚两山、屋架和东折廊口。水中敞榭属早貌。
样1203定位，绢本二十九景见浅山墙上青饰，西山对作和屋内托木为推拟。
"""
PANES = [('north', '跨河直廊', 3008, 536)]

# 实际合并由 sid 解释完整状态。数字仅供 studyQ 本地复验。
NAMES = {
    0: 'air',
    23274: 'deepslate_tiles',
    23356: 'deepslate_tile_slab[type=top,waterlogged=false]',
    9216: 'white_terracotta',
    9225: 'cyan_terracotta',
    18446: 'warped_hyphae[axis=z]',
    150: 'dark_oak_log[axis=z]',
    9905: 'dark_oak_stairs[facing=north,half=top,shape=straight,waterlogged=false]',
    9925: 'dark_oak_stairs[facing=south,half=top,shape=straight,waterlogged=false]',
}


def plan():
    out = {}
    for x in (2999, 3017):
        # 原青枋以上的整带透空。两侧顺原斜边收细，中央留青带。
        for z in range(532, 541):
            d = abs(z - 536)
            t = 9225 if d == 4 else 18446 if d <= 1 else 9216
            out[x,76,z] = NAMES[0], NAMES[t]
        # 山尖沿曲瓦内皮，补原上半瓦下的半格透缝。瓦面标高、出檐不变。
        for dz, y in ((-4,77), (-2,78), (0,79), (2,78), (4,77)):
            out[x,y,536+dz] = NAMES[23356], NAMES[23274]
    for x in (3005, 3011):
        # 上层短柱落到横木。两托木高边向内，端上与原短枋贴合。
        for z in range(533, 540):
            t = 9925 if z == 533 else 9905 if z == 539 else 150
            out[x,76,z] = NAMES[0], NAMES[t]
    # 门楣接到南柱，下面不落柱，保持三格通廊。
    for z in (539, 540):
        out[3017,74,z] = NAMES[0], NAMES[18446]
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
            raise ValueError(('三潭印月南屋原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

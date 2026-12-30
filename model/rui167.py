"""R167 / 蕊珠宫北一空。收回水中翼尾，接回两侧干肩。用于 studyM 合成末段。"""
from blockstates import sid


def apply(A, low, ox=0, oz=0, book=None):
    """在 Z,Y,X 数组中局部核值后再写入。允许传入裁有此段的局部窗。"""
    def index(x, y, z):
        i = z - oz, y - low, x - ox
        if not all(0 <= a < n for a, n in zip(i, A.shape)):
            raise ValueError(('rui167 window', x, y, z))
        return i

    def expect(x, y, z, name):
        if int(A[index(x, y, z)]) != sid(name):
            raise ValueError(('rui167 changed edge', x, y, z, name))

    # 西南角有岸承接，旧线也在这里收尾。中央水带、东涵和夹道低石不动。
    expect(3399, 65, 393, 'stone_bricks')
    expect(3398, 65, 393, 'stone_bricks')
    expect(3399, 68, 393, 'smooth_stone')
    expect(3417, 66, 397, 'smooth_stone')
    expect(3417, 68, 388, 'spruce_planks')
    for x in (3404, 3417, 3424):
        for z in range(385, 392):
            expect(x, 65, z, 'water')

    edits = []
    # 通用翼石最外一列在此处偏到侧水，四面都是水。退回至实翼，保留咬入
    # 翼石的倒阶。按邻床恢复深两格的侧水，不动原来七格通孔及任何湿列。
    for x, z, bed in ((3398,383,'clay'), (3410,383,'gravel'), (3410,393,'clay')):
        for u, v in ((x-1,z), (x+1,z), (x,z-1), (x,z+1)):
            expect(u, 65, v, 'water')
            expect(u, 64, v, 'water')
        lip = 384 if z < 388 else 392
        face = 'east' if x == 3398 else 'west'
        expect(x, 67, lip, 'polished_andesite_stairs[facing='+face+',half=top]')
        expect(x + (1 if face == 'east' else -1), 67, lip, 'stone_bricks')
        expect(x, 60, z, 'stone')
        for y, dst in enumerate(('dirt','dirt',bed,'water','water','air','air','air'), 61):
            src = 'stone_bricks' if y < 67 else 'polished_andesite' if y == 67 else 'smooth_stone_slab'
            edits.append((x, y, z, src, dst))

    # 北岸绕开原来的一格水湾，南岸保留旧卵石。只接干地，踏面及石种属推拟。
    expect(3409, 65, 380, 'water')
    expect(3409, 67, 397, 'cobblestone')
    for x, z, edge, src in ((3409,379,380,'gravel'), (3408,397,397,'grass_block')):
        expect(x, 66, z, 'dirt')
        expect(3411, 66, edge, 'smooth_stone')
        expect(3410, 65, edge, 'dirt')
        edits.extend((
            (x, 67, z, 'grass_block', 'andesite'),
            (x, 68, z, 'air', 'andesite_slab'),
            (3410, 66, edge, 'dirt', 'stone'),
            (3410, 67, edge, src, 'polished_andesite_slab'),
        ))

    pending = []
    for x, y, z, src, dst in edits:
        i = index(x, y, z)
        found, new = int(A[i]), sid(dst)
        if found == new:
            continue
        if found != sid(src):
            raise ValueError(('rui167 conflict', x, y, z, found, src))
        pending.append((i, [x, y, z, new]))
    for i, rec in pending:
        A[i] = rec[3]
        if book is not None:
            book.append(rec)
    return len(pending)

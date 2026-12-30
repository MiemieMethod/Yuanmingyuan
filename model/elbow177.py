"""G1185 七孔闸外窄跨两堍。studyN 成格后接南折墙，收实岸垛。"""

def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid, string

    def index(x, y, z):
        idx = (z-oz, y-low, x-ox)
        if any(i < 0 or i >= n for i, n in zip(idx, A.shape)):
            raise ValueError(('elbow177 crop', x, y, z))
        return idx

    for x, y, z, material in (
        (5119, 69, 779, 'andesite'), (5119, 71, 781, 'polished_deepslate_slab'),
        (5119, 71, 815, 'polished_deepslate_slab'), (5119, 71, 816, 'stone_bricks'),
        (5118, 69, 817, 'stone_bricks'), (5118, 68, 816, 'andesite'),
        (5118, 67, 780, 'smooth_stone'), (5118, 67, 814, 'smooth_stone'),
        (5123, 65, 787, 'water'), (5123, 65, 808, 'water')):
        if int(A[index(x, y, z)]) != sid(material):
            raise ValueError(('elbow177 adjacent', x, y, z))

    pending = []
    def put(x, y, z, old, material):
        key = index(x, y, z)
        have, need = int(A[key]), sid(material)
        if have == need:
            return
        if have != sid(old):
            raise ValueError(('elbow177 conflict', x, y, z, string(have), old))
        pending.append((key, [x, y, z, need]))

    # 北垛的整石下仍留朝西的半阶。人行实用的是西邻两格，南堍同向旧阶仍在用。
    put(5119, 67, 780, 'stone_brick_stairs[facing=west]', 'stone_bricks')
    for z in (781, 815, 816):
        put(5119, 67, z, 'dirt', 'stone_bricks')
        put(5119, 68, z, 'grass_block', 'andesite')

    # 南段向西收一格。留住外侧干岸和桥前转脚，在原挑沿内侧补咬砌。
    put(5118, 67, 816, 'dirt', 'stone_bricks')
    for y, material in enumerate(('stone_bricks', 'stone', 'stone_bricks',
                                  'polished_andesite', 'polished_deepslate_slab'), 69):
        put(5118, y, 816, 'air', material)

    for key, rec in pending:
        A[key] = rec[3]
        if book is not None:
            book.append(rec)
    return len(pending)

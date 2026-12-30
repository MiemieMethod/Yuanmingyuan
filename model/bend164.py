"""远瀛观后五间房北，顺旧渠两端内弯。只在北渠与低盖已落定后调用。"""

# 以旧岸尖为原点，u 沿横渠向轴心，v 正南。旧岸到 v=3 已外退一格。
# 顺 3、1、0、-1 收分，保留两侧 (1,1) 的贴岸实脚，不动中轴、外岸和旧水。
def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid
    dirt, air, water = (sid(k) for k in ('dirt', 'air', 'water'))
    edits = []
    for X, Z, side, tops, toe in (
        (4068, 496, 1, ('grass_block', 'andesite', 'grass_block', 'grass_block'),
         ('clay', 'gravel', 'gravel', 'sand')),
        (4322, 497, -1, ('gravel', 'grass_block', 'stone', 'gravel'),
         ('clay', 'clay', 'clay', 'sand')),
    ):
        def state(u, y, v):
            i, j, k = Z+v-oz, y-low, X+side*u-ox
            if not (0 <= i < A.shape[0] and 0 <= j < A.shape[1] and 0 <= k < A.shape[2]):
                raise ValueError('北渠两弯未全载入')
            return int(A[i, j, k])

        for u, v in ((-1, 0), (-1, 1), (0, -1), (1, -1), (2, -1)):
            if state(u, 65, v) != water:
                raise ValueError(('原渠不相接', X, Z, u, v))
        if state(1, 65, 1) != dirt or state(1, 66, 1) in (air, water):
            raise ValueError(('内岸脚位变化', X, Z))
        for (u, v), top, bed in zip(((0, 0), (1, 0), (2, 0), (0, 1)), tops, toe):
            if tuple(state(u, y, v) for y in range(64, 69)) != (dirt, dirt, sid(top), air, air):
                raise ValueError(('内岸土角与 studyL 不符', X+side*u, Z+v))
            edits.extend((X+side*u, y, Z+v, int(b)) for y, b in
                         ((64, sid(bed)), (65, water), (66, air)))
    for x, y, z, b in edits:
        A[z-oz, y-low, x-ox] = b
    if book is not None:
        book.extend(edits)
    return len(edits)

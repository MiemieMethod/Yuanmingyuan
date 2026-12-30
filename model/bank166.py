"""R166 / G1185 外窄跨东侧，从两处低石接回墙外岸肩。仅在 studyL 成品格上应用。"""

from blockstates import sid


def apply(A, low, ox=0, oz=0, book=None):
    """A 按 Z、Y、X 排列。核对全部旧值、邻水和原低石后，再写两处干岸。"""
    def index(x, y, z):
        i = z - oz, y - low, x - ox
        if not all(0 <= a < n for a, n in zip(i, A.shape)):
            raise ValueError(('bank166 window', x, y, z))
        return i

    def require(x, y, z, name):
        if int(A[index(x, y, z)]) != sid(name):
            raise ValueError(('bank166 shoulder', x, y, z, name))

    # 不把原来贴近岸边的水面、墙基或已铺的踏脚当作可填空位。
    for z in (787, 808):
        require(5122, 66, z, 'polished_andesite_slab')
    require(5122, 66, 783, 'grass_block')
    require(5122, 66, 813, 'polished_andesite')
    require(5122, 67, 815, 'grass_block')
    require(5121, 68, 816, 'grass_block')
    for z in (814, 815, 816):
        require(5123, 65, z, 'water')

    # 实图只支持南折水边和两翼岸地。以不等长的露石收坡，半级为步行推拟。
    edits = (
        # 北岸。移去草肩最高一层的半格，在原凝灰岩上折向东。
        (5121, 68, 781, 'grass_block', 'andesite_slab'),
        (5121, 66, 782, 'grass_block', 'stone'),
        (5121, 67, 782, 'air', 'andesite'),
        (5122, 67, 782, 'air', 'andesite_slab'),
        # 南岸。中间原土坎留住，前后各垫半级，再向西上干脊。
        (5122, 66, 814, 'grass_block', 'andesite'),
        (5122, 67, 814, 'air', 'polished_andesite_slab'),
        (5122, 67, 816, 'grass_block', 'andesite'),
        (5122, 68, 816, 'air', 'andesite_slab'),
    )
    pending = []
    for x, y, z, src, dst in edits:
        i = index(x, y, z)
        found, new = int(A[i]), sid(dst)
        if found == new:
            continue
        if found != sid(src):
            raise ValueError(('bank166 conflict', x, y, z, found, src))
        pending.append((i, [x, y, z, new]))

    for i, rec in pending:
        A[i] = rec[3]
        if book is not None:
            book.append(rec)
    return len(pending)

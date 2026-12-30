"""R168 远瀛观后北渠。仅在原低盖南端两岸石脚上理顺踏面。"""
from blockstates import sid


def apply(A, low, ox=0, oz=0, book=None):
    """在 culvert145、qu153 和 bend164 后执行，可在裁窗内复验。"""
    def at(x, y, z):
        ijk = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(ijk, A.shape)):
            raise ValueError(('qu168 window', x, y, z))
        return ijk

    def expect(x, y, z, block):
        if int(A[at(x, y, z)]) != sid(block):
            raise ValueError(('qu168 shoulder', x, y, z, block))

    # 盖下两层水、净空和南梁台均保留。只在外侧四列干石上接半步。
    for x in range(4201, 4208):
        for z in (495, 496):
            expect(x, 64, z, 'water')
            expect(x, 65, z, 'water')
            expect(x, 66, z, 'air')
        expect(x, 66, 497, 'stone_bricks')
    todo = []
    for sign in (-1, 1):
        inside, near, far, toe = (4204 + sign*i for i in (3, 4, 5, 6))
        expect(inside, 68, 496, 'smooth_stone')
        expect(near, 67, 496, 'tuff')
        expect(far, 66, 496, 'andesite' if sign < 0 else 'tuff')
        expect(toe, 67, 496, 'andesite_slab')
        expect(near, 68, 497, 'polished_andesite_slab')
        for x in (near, far):
            expect(x, 65, 495, 'water')
            expect(x, 69, 496, 'air')

        # 原行由低到高为 67.5、67.5、68、69，末步整级。
        # 新行以 Z497 原来的 67.5、68、68.5、69 接齐，材质属推拟。
        for x, y, src, dst in ((far, 67, 'andesite_slab', 'andesite'),
                               (near, 68, 'air', 'polished_andesite_slab')):
            pos = at(x, y, 496)
            if int(A[pos]) == sid(dst):
                continue
            expect(x, y, 496, src)
            todo.append((pos, [x, y, 496, sid(dst)]))

    for pos, row in todo:
        A[pos] = row[-1]
        if book is not None:
            book.append(row)
    return len(todo)

"""G786 · 竹亭前双花坛。只取故宫故00009171《竹亭北面》能数到的瓶形顶饰。"""

# 铜版面南。距中轴的格数和世界 Z。两端、近缘二处、花后露顶三处。
# 借原双坛的整石高点落座，不把每一朵低花都加高。
FINIALS = ((10, 671), (30, 671), (15, 666), (25, 666),
           (14, 674), (22, 676), (28, 674))


def cases(ox=0, oz=0):
    return [('europe', '五竹亭', x - ox, 671 - oz) for x in (3720, 3760)]


def edits():
    for side in (-1, 1):
        for dist, z in FINIALS:
            x = 3740 + side * dist
            yield x, 70, z, 22254, 17262  # 平盖下起束腰，四旁无接枝
            yield x, 71, z, 0, 22254      # 原绿铜色盖上移，材色和背面从简


def apply(A, low, ox=0, oz=0):
    changes = []
    for x, y, z, old, new in edits():
        i, j, k = z - oz, y - low, x - ox
        if not (0 < i < A.shape[0]-1 and 2 <= j < A.shape[1]-1 and 0 < k < A.shape[2]-1):
            raise IndexError((x, y, z))
        state = int(A[i, j, k])
        if state not in (old, new):
            raise ValueError(('R204 北面花坛底稿有变', x, y, z, state))
        if y == 70:
            if (int(A[i, j-1, k]) != 9096 or
                    any(A[i+a, j, k+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
                raise ValueError(('R204 须复查石座与接面', x, z))
        if state != new:
            changes.append(((i,j,k), new))
    for address, block in changes:
        A[address] = block
    return len(changes)

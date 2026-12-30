"""G1210 泽兰堂山庭东三间周围的山石。按 studyP 实格上已有的土脊落脚。"""
GRASS = 'grass_block[snowy=false]'
AIR = 'air'
TUFF = 'tuff'
STONE = 'stone'
AND = 'andesite'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'

# 从北向南逐行列出。每个片段为起始 X、Z、冻底草顶标高和该行出地高度（半格计）。
# 071-1 页缝不用于量宽。北组贴已有廊外旧岩南端，东南组顺 0/220 图91 两道斜笔。
REAR = (
    (4245, 775, 68, '321'),
    (4241, 776, 68, '1346542'),
    (4242, 777, 68, '123476331'),
    (4244, 778, 68, '124342'),
    (4247, 779, 68, '21'),
)
SPUR = (
    (4281, 810, 68, '1221'),
    (4280, 811, 69, '2'), (4281, 811, 68, '432'),
    (4278, 812, 69, '242'), (4281, 812, 68, '1'),
    (4276, 813, 69, '252'),
    (4271, 813, 69, '12'),
    (4269, 814, 69, '2364212341'),
    (4267, 815, 69, '124487532'),
    (4269, 816, 68, '2'), (4271, 816, 68, '4541'),
    (4270, 817, 68, '1231'),
)
FOOT = (
    (4264, 818, 68, '2131'),
    (4261, 819, 68, '123442'),
    (4259, 820, 68, '235641'),
    (4258, 821, 68, '1222'),
)


def changes202():
    for group in (REAR, SPUR, FOOT):
        for left, z, base, profile in group:
            for x, v in enumerate(profile, left):
                high, half = divmod(int(v), 2)
                for y in range(base, base + high + 1):
                    # 相邻岩面分层，按土顶镶根，不抬高两旁土路。
                    rock = (AND, STONE, TUFF, STONE, AND, TUFF)[
                        ((x - z) // 3 + (y + z // 3) // 2 + y * 2) % 6]
                    yield x, y, z, GRASS if y == base else AIR, rock
                if half:
                    yield x, base + high + 1, z, AIR, HALF


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid

    def index(x, y, z):
        pos = (z-oz, y-low, x-ox)
        if not all(0 <= k < size for k, size in zip(pos, grid.shape)):
            raise IndexError(pos)
        return pos

    # 先核实既有廊外岩、后阶净空与主径。碰到前批实差整批不写。
    for x, y, z, expected in ((4242, 69, 775, AND),
                              (4255, 69, 786, AIR),
                              (4266, 68, 809, 'polished_andesite')):
        if int(grid[index(x, y, z)]) != sid(expected):
            raise ValueError(('songshi202 anchor', x, y, z))
    pending = {}
    for x, y, z, old, new in changes202():
        pos = index(x, y, z)
        now = int(grid[pos])
        if now == sid(new):
            continue
        if now != sid(old) or pos in pending:
            raise ValueError(('songshi202', x, y, z, old, now))
        pending[pos] = sid(new)
    for pos, value in pending.items():
        grid[pos] = value
    return len(pending)

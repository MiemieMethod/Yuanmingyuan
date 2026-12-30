"""第70景南冈。展43西部两列坡石及各列南面离断的水边石笔。
保留原山体、草隙、树和水。踏面是对不规则石纹的游览性推拟，不还原旧院长阶。
"""
CASES = [
    ('changchun', '转香帆旧址南坡西列石', 4506, 825),
    ('changchun', '转香帆旧址南坡东列石', 4546, 833),
]
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
NORTH = 'andesite_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
GRASS = 'grass_block[snowy=false]'
A, B, C = 'andesite', 'tuff', 'stone'


def edits209():
    # Z、石脚上缘、起列、落石形。点是保留原草土。大写加半高，n 为北高南低。
    # 西簇沿原坡向东南分数折，过脊处保留土面。东簇略短，沿坡向南。
    for z, y, x0, marks in (
        (810, 69, 4491, 'A'),
        (811, 70, 4491, 'ca'),
        (812, 70, 4491, 'AB'),
        (813, 71, 4492, 'baA'),
        (813, 72, 4495, 'bc..a'),
        (814, 72, 4499, 'bCAa'),
        (815, 73, 4500, 'ac'),
        (816, 73, 4501, 'Ba'),
        (817, 74, 4502, 'c.ab'),
        (818, 74, 4503, 'bAA'),
        (819, 75, 4504, 'bc'),
        (820, 75, 4504, 'ABa'),
        (821, 76, 4505, 'ca..b'),
        (822, 76, 4507, 'bca'),
        (823, 76, 4509, 'ab'),
        (824, 76, 4508, 'cb'),
        (825, 76, 4506, 'bca'),
        (825, 75, 4510, 'ABa..c'),
        (826, 75, 4513, 'b.ca'),
        (827, 74, 4514, 'bAAc'),
        (828, 74, 4515, 'ann'),
        (829, 73, 4516, 'ac'),
        (830, 73, 4514, 'bnn'),
        (831, 72, 4515, 'ann'),
        (832, 71, 4516, 'cb'),
        (833, 71, 4515, 'bnn'),
        (834, 70, 4515, 'anc'),
        (828, 75, 4544, 'cbac'),
        (829, 75, 4545, 'a.b'),
        (830, 74, 4544, 'bAA'),
        (831, 74, 4545, 'cab'),
        (832, 74, 4546, 'nna'),
        (833, 73, 4545, 'bcaa'),
        (834, 73, 4546, 'nnb'),
        (835, 72, 4544, 'annc'),
        (836, 71, 4544, 'ab.'),
        (837, 71, 4546, 'nnb'),
        (838, 70, 4545, 'anbc'),
    ):
        for i, m in enumerate(marks):
            if m == '.':
                continue
            x = x0 + i
            yield x, y-1, z, GRASS, {'a': A, 'b': B, 'c': C, 'n': NORTH}[m.lower()]
            if m.isupper():
                yield x, y, z, 'air', HALF
    # 几处露尖低于人身，压在各列支石上，空出脊顶和两石列中间原有的草坡。
    for x, y, z, tip in (
        (4500, 73, 815, HALF), (4503, 74, 818, B), (4504, 75, 819, HALF),
        (4507, 76, 822, B), (4508, 76, 822, HALF), (4506, 76, 825, C),
        (4507, 76, 825, HALF), (4513, 75, 826, HALF), (4514, 74, 827, A),
        (4517, 73, 829, HALF), (4514, 73, 830, B), (4515, 72, 831, HALF),
        (4517, 71, 832, HALF), (4515, 70, 834, HALF),
        (4544, 75, 828, B), (4545, 75, 828, HALF), (4547, 75, 829, A),
        (4544, 74, 830, HALF), (4548, 74, 832, HALF), (4548, 73, 833, B),
        (4545, 73, 833, HALF), (4544, 72, 835, C), (4545, 71, 836, HALF),
        (4548, 71, 837, A), (4547, 70, 838, HALF),
    ):
        yield x, y, z, 'air', tip
    # 岸石贴在水边已有干地，前缘下接土芯。故意与上面两列分开。
    for x, z, material in (
        (4513, 840, HALF), (4514, 840, B), (4515, 840, A), (4516, 840, HALF),
        (4515, 839, HALF), (4517, 840, HALF),
        (4544, 844, HALF), (4545, 844, A), (4546, 845, HALF),
        (4548, 845, HALF), (4549, 845, B), (4550, 846, A), (4551, 846, HALF),
    ):
        if x in (4515,4544,4545) and z in (840,844):
            yield x, 66, z, GRASS, C
        yield x, 67, z, 'air', material


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x, y, z, old, new in edits209():
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('gang209', x, y, z))
        v = int(grid[k])
        if v == sid(new):
            continue
        if v != sid(old):
            raise ValueError(('gang209', x, y, z, v, old))
        delta[k] = sid(new)
    for k, v in delta.items():
        grid[k] = v
    return len(delta)

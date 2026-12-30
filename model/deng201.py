"""T0063 亭南石磴的两肩和巷口。只接既有山石，不动门、原路、亭基或溪岸。"""
CASES = [('fuhai', '正殿西北六方亭', 3167, 1826)]
GRASS = 'grass_block[snowy=false]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'

# z, 西端 x, 从西至东逐列。由脚至顶逐字给料，点是半格，空列留作透隙。
# 入土一格另计。坡脚随旧土坎向西收，北端接 Z1830 现状叠石。
BEDS = (
    (1831, 3158, ('a', 'tm', 'a.')),
    (1832, 3157, ('.', 'ta.', 'sc', 't')),
    (1833, 3157, ('m', 'st', 'a.', '')),
    (1834, 3157, ('', 't.', 's', '.')),
    (1835, 3157, ('a', 'ts.', 'ta', 'm')),
    (1836, 3157, ('m.', 'st', 'c.', '')),
    (1837, 3156, ('.', 's', 'aa.', 't')),
    (1838, 3156, ('', 't.', 'm', '.')),
    (1839, 3157, ('', '.')),
    # 内侧短石靠近殿西北角，Z1836 横向留口。X3161..3163 巷内无改动。
    (1833, 3165, ('a', 't.', '.')),
    (1834, 3164, ('.', 'sm.', 'a')),
    (1835, 3164, ('.', '.')),
    # 南阶旁原有山石在 Z1822 截齐。从石脚起落，避开踏面和两条垂带。
    (1823, 3168, ('ta.',)),
    (1826, 3168, ('.',)),
    (1823, 3174, ('sta.', 'tm')),
    (1824, 3174, ('tc.', 'a.')),
    (1825, 3174, ('a.', '.')),
    (1826, 3174, ('.',)),
)
ROCK = dict(a='andesite', t='tuff', s='stone', c='cobblestone', m='mossy_cobblestone')
ROCK['.'] = HALF


def layout():
    out = {}
    for z, first, courses in BEDS:
        for x, line in enumerate(courses, first):
            if not line:
                continue
            h = 69 if x <= 3157 and 1834 <= z <= 1839 else 68
            assert (x,h,z) not in out and '.' not in line[:-1]
            out[x,h,z] = GRASS, ('tuff' if line[0] in 'sac' else 'stone')
            for i, token in enumerate(line,1):
                out[x,h+i,z] = 'air', ROCK[token]
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z), (before,after) in layout().items():
        key = (z-z0,y-low,x-x0)
        if int(A[key]) != resolve(before):
            raise ValueError(('R201 亭南石磴原格不符',x,y,z,before,int(A[key])))
        edits.append((key,resolve(after)))
    for key, value in edits:
        A[key] = value
    return len(edits)

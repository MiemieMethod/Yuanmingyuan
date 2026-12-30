"""第39景长青洲。故宫书00004286与样039-1所见的洲缘卧石。
保留原石峰、松柏、题石、洲南汊与桥口。脚下只收干出的表面，不触及坡外的水。
"""
PANES = [('north', '长青洲', 1765, 517), ('north', '长青洲', 1796, 517)]
CAP = 'andesite_slab[type=bottom,waterlogged=false]'
BASE = {'g':'grass_block[snowy=false]', 'm':'moss_block', 'c':'coarse_dirt', 't':'tuff'}

# Z，西端 X，原 Y68 表面，按半格记露高。图定相对分布，叠法与分石均系推拟。
BEDS = (
    # 桥西
    (527, 1757, 'mggg', '1221'),
    (528, 1754, 'gggggggg', '12344321'),
    (529, 1754, 'ggtgggg', '2465542'),
    (530, 1757, 'cgg', '232'),
    # 西北
    (503, 1761, 'gggg', '1321'),
    (504, 1759, 'ggggg', '23452'),
    (505, 1759, 'gggg', '1221'),
    # 北凹
    (507, 1779, 'gmgg', '2331'),
    (508, 1777, 'ggggmg', '124543'),
    (509, 1778, 'gggggcgg', '23212432'),
    (510, 1782, 'cgg', '121'),
    # 南缘
    (522, 1793, 'gggg', '1221'),
    (523, 1791, 'gggggggg', '12345221'),
    (524, 1789, 'gggggggggg', '2355543321'),
    (525, 1789, 'gggggg', '122112'),
    # 东北
    (508, 1805, 'gggg', '1432'),
    (509, 1804, 'ggggggg', '2354211'),
    (510, 1805, 'ggggggg', '2212321'),
    (511, 1809, 'gg', '21'),
)
def plan():
    out = {}
    layers = ('tuff','stone','andesite','tuff','andesite','stone')
    for z,x0,before,heights in BEDS:
        assert len(before) == len(heights)
        for x,(key,raw) in enumerate(zip(before,heights),x0):
            n = int(raw)
            if key != 't':
                out[x,68,z] = BASE[key], ('tuff' if n>1 else 'andesite')
            for j in range((n+1)//2):
                rock = layers[(j + z//2 + x//3) % len(layers)]
                if 2*j+1 == n:
                    rock = CAP
                elif j == 0 and (x+2*z)%7 == 0:
                    rock = 'mossy_cobblestone'
                out[x,69+j,z] = 'air', rock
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
            raise ValueError(('长青洲石脚原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

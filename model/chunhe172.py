"""春和镇西汊两组对房以西，接横岗西麓的南收段。
样1203、书00005462画到南弯前收头。只起土坡，不作门、墙、水口或房。
局部三道土面为贴合现有树根、汊沿与纵路的拟合，非图上等高线。
"""

# 每行 Z、坡西端 X、坡东端 X，含端点。北接现地 Y69 土舌，南止于旧路口。
_SLOPES = (
    (69, ((2085,2070,2071),(2086,2068,2073),(2088,2069,2075),
          (2091,2069,2076),(2094,2068,2079),(2097,2069,2080),
          (2101,2070,2083),(2104,2070,2084),(2107,2069,2083),
          (2109,2069,2080),(2111,2068,2076),(2113,2068,2074),
          (2115,2067,2075),(2118,2067,2077),(2121,2068,2079),
          (2123,2068,2080),(2125,2069,2079),(2127,2071,2078),
          (2130,2070,2077),(2132,2069,2075),(2134,2070,2073),
          (2135,2071,2072))),
    (70, ((2091,2072,2073),(2094,2071,2075),(2097,2072,2078),
          (2101,2073,2080),(2104,2073,2081),(2107,2072,2079),
          (2109,2072,2076),(2111,2071,2073),(2113,2071,2071))),
    (71, ((2099,2075,2076),(2102,2075,2078),(2104,2076,2078),
          (2106,2075,2076))),
    (70, ((2118,2071,2072),(2121,2071,2076),(2123,2072,2077),
          (2126,2073,2076),(2129,2073,2074),(2130,2073,2073))),
)


def profile():
    out = {}
    for y, line in _SLOPES:
        for (a, l, r), (b, u, v) in zip(line, line[1:]):
            for z in range(a, b+1):
                t = (z-a)/(b-a)
                for x in range(round(l+(u-l)*t), round(r+(v-r)*t)+1):
                    out[x,z] = max(y, out.get((x,z), 68))
    return out


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 2067 and ox+A.shape[2] > 2084 and oz <= 2085 and
            oz+A.shape[0] > 2135 and low <= 68 and low+A.shape[1] > 72):
        raise ValueError("春和镇西汊土岗南端不在区域内")

    air, soil, turf = (sid(s) for s in ('air','dirt','grass_block'))
    plants = {sid(k) for k in ('grass','fern','dandelion','lily_of_the_valley',
                               'oxeye_daisy','blue_orchid','poppy','white_tulip')}
    pending = []
    for (x,z), top in profile().items():
        col = A[z-oz, :, x-ox]
        if col[top-low] == turf and all(col[h-low] == soil for h in range(68, top)):
            continue
        # 只在旧草土上接坡。小草和花随表土抬升，不动现有乔木、旧铺面或水格。
        cover = int(col[69-low])
        if (col[68-low] != turf or (cover != air and cover not in plants) or
                any(col[h-low] != air for h in range(70, top+2))):
            raise ValueError(('西汊岗脚与既有实物冲突', x, z, list(col[68-low:top+2-low])))
        for y in range(68, top):
            pending.append([x,y,z,soil])
        pending.append([x,top,z,turf])
        if cover != air:
            pending.append([x,top+1,z,cover])
    for x,y,z,state in pending:
        A[z-oz,y-low,x-ox] = state
    if book is not None:
        book.extend(pending)
    return len(pending)

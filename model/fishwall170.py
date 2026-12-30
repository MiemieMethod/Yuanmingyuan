"""鱼跃鸢飞大北墙。对位地盘上的单线，不改原山脊、门轴及路面。"""

# Z420 东屋东山起，跨原南北路，沿观澜亭南冈接五间院西南角。
# 每个点是墙脚平面拐点。Y 为已合成地表方块，不是脚高。
BENDS = ((1978,420),(1996,420),(1996,421),(2000,421),(2000,422),
         (2004,422),(2004,423),(2010,423),(2010,424),(2018,424),
         (2018,425),(2034,425),(2034,426),(2049,426),(2049,427),
         (2052,427),(2052,428),(2075,428),(2075,427),
         (2078,427),(2078,426),(2085,426))


def course():
    x,z = BENDS[0]
    for u,v in BENDS[1:]:
        while (x,z) != (u,v):
            yield x,z
            x += (u>x)-(u<x)
            z += (v>z)-(v<z)
    yield x,z


def grade(x,z):
    if x <= 1980 or x >= 2081:
        return 68
    if x <= 1995 or x >= 2079:
        return 69
    if x <= 1998 or x >= 2077:
        return 70
    if 2001 <= x <= 2009 or (x,z)==(2010,423):
        return 72
    return 71


def plan():
    out = {}
    for x,z in course():
        h = grade(x,z)
        if 1981 <= x <= 1991:
            # 图无门楼详样。在原九格路上方留平过梁，墩边均在路外。
            if x in (1981,1991):
                out[x,70,z] = 'polished_andesite'
                for y in range(71,74):
                    out[x,y,z] = 'stripped_spruce_log'
            out[x,74,z] = 'dark_oak_log[axis=x]'
            out[x,75,z] = 'smooth_stone_slab'
            continue

        # 绢本可见浅压顶和暖色杂石。坡上控制外露壁高，足下原土不挖平。
        out[x,h+1,z] = ('tuff','andesite','stone','andesite')[(x+z)%4]
        courses = ('packed_mud','mud_bricks','packed_mud','dripstone_block',
                   'packed_mud','terracotta','dripstone_block','packed_mud')
        for j in range(2,5):
            p = (x+j%2)//2
            out[x,h+j,z] = courses[(p*5+p//4+3*j+z)%len(courses)]
        out[x,h+5,z] = 'smooth_stone_slab'

    # 两排各自的前踏。补到原横路北缘，避开登临线和墙后院路。
    for x in range(1949,1952):
        out[x,68,438] = 'andesite'
    for z in range(432,439):
        for x in range(1967,1970):
            if (x,z) in ((1969,433),(1967,436),(1969,437)):
                continue
            out[x,68,z] = ('gravel','coarse_dirt','andesite','packed_mud')[(x+z*2)%4]

    # 西短隔墙外，取样045-1斜向石皴。沿已有石面抬两道低脊，不越路沿。
    stone = ('tuff','andesite','mossy_cobblestone','stone','cobblestone','tuff')
    for z,x0,rise in ((427,1921,'0112100012011'),(428,1917,'012233221011222211'),
                      (429,1917,'111222111233221211'),(430,1920,'100010112211010')):
        for i,r in enumerate(rise):
            x = x0+i
            g = 68 if z<=428 else 69
            for j in range(int(r)):
                out[x,g+1+j,z] = stone[(x//2+3*j+z)%6]
    for x,y,z in ((1924,71,427),(1918,70,428),(1921,72,428),
                  (1925,71,429),(1928,73,429),(1933,71,430)):
        out[x,y,z] = 'andesite_slab'
    return out


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    rows = []
    for x,z in course():
        if 1982<=x<=1990:
            continue
        if NAME[int(A[z-oz,grade(x,z)-low,x-ox])] != 'grass_block':
            raise ValueError(('墙下地势待核',x,z))
    for (x,y,z),mat in plan().items():
        before = int(A[z-oz,y-low,x-ox])
        after = int(sid(mat))
        if before == after:
            continue
        allowed = ('grass_block',) if y==68 else ('air','grass','fern','dandelion','oxeye_daisy')
        if NAME[before] not in allowed:
            raise ValueError(('两排值房旧格待核',x,y,z,NAME[before],mat))
        rows.append([x,y,z,before,after])
    for x,y,z,_,v in rows:
        A[z-oz,y-low,x-ox] = v
    if book is not None:
        book.extend(rows)
    return len(rows)

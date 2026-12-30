"""北远山村东南汊。续水关以东横墙，保留原水位、树根和过墙路。"""

def course():
    # 以东折房短墙、券身和东界为锚。南转一格接现存 Z429 墙。
    yield 2296,427
    for x in range(2296,2333):
        if x <= 2321:
            yield x,428
        if x >= 2321:
            yield x,429


def grade():
    import village_gate as vg
    h = vg._bank()
    vg._east_bank161(h)
    return h


def plan():
    from village_gate import _fieldstone
    h = grade()
    out = {}
    for x,z in course():
        g = h[x,z]
        # 顺冈降阶，压顶接旧券。最高处保留原大石，只露压条。
        head = min(80, max(73, g+4))
        for y in range(g+1,head):
            out[x,y,z] = 'andesite' if y == g+1 else _fieldstone(x,y,z)
        out[x,head,z] = 'polished_andesite'
        out[x,head+1,z] = 'stone_brick_slab'

    # 样040-1三短凸均在村内面。出墙一格，功能不定，不开附门。
    for x0,z,top in ((2255,426,78),(2285,426,74),(2315,427,73)):
        for x in range(x0,x0+4):
            for y in range(h[x,z]+1,top+1):
                out[x,y,z] = 'andesite' if y < top else 'polished_andesite'
            out[x,top+1,z] = 'smooth_stone_slab'

    # 图上界线至东北折角。沿用原路豁口，顶部接一根素梁，不立门楼。
    for x in range(2333,2336):
        out[x,73,429] = 'dark_oak_log[axis=x]'
        out[x,74,429] = 'deepslate_tile_slab'

    # 利用小门内折墙和东冈之间的空带。仅在断级点垫踏脚，保留两旁草坡。
    for x,y,z in ((2303,73,422),(2304,73,422),(2313,74,425),(2314,73,425),
                  (2314,73,424),(2333,67,427),(2333,67,428),(2333,67,429)):
        out[x,y,z] = 'andesite' if (x+z)%2 else 'tuff'
    for x,y,z in ((2303,71,418),(2303,72,420),(2302,73,422),(2304,74,422),
                  (2306,75,423),(2312,75,425),(2314,74,425),(2315,73,424),
                  (2317,72,424),(2320,71,425),(2327,70,426),(2328,69,427),
                  (2333,68,427)):
        out[x,y,z] = 'andesite_slab' if (x+z)%3 else 'stone_slab'
    return out


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    rows = []
    h = grade()
    for x,z in course():
        if NAME[int(A[z-oz,h[x,z]-low,x-ox])] not in (
                'stone','andesite','mossy_cobblestone','moss_block','tuff','grass_block'):
            raise ValueError(('水关东墙地势待核',x,z))
    for (x,y,z),mat in plan().items():
        before = int(A[z-oz,y-low,x-ox])
        after = int(sid(mat))
        if before == after:
            continue
        if NAME[before] not in ('air','grass','fern','dandelion','oxeye_daisy'):
            raise ValueError(('村南汊旧格待核',x,y,z,NAME[before],mat))
        rows.append([x,y,z,before,after])
    for x,y,z,_,v in rows:
        A[z-oz,y-low,x-ox] = v
    if book is not None:
        book.extend(rows)
    return len(rows)

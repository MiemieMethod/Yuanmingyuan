"""G313 春和镇南岗。故宫书00005462西折墙内的单格，位置参校样1203。
仅依轮廓设朝南敞间，屋面和步数推拟。保留旧墙，不作过墙门、水关或洞道。
在局部装配末段调用 apply(A, LOW)。不参与全园地势、占地或植被掩膜。
"""


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 2222 and ox+A.shape[2] > 2261 and oz <= 1973 and oz+A.shape[0] > 1985
            and low <= 68 and low+A.shape[1] > 78):
        raise ValueError("春和镇西折墙及排房北阶须在同一块内")
    todo = {}

    def old(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    natural = {sid(k) for k in ("air", "grass_block", "dirt", "andesite", "tuff",
                                "coarse_dirt", "grass", "fern")}
    def put(x, y, z, state):
        v = sid(state)
        if old(x,y,z) == v:
            return
        # 只允许重跑时就地更新两处旧挑檐及原弯角一格苔，不放宽整段材料检查。
        seat = (x in (2231,2235) and (y,z)==(76,1979) and state=="deepslate_tiles"
                and old(x,y,z)==sid("deepslate_tile_slab[type=top]"))
        moss = (x,y,z)==(2224,68,1983) and old(x,y,z)==sid("moss_block")
        if old(x,y,z) not in natural and not (seat or moss):
            raise ValueError(("南岗原材变化",x,y,z,old(x,y,z)))
        todo[x,y,z] = v

    # 西墙内侧依山。北靠旧地表，西帮避原墙瓦，台阶由南向北上行。
    base = "stone_bricks"
    dress = "polished_andesite"
    post = "stripped_spruce_log"
    beam = "dark_oak_log[axis=x]"
    cap = "deepslate_tile_slab"
    for z in range(1974,1979):
        for x in range(2230,2236):
            if z == 1978 and 2231 <= x <= 2235:
                continue  # 首级与两帮由下方台阶一次写齐，避免重跑时先以实砖覆盖阶心。
            edge = x in (2230,2235) or z == 1978
            for y in range(69,73):
                if old(x,y,z) in (sid("dirt"),sid("andesite"),sid("tuff")):
                    continue
                put(x,y,z,(dress if edge else "andesite") if y == 72 else
                    base if edge else "stone")
    # 山侧齐到原土肩，北与西侧挡石高出平座。贴旧墙檐的阶差留原瓦。
    for x in range(2230,2236):
        for y in (73,74):
            put(x,y,1974,base if y == 73 else dress)
    for z in range(1975,1979):
        put(2230,73,z,base)
        if z < 1978:
            put(2230,74,z,dress)
        for x in (2231,2235):
            put(x,73,z,dress)
    for x in range(2232,2235):
        put(x,73,1975,dress)
    for x in range(2231,2236):
        for y in (75,76):
            put(x,y,1974,post if x in (2231,2235) else "spruce_planks")
        put(x,77,1974,beam)
        put(x,76,1978,beam)
        for z in range(1975,1978):
            put(x,76,z,"stripped_spruce_log[axis=z]" if x in (2231,2235)
                else "spruce_slab[type=top]")
    for x in (2231,2235):
        for y in (74,75):
            put(x,y,1978,post)
        put(x,75,1979,"dark_oak_stairs[half=top,facing=north]")
    # 单坡灰瓦，顺北高南低出檐。西边在旧墙披瓦外上方搭接。
    for x in range(2230,2237):
        tile = "polished_deepslate" if x in (2230,2236) else "deepslate_tiles"
        half = "polished_deepslate_slab" if x in (2230,2236) else cap
        for z in range(1973,1980):
            if z <= 1974:
                put(x,78,z,half)
            if 1975 <= z <= 1978 or (z == 1974 and x in (2230,2236)):
                put(x,77,z,tile if z <= 1976 else half)
            if z == 1979:
                put(x,76,z,"deepslate_tiles" if x in (2231,2235) else half+"[type=top]")
    # 西帮原墙披瓦逐级向南降，沿旧瓦背收三列短泛水。保留瓦下空隙及西墙本身。
    for z in (1976,1977,1978):
        put(2230,76,z,"polished_deepslate")
    put(2230,75,1978,"polished_deepslate")
    # 既有院心为杂石地。只在坡脚至台边收四步，不上切山嘴。
    # 首级嵌入台边，最下一步两帮收短，避开东侧斜入的旧石路。
    for z in range(1978,1982):
        top = 72-(z-1978)
        for x in range(2231,2236):
            if z==1981 and x in (2231,2235):continue
            for y in range(69,top):
                put(x,y,z,base if x in (2231,2235) else "stone")
            put(x,top,z,dress if x in (2231,2235) else "stone_brick_stairs[facing=north]")
    # 九间北门踏头东侧的草缝。留中、西两股原线脚位，用短边石收至旧铺面。
    for x in (2260,2261):
        for z in (1984,1985):
            if old(x,68,z) == sid("grass_block"):
                put(x,68,z,dress if z == 1985 else "andesite")
    # 两处异向收口，不穿西墙。西路从岗脚往南就排房西阶，内股只及附构南阶。
    for x in range(2222,2226):
        for z in (1983,1984):
            put(x,68,z,dress if (x,z) in ((2222,1983),(2225,1984)) else "andesite")
    for z in (1982,1983,1984):
        put(2232,68,z,dress if z==1984 else "andesite")
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox] = v
        if book is not None:
            book.append([x,y,z,int(v)])
    return len(todo)

"""濂溪南岸。仅补冻底空格。室内均属陈设推拟。图17只据石件，不沿用新筑圆洞墙。"""
PANES = [('west','汇万总春之庙',1016,1040),
         ('west','蕃育群芳殿',1016,995),
         ('west','香远益清楼',1041,962),
         ('west','宝莲航',1095,932)]
NAMES = {0:'air', 7:'polished_andesite', 21:'dark_oak_planks',
         148:'dark_oak_log[axis=x]', 6541:'chiseled_stone_bricks',
         7398:'cauldron', 8567:'flower_pot', 9096:'chiseled_quartz_block',
         11060:'dark_oak_slab[type=bottom,waterlogged=false]',
         11144:'quartz_slab[type=bottom,waterlogged=false]', 11165:'smooth_stone',
         20829:'red_candle[candles=2,lit=true,waterlogged=false]'}


def plan():
    cells = {}
    def put(x,y,z,i):
        if (x,y,z) in cells:
            raise ValueError((x,y,z))
        cells[x,y,z] = ('air',NAMES[i])

    # 南明间。旧梁朝外一皮，额下托木与两肩，门心不垂挂实体。
    for x in range(1013,1020):
        put(x,74,1047,148)
    for x in range(1014,1019):
        put(x,75,1047,6541 if x in (1014,1018) else 11165)
    # 沿用原木主、供案及案端花供，中置香器，两旁烛台。
    for x in (1014,1018):
        put(x,71,993,20829)
    put(1016,71,993,7398)

    # 楼西次间北窗与舫舱前窗，窗柱下施小几，两旁作低坐。
    for a,z in ((1035,959),(1103,927)):
        for x in range(a-2,a+3):
            put(x,70,z,21 if x==a else 11060)
        put(a,71,z,8567)
    # 舫首弱证概括。折肩依石帮旧轮廓内退，中央略高，不跨出舷外。
    put(1082,69,930,9096)
    put(1082,70,930,11144)
    for sign in (-1,1):
        for i in range(1,5):
            z = 930+sign*i
            put(1081+i,69,z,11165 if i in (1,3) else 9096)
            if i == 1:
                put(1082+i,69,z,11144)
            elif i != 3:
                put(1080+i,69,z,11144)
    # 西舱接廊的落阶和临水肩边。三列旧踏步全留。
    for x in (1090,1094):
        for z in range(936,940):
            put(x,69,z,6541 if z in (936,939) else 7)
            if z in (936,939):
                put(x,70,z,11144)
    return cells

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
            raise ValueError(('濂溪南岸原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

"""舍卫城北濠两列之间，图128及样1704。过房走向依既有步道推拟。"""


def plan():
    edits = {}
    def put(x,y,z,new,was='air'):
        assert (x,y,z) not in edits
        edits[x,y,z] = (was,new)

    # 北岸西角。既有巷两端只压素梁，两屋的对向踏口都保持原高。
    for x in (1772,1782):
        for z in (714,718):
            put(x,70,z,'smooth_stone')
            for y in (71,72):
                put(x,y,z,'stripped_spruce_log')
        for z in range(714,719):
            put(x,73,z,'dark_oak_log[axis=z]')
            put(x,74,z,'deepslate_tile_slab')

    # 图128南列只有两个小角框。沿用原瓦面，柱下隔两角，中间退空。
    for x in (1775,1779):
        for z in (720,722):
            put(x,70,z,'stone_bricks')
            for y in (71,72):
                put(x,y,z,'white_terracotta')
        for z in range(720,723):
            put(x,73,z,'dark_oak_log[axis=z]')
    for x in range(1776,1779):
        for z in range(720,723):
            put(x,69,z,'smooth_stone' if z==721 else 'andesite','spruce_planks')

    # 最东深房末格内有约三分之一格的窄带。加柱分开窗与板壁，
    # 屋内用短隔扇，中段不封。不另增一大间，不把东墙截成门。
    for z in (711,719):
        put(1949,70,z,'smooth_stone','stone_bricks' if z==711 else 'spruce_planks')
        for y in (71,72):
            put(1949,y,z,'stripped_spruce_log','white_terracotta' if z==711
                else 'light_gray_stained_glass_pane')
        put(1949,73,z,'stripped_spruce_log','dark_oak_log')
        put(1949,74,z,'dark_oak_log[axis=z]','spruce_planks')
    for y in (71,72):
        put(1950,y,719,'spruce_planks','light_gray_stained_glass_pane')
        put(1947,y,719,'light_gray_stained_glass_pane[east=true,west=true]',
            'light_gray_stained_glass_pane')
    for z in (712,713,717,718):
        put(1949,70,z,'spruce_planks','spruce_slab' if z==712 else 'air')
        for y in (71,72):
            put(1949,y,z,'stripped_spruce_log' if z in (713,717) else 'spruce_planks')
    for z in range(712,719):
        put(1949,73,z,'dark_oak_log[axis=z]')
        if z!=715:
            put(1949,74,z,'dark_oak_log[axis=z]')

    # 东长房东山面外的小方框，北接横墙内空地。图上不详檐式，
    # 低檐向东落，檐下留两向旧脚，原山面、旧路 X1931、X1934 下皮不动。
    for x in range(1929,1934):
        for z in range(739,744):
            if x!=1931:
                put(x,68,z,'andesite' if x in (1929,1933) else 'stone_bricks','grass_block')
    for x in (1929,1933):
        for z in (739,743):
            put(x,69,z,'smooth_stone')
            for y in range(70,74 if x==1929 else 73):
                put(x,y,z,'stripped_spruce_log')
    for z in range(739,744):
        put(1929,74,z,'dark_oak_log[axis=z]')
        put(1933,73,z,'dark_oak_log[axis=z]')
        if z in (739,743):
            for x in range(1930,1933):
                put(x,73,z,'dark_oak_log[axis=x]')
            put(1930,74,z,'spruce_planks')
    for z in (740,741,742):
        put(1933,69,z,'spruce_slab')
        put(1929,69,z,'stone_bricks')
    for z in range(738,745):
        for x,y in ((1929,75),(1930,75),(1931,74),(1932,74),(1933,74),(1934,73)):
            if x in (1931,1934):
                put(x,y,z,'deepslate_tiles')
                put(x,y+1,z,'deepslate_tile_slab')
            else:
                put(x,y,z,'polished_deepslate' if z in (738,744) else 'deepslate_tiles')
    return edits


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    rows = []
    for (x,y,z),(expected,material) in plan().items():
        before = int(A[z-oz,y-low,x-ox])
        after = int(sid(material))
        if before==after:
            continue
        if NAME[before]!=expected:
            raise ValueError(('北濠排房旧格待核',x,y,z,NAME[before],expected))
        rows.append([x,y,z,before,after])
    for x,y,z,_,v in rows:
        A[z-oz,y-low,x-ox]=v
    if book is not None:
        book.extend(rows)
    return len(rows)

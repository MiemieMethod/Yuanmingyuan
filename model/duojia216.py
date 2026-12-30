"""多稼如云东小殿。西山通廊接缝、南面可见的两格和院南短列。
旧图可辨门窗、墙脚与高低两檐。保留原柱位、两级对向踏步、旧屋面和无额状态。
"""
NAME = '湛绿室'  # 仅随现行索引，不能据此比定额位
SOUTH = '多稼如云东院南短廊'
# lay62 窗口为 31 格，南窗口向南错开，避免重计北窗檐口。
PANES = [('north', NAME, 1155, 406), ('north', SOUTH, 1150, 437)]
NAMES = {
    0: 'air',
    6: 'andesite',
    7: 'polished_andesite',
    9: 'grass_block[snowy=false]',
    16: 'spruce_planks',
    148: 'dark_oak_log[axis=x]',
    150: 'dark_oak_log[axis=z]',
    163: 'stripped_spruce_log[axis=y]',
    6538: 'stone_bricks',
    9216: 'white_terracotta',
    9227: 'blue_terracotta',
    9246: 'white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]',
    11631: 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]',
    23274: 'deepslate_tiles',
    23358: 'deepslate_tile_slab[type=bottom,waterlogged=false]',
}


def plan():
    edits = {}
    def add(x,y,z,i):
        if (x,y,z) in edits:
            raise ValueError((x,y,z))
        edits[x,y,z] = ('air', NAMES[i])

    # 接原东廊外檐和西山门枋。只在相向两阶外侧起两根柱。
    for z in (403,407):
        add(1143,69,z,7)
        for y in range(70,74):
            add(1143,y,z,163)
    for x in range(1142,1145):
        for z in range(403,408):
            if z in (403,407):
                add(x,74,z,148)
            elif x==1143:
                add(x,74,z,150)
            add(x,75,z,23274)
        for z in (402,408):
            add(x,75,z,23358)
        add(x,76,405,23358)
    # 绢本东端小屋露出两间。左间中留门，右间中梃，白窗下露灰脚。
    # 不把相邻西一间也封死。原门里一行 Y70 仍可横向通行。
    for x in (1152,1153,1157,1158,1160,1161,1162,1163,1164):
        add(x,70,411,6538)
        add(x,71,411,16)
        add(x,72,411,16 if x in (1153,1157,1162) else 9246)
        add(x,73,411,16 if x in (1153,1157,1162) else 11631)
    for y in range(70,75):
        add(1165,y,410,6538 if y<=71 else 9216)
    # 蓝色短缘略示，不题字。前出木枋由原三处斗头承托，浅檐压入原檐下。
    for x in range(1154,1157):
        add(x,74,412,9227)
    for x in range(1151,1166):
        add(x,74,413,148)
        add(x,75,413,23274)
        add(x,75,414,23274 if x in (1151,1165) else 23358)
    # 样1704、1203另见东院浅横排。院树仍在 Z424，屋身让南两格。
    # 三格北向，东端下贯，枝下短檐不碰树身。柱网及开法为拟作。
    for x in range(1141,1160):
        for z in range(425,430):
            edits[x,68,z] = (NAMES[9], NAMES[6 if z in (425,429) else 7])
        for z in (426,428):
            if x in (1141,1147,1153,1159):
                for y in (69,70,71):
                    add(x,y,z,7 if y==69 else 163)
            elif z==428 and x<1153:
                for y in (69,70,71):
                    add(x,y,z,6538 if y==69 else 9216)
            add(x,72,z,148)
        if x in (1141,1147,1153,1159):
            add(x,72,427,150)
        for z in range(425,430):
            add(x,73,z,23358 if z in (425,429) else 23274)
        add(x,74,427,23358)
    for x in (1141,1159):
        for z in (425,427):
            for y in (69,70,71):
                add(x,y,z,6538 if y==69 else 9216)
    add(1141,72,425,150)
    return edits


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
            raise ValueError(('多稼如云东小殿原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

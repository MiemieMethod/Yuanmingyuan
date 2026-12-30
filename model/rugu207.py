"""R207 静通斋、竹香斋前殿。按最终格复核，绝不依赖生产目录。"""
HALLS = [('lake','静通斋',948,2040),('lake','竹香斋前殿',949,2112)]
SIDE = [('lake','竹香斋前院东夹道短覆间',971,2121)]


def layout():
    cells = {}
    board = 'dark_oak_planks'
    paper = 'white_stained_glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]'
    stone, cut = 'stone_bricks', 'smooth_stone'
    grass, path = 'grass_block[snowy=false]', 'polished_andesite'
    post = 'stripped_spruce_log[axis=y]'
    across, along = 'dark_oak_log[axis=x]', 'dark_oak_log[axis=z]'
    tile, lip = 'deepslate_tiles','deepslate_tile_slab[type=bottom,waterlogged=false]'

    def put(x,y,z,block,old='air',phase=0):
        if (x,y,z) in cells or block == old:
            raise ValueError(('R207 重复',x,y,z))
        cells[x,y,z] = phase,old,block

    # 样023-6 明间门毡竹帘各一架。原南竹帘仍用，卷毡暂配北面。
    for x in range(947,950):
        put(x,73,2037,'white_wool')

    # 图111东尽间：贴改后西口在南，北里间糙木床前见两截短线。
    # 原有北、东两面床边、后檐窗、明间东两开板门均留。不开花罩。
    for y in range(70,74):
        for z in range(2111,2114):
            put(958,y,z,post if z==2113 else board)
        for z in (2114,2115):
            put(958,y,z,'air',paper if z==2115 and y>=72 else board)
        for x in (959,960,963,964):
            if y==70 and x>=963:
                continue  # 东短隔落在原床端，不把床截断
            put(x,y,2113,post if x in (960,963) else 'spruce_planks')
    for x in range(959,965):
        put(x,74,2113,across)

    # 023-1、023-2 前殿与正殿夹缝北侧短框，按一覆间。
    # 旧廊在西，东柱借正殿台沿。檐下中间两列通往北面，留原横路三格。
    def side(x,y,z,block,old='air'):
        put(x,y,z,block,old,1)
    for x in range(970,974):
        for z in range(2119,2123):
            if x!=973 or z>=2121:
                side(x,68,z,path,grass)
        for z in (2120,2122):
            if x in (970,973):
                if x!=973 or z!=2120:
                    side(x,69,z,cut)
                    side(x,70,z,post)
                for y in (71,72):
                    side(x,y,z,post)
            side(x,73,z,across)
        side(x,73,2121,along)
        for z in range(2119,2124):
            side(x,74,z,lip if z in (2119,2123) else tile)
        side(x,75,2121,lip)

    # 同一夹地南端只有小方折。以低沿收于原墙前，中央不立房。
    for z in range(2127,2130):
        for x in (972,973,974):
            side(x,68,z,cut if x==973 and z>2127 else stone,grass)
            if x!=973 or z==2127:
                side(x,69,z,'stone_brick_slab[type=bottom,waterlogged=false]')
    return cells


def apply(A,low,ox=0,oz=0,sid=None,phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x,y,z),(group,old,new) in layout().items():
        if phase is not None and phase!=group:
            continue
        q=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(q,A.shape)):
            raise ValueError(('R207 超窗',x,y,z))
        v=int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R207 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)

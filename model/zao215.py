"""R215 藻园西院直汊。只接北六间与南五间之间的两跨，保留两端柱列与原踏跺。"""
CASES = [('enclosure', '藻园直汊西廊中段两跨', 161, 2365)]
NAMES = {0:'air', 9:'grass_block[snowy=false]'}


def plan():
    out = {}
    def put(x,y,z,after,old=0):
        if (x,y,z) in out:
            raise ValueError(('R215 重格',x,y,z))
        out[x,y,z] = old,after

    def stair(t,d,half):
        return t+'_stairs[facing='+d+',half='+half+',shape=straight,waterlogged=false]'

    # 样1704、1203均见两岸长列。间架、柱距和屋坡据现有上下游柱网推排。
    # 西栏不封口，旧岸石在 X167 Z2367 起，廊内保留原地面和装卸高差。
    for z in range(2360,2370):
        for x in (161,167):
            if z>2360 and not (x==167 and z>=2367):
                put(x,68,z,'stone_bricks' if z==2365 else 'smooth_stone',9)
            if z==2365:
                put(x,69,z,'smooth_stone')
                for y in range(70,73):
                    put(x,y,z,'stripped_mangrove_log[axis=y]')
                put(x,73,z,'dark_prismarine')
                put(x+(1 if x==161 else -1),73,z,
                    stair('dark_oak','west' if x==161 else 'east','top'))
            else:
                put(x,74,z,'stripped_dark_oak_log[axis=z]')
                if z in (2360,2364,2366,2369):
                    put(x,73,z,stair('dark_oak','north' if z in (2360,2366) else 'south','top'))
        if z==2365:
            for x in range(161,168):
                put(x,74,z,'stripped_dark_oak_log[axis=x]')
        # 两端旧瓦坡均在 X164 收脊。原书屋檐在西侧，汊上不添架。
        for x in range(162,167):
            put(x,75,z,'deepslate_tiles')
        for side,d in ((-1,'east'),(1,'west')):
            put(164+4*side,75,z,'deepslate_tile_slab[type=bottom,waterlogged=false]')
            put(164+3*side,75,z,stair('deepslate_tile',d,'bottom'))
            put(164+2*side,76,z,'deepslate_tile_slab[type=bottom,waterlogged=false]')
            put(164+side,76,z,stair('deepslate_tile',d,'bottom'))
        put(164,76,z,'polished_deepslate')
        put(164,77,z,'polished_deepslate_slab[type=bottom,waterlogged=false]')
    return out


OLD = {p:old for p,(old,_) in plan().items()}



def apply(A,low,ox=0,oz=0,sid=None,phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x,y,z),(oldcode,new) in plan().items():
        if phase is not None and phase!=0:
            continue
        q = z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(q,A.shape)):
            raise ValueError(('R215 超窗',x,y,z))
        old = NAMES[oldcode]
        v = int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R215 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)

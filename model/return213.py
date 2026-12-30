"""R213 慈云普护。补花墙转角收檐、龙王殿北廊墙外框。"""
CASES = [
    ('lake', '慈云普护', 1393, 1597),
    ('lake', '慈云普护龙王殿北廊镶石墙边框', 1395, 1530),
]
NAMES = {0:'air'}


def plan():
    out = {}
    def add(phase,x,y,z,state):
        if (x,y,z) in out:
            raise ValueError('R213 交叠')
        out[x,y,z] = phase,state
    # 横廊四窗收在池廊屋面下。补两头枋，顺近柱接过三格露天细缝。
    for z in (1593,1599):
        add(0,1393,74,z,'dark_oak_log[axis=x]')
    for z in (1597,1598):
        add(0,1393,74,z,'dark_oak_log[axis=z]')
    for z in (1597,1598,1599):
        add(0,1393,75,z,'deepslate_tiles')
    add(0,1393,76,1597,'deepslate_tile_slab[type=bottom,waterlogged=false]')
    # 北段门洞在石心之北。门、石心之间共一边。外框随原门口、龙王殿山墙收住。
    # 原红柱及墙内石色全留。门口三格只在三格净高以上过一薄枋。
    for z in range(1522,1535):
        if z in (1522,1526,1534):
            for y in range(69,73):
                add(1,1395,y,z,'smooth_stone')
        elif z>1526:
            add(1,1395,69,z,'polished_andesite_slab[type=bottom,waterlogged=false]')
        add(1,1395,73,z,'smooth_stone_slab[type=bottom,waterlogged=false]')
    return out


OLD = dict.fromkeys(plan(),0)



def apply(A,low,ox=0,oz=0,sid=None,phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x,y,z),(group,new) in plan().items():
        if phase is not None and phase!=group:
            continue
        q = z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(q,A.shape)):
            raise ValueError(('R213 超窗',x,y,z))
        old = NAMES[OLD[(x,y,z)]]
        v = int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R213 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)

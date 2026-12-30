"""R214 月地云居。仅在东八角亭台前原阶两侧收折栏。"""
CASES = [('west', '月地云居东八角亭南阶与折栏', 405, 1321)]
NAMES = {0: 'air'}


def plan():
    out = {}
    def put(x,y,z,material):
        if (x,y,z) in out:
            raise ValueError('R214 重位')
        out[x,y,z] = 0,material

    # 绢本最清楚的是西南斜面、转柱与阶两侧的斜边。
    # 东南斜面有枝障，依同一台的对侧接法推排。侧面只收到转柱为止。
    for side in (-1,1):
        def at(w,y,z,m):
            put(408+side*w,y,z,m)
        def panel(w,z,pier=False):
            at(w,71,z,'smooth_stone' if pier else 'smooth_sandstone')
            at(w,72,z,'smooth_stone' if pier else
               'smooth_stone_slab[type=bottom,waterlogged=false]')
        panel(9,1315,True)
        for j in range(5):
            w,z = 9-j,1316+j
            panel(w,z)
            # 原八角形边沿逐列斜移。只在外角补齐台脚，栏与邻栏以面相连。
            at(w,69,z+1,'stone_bricks')
            at(w,70,z+1,'smooth_stone')
            panel(w,z+1,j==4)
        panel(4,1321)
        panel(3,1321,True)
        # 阶心原五列与两梢原垂带均不改。沿垂带做一格高的斜栏。
        for j in (0,1):
            at(3,71-j,1322+j,'polished_andesite_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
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
            raise ValueError(('R214 超窗',x,y,z))
        old = NAMES[OLD[(x,y,z)]]
        v = int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R214 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)

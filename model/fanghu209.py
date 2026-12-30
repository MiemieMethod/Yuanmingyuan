"""方壶胜境高台南排西三间，样042-3-1图68。台顶干作，不触水路。
柱线、梁上坡、两头借山面承接按原状。柱下出脚和梁下托木作方格近似。
"""
PANES = [('north', '高台两层连廊', 3145, 497)]

# 数值只供离线比对 studyQ。正式合成按完整状态名取得 palette 索引。
NAMES = {0:'air', 183:'stripped_mangrove_log[axis=x]', 185:'stripped_mangrove_log[axis=z]',
         13986:'smooth_quartz_slab[type=bottom,waterlogged=false]',
         11058:'dark_oak_slab[type=top,waterlogged=false]'}
for i, d in enumerate(('north','south','west','east')):
    NAMES[9111+i*20] = f'quartz_stairs[facing={d},half=bottom,shape=straight,waterlogged=false]'
    if i < 2:
        NAMES[9905+i*20] = f'dark_oak_stairs[facing={d},half=top,shape=straight,waterlogged=false]'


def plan():
    out = {}
    def place(x,y,z,t):
        if (x,y,z) in out:
            raise ValueError((x,y,z))
        out[x,y,z] = NAMES[0], NAMES[t]

    for z in (494,500):
        # 两档独立石座，束腰仍用旧雕石。四隅半级，四面斜收，不做通长墙。
        for x in (3143,3148):
            for dx,dz,t in ((0,1,9111),(0,-1,9131),(1,0,9151),(-1,0,9171)):
                place(x+dx,76,z+dz,t)
            for a in (-1,1):
                for b in (-1,1):
                    place(x+a,76,z+b,13986)
        # 沿用原挑头及两盏灯，梁底贴薄缘。跨中上坡的两根枋补一格搭接。
        for x in (3139,3141,3145,3150,3152):
            place(x,82 if x<3146 else 83,z,11058)
        place(3146,83,z,183)
        # 西楼山面两柱间与殿山面外挑处，补横枋和朝向檐柱的托木。
        # 不在回梯口和上层走板下落新柱。
        for x,y in ((3137,81),(3154,83)):
            place(x,y,z,185)
            place(x,y-1,z,9925 if z==494 else 9905)
    return out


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
            raise ValueError(('西飞廊原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

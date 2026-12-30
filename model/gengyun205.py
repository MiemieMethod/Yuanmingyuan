"""R205 · 若帆之阁东折至耕云堂。晚图定联络，石脚、木作均为概括。
不分配爽籁居匾额。对 studyQ 实格末段一次校验后写入，不向地势外扩。
"""
PANES = [('enclosure', '耕云堂东西山廊', 2381, 193),
         ('enclosure', '耕云堂东西山廊', 2412, 193)]
LIP = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
TILE = 'deepslate_tiles'
BEAM = 'dark_oak_log[axis=x]'
LANDINGS = ((2391,2393,81), (2400,2402,87), (2409,2413,93))
# z、起始 x、邻坡原顶、砖基改用山石的上界。只替廊基外皮，不占原坡。
FOOT = (
    (191,2397,(76,75,74,73,75,76,78,79,79,78,79,80,80,83,83,82),
              (77,77,78,78,79,78,79,81,82,82,83,85,84,84,85,85)),
    (195,2403,(78,79,79,77,77,78,79,80,80,81,82),
              (79,80,82,82,83,84,84,83,84,85,84)),
)


def plan():
    out = {}
    def put(x,y,z,after,before='air'):
        if (x,y,z) in out:
            raise ValueError(('R205 重复点',x,y,z))
        out[x,y,z] = before,after

    # 转角既有南北脊。北坡五列，南坡只接出角处，不动灯或梁。
    for x in range(2381,2386):
        put(x,76,191,TILE,LIP)
        put(x,76,192,BEAM)
    for z in (193,194):
        put(2384,76,z,TILE,LIP)
    put(2385,76,194,BEAM)
    put(2385,76,195,TILE,LIP)
    for first,last,y in LANDINGS:
        for x in range(first,last+1):
            for side,inner in ((191,192),(195,194)):
                put(x,y,side,TILE,LIP)
                put(x,y,inner,BEAM)

    # 相邻地面即使只余一格，也保留原有落脚。下部让山石吃入廊基，最上仍收砖沿。
    for z,x0,old,new in FOOT:
        for x,(lo,hi) in enumerate(zip(old,new),x0):
            for y in range(lo+1,hi+1):
                if y==hi:
                    stone = ('andesite','tuff','stone','andesite','cobblestone')[(x+z+hi)%5]
                elif y==lo+1:
                    stone = 'mossy_cobblestone' if (x+z)%3==0 else 'tuff'
                else:
                    stone = 'stone' if (x//2+y+z)%4 else 'andesite'
                put(x,y,z,stone,'stone_bricks')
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
            raise ValueError(('R205 山廊原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)


def install(A, low, lay62, fresh62, ox=0, oz=0, *, resolve=None):
    # 冻底 lay62 只取 60..87，最高一段平廊在 93。高处格只记入本次生成的同一项。
    rows = []
    cases = [(area, name, x-ox, z-oz) for area,name,x,z in PANES]
    result = lay62(cases, lambda: apply(A, low, rows, ox, oz, resolve=resolve))
    own = fresh62[-1]
    assert own[:2] == list(PANES[0][:2])
    own[2].extend([x-ox,y,z-oz,b,c] for x,y,z,b,c in rows if y>=88)
    assert all(abs(x-2412)<=15 for x,y,z,b,c in rows if y>=88)
    assert result == sum(len(i[2]) for i in fresh62[-len(cases):])
    return result

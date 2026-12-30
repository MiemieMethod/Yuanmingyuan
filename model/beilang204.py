"""R204. 福海北岸东段折廊屋。样1203定各处折向，栏与檐下做法参第三十六景。
仅在 studyQ 的 lay62 末段落位。新旧站、题额、河岸和桥口均沿用。
"""
PANES = [('enclosure', '福海北岸东段折廊屋', x,z)
         for x,z in ((2958,718),(2989,735),(3020,740),(3051,755))]
STONE = 'smooth_stone'
POST = 'stripped_mangrove_log[axis=y]'
CAP = 'dark_prismarine'
BEAM = 'dark_oak_log[axis=x]'
RED = 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
LIP = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
TILE = 'deepslate_tiles'

# 仅限折廊与山面相交处。逐点查到半瓦上另有枋、过脊或上层瓦。
# 只补半瓦的上半，不外挑，不更换无上荷的檐梢。
SEAMS = (
    (75,726,(2999,)), (75,727,(2999,3001,3002,3003)),
    (75,728,(2999,)), (75,729,(2999,3005)), (75,730,(3005,)),
    (75,747,(3008,3009,3011)), (75,748,(3011,)), (75,749,(3011,)),
    (75,750,(3004,3011,3027)), (75,753,(3009,)),
    (76,717,(2950,)), (76,720,(2967,2968,3000)), (76,721,(3001,)),
    (76,725,(3001,)), (76,726,(3000,3001)), (76,727,(3001,)),
    (76,728,(3001,)), (76,729,(3001,)), (76,748,(3009,)),
    (76,749,(3009,)), (76,751,(3009,)), (76,753,(3039,)),
)


def plan():
    out = {}
    def put(x,y,z,after,before='air'):
        if (x,y,z) in out:
            raise ValueError(('北岸折廊重复定位',x,y,z))
        out[x,y,z] = before,after

    # 五间南檐现有六柱。只在两翼柱间复低栏，保留明间及栏内外两条横路。
    for start in (2969,2975,2987,2993):
        for x in range(start+1,start+6):
            put(x,70,729,RED)
    # 五间屋石沿到侧间南口的凹口，恰在旧石与廊砖之间。就原土上补一方。
    put(3001,69,730,STONE)
    # 内角与东北外角同制，接原十字枋。旧灯与直廊柱距照旧。
    for y,block in enumerate((STONE,POST,POST,CAP),70):
        put(3006,y,731,block)
    put(3005,74,729,BEAM)
    put(3009,74,731,BEAM)
    for y,z,xs in SEAMS:
        for x in xs:
            put(x,y,z,TILE,LIP)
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
            raise ValueError(('北岸东段折廊原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

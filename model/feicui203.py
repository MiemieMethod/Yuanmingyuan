"""R203 方壶胜境。翡翠楼西折廊。仅在 studyP 末段按完整原态落栏。
外折线据图 042-2，前池内折线及台边层次兼参第二十九景。格宽和材质为拟。
"""
PANES = [('north','翡翠楼',3103,563)]
EW = 'diorite_wall[east=low,north=none,south=none,up=false,waterlogged=false,west=low]'
NS = 'diorite_wall[east=none,north=low,south=low,up=false,waterlogged=false,west=none]'
RED = 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
CAP = 'quartz_slab[type=bottom,waterlogged=false]'
BEAM = 'quartz_slab[type=top,waterlogged=false]'
STONE = 'smooth_quartz'
KEY = 'chiseled_quartz_block'
POST = 'quartz_pillar[axis=y]'

# 两次曲折从西楼向西，转南至凝祥亭。首端、末端接原台，合用转角。
BENDS = (
    ((3091,3094,3098,3101,3104,3108,3111,3114), (551,556,561,565,570,575)),
    ((3101,3104,3108,3111,3114), (561,566,570,575)),
)

def plan():
    out = {}
    def put(x,y,z,after,before='air'):
        p = (x,y,z)
        if p in out:
            raise ValueError(('重复落格',p))
        out[p] = before,after

    # 二层露道和下层廊在折角共用北端一跨，旧纵向净空把两道朱栏切断。
    for y in (71,79):
        for x in range(3094,3099):
            put(x,y,553,RED)

    apron = set()
    for xs,zs in BENDS:
        u,v = xs[0],zs[0]
        for x in range(u,xs[-1]+1):
            if x in xs:
                put(x,71,v,POST,NS if x==xs[-1] else 'air')
                put(x,72,v,CAP)
            else:
                put(x,71,v,EW)
        for z in range(v+1,zs[-1]+1):
            if z in zs:
                put(u,71,z,POST,EW if z==zs[-1] else 'air')
                put(u,72,z,CAP)
            else:
                put(u,71,z,NS)

    # 木栏外一格净台沿，第二格承栏。内外弯各自填实转角，原柱脚间一律留水。
    apron.update((x,z) for x in range(3091,3114) for z in (551,552))
    apron.update((x,z) for x in (3091,3092) for z in range(553,575))
    apron.update((x,z) for x in range(3100,3114) for z in (560,561))
    apron.update((x,z) for x in (3100,3101) for z in range(562,575))
    for x,z in sorted(apron):
        put(x,70,z,STONE)
        put(x,69,z,KEY if out.get((x,71,z),('',''))[1]==POST else BEAM)
    return out


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('翡翠楼西折廊原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

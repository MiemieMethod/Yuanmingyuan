"""碧云楼东折廊。042-2 定走向，绢本校石木内外，跨距按东廊实格折算。"""
NAME = '碧云楼'
PANES = [('north', NAME, 3250, 563)]
NAMES = {
    0: 'air',
    9096: 'chiseled_quartz_block',
    9098: 'quartz_pillar[axis=y]',
    11142: 'quartz_slab[type=top,waterlogged=false]',
    11144: 'quartz_slab[type=bottom,waterlogged=false]',
    11167: 'smooth_quartz',
    11631: 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]',
    13502: 'smooth_quartz_stairs[facing=west,half=top,shape=straight,waterlogged=false]',
    17964: 'diorite_wall[east=none,north=low,south=low,up=false,waterlogged=false,west=none]',
    18025: 'diorite_wall[east=low,north=none,south=none,up=false,waterlogged=false,west=low]',
}
# 北面两角向南折，横向从楼东台起，纵向止于集瑞亭北台。端点与原栏共柱。
BENDS = (
    ((3238,3241,3244,3248,3251,3254,3258,3261), (551,556,561,565,570,575)),
    ((3238,3241,3244,3248,3251), (561,566,570,575)),
)


def plan():
    cells = {}

    def put(x,y,z,new,old=0):
        if (x,y,z) in cells or new==old:
            raise ValueError((x,y,z))
        cells[x,y,z] = NAMES[old], NAMES[new]

    # 纵廊入口在转角以南。北缘两柱间原有五格空档，上下两层均在此止步。
    for y in (71,79):
        for x in range(3254,3259):
            put(x,y,553,11631)

    posts = set()
    panels = {}
    for xs,zs in BENDS:
        k = xs[-1]
        posts.update((x,zs[0]) for x in xs)
        posts.update((k,z) for z in zs)
        for x in range(xs[0],k+1):
            panels[x,zs[0]] = 18025
        for z in range(zs[0]+1,zs[-1]+1):
            panels[k,z] = 17964
    for (x,z),side in panels.items():
        before = 17964 if x==3238 else 18025 if z==575 else 0
        put(x,71,z,9098 if (x,z) in posts else side,before)
        if (x,z) in posts:
            put(x,72,z,11144)

    # 台面与原廊同高。收分在水上，不另立桩或处理水底。
    deck = set()
    for a,b,c,d in ((3239,551,3261,552),(3260,553,3261,574),
                    (3239,560,3252,561),(3251,562,3252,574)):
        deck.update((x,z) for x in range(a,c+1) for z in range(b,d+1))
    for x,z in sorted(deck):
        put(x,70,z,11167)
        put(x,69,z,9096 if (x,z) in posts else 11142)
    # 外侧挑头只出一格，位置取纵臂中间四柱。
    for z in BENDS[0][1][1:-1]:
        put(3262,69,z,13502)
    return cells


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
            raise ValueError(('碧云楼东折廊原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)

"""延赏亭以东干岸的回折土石和问津西洞来水脚。只在 lay62 最后一段调用。"""

# 31×31 窗口按 X831/832 和 Z547/548 分开。中心只定记账范围。
PANES = [('north', '延赏亭', 820, 524),
         ('north', '延赏亭东折冈', 847, 532),
         ('north', '问津西山径', 853, 563)]

# 以亭心定向。图26石笔沿亭东回折，南端接原岩。每行是 z、起 x、顶块相对 Y67 高差。
# 缓坡土脊，东北端留土，不延成一道石墙。高程推拟，不用总图颜色标绝对标高。
BACK = (
    (529,842,'211'),
    (530,841,'2321'),
    (531,840,'23332'),
    (532,840,'234421'),
    (533,839,'2234321'),
    (534,838,'22344321'),
    (535,838,'2345432'),
    (536,837,'23444321'),
    (537,838,'3443321'),
    (538,839,'3.34321'),
    (539,841,'34321'),
    (540,842,'4321'),
    (541,842,'3321'),
    (542,843,'321'),
    (543,844,'21'),
)

def plan():
    cells = {}
    grass = 'grass_block[snowy=false]'
    slab = 'andesite_slab[type=bottom,waterlogged=false]'
    def put(x, y, z, old, new):
        assert (x, y, z) not in cells
        if old != new:
            cells[x, y, z] = old, new

    # 原有三格宽的北阶，第二踏之下皆为空。仅在旧柱体高度以下补实。
    for x in (829,830,831):
        put(x,69,524,'air','andesite')

    # 晚图能定土石曲折和低岸分界。石面、岩肩高低及半级是方块表达。
    plants = {(841,534):'grass', (842,535):'grass', (843,535):'fern'}
    bare = {
        (843,531),(844,531),(844,532),(845,532),(844,533),
        (840,534),(841,534),(842,534),(839,535),(840,535),(841,535),
        (842,535),(838,536),(839,536),(840,536),(841,536),(842,536),
        (838,537),(839,537),(840,537),(843,537),(844,537),
        (839,538),(841,538),(842,538),(843,538),(844,538),
        (841,539),(842,539),(843,539),(842,540),(843,540),
        (842,541),(843,541),(843,542),(844,542),(844,543),
    }
    cap = {(844,531),(842,534),(839,535),(840,536),
           (843,537),(841,538),(843,540),(844,542)}
    for z, start, line in BACK:
        for i, ch in enumerate(line):
            if ch=='.':
                continue
            x = start+i
            base = 68 if x <= (843 if z<538 else 844 if z<542 else 845) else 67
            peak = 67+int(ch)
            face = (x,z) in bare
            if peak==base and not face:
                continue
            for y in range(base,peak+1):
                was = grass if y==base else plants.get((x,z),'air') if y==base+1 else 'air'
                material = grass if y==peak else 'dirt'
                if face and y>=peak-(1+(x+2*z)%2):
                    material = ('stone','tuff','andesite','stone','andesite')[(x+z*3+y//2)%5]
                put(x,y,z,was,material)
            if (x,z) in cap:
                put(x,peak+1,z,'air',slab)
            if (x,z) in plants and not face:
                put(x,peak+1,z,'air',plants[x,z])

    # 湖侧原缓肩留草，只压半格到下层。不向东推进水面。
    put(844,67,522,grass,'andesite')
    put(844,68,522,'air',slab)
    # 西洞来水侧，原石脚前散收，最低仍在水皮之上。
    for x,y,z,t in ((849,68,551,'tuff'),(850,67,551,'stone'),
                    (850,67,550,'andesite'),(851,67,550,'tuff'),
                    (852,66,550,'stone'),(852,67,551,'andesite')):
        put(x,y,z,grass,t)
    put(852,67,550,'air',slab)
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(resolve(material))
        if old == new:
            continue
        if old != resolve(expected):
            raise ValueError(('亭东回冈或西洞岸脚原格不合', x, y, z, old, expected))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)

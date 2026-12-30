"""问津西口与东北支道。仅接干岸和旧冈，水中及洞顶净空均不动。"""


def plan():
    out = {}
    def put(x,y,z,name):
        out[x,y,z]=name

    def rib(x,z,base,crown):
        # 下端一层嵌回原地。高点随原有岩肩断续，不按桥台作通长整砌。
        for y in range(base,crown+1):
            k=(x*3+z+y//2)%7
            a=('stone','stone','andesite','tuff','stone','andesite','stone')[k]
            if y==base and y<=68:a='mossy_cobblestone' if (x+z)%4==0 else 'tuff'
            put(x,y,z,a)

    # 山口原水下和悬挑保留。东南两列虽已在旱地，旧下沿比草顶高出两格。
    # 在临水断面前收回岩脚，南缘向岸内递落。东侧台路和观水缺口均留出。
    for x,z,h,e in (
            (881,563,68,70),(881,564,68,70),
            (880,565,67,68),(881,565,67,70),(882,565,68,72),
            (881,566,67,68),(882,566,67,69),(883,566,68,70),
            (883,567,67,68),(884,567,68,69),
            (887,551,67,68),(887,552,67,70),(888,552,68,70),(889,552,68,69),
            (888,551,67,69),(889,551,67,68),
            (851,551,67,68),(850,552,68,70),(851,552,68,71),
            (852,552,67,69),(852,553,67,72)):
        rib(x,z,h,e)

    # 样036-1内外两列石笔夹点路，入后冈即散。沿地势接回石根，
    # 留北侧露土的坡脊与向湾看水的口子。厅后孤挑与相邻侧峰咬合。
    put(910,74,540,'tuff')
    for x,z,h,e in (
            (910,527,67,68),(911,527,68,69),(912,527,68,70),
            (911,528,68,70),(912,528,68,70),(912,526,68,69),
            (911,526,67,68),(913,526,68,69),
            (917,525,70,70),(918,525,70,70),
            (919,530,70,71),(919,531,70,70),
            (919,532,70,70),(919,533,70,70),(919,534,69,69)):
        rib(x,z,h,e)
    put(919,70,534,'stone_slab')
    for x,z,h in ((881,566,69),(882,565,73),(887,551,69),(852,552,70),
                  (911,527,70),(918,525,71),(919,533,71)):
        put(x,h,z,'andesite_slab')

    # 旧线从峰南过。新走法借西侧留隙绕北肩，脊前降半踏，
    # 折东还上脊，沿东面下降回到旧桥口。踏法是游戏适配，无实测级数。
    for x,y,z,k in (
            (914,70,528,'andesite_stairs[facing=south]'),
            (915,70,526,'andesite_stairs[facing=east]'),
            (920,70,528,'andesite_slab'),
            (920,69,535,'andesite_stairs[facing=north]')):
        put(x,y-1,z,'andesite')
        put(x,y,z,k)
    # 断续露土，不向北尖续铺，也不封原路或占用题额。
    for x,z,y,a in ((914,530,70,'gravel'),(914,529,70,'andesite'),
                    (914,527,69,'coarse_dirt'),(914,526,69,'stone'),
                    (916,526,70,'gravel'),(917,526,70,'coarse_dirt'),
                    (919,526,70,'stone'),(919,527,70,'andesite'),
                    (919,528,70,'coarse_dirt'),(920,529,69,'gravel'),
                    (920,530,69,'stone'),(920,532,69,'coarse_dirt'),
                    (920,534,69,'andesite'),(920,536,68,'stone'),
                    (921,536,68,'gravel')):
        put(x,y,z,a)
    return out


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    changes=[]
    for (x,y,z),name in plan().items():
        j=int(A[z-oz,y-low,x-ox])
        i=int(sid(name))
        if j==i:continue
        if NAME[j] not in ('air','grass_block','dirt','grass','moss_block','coarse_dirt',
                            'stone','tuff','andesite','gravel','cobblestone','mossy_cobblestone'):
            raise ValueError(('问津岸脚待核',x,y,z,NAME[j],name))
        changes.append([x,y,z,j,i])
    for x,y,z,j,i in changes:A[z-oz,y-low,x-ox]=i
    if book is not None:book.extend(changes)
    return len(changes)

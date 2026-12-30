"""R169 含晖园东墙南水口。接在墙体、旧路与岸形落定后。"""
from blockstates import sid

# 墩两侧各让出一段连续深水，保持近岸浅缘。上下游控制行来自 studyM。
# 只改一层床面，不挪墩、墙脚、旧深水或原有水面。坐标为 X、起止 Z。
_BED = (
    (2687, 3034, 3038), (2688, 3034, 3040), (2689, 3034, 3042),
    (2690, 3034, 3043), (2691, 3035, 3038), (2691, 3041, 3043),
    (2692, 3036, 3044), (2693, 3037, 3045), (2694, 3038, 3045),
    (2695, 3039, 3046), (2696, 3040, 3047), (2697, 3041, 3050),
    (2698, 3043, 3051), (2699, 3044, 3052),
)

# 东溪与出园小汊交汇，山脚末端原呈五格平口。只顺水线退浅滩，不碰树根。
_TIP = (
    (2719,3053,'stone','gravel'),
    (2720,3053,'stone','clay'), (2720,3052,'stone','gravel'),
    (2721,3053,'tuff','clay'), (2721,3052,'grass_block','sand'),
    (2721,3051,'mossy_cobblestone','gravel'), (2721,3050,'moss_block','clay'),
)


def apply(A, low, ox=0, oz=0, book=None):
    """局部或全幅 Z,Y,X 实格。全量核原位后写入，重复调用不改成品。"""
    def pos(x, y, z):
        ijk = z-oz, y-low, x-ox
        if not all(0 <= i < n for i,n in zip(ijk, A.shape)):
            raise ValueError(('han169 window', x,y,z))
        return ijk

    def get(x,y,z):
        return int(A[pos(x,y,z)])

    def check(x,y,z,*names):
        actual = get(x,y,z)
        if actual not in map(sid,names):
            raise ValueError(('han169 context', x,y,z,actual,names))

    changes = []
    def put(x,y,z,src,dst):
        if get(x,y,z) == sid(dst):
            return
        check(x,y,z,src)
        changes.append((pos(x,y,z), [x,y,z,sid(dst)]))

    for x,z in ((2692,3030),(2691,3051),(2691,3054)):
        check(x,66,z,'stone_bricks')
    check(2691,63,3040,'polished_andesite')
    for y in range(64,70):
        check(2691,y,3040,'stone_bricks')
    check(2692,67,3031,'polished_andesite')
    check(2691,67,3050,'polished_andesite')
    check(2718,68,3048,'dark_oak_log')

    grains = ('clay','gravel','sand','stone','dirt')
    for x,z0,z1 in _BED:
        for z in range(z0,z1+1):
            check(x,65,z,'water')
            check(x,66,z,'air','lily_pad')
            check(x,64,z,'water',*grains)
            check(x,63,z,*grains)
            if get(x,64,z) != sid('water'):
                # 原床料顺降，留一层浅水的两侧不铺人工石底。
                src = next(k for k in grains if sid(k)==get(x,64,z))
                put(x,63,z,'dirt',src)
                put(x,64,z,src,'water')

    for x,z,bank,bed in _TIP:
        check(x,67,z,'air')
        put(x,64,z,'dirt',bed)
        put(x,65,z,'dirt','water')
        put(x,66,z,bank,'air')

    # 仅在南折墙外的两处一级差落半格露石，不动墙基和脚下草土。
    for y,z in ((67,3056),(68,3062)):
        check(2692,y-1,z,'grass_block')
        check(2692,y+1,z,'air')
        check(2692,y,z+1,'grass_block','tuff')
        put(2692,y,z,'air','andesite_slab')

    for ijk, row in changes:
        A[ijk] = row[-1]
        if book is not None:
            book.append(row)
    return len(changes)

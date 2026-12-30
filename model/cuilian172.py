"""门额沿用原字、原面、原坐标。仅收南额边，补券喉与墙脚两处小凸。"""

# 571/52–53 为移出后的实物，不能借取院中假山。595 与 588/101
# 只支持水关东西贴墙各一短笔。石脚的出挑、构造和高差是概括。
def apply(A,low,ox=0,oz=0,book=None):
    from blockstates import sid, string, WATER
    if not (ox<=3123 and ox+A.shape[2]>3149 and oz<=2852 and oz+A.shape[0]>2856
            and low<=64 and low+A.shape[1]>73):
        raise ValueError('cuilian172: window')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    if (get(3136,72,2856)!=sid('birch_wall_sign[facing=south,waterlogged=false]')
            or get(3136,72,2855)!=sid('calcite')
            or any(get(x,65,z)!=WATER for x in range(3132,3141) for z in range(2852,2857))):
        raise ValueError('cuilian172: check sign or water')
    writes=[]
    def put(x,y,z,old,new):
        k=get(x,y,z)
        if k==sid(new):
            return
        if k!=sid(old):
            raise ValueError(('cuilian172',x,y,z,string(k),old))
        writes.append([x,y,z,sid(new)])

    # 石额本身短而横，南脸七格中仅留当心三格白底，原牌不写入。
    for x in (3133,3134,3138,3139):
        put(x,72,2855,'calcite','polished_andesite')

    # 旧墙核夹在两面券脚之间，土从侧面露至水线。只续改一列贴皮。
    for x in (3131,3141):
        put(x,65,2854,'dirt','stone_bricks')
        put(x,66,2854,'dirt','andesite')

    # 两侧墙南小脚。就原坡接回，东侧边沿下收半级。墙身、旧草径及水域不动。
    for x,old in [(3123,'andesite'),(3124,'grass_block'),(3125,'air'),(3126,'air'),
                  (3146,'moss_block'),(3147,'stone'),(3148,'grass_block'),(3149,'grass_block')]:
        put(x,67,2855,old,'andesite' if x in (3125,3126,3146,3147) else 'polished_andesite')
    for x in (3123,3149):
        put(x,68,2855,'air','andesite_slab[type=bottom]')
    put(3147,67,2856,'air','andesite_slab[type=bottom]')
    for x,y,z,k in writes:
        A[z-oz,y-low,x-ox]=k
        if book is not None:
            book.append([x,y,z,k])
    return len(writes)

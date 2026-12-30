"""G219 墙外西岸。样1203与书00005462外肩向西展开，未据门目添门。
水深、坡脚和翼石末端的露石均为推拟。仅局部表土，保留已有水与树根。
"""

# 各排从西向东的首水 X。向西放到旧树北侧，树边回接原有低滩。
_BEND = (
    # Z2518
    315,314,314,314,313,313,313,313,312,312,
    312,312,312,311,311,311,311,311,310,310,
    310,310,310,310,310,310,311,311,311,312,
    312,313,314,314,315,316,317,318,
)


def apply(A,low,ox=0,oz=0,book=None):
    from blockstates import WATER, AIR, NAME, sid, string
    if not (ox<=293 and ox+A.shape[2]>324 and oz<=2512 and oz+A.shape[0]>2556
            and low<=62 and low+A.shape[1]>70):
        raise ValueError('bend173: window')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    for x,y,z,expected in ((318,67,2513,'polished_andesite'),(316,67,2556,'dark_oak_log'),
                           (315,65,2517,'water'),(320,65,2556,'water')):
        if NAME[get(x,y,z)]!=expected:
            raise ValueError(('bend173: anchor',x,y,z,string(get(x,y,z))))

    writes=[]
    def put(x,y,z,value,allow):
        k=get(x,y,z)
        if k==value:
            return
        if NAME[k] not in allow:
            raise ValueError(('bend173: conflict',x,y,z,string(k)))
        writes.append([x,y,z,int(value)])

    soil=('dirt','grass_block','coarse_dirt','gravel','stone','tuff','andesite',
          'moss_block','cobblestone','mossy_cobblestone')
    cover=soil+('air','grass','fern','oxeye_daisy','poppy','dandelion','white_tulip')
    rock=('gravel','clay','stone','gravel','dirt','clay','gravel','sand','clay')
    for j,first in enumerate(_BEND):
        z=2518+j
        # 原水边保留。新增的西滩浅，深槽逐渐靠近原有的两层水。
        old=316 if z<2534 else 317 if z<2537 else 318 if z<2542 else 319 if z<2548 else 320
        if get(old,65,z)!=WATER:
            raise ValueError(('bend173: old edge',old,z))
        toe=max(324-j,first+5+(z//4)%2)
        for x in range(first,old):
            key=(3*x+5*z+(x*z)%7)
            if x<toe:
                put(x,64,z,sid(rock[key%9]),('dirt',))
            put(x,65,z,WATER,('dirt',))
            for y in range(66,70):
                put(x,y,z,AIR,cover)
        # 整理新浅滩与旧中槽交界，不降老深水、不掀旧盖石。
        for x in range(toe,325):
            if get(x,65,z)!=WATER and x>=old:
                raise ValueError(('bend173: bank',x,z))
            if get(x,64,z)==WATER:
                break
            bed=get(x,64,z)
            if x<old:
                bed=sid(rock[(3*x+5*z+(x*z)%7)%9])
            if NAME[bed] not in rock:
                raise ValueError(('bend173: bed',x,z))
            put(x,63,z,bed,('dirt',))
            put(x,64,z,WATER,rock)

        # 陆侧分两个高程，旧坡更低处不抬高。随岸收放，横渠北的老树不进操作区。
        for x in range(first-8,first):
            gap=first-x
            h=66 if gap<=2+(z//5)%2 else 67 if gap<=6+(z//4)%2 else 68
            if h==68 or get(x,h+1,z)==AIR or NAME[get(x,h+1,z)] not in soil:
                continue
            if NAME[get(x,h,z)]!='dirt':
                raise ValueError(('bend173: shoulder',x,h,z))
            top='grass_block'
            if gap==1:
                top=('grass_block','gravel','tuff','grass_block','grass_block','andesite',
                     'moss_block','grass_block','coarse_dirt','grass_block')[(x*3+z)%10]
            put(x,h,z,sid(top),soil)
            for y in range(h+1,70):
                put(x,y,z,AIR,cover)

    # 西石帮末端接土岸。露出半级独石，不把整段滩地铺成官道。
    for x,z in ((317,2514),(316,2514),(315,2514)):
        put(x,65,z,sid('stone' if x!=316 else 'tuff'),('dirt',))
        put(x,66,z,sid('andesite' if x!=317 else 'tuff'),('dirt','moss_block'))
    put(317,67,2514,sid('andesite'),('grass_block',))
    put(315,67,2514,sid('andesite_slab[type=bottom]'),('air',))
    if len({tuple(p[:3]) for p in writes})!=len(writes):
        raise ValueError("bend173: duplicate")
    for x,y,z,k in writes:
        A[z-oz,y-low,x-ox]=k
        if book is not None:
            book.append([x,y,z,k])
    return len(writes)

"""万花阵西沟。铜版第五幅左缘的石岸、树丛与山面收口，位置由门与水弯约束。
地形及水边落定后执行。横向格距很窄，不把岸零石、树干计入建筑地基。
"""
from blockstates import sid


# 树是画上的丛数，不能断为清册株数。每条枝从上一段末点或主干侧面伸出。
# 不判上游方向，坐标自门北近端向远、再列南岸一丛。
GROVES = (
    # z，主干顶，枝材与叶材，分枝 (起高，向水伸，南北偏，升)，叶丛 (相对坐标，三半轴)
    (467, 73, 'oak', 'birch', ((70, 1, 2, 1), (71, 0, -2, 1)),
     ((1, 71, 2, 1, 1, 1), (0, 72, -2, 1, 1, 2), (0, 74, 0, 1, 2, 2))),
    (458, 71, 'oak', 'oak', ((69, 1, -1, 1),),
     ((0, 72, 0, 1, 1, 2), (1, 71, -1, 1, 1, 1))),
    (446, 77, 'dark_oak', 'oak', ((70, 1, -1, 5), (72, 1, 2, 1), (75, 1, -2, 1)),
     ((1, 73, 2, 2, 1, 2), (1, 76, -2, 2, 2, 2), (0, 78, 0, 2, 2, 3))),
    (420, 73, 'spruce', 'spruce', ((70, 1, -1, 1), (71, 0, 2, 1)),
     ((1, 72, -1, 1, 2, 2), (0, 72, 2, 1, 1, 2), (0, 74, 0, 1, 1, 1))),
    (405, 76, 'oak', 'birch', ((69, 1, 2, 5), (73, 1, -1, 2)),
     ((1, 75, 2, 1, 2, 2), (1, 76, -1, 2, 2, 2), (0, 77, 0, 1, 2, 2))),
    (491, 75, 'dark_oak', 'dark_oak', ((70, 1, 1, 3), (71, 1, -2, 1)),
     ((1, 73, 2, 2, 1, 2), (1, 73, -2, 1, 2, 2), (0, 76, 0, 2, 2, 2))),
)


def apply(A, low, ox=0, oz=0, book=None):
    """A 按 ZYX。检查旧墙、两岸和全部改格后再写，保留西垣、桥面、原闸。"""
    if not (ox <= 3424 and ox+A.shape[2] > 3435 and oz <= 399 and oz+A.shape[0] > 497
            and low <= 65 and low+A.shape[1] > 80):
        raise ValueError('万花阵西沟缺取样格')
    def read(x, y, z):
        return int(A[z-oz, y-low, x-ox])
    work = {}
    def put(x, y, z, new, old='air'):
        q = (x,y,z)
        if read(*q) != sid(old) or (q in work and work[q] != sid(new)):
            raise ValueError(('西沟原格变化',q,read(*q),old))
        if read(*q) != sid(new):
            work[q] = sid(new)

    # 图五南山面：墙帽抵下横带，斜瓦下有实三角面。北面从南面推。
    for z, side in ((473,474), (481,480)):
        put(3424,77,z,'cut_sandstone','cut_sandstone_slab')
        for x in (3425,3426):
            put(x,77,z,'polished_diorite_slab[type=top]')
        for x in range(3424,3427):
            put(x,78,z,'smooth_sandstone')
        put(3425,79,z,'smooth_quartz')
        # 石脚与素壁间横勒，止于门垛，不入五格通口。
        put(3427,72,side,'polished_diorite_slab[type=top]')

    # 西岸三层原坡分别在 69、68、67。只在最下层干脚叠石，故意留草缝。
    # 避原生芦草。片石临水的明暗用半砖和阶石表示，不占水面。
    for start, form in ((400,'labba'), (407,'bala'), (413,'blab'), (419,'abbbla'),
                        (429,'labb'), (435,'almabla'), (444,'blab'), (450,'aabl'),
                        (456,'la'), (459,'abmbl'), (465,'blaba'), (484,'balb'), (490,'albabla')):
        for i, c in enumerate(form):
            z = start+i
            if read(3428,65,z) != sid('water') or read(3427,66,z) in (sid('air'),sid('water')):
                raise ValueError(('西沟岸脚变化',z))
            # 只换临水露面的草泥为石，底面不扩到水下，原有石脚留存。
            for ground in ('grass_block','moss_block','coarse_dirt','gravel'):
                if read(3427,66,z) == sid(ground):
                    put(3427,66,z,'andesite' if z%4 else 'tuff',ground)
                    break
            put(3427,67,z,{'a':'andesite_stairs[facing=west]', 'b':'tuff' if z%3 else 'mossy_cobblestone',
                          'l':'cobblestone_slab','m':'andesite'}[c])
            if c == 'm':
                put(3427,68,z,'cobblestone' if z < 450 else 'andesite_slab')

    # 树根随坡，叶只在通行面三格以上向墙头或沟面偏展，不遮门。
    wood = {}
    for z, high, stem, leaves, forks, tufts in GROVES:
        if read(3426,67,z) in (sid('air'),sid('water')):
            raise ValueError(('西沟根脚变化',z))
        for y in range(68,high+1):
            wood[3426,y,z] = stem+'_log'
        for h, dx, dz, dy in forks:
            n = max(abs(dz),dy,dx)
            prev = [3426,h,z]
            for i in range(1,n+1):
                pt = 3426+round(i*dx/n),h+round(i*dy/n),z+round(i*dz/n)
                for axis in (1,2,0):
                    prev[axis] = pt[axis]
                    wood.setdefault(tuple(prev),stem+'_wood')
    for pos,v in wood.items():
        put(*pos,v)
    for z, high, stem, leaves, forks, tufts in GROVES:
        for u,cy,v,a,b,c in tufts:
            for i in range(-a,a+1):
                for j in range(-b,b+1):
                    for k in range(-c,c+1):
                        pos = x,y,w = 3426+u+i,cy+j,z+v+k
                        if x<3425 or (x==3425 and y<72) or pos in work:
                            continue
                        if (i/a)**2+(j/b)**2+(k/c)**2 <= 1.20:
                            put(*pos,leaves+'_leaves[persistent=true]')
    for (x,y,z),v in work.items():
        A[z-oz,y-low,x-ox] = v
        if book is not None:
            book.append([x,y,z,int(v)])
    return len(work)

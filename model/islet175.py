"""若帆东水，祠南小洲。留两座和原水界，只在短屋南阶两翼依原干岸收坡。"""


def plan():
    out = {}
    def at(x, y, z, block):
        out[x, y, z] = block

    # 只换实岸迎水面露出的土皮。原土基、水底、台面和中阶俱留。
    for x, z in ((2904,354),(2905,353),(2906,353),(2907,352),(2908,351),
                 *((i,350) for i in range(2909,2921)), (2921,351),(2922,351)):
        at(x,66,z,('stone','tuff','andesite','stone','tuff')[(x+z*2)%5])
    for x in (2910,2911,2914):
        at(x,67,350,'stone' if x==2911 else 'tuff')

    # 两翼随湾向外错落。整石上只露半格，未在水中补台、铺桥或凿出规则码头。
    for x,z,y,stone in ((2907,351,68,'stone'), (2904,352,68,'tuff'),
                        (2906,353,67,'andesite'), (2903,354,67,'stone'),
                        (2916,350,68,'andesite'), (2919,349,68,'stone'),
                        (2920,350,67,'tuff'), (2921,349,67,'andesite')):
        at(x,y-1,z,stone)
        at(x,y,z,'stone_slab' if stone=='stone' else 'andesite_slab')
    return out


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import NAME, sid, string
    changed = []
    for (x,y,z), material in plan().items():
        col = A[z-oz,:,x-ox]
        old = int(col[y-low])
        new = int(sid(material))
        if old == new:
            continue
        if NAME[int(col[65-low])] == 'water' or NAME[old] not in (
                'air','grass','grass_block','dirt','gravel','andesite'):
            raise ValueError(('祠南小洲短屋岸脚需复核', x, y, z, string(old)))
        changed.append([x,y,z,old,new])
    for x,y,z,_,new in changed:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)

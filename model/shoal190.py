"""G1655 祠南洲西小汀的南尖及观汀处低滩。限原干格，不扩陆，不改水。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid

    if (ox > 2646 or oz > 279 or low > 64 or ox+A.shape[2] <= 2673
            or oz+A.shape[0] <= 330 or low+A.shape[1] <= 70):
        raise ValueError('shoal190 crop')

    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    def keep(x,y,z,name):
        if at(x,y,z)!=sid(name):
            raise ValueError(('shoal190 interface',x,y,z,name,at(x,y,z)))

    # 原站、石座与两侧水缘。南滩不许垫入水，汀上不加第二个方记。
    keep(2653,68,329,'coarse_dirt')
    keep(2669,66,285,'grass_block')
    keep(2671,70,279,'stone_brick_slab')
    for x in range(2665,2674):
        keep(x,65,286,'water')
    for x in range(2646,2655):
        keep(x,65,326,'water')
    for x in (2668,2672):
        keep(x,64,285,'dirt')
        keep(x,67,285,'air')
    keep(2669,67,284,'tuff')
    keep(2671,66,284,'andesite')

    changes = {}
    def put(x,y,z,old,new):
        if (x,y,z) in changes:
            raise AssertionError((x,y,z))
        changes[x,y,z]=sid(old),sid(new)

    # 南尖原九格平沿，沿旧露石分两处收薄。最下层嵌在原土内，不设水下桩。
    for x,rock,lip in ((2668,'tuff','andesite_slab'),
                       (2672,'andesite','mossy_cobblestone_slab')):
        put(x,65,285,'dirt',rock)
        put(x,66,285,'grass_block',lip)
        put(x,66,284,'dirt',rock)
    put(2669,66,284,'dirt','tuff')
    put(2667,66,285,'grass_block','gravel')
    put(2673,66,285,'grass_block','moss_block')

    # 对岸两道自然退台。两组错开的坡石各落在原肩上，保留临水九格的高程与岸形。
    for x,y,z,rock,lip in (
            (2647,68,329,'tuff','mossy_cobblestone_slab'),
            (2648,67,328,'andesite','andesite_slab'),
            (2652,67,328,'tuff','mossy_cobblestone_slab'),
            (2654,68,329,'andesite','andesite_slab')):
        keep(x,y+1,z,'air')
        keep(x,y-2,z,'dirt')
        put(x,y-1,z,'dirt',rock)
        put(x,y,z,'grass_block',lip)
    put(2647,67,328,'grass_block','tuff')
    put(2654,67,328,'grass_block','andesite')

    if all(at(*p)==v for p,(_,v) in changes.items()):
        return 0
    for p,(old,new) in changes.items():
        if at(*p)!=old:
            raise ValueError(('shoal190 prior',p,old,at(*p)))
    for (x,y,z),(_,v) in sorted(changes.items()):
        A[z-oz,y-low,x-ox]=v
        if book is not None:
            book.append([x,y,z,int(v)])
    return len(changes)

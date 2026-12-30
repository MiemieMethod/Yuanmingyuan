"""G220 藻园直汊西岸。旧横阶两肩收半步，不改柱础、木埠、门墙与水域。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid

    if (ox > 167 or oz > 2324 or low > 65 or ox+A.shape[2] <= 171
            or oz+A.shape[0] <= 2336 or low+A.shape[1] <= 70):
        raise ValueError('berth189 crop')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def keep(x, y, z, name):
        if at(x,y,z) != sid(name):
            raise ValueError(('berth189 interface', x,y,z,name,at(x,y,z)))

    # 坞柱、横阶、原水线和两边上口均不得挪动。
    for z in (2327,2334):
        keep(169,69,z,'smooth_stone')
        keep(169,70,z,'polished_andesite')
    for z in range(2328,2333):
        for x in range(167,171):
            keep(x,66+(170-x),z,'stone_brick_stairs[facing=west]')
    for z in range(2324,2337):
        keep(171,65,z,'water')
        keep(171,66,z,'air')
        keep(170,69,z,'air')
    for z in (2324,2336):
        keep(170,68,z,'smooth_stone')

    # 上下口错半步。两角各收一块侧踏，西路仍沿旧平台。
    changes = {}
    def put(x,y,z,old,new):
        changes[x,y,z] = sid(old),sid(new)

    for z,step in ((2327,-1),(2333,1)):
        keep(170,66,z,'polished_andesite')
        put(170,68,z,'polished_andesite','air')
        riser = 'north' if step<0 else 'south'
        put(170,67,z,'polished_andesite',f'stone_brick_stairs[facing={riser}]')
        put(170,68,z+step,'smooth_stone' if step<0 else 'polished_andesite','air')
        keep(170,67,z+step,'stone_bricks' if step<0 else 'polished_andesite')
        put(170,68,z+2*step,'smooth_stone','andesite_slab')
        keep(170,67,z+2*step,'stone_bricks')
    put(169,68,2326,'smooth_stone','polished_andesite_slab')
    put(169,68,2333,'polished_andesite','polished_andesite_slab')

    if all(at(*p)==v for p,(_,v) in changes.items()):
        return 0
    for p,(old,new) in changes.items():
        if at(*p)!=old:
            raise ValueError(('berth189 prior',p,old,at(*p)))
    for (x,y,z),(_,v) in sorted(changes.items()):
        A[z-oz,y-low,x-ox]=v
        if book is not None:
            book.append([x,y,z,int(v)])
    return len(changes)

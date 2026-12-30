"""绮春园南外沟。末段写入，两处可分取，均不进他他房界内。"""


def apply(A, low, ox=0, oz=0, book=None, *, west=True, east=True):
    from blockstates import sid
    if not (west or east):
        return 0
    if (ox > 3654 or oz > 3730 or low > 64 or ox+A.shape[2] <= 3721
            or oz+A.shape[0] <= 3746 or low+A.shape[1] <= 69):
        raise ValueError('south187 window')

    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    def keep(x,y,z,name):
        if at(x,y,z) != sid(name):
            raise ValueError(('south187 interface', x,y,z,name,at(x,y,z)))

    changes = {}
    def put(x,y,z,old,new):
        if (x,y,z) in changes:
            raise AssertionError((x,y,z))
        changes[x,y,z] = sid(old),sid(new)

    # 两座方脚和第一跨均不重作。纵沟十一格、支沟五格全留。
    for x in range(3674,3685):
        keep(x,65,3743,'water')
    if west:
        # 样100-3 西框沿界向西突出。低边和齐土的西沿不封旧路。
        for z in (3740,3746):
            keep(3663,66,z,'stone_bricks')
            keep(3663,67,z,'stone_bricks')
            for x in (3660,3661,3662):
                old = 'gravel' if (x,z)==(3661,3746) else 'grass_block'
                put(x,66,z,old,'stone' if x==3660 else 'andesite')
                put(x,67,z,'air','andesite_slab' if x==3660 else 'stone_bricks')
            put(3662,68,z,'air','andesite_slab')
        for z in range(3741,3746):
            keep(3664,66,z,'stone')
            put(3660,66,z,'coarse_dirt' if z==3742 else 'grass_block',
                'andesite' if z in (3741,3745) else 'stone')
        # 只收原土肩两级，西面没有可定长度的通衢。
        for x,y in ((3654,64),(3657,65)):
            for z in range(3742,3745):
                put(x,y,z,'grass_block','packed_mud')
                put(x,y+1,z,'air','mud_brick_slab')

    if east:
        # 图83短支在东界前有横收笔。保留界外两格干肩，跨口不加墩。
        for z in range(3732,3737):
            keep(3697,65,z,'water')
            keep(3715,65,z,'water')
            keep(3720,65,z,'grass_block')
            keep(3721,65,z,'andesite')
            for x in range(3716,3719):
                bottom = ('gravel','clay','sand','gravel','clay')[(x+z)%5]
                put(x,64,z,'dirt',bottom)
                put(x,65,z,'grass_block' if x==3718 else 'dirt','water')
                if x < 3718:
                    cap = {(3716,3734):'coarse_dirt',(3717,3735):'gravel'}.get((x,z),'grass_block')
                    put(x,66,z,cap,'air')
            put(3719,65,z,'grass_block','stone' if z%2 else 'andesite')
        for z in (3730,3731,3737,3738):
            put(3718,65,z,'grass_block','stone' if z%2 else 'tuff')
            put(3718,66,z,'air','andesite_slab')
        for z in (3731,3737):
            put(3717,66,z,'grass_block','andesite')
            put(3719,65,z,'grass_block','tuff')
            # 主沟向东分叉的上下撇口，浅水各退一角，不切主沟的深床。
            keep(3684,65,z,'water')
            put(3685,64,z,'dirt','gravel' if z==3731 else 'clay')
            put(3685,65,z,'dirt','water')
            put(3685,66,z,'grass_block','air')

    if all(at(*p)==v for p,(_,v) in changes.items()):
        return 0
    for p,(old,new) in changes.items():
        if at(*p)!=old:
            raise ValueError(('south187 prior',p,old,at(*p)))
    for (x,y,z),(_,v) in sorted(changes.items()):
        A[z-oz,y-low,x-ox] = v
        if book is not None:
            book.append([x,y,z,int(v)])
    return len(changes)

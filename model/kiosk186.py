"""方外观西亭前的水际。只换干岸，不把临水石块送回地形外扩。

在 compose.build 现有 grassbank65 之后、adjust 之前调用。
第八幅可辨折岸高低石和阶前斜铺，单石切分、露高及材质据实格推配。
"""
from blockstates import sid, string


def apply(A, low, x0=0, z0=0):
    changes = []

    def put(x, y, z, prior, material):
        col = A[z-z0, :, x-x0]
        was = int(col[y-low])
        if was != sid(prior) or col[65-low] == sid('water'):
            raise ValueError(('西亭临水石岸', x, y, z, string(was), prior))
        changes.append([x, y, z, string(was), string(sid(material))])

    # 引桥西侧两处凹水留在原位。三簇石的根埋在现有岸内，沿水未加宽一格。
    for x,z,old,foot,head in (
        (3686,630,'grass_block','andesite','stone'),
        (3687,630,'grass_block','tuff','andesite'),
        (3688,630,'gravel','tuff','cobblestone'),
        (3689,629,'gravel','andesite','tuff'),
        (3690,629,'coarse_dirt','stone','andesite'),
        (3691,630,'grass_block','tuff','stone'),
        (3692,630,'grass_block','andesite','tuff'),
        (3693,630,'grass_block','stone','andesite'),
        (3694,629,'gravel','tuff','stone'),
        (3695,629,'grass_block','andesite','tuff'),
        (3696,630,'grass_block','tuff','cobblestone'),
    ):
        put(x,66,z,'dirt',foot)
        put(x,67,z,old,head)
    # 内收一格的折脊与两端低肩。半块均有整面实托。
    for x,z in ((3688,629),(3691,629),(3693,629),(3697,630)):
        put(x,67,z,'grass_block','andesite' if x in (3688,3697) else 'tuff')
    for x,z in ((3686,630),(3688,630),(3688,629),(3690,629),(3691,629),
                (3692,630),(3693,629),(3695,629),(3697,630)):
        put(x,68,z,'air','stone_slab' if x in (3688,3691,3692,3697) else 'andesite_slab')
    for x in (3697,3698):
        put(x,67,631,'dirt','andesite' if x==3697 else 'tuff')
        put(x,68,631,'grass_block' if x==3697 else 'gravel','stone' if x==3697 else 'andesite')

    # 阶脚外转折铺边与石肩分列。旧路脚高保持 69，不把散石推到水里。
    for x in (3707,3708):
        put(x,68,630,'grass_block','cut_sandstone' if x==3707 else 'smooth_quartz')
    for x,cap in enumerate(('andesite','tuff','stone','andesite','tuff','stone','andesite'),3704):
        put(x,68,631,'gravel' if x==3708 else 'grass_block',cap)

    # 各列校完旧值再写，偏移只用于本批裁区重放。
    for x,y,z,_,material in changes:
        A[z-z0,y-low,x-x0] = sid(material)
    return changes

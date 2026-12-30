"""狮子林北溪。图41沿两岸点石，石脚、缓坡和入夹口的收边依现地取舍。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid, string

    def pos(x, y, z):
        k = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(k, A.shape)):
            raise ValueError(('lions179 bounds', x, y, z))
        return k

    pending = []

    def put(x, y, z, old, new):
        k = pos(x, y, z)
        actual = int(A[k])
        if actual == sid(new):
            return
        if actual != sid(old):
            raise ValueError(('lions179 conflict', x, y, z, string(actual), old))
        pending.append((k, [x, y, z, sid(new)]))

    for x, z in ((4827,743), (4841,749), (4813,755), (4821,755),
                 (4831,755), (4839,755), (4864,773)):
        put(x, 65, z, 'water', 'water')
    put(4878, 69, 772, 'polished_andesite', 'polished_andesite')

    # 仅干岸上原有的土层。以短簇接现有石头，局部留土和草，不横铺溪底。
    t, s, a, m = 'tuff', 'stone', 'andesite', 'mossy_cobblestone'
    grass = 'grass_block'
    half = 'stone_slab[type=bottom,waterlogged=false]'
    rough = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'

    def foot(x, z, layers):
        for y, name in enumerate(layers, 64):
            put(x, y, z, 'dirt', name)

    # 北岸已有石顶，向下续两层，保留间隔的泥岸。
    for z, x0, pairs in (
        (743,4828,((t,a),)), (744,4828,((t,s),)),
        (745,4829,((a,t),(t,m),(t,a))), (746,4833,((t,s),)),
        (746,4835,((s,a),)), (748,4839,((t,m),(s,t),(t,a))),
        (749,4842,((a,s),)), (752,4853,((s,t),))
    ):
        for x, pair in enumerate(pairs, x0):
            foot(x, z, pair)

    # 南岸旧直土坎，按浅凹、草肩、石鼻分别收坡。自西向东沿边可落脚。
    for x, layers, top in (
        (4812,(t,a,t,s),half), (4813,(t,t,m,s),'air'), (4814,(t,a,t,t),rough),
        (4815,(s,t,t,a),a), (4816,(s,t,m),grass), (4817,(t,a,a,t),a),
        (4818,(s,t,m,t),half), (4819,(s,t,s,a),'air'),
        (4820,(t,m,t,rough),'air'), (4821,(t,t,s,'air'),'air'),
        (4822,(a,s,half,'air'),'air'), (4823,(a,t,m,'air'),'air'),
        (4824,(t,t,s,t),t), (4825,(a,t,t),grass), (4826,(t,a,t,s),half),
        (4827,(t,a,t,t),rough), (4828,(s,t,a,a),a),
        (4829,(t,m,t),grass), (4830,(a,t,s,t),half),
        (4831,(a,t,m,a),'air')
    ):
        foot(x, 756, layers)
        old = {4817:a, 4823:'gravel', 4824:t, 4827:'gravel', 4828:a}.get(x, grass)
        put(x, 68, 756, old, top)
    # 在原砾石间退两小进，最低一层仍比溪面高半格，保留原砾土上缘。
    for x, layer, shoulder, cap, old in (
        (4820,t,m,rough,'gravel'), (4821,t,a,'air',grass),
        (4822,s,rough,'air','moss_block'), (4823,a,half,'air',a),
        (4824,t,a,'air',grass), (4825,t,t,half,grass)
    ):
        put(x, 66, 757, 'dirt', layer)
        put(x, 67, 757, 'dirt', shoulder)
        put(x, 68, 757, old, cap)
    for x,old,cap in ((4821,grass,half),(4822,'gravel','air'),
                      (4823,grass,'air'),(4824,'gravel',rough)):
        put(x, 67, 758, 'dirt', t)
        put(x, 68, 758, old, cap)
    put(4823, 68, 759, grass, half)

    # 折角原岸尖及回凹，水与上方荷叶一律不动。
    for x,z,layers in (
        (4812,755,(a,t,s)), (4831,753,(s,t)), (4832,753,(t,m)),
        (4831,754,(t,a,t)), (4832,755,(s,t,a)), (4833,754,(t,s,t)),
        (4834,754,(t,t,m)), (4835,754,(a,t,m)), (4836,755,(s,m,a)),
        (4838,755,(t,a,t)), (4839,756,(t,a,s,t)),
        (4840,756,(s,t,t,m)), (4841,756,(a,t,a,t))
    ):
        foot(x, z, layers)
    for x,y,z,name in ((4831,66,753,t), (4832,66,753,a), (4831,67,754,rough),
                       (4832,68,756,half), (4835,67,754,a), (4840,68,756,rough)):
        put(x, y, z, grass, name)

    # 值房接墙处，东垛承石与门内两处折角。不挪门柱、题石、踏步。
    for x,z,name in ((4878,772,a),(4875,775,a),(4871,776,s)):
        put(x, 68, z, grass, name)

    for key, entry in pending:
        A[key] = entry[3]
        if book is not None:
            book.append(entry)
    return len(pending)

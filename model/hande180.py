"""含德园西河。水门据书00004168定位，两口翼脚和桥下收岸为推拟。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid, string

    def pos(x, y, z):
        k = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(k, A.shape)):
            raise ValueError(('hande180 bounds', x, y, z))
        return k

    pending = []

    def put(x, y, z, old, new):
        k = pos(x, y, z)
        actual = int(A[k])
        if actual == sid(new):
            return
        if actual != sid(old):
            raise ValueError(('hande180 conflict', x, y, z, string(actual), old))
        pending.append((k, [x, y, z, sid(new)]))

    # 锁定南北口及南桥两列桩。旧券、桥板、河床与地面站位不写入。
    for x, z in ((3053,2543), (3064,2542), (3071,2542), (3079,2542),
                 (3091,2543), (3095,2545), (3053,2551), (3127,2392),
                 (3136,2392), (3126,2394), (3133,2394)):
        put(x, 65, z, 'water', 'water')
    for x in (3065, 3078):
        put(x, 65, 2542, 'stone_bricks', 'stone_bricks')
    for z in (2545, 2551):
        for x in (3064, 3078, 3092):
            put(x, 65, z, 'stripped_spruce_log', 'stripped_spruce_log')
    for x,z in ((3052,2543), (3092,2543), (3126,2392), (3137,2392)):
        put(x, 65, z, 'andesite', 'andesite')

    t, s, a = 'tuff', 'stone', 'andesite'
    grass = 'grass_block'
    half = 'stone_slab[type=bottom,waterlogged=false]'
    moss = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'

    def toe(x, z, layers):
        for y, name in enumerate(layers,65):
            put(x, y, z, 'dirt', name)

    # 南水门南向石根。两岸有错口，按已有陆地短折入木桥，保持外侧浅水缝。
    for x,z,base,face,old,cap in (
        (3052,2544,a,s,grass,a), (3093,2543,a,t,'gravel',a),
        (3094,2543,t,a,grass,s), (3095,2543,s,t,grass,t),
        (3096,2544,a,t,grass,a),
        (3052,2552,s,t,'moss_block',a), (3053,2553,t,a,'gravel',s),
        (3054,2553,t,s,grass,t), (3056,2553,a,t,grass,a),
        (3096,2552,t,s,grass,a), (3095,2553,t,a,grass,t)
    ):
        toe(x, z, (base, face))
        put(x, 67, z, old, cap)

    # 仅沿原先与桥板直接相抵的土面做两岸石脚。切勿再向河内放支墩。
    for x, edge in ((3052, (a,s,t,t,a,t,s)), (3096, (s,t,a,s,t,t,a))):
        for j, material in enumerate(edge):
            z = 2545 + j
            put(x, 69, z, 'spruce_planks', 'spruce_planks')
            toe(x, z, (edge[(j+2)%7], material, edge[(j+1)%7]))
            old = ('moss_block' if x==3052 and z in (2546,2547) else
                   'gravel' if x==3096 and z==2551 else grass)
            put(x, 68, z, old, s if j in (0,3,6) else a)

    # 在桥后现成岸肩退成半步。不动桥边踏步或栏杆。
    for x in (3052, 3096):
        put(x, 68, 2552, 'air', half)
    put(3055, 66, 2554, 'dirt', t)
    put(3055, 67, 2554, grass, moss)
    put(3096, 66, 2554, grass, t)
    put(3096, 67, 2554, 'air', moss)

    # 北穿口仍为单道。西侧随水深落两层，东肩退一格，没有跨到对岸。
    for x,z,name in ((3126,2390,t), (3126,2391,a), (3126,2393,s),
                     (3138,2391,a), (3136,2393,a), (3137,2393,t),
                     (3135,2394,s), (3134,2394,t), (3139,2390,t),
                     (3140,2389,a)):
        toe(x, z, (name,))
    for z in (2390,2391,2393):
        put(3126, 64, z, 'dirt', t)
    for x,z,old,cap in ((3126,2391,'gravel',a), (3126,2393,'moss_block',t),
                        (3136,2393,'moss_block',a), (3142,2391,grass,t)):
        put(x, 66, z, old, cap)
    put(3142, 67, 2391, 'air', half)
    put(3144, 67, 2393, grass, t)
    put(3144, 68, 2393, 'air', moss)

    for key, entry in pending:
        A[key] = entry[3]
        if book is not None:
            book.append(entry)
    return len(pending)

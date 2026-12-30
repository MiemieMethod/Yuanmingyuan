"""春泽斋西池的西岸山脚。保留原 Y65 横向水线、原夹堤及两侧水关。"""
# 展品三、书00005462 西池西岸回曲。北口留出宅门内原径，南端贴旧山坡。
# 每行 Z、由西到东的上岸始止、两侧草坡顶的始止。只增土石，不移动旧墙和夹堤。
FOOT = (
    (2498,3137,3143,3138,3142), (2499,3136,3145,3138,3143),
    (2500,3135,3146,3138,3143), (2501,3134,3148,3137,3144),
    (2502,3133,3149,3137,3144), (2503,3132,3150,3136,3144),
    (2504,3131,3151,3136,3145), (2505,3131,3150,3135,3144),
    (2506,3132,3149,3135,3144), (2507,3132,3148,3136,3143),
    (2508,3132,3147,3136,3143), (2509,3133,3146,3136,3143),
    (2510,3134,3145,3136,3143),
    (2516,3134,3146,3136,3143), (2517,3134,3147,3136,3143),
    (2518,3133,3148,3136,3143), (2519,3133,3150,3136,3143),
    (2520,3133,3151,3136,3144), (2521,3134,3152,3137,3144),
    (2522,3134,3153,3137,3145), (2523,3135,3153,3137,3145),
    (2524,3136,3152,3138,3145), (2525,3137,3150,3138,3144),
    (2526,3138,3149,3139,3144), (2527,3139,3148,3139,3144),
    (2528,3140,3147,3140,3144), (2529,3141,3146,3141,3144),
    (2530,3142,3145,3142,3144), (2531,3143,3145,3143,3144),
    (2532,3143,3145,3143,3144), (2533,3143,3145,3143,3144),
    (2534,3144,3145,3144,3144),
)


def apply(A,low,ox=0,oz=0,book=None):
    from blockstates import sid, NAME, WATER, AIR
    if not (ox<=3095 and oz<=2496 and ox+A.shape[2]>3183 and oz+A.shape[0]>2543
            and low<=61 and low+A.shape[1]>72):
        raise ValueError('westpool171: window')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    writes={}
    def want(x,y,z,n,*allowed):
        k=sid(n)
        old=get(x,y,z)
        if k==old:return
        if NAME[old] not in allowed:
            raise ValueError(('westpool171: context',x,y,z,NAME[old],n))
        writes[x,y,z]=k

    if any(get(x,65,2519)!=WATER for x in range(3179,3184)) or get(3095,65,2515)!=WATER:
        raise ValueError('westpool171: original passages')
    # 保留原浅槽最深线。两侧留两格净空，中三列保持原三格通路。严禁将有签的西南水门移到这里。
    for x in range(3136,3144):
        for z in range(2511,2516):
            if (get(x,64,z)!=WATER or get(x,65,z)!=WATER or
                    get(x,66,z)!=AIR or get(x,67,z)!=AIR):
                raise ValueError(('westpool171: passage',x,z))
            if 2512<=z<=2514:
                if get(x,68,z)!=AIR:
                    raise ValueError(('westpool171: high slot',x,z))
                tone=('andesite','stone','mossy_cobblestone','tuff','andesite','mossy_cobblestone')
                want(x,69,z,tone[(x*7+z*5+x*z)%6],'air')
            else:
                want(x,68,z,'andesite' if x in (3136,3143) else 'stone','air')
                want(x,69,z,'andesite' if x in (3136,3143) or (x+z)%4==0 else 'grass_block','air')

    # 在旧水面西段最浅处补陆肩。中部留低覆，只以素石收其两端，涵制与高程均推拟。
    natural=('grass_block','coarse_dirt','gravel','andesite','stone','tuff',
             'moss_block','mossy_cobblestone','cobblestone','dirt','sand','clay')
    for z,l,r,u,v in FOOT:
        for x in range(l,r+1):
            rim=min(x-l,r-x)
            h=68 if u<=x<=v else (67 if rim else 66)
            if 2507<=z<=2519:
                cut=2 if z in (2507,2519) else int(z in (2508,2517,2518))
                if 3137+cut<=x<=3142-cut:h=69
            if z in (2510,2516) and 3136<=x<=3143:h=max(h,68)
            if get(x,h+1,z)!=AIR:
                if NAME[get(x,h+1,z)] not in (*natural,'grass','fern','andesite_slab'):
                    raise ValueError(('westpool171: crest',x,h+1,z))
                continue
            if get(x,65,z)==WATER:
                for y in range(62,66):
                    if get(x,y,z)==WATER:
                        want(x,y,z,'dirt','water')
            key=(x*19+z*7+x*z)%11
            for y in range(66,h+1):
                if y==h:
                    n='grass_block' if h>=68 else (
                        ('stone','gravel','andesite','moss_block','tuff','gravel',
                         'mossy_cobblestone','stone','moss_block','grass_block','andesite')[key])
                elif z in (2510,2516) and 3136<=x<=3143 and y<=68:
                    n='stone' if 3137<=x<=3142 else 'andesite'
                elif rim<2 and y==66:n='stone'
                else:n='dirt'
                if x==3140 and z in (2506,2520) and y==68:n='andesite'
                if y==69 and (x,z) in ((3141,2509),(3141,2510),(3139,2516),(3138,2516),(3139,2517)):
                    n='andesite' if x%2 else 'mossy_cobblestone'
                # 未开挖的旧土岸只补到目标高，保留同高石土。
                if NAME[get(x,y,z)] in natural:
                    continue
                want(x,y,z,n,'air','grass','fern','dandelion',*natural)
    for z in (2506,2520):
        want(3140,69,z,'andesite_slab[type=bottom]','air')
    for (x,y,z),k in sorted(writes.items()):
        A[z-oz,y-low,x-ox]=k
        if book is not None:book.append([x,y,z,k])
    return len(writes)

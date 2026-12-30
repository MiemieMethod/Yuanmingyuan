"""春泽斋山嘴西侧。按地盘补陆，不立第二座有额水门。
只在全园末段接入，不经过分区外扩。留西隔墙原断面、原深槽和夹堤。
"""
from math import exp


def neck(x):
    # 追旧河床两格深处。向东对原西收岸的五格低口。
    center = 2515 if x <= 3110 else 2514 if x <= 3119 else 2513
    half = max(2, 3104 - x)
    return center, half


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import AIR, WATER, NAME, sid
    if ox > 3094 or oz > 2501 or low > 63 or (
        ox+A.shape[2] <= 3136 or oz+A.shape[0] <= 2528 or low+A.shape[1] <= 73
    ):
        raise ValueError('xi183 window')
    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])
    def check(ok, *pos):
        if not ok:
            raise ValueError(('xi183 原格', *pos))
    for z in range(2507,2524):
        check(at(3095,65,z)==WATER and at(3095,66,z)==AIR,3095,z)
    for z in range(2511,2516):
        check(at(3136,64,z)==at(3136,65,z)==WATER,3136,z)
    # 完整复用时不再覆写。缺一段支承则拒绝半合稿。
    if at(3102,69,2515)==sid('andesite'):
        for x in range(3102,3136):
            m,k=neck(x)
            for z in range(m-k,m+k+1):
                check(at(x,65,z)==WATER and at(x,66,z)==at(x,67,z)==AIR
                      and NAME[at(x,69,z)] in ('stone','andesite','tuff'),x,z)
        check(at(3098,68,2503)==sid('andesite_slab') and
              at(3097,68,2527)==sid('andesite_slab'), '半级')
        return 0

    edits={}
    def put(x,y,z,block,old):
        t=at(x,y,z)
        check(NAME[t] in old.split(),x,y,z,NAME[t])
        if t != sid(block):
            check((x,y,z) not in edits,x,y,z)
            edits[x,y,z]=sid(block)
    # 湿格的上一层有时有睡莲。淤浅处只回填旧横笔的单层水。
    ground='air grass fern sugar_cane lily_pad white_tulip'
    rim=('andesite','stone','tuff','stone','andesite','tuff','andesite')
    for x in range(3096,3136):
        m,k=neck(x)
        for z in range(2503,2526):
            h=abs(z-m)
            i=(x*7+z*17+(x*z)%19)%7
            rock=rim[i]
            water=at(x,65,z)==WATER
            if h<=k:
                check(water,x,z)
                if x>=3102:
                    # 两侧退一格，中部三列保留三格整气，东西端逐格接实。
                    for y in (66,67,68):
                        if h==k and y==68:
                            put(x,y,z,'andesite' if x in (3102,3135) else 'stone','air')
                        else:
                            put(x,y,z,'air','lily_pad air')
                    put(x,69,z,'andesite' if x in (3102,3135) else rock,'air')
                else:
                    put(x,66,z,'air','lily_pad air')
                    continue
            elif not water:
                # 校原坡上的短草与孤根，不改旧西收岸已写入的土石。
                if x>=3131 and not (2508<=z<=2518):
                    continue
                if x<=3099 or not (2504<=z<=2525):
                    continue
            else:
                check(at(x,64,z)!=WATER,x,z)
                put(x,65,z,rock if h==k+1 else 'dirt','water')

            # 西头贴旧墙，东头接上一批覆土。中间起伏随南岗与北坡偏移。
            swell = 2.45*exp(-((x-3116)/8)**2-((z-2511)/4.7)**2)
            swell += 1.42*exp(-((x-3126)/6)**2-((z-2516)/4.2)**2)
            top = round(69.1-max(0,h-2)*.43+swell+(i-3)*.075)
            top = max(66,min(71,top,66+max(0,x-3098)))
            if x<=3101:top=min(top,66+(x-3098)//2 if x>=3098 else 66)
            if x>=3131:top=min(top,69 if h<=3 else 68 if h==4 else 67)
            if x in (3132,3133) and h==4:top=67
            if x in (3132,3133) and h==3:top=68
            if x==3124 and z==2510:top=70
            if h<=k:
                top=max(69,top)
                first=70
            else:
                first=66
                if h==k+1 and x>=3102:top=max(top,68)
                if h==k+1 and x==3101:top=68
                if x==3102 and h<=5:top=68
                if x==3103 and h<=5:top=69 if h<=3 else 68
                if z in (2508,2522) and x==3102:top=67
                while first<=72 and NAME[at(x,first,z)] not in ground.split():
                    check(NAME[at(x,first,z)]in ('stone','andesite','tuff','mossy_cobblestone','dirt','grass_block','gravel','moss_block','coarse_dirt'),x,first,z)
                    first+=1
            cane=NAME[at(x,66,z)]=='sugar_cane'
            if cane: top=max(66,top)
            if top<first:continue
            for y in range(first,top+1):
                shoulder=(h==k+1 and y<=68) or (x<3104 and h<=k+2)
                n=rock if shoulder else ('grass_block' if y==top else 'dirt')
                if y==top and (x<=3102 and i in (0,5) or h==3 and x>=3133):n=rock
                put(x,y,z,n,ground)
            if cane:
                for y in range(top+1,69):
                    if NAME[at(x,y,z)]=='sugar_cane':put(x,y,z,'air','sugar_cane')
    # 翼端只替换贴水干岸的露土，不加券脸。南北阶石错落到地。
    for x,z in ((3094,2506),(3095,2506),(3096,2506),(3097,2506),
                (3094,2523),(3095,2524),(3096,2524),(3097,2524)):
        put(x,65,z,'andesite' if x==3095 else 'stone','dirt')
        if x!=3095:put(x,66,z,'tuff' if x==3097 else 'andesite','grass_block')
    for x,y,z in ((3097,67,2526),(3098,68,2503),(3098,67,2505),(3098,67,2526),(3097,68,2527)):
        put(x,y-1,z,'andesite','grass_block')
        put(x,y,z,'andesite_slab','air')
    for x,y,z in ((3099,67,2507),(3101,68,2510),(3102,69,2512),
                  (3102,69,2518),(3101,68,2520),(3100,67,2523)):
        put(x,y,z,'andesite_slab','air')
    # 随岗的两处山石半步，只上原坡顶，不铺成路。
    for x,y in ((3104,70),(3112,71)):
        put(x,y,2514,'andesite_slab','air')
    # 山背沿用相邻地表短草的疏密，不作定种考证。
    for (x,y,z),t in list(edits.items()):
        if (t==sid('grass_block') and 3105<=x<=3131 and z!=2514
            and (x*31+z*7+x*z)%23 in (5,13)
            and at(x,y+1,z)==AIR):
            put(x,y+1,z,'grass','air')
    for (x,y,z),t in sorted(edits.items()):
        A[z-oz,y-low,x-ox]=t
        if book is not None:book.append([x,y,z,int(t)])
    return len(edits)

"""秀清村门西渠。冻结格网 [z,y-48,x]，在 recalc 后、adjust 前调用 apply(A)。
只补红墙下旧预留缺基，不改水源及水位。两端墙身、附墙斜券断面均按当地岸形转译。
"""
def _west(A):
    from blockstates import sid, WATER
    brick=sid('stone_bricks')
    stone=sid('polished_andesite')
    # 西北至东南仅指水道走向。水口正逢墙线折西，沿转角斜收，南拱脚偏西。
    # 每排左、右边线。坐实在两处原生实岸上，东南原有明水不落墩。
    rows=[(3012,3016)]*3+[(3011,3015)]*6+[(3010,3014),
          (3010,3014),(3008,3014),(3008,3013),(3008,3012),(3008,3011)]
    edits={}
    for z,(l,r) in enumerate(rows,2200):
        for x in range(l,r+1):
            wet=A[z,17,x]==WATER
            dry=(z<=2201 or x<=3009 or (z>=2213 and x<=3011) or (z==2202 and x==3016))
            if wet==dry:raise ValueError(('西渠岸线已变',x,z))
            t=x-z
            face=x in (l,r) or z in (2200,2214) or (x<3010 and z==2211)
            # 斜向拱肩随两岸收分。中心保留原水，券脚顺着实岸退台。
            if wet:
                h=70 if 804<=t<=808 else 69 if 802<=t<=810 else 68 if 801<=t<=811 else 67
                if t<798 or t>813:raise ValueError(('西渠岸线已变',x,z))
            else:
                h=66
            for y in range(h,71):
                # 石条封口，腹内砌砖。墙下明水首尾均不铺底板。
                kind=stone if (face and y==h) or y==70 or (face and not wet and y in (67,69)) else brick
                edits[x,y,z]=kind
    return edits

def _north(A):
    from blockstates import sid, SOLID, WATER
    wall=sid('red_terracotta')
    # 预留盒北端整段落在旱地，其中包括两墙交会。沿现成红墙逐列归还墙基。
    q={}
    for z in range(2027,2040):
        for x in range(3073,3096):
            if A[z,71-48,x]!=wall or (z>=2038 and x==3073):continue
            if A[z,65-48,x]==WATER or not SOLID[A[z,67-48,x]]:
                raise ValueError(('秀清村门西夹墙地下有变',x,z))
            q[x,68,z]=sid('stone_bricks')
            q[x,69,z]=sid('stone_bricks')
            q[x,70,z]=sid('polished_andesite')
    if len(q)!=288:raise ValueError(('秀清村门西夹墙有改，需复核干地范围',len(q)))
    return q

def apply(A, *, north=True):
    """可用 north=False 只做西渠。若周围已改则在写入之前报错。"""
    from blockstates import sid, AIR, WATER, NAME
    edits=_west(A)
    if north:edits.update(_north(A))
    wall=sid('red_terracotta')
    soil={'grass_block','dirt','tuff','stone','andesite','moss_block','gravel','clay','coarse_dirt','sand'}
    for x1,z1,x2,z2 in [(3008,2200,3016,2214)]+([(3073,2027,3095,2039)]if north else []):
        for z in range(z1,z2+1):
            for x in range(x1,x2+1):
                if A[z,23,x]==wall and A[z,22,x]==AIR and (x,70,z) not in edits:
                    raise ValueError(('墙线变化',x,z))
    for (x,y,z),kind in edits.items():
        was=int(A[z,y-48,x])
        if was in (kind,AIR):continue
        if (y<=68 and NAME[was] in soil and A[z,17,x]!=WATER):continue
        if (y==69 and NAME[was] in ('grass','fern')):continue
        raise ValueError(('西渠与现状不符',x,y,z,NAME[was]))
    n=0
    for (x,y,z),kind in edits.items():
        if A[z,y-48,x]!=kind:
            A[z,y-48,x]=kind
            n+=1
    return n


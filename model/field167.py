"""北田横河两方屋。样1704、1203只给单框和地形关系，踏步及台明收边为表现。"""

def plan():
    p={}
    # 一格整圈亮石延至角外，收成柱内方台、两面出踏。下沿凹进，不减柱脚。
    for cx,cz,h in ((1412,380,5),(1640,324,4)):
        for a in range(-h,h+1):
            for b in range(-h,h+1):
                if max(abs(a),abs(b))!=h or abs(a)<=1:continue
                x,z=cx+a,cz+b
                if abs(a)==h==abs(b):
                    p[x,69,z]='air'
                else:
                    p[x,68,z]='andesite'
                    p[x,69,z]='stone_slab'
    # 西屋背后长冈西肩。将削齐的直肩还作渐收的草坡，保留额前南北路。
    for x,z0,z1 in ((1403,380,388),(1404,382,387),(1405,384,386)):
        for z in range(z0,z1+1):
            p[x,68,z]='dirt'
            p[x,69,z]='grass_block'
    # 西屋北踏至干岸仍差一整级。最后一级收在旱坡内，沿低岸向西，
    # 半踏回到原有草地。西头同样收在桥东自然坡上，不铺横河石路。
    for x in range(1411,1414):
        p[x,67,371]='stone_brick_stairs[facing=south]'
    for x in (1408,1409):
        p[x,67,370]='andesite_slab'
    for x in (1301,1302):
        p[x,67,384]='andesite'
        p[x,68,384]='andesite_slab'
    # 东屋在田外、临湾尖冈以东。旧踏缩窄后两条高棱夹着平滩，
    # 原有东西脚线不动，两肩由68递落67、66。只削原草土，不进河格。
    for x,z0,z1 in ((1637,332,335),(1643,332,336)):
        for z in range(z0,z1+1):
            p[x,68,z]='air'
            p[x,67,z]='grass_block'
    for x,z0,z1 in ((1635,335,335),(1636,335,336),(1637,334,337),
                    (1643,335,338),(1644,337,338)):
        for z in range(z0,z1+1):
            p[x,67,z]='air'
            p[x,66,z]=('gravel' if (x,z) in ((1636,336),(1637,337),(1643,338))
                       else 'moss_block' if (x,z) in ((1637,335),(1644,337)) else 'grass_block')
    return p

def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    changes=[]
    for (x,y,z),s in plan().items():
        j=int(A[z-oz,y-low,x-ox])
        i=int(sid(s))
        if j==i:continue
        prev=NAME[j]
        if prev not in ('air','grass_block','grass','dirt','gravel','tuff','moss_block',
                        'coarse_dirt','smooth_stone','andesite','short_grass'):
            raise ValueError(('北田坡脚待核',x,y,z,prev,s))
        changes.append([x,y,z,j,i])
    for x,y,z,j,i in changes:A[z-oz,y-low,x-ox]=i
    if book is not None:book.extend(changes)
    return len(changes)

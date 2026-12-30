"""西洋楼东墙外分汊两桥。供合成末尾调用，先读取两汊的实水边，再在陆上落桥脚。
故宫书00005462、样1309摹图分别画两跨。石材、坡度、券底和路面均为示意。
"""

# (轴 X，轴上水面首末 Z，各横列实测的水边)。北汊斜向，不将斜岸改成平岸。
SPANS = (
    (5182, 695, 715, ((693,713),(693,713),(694,713),(694,714),(694,714),
                      (695,715),(695,715),(696,716),(696,716),(697,717),(697,717))),
    (5185, 791, 810, ((791,810),)*11),
)


def trail(z):
    """沿旧地微起伏。夹地分三次向东让行，绕开树脚。返回轴 X、脚高。"""
    x = 5182 if z < 733 else 5183 if z < 764 else 5184 if z < 770 else 5185
    if z in (663,751,762,838):
        return x,67.5
    if z in (678,735,776,825):
        return x,68.5
    if z < 663 or 751 < z < 762 or z > 838:
        return x,67
    if z < 678 or 735 < z < 776 or z > 825:
        return x,68
    return x,69


def apply(A,low,ox=0,oz=0):
    """在 northcanal59、夹道和地面植被完成后，adjust 前运行。A 的维度为 z,y,x。"""
    from blockstates import NAME,sid
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    air,water=sid('air'),sid('water')
    soil={'grass_block','coarse_dirt','dirt','moss_block','gravel','andesite',
          'tuff','stone','cobblestone','mossy_cobblestone'}
    herbs={'grass','tall_grass','blue_orchid','poppy','oxeye_daisy','dandelion',
           'lily_of_the_valley','white_tulip','fern','large_fern','lily_pad'}
    changes={}
    def put(x,y,z,state):
        i=at(x,y,z)
        if i==state:
            return
        m=NAME[i]
        if (y<66 or i==water or
            not (i==air or m in herbs or m.endswith('_leaves') or (y<=68 and m in soil))):
            raise ValueError(('分汊桥路原位冲突',x,y,z,m))
        changes[x,y,z]=state
    def clear(x,z,h):
        # 半级相接时，身高按相邻较高踏面计算，低一侧也须让出头顶。
        for y in range(int(h+.5),int(h+2.31)+1):
            put(x,y,z,air)
    def floor(x,z):
        for y in (68,67,66):
            if NAME[at(x,y,z)] in soil:
                return y
        raise ValueError(('缺岸或路肩',x,z))
    # 全数验完再写入。水面一格不填，左右岸实测脚柱不得落在水中。
    for cx,a,b,banks in SPANS:
        for dx,(l,r) in enumerate(banks,-5):
            x=cx+dx
            if any((at(x,65,z)==water)!=(l<=z<=r) for z in range(a-5,b+6)):
                raise ValueError(('东汊水边变化',x,l,r))
        for z in range(a-5,b+6):
            d=min(z-a,b-z)
            # 平面两头展宽，轴上由石肩经半级到桥心。宽含两侧矮缘。
            w=5 if -4<=d<=-3 else 4 if d<0 else 3
            feet=69 if d<=-4 else 69.5 if d<=-2 else 70 if d<=1 else 70.5 if d<=4 else 71
            for dx in range(-w,w+1):
                x=cx+dx
                edge=abs(dx)==w
                l,r=banks[dx+5]
                k=min(z-l,r-z)
                # 半级起券，首排留半格，跨中升至水上三格半。桥外侧用浅色券石收边。
                if k>=0:
                    soffit=min(69.5,66.5+k*.5)
                    y=int(soffit)
                    if soffit>y:
                        put(x,y,z,sid('polished_andesite_slab[type=top]' if edge else 'stone_brick_slab[type=top]'))
                        y+=1
                else:
                    y=floor(x,z)
                # 外缘独立收低石沿。仅在桥脚和券肩处略起端石，不设闸机、门扇和高栏。
                h=feet
                if edge:
                    h+=1 if d in (-4,2) else .5
                while y<int(h):
                    if y==int(h)-1 and h==int(h):
                        mat='polished_andesite' if edge or d in (-5,0,5) else 'smooth_stone'
                    elif edge:
                        mat='andesite' if k<0 and y==66 else 'polished_andesite'
                    else:
                        mat='stone_bricks'
                    put(x,y,z,sid(mat))
                    y+=1
                if h>int(h):
                    put(x,int(h),z,sid('polished_andesite_slab' if edge else 'smooth_stone_slab'))
                if not edge:
                    clear(x,z,h)
                elif NAME[at(x,int(h+.5),z)].endswith('_leaves'):
                    put(x,int(h+.5),z,air)
    # 路至两桥各自外岸土坡止。只在降级处以石条过渡，不把夹地垫平成一座长堤。
    for z in range(662,841):
        if any(a-5<=z<=b+5 for _,a,b,_ in SPANS):
            continue
        cx,h=trail(z)
        w=2 if min(min(abs(z-a),abs(z-b)) for _,a,b,_ in SPANS)<=7 else 1
        for x in range(cx-w,cx+w+1):
            y=floor(x,z)
            if y>=int(h):
                raise ValueError(('旧坡高于踏面',x,y,z,h))
            while y<int(h)-1:
                put(x,y,z,sid('dirt' if abs(x-cx)<w else 'andesite'))
                y+=1
            # 中间一线连铺，转折处两格接角，路肩仍用粗土。
            mat='gravel' if x in (cx,trail(z-1)[0]) else 'coarse_dirt'
            if w==2:
                mat='andesite' if abs(x-cx)==w else 'stone'
            put(x,y,z,sid(mat))
            if h>int(h):
                put(x,int(h),z,sid('andesite_slab'))
            clear(x,z,h)
    for (x,y,z),state in changes.items():
        A[z-oz,y-low,x-ox]=state
    return len(changes)

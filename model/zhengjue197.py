"""R197 正觉寺。山门两侧折墙、门墩、北翼接檐与西南坡三格屋。"""



LABEL="正觉寺西南斜墙内三间横房"


def _west():
    # 展品三 1550..1572 / 1789..1799，门向和屋架按园内小屋统筹。
    # 择两株树间净地，随东西高差落脚，不削山尖、不动树木、寺墙与门外值房。
    r={}
    def put(x,y,z,k):
        r[x,y,z]=k
    for z in range(3367,3377):
        for x in range(3226,3241):
            for y in range(69,72):
                put(x,y,z,6538 if y<71 else (7 if x in (3226,3240)or z in(3367,3376)else 16))
    for z in range(3368,3374):
        for x in (3227,3239):
            for y in range(72,77):
                put(x,y,z,6538 if y==72 else 9216)
    posts=(3227,3231,3235,3239)
    for z in (3368,3373):
        for x in range(3228,3239):
            if x in posts:continue
            if z==3373 and abs(x-3233)<=1:
                if x!=3233:put(x,75,z,21)
                continue
            for y in range(72,76):
                k=6538 if y==72 else (21 if y==73 else 9216)
                if z==3373 and y>=74:k=9246
                if z==3368 and abs(x-3233)<=1 and y==75:k=9246
                put(x,y,z,k)
    for z in (3368,3373,3375):
        for x in posts:
            put(x,72,z,11165)
            for y in range(73,76):put(x,y,z,163)
        for x in range(3227,3240):put(x,76,z,148)
    # 伸出的两扇门板不占明间中缝。槛窗和后墙高窗为透光处理。
    for x,k in ((3232,6069),(3234,6085)):
        for y in range(72,75):put(x,y,3374,k)
    for x in posts:
        for z in range(3367,3376):
            if z not in (3368,3373,3375):put(x,76,z,150)
    for x in (3228,3238):
        for z in range(3369,3372):
            put(x,72,z,16)
            put(x,73,z,11060)
    # 石阶前接缓坡。横向留出半级落脚，再向东南借草地走到夹道。
    for x in (3232,3233,3234):
        put(x,71,3377,14010)
    for x,y,z in ((3236,70,3378),(3240,69,3378)):
        put(x,y,z,13998)
    # 小式双坡，通长脊、檩、垫背和山面依次收边。无黄瓦依据。
    for z in range(3366,3377):
        d=abs(z-3371)
        h=77+(5-d)//2
        for x in range(3225,3242):
            end=x in (3225,3241)
            if z in (3366,3376)and end:continue
            if d in (3,2,1,0):
                put(x,h-1,z,148)
            if d<=1:
                put(x,77,z,148)
            if x in posts and h>=78:
                for y in range(77,h):
                    if (x,y,z)not in r:put(x,y,z,150)
            put(x,h,z,23274 if d%2==0 or end else 23358)
            if d==0 or (end and d==2):put(x,h+1,z,23358)
    # 脊下两山实收。为免悬挑处只接斜棱，半瓦上方不再压檩。
    for x in (3227,3239):
        for z in range(3369,3374):
            for y in range(77,77+(5-abs(z-3371))//2):
                if (x,y,z) not in r:put(x,y,z,9216)
    return r

def _bank():
    # Z3367 至 3376，每行自西向东，三段为 Y69/70/71，严格保留原地形以便合并时查冲突。
    rows=[
       'dddddddd9999900 dddd99990000000 999900000000000',
       'dddddddd9999900 dddd99990000000 999900000000000',
       'ddddddddd999900 dddd99999000000 999900000000000',
       'ddddddddd999900 dddd99999000000 999900000000000',
       'ddddddddd99999g dddd99999o00000 9999g0000000000',
       'ddddddddd999990 ddddd9999000000 999990000000000',
       'ddddddddd999990 ddddd9999f00000 9999900g0000000',
       'ddddddddd999990 ddddd99990000g0 999990000000000',
       'ddddddddd999990 ddddd9999000000 999990000000000',
       'dddddddddd99990 ddddd9999900000 9999900g0000000',
    ]
    key={'0':0,'9':9,'d':10,'f':2006,'g':2005,'o':2075}
    old={(3227,72,3371):2005,(3227,72,3373):2005}
    for z,row in enumerate(rows,3367):
        for y,line in enumerate(row.split(),69):
            for x,k in enumerate(line,3226):
                old[x,y,z]=key[k]
    return old


def blocks():
    old=_bank()
    for p,n in _west().items():
        yield *p,old.get(p,0),n

    for s in (-1, 1):
        # 山门与两旁门之间的壁心已经存在。原折线逐段压到砖脚下，不拉直。
        for v, a, b in ((0,15,19),(1,19,22),(2,22,25),(3,25,28),
                        (4,28,32),(5,31,32),(2,33,33),(3,33,33),(4,33,33)):
            for u in range(a,b+1):
                yield 3316+s*u,68,3392+v,9,6538
        # 照片中低墙上下均有浅线，墙角转到门垛。色和细部按近照概括。
        for u,v in ((15,0),(16,0),(17,0),(33,2),(33,3),(33,4)):
            x,z=3316+s*u,3392+v
            if u!=15:
                yield x,70,z,7,11166
            yield x,73,z,6538,11166
        for u in (34,42):
            for z in range(3392,3395 if u==34 else 3393):
                yield 3316+s*u,70,z,9230,11166
        # 石座置于门柱外侧的实心垛内，避让阶侧原半砖。不复刻细雕。
        for u in (35,41):
            x=3316+s*u
            yield x,70,3393,7,11165
            yield x,70,3394,7,11165
            yield x,71,3394,9230,11166
            yield x,72,3394,9230,11165

        # 最上楼前东西配殿南山到亭侧高台。保留两台间的落差，
        # 山面间草槽作下沉散水。檐下并行原阶，不把槽口填成新通道。
        x0=3316+s*52
        for d in range(-6,3):
            x=x0-s*d
            yield x,68,3165,9,6538
            yield x,68,3166,9,6
            yield x,68,3167,9,6538
        # 北排南山前柱列与新起的高台檐下柱错两格。沿原挑枋两侧
        # 续作贴柱短枋，三道之间横搭。工艺推拟，下面的踏步不移位。
        for d in (2,4):
            for z in range(3165,3168):
                yield x0-s*d,77,z,0,150
        for z in (3165,3167):
            for d in range(2,6):
                if z==3167 and d==5:
                    continue
                yield x0-s*d,78,z,0,148
        for d in (2,4):
            for z in (3165,3167):
                yield x0-s*d,79,z,0,184
        yield x0-s*3,78,3166,0,148
        yield x0-s*2,78,3166,0,148
        yield x0-s*2,79,3166,0,184


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R197 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R197 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

"""R199 | 绮春园寝宫中路。仅供 studyQ/compose.py 的 lay62 末段调用。"""


def blocks():
    # 内宫门向内收扇，南口原横枋到两正柱，门顶沿既有四格深度折回。
    for x in (3821,3827):
        for z in (3056,3057,3058):
            yield x,75,z,21,150
    for x in (3820,3828):
        for y in (77,78):
            yield x,y,3055,0,184
        yield x,77,3058,0,184

    # 前殿同样按现有退入后的金柱线收横枋，不掩后檐小门，不改南窗的位置。
    posts=(3812,3819,3829,3836)
    for z in (2947,2965):
        for x in range(3805,3844):
            if x in posts or 3820<=x<=3828:
                yield x,77,z,0,184 if x in posts else 177
            if x not in posts:
                yield x,78,z,0,9225
            if 3806<=x<=3842:
                yield x,79,z,0,184 if x in posts else 183
            if 3807<=x<=3841 and x not in posts:
                yield x,80,z,0,21

    # 工字后殿。两排窗门已退至金柱，原外圈梁保留。柱头接梁，板楣随山收头。
    for z in (2893,2915):
        for x in range(3805,3844):
            yield x,78,z,0,184 if x in posts else 183
            if x not in posts:
                yield x,79,z,0,9225
            if 3806<=x<=3842:
                yield x,80,z,0,184 if x in posts else 183
            if 3807<=x<=3841 and x not in posts:
                yield x,81,z,0,21

    # 图87南檐接穿堂一排短格，表现为两侧各三扇收起。只取靠柱3/16厚。
    for x,leaf in ((3821,6085),(3827,6069)):
        for z in range(2919,2922):
            for y in range(71,74):
                yield x,y,z,0,leaf
            if z>2919:
                yield x,74,z,0,150

    # 两山原台明与廊端之间。西侧两道横枋各跨一格接柱，东侧沿套殿转角收头。
    # 挑檐均在大屋檐下，不再延长廊面、不增落地柱或封堵山面口。
    for z0 in (2891,2917):
        for z in range(z0-2,z0+3):
            if abs(z-z0)==2:
                yield 3803,74,z,0,148
            yield 3803,75,z,0,23274
    for z in (2889,2890,2891):
        yield 3845,75,z,0,23274
        yield 3845,74,z,0,150
    for z in (2890,2891):
        yield 3844,75,z,0,23274
    yield 3844,74,2891,0,148

    # 表九。东西两缝后段收在仙楼板口，西方门已有楣，东补嵌扇的上抹。
    for x in (3812,3836):
        for z in range(2894,2915):
            if z!=2904:
                yield x,78,z,0,179
        for z in range(2894,2902):
            if z not in (2897,2898):
                yield x,74,z,21,150
            elif x==3836:
                yield x,74,z,0,150
    # 东次间南面东缝。真口保留两格，靠南的实板加框、裙及绦环，禁止凿穿。
    for z in (2908,2909):
        yield 3836,75,z,0,150
    for z in (2911,2913):
        for y in range(72,76):
            yield 3836,y,z,17,178
    for z in (2895,2896,2899,2900,2906,2907,2912):
        yield 3836,72,z,17,22
    for z in (2906,2907,2912):
        yield 3836,74,z,17,179
    # 西梢板墙假方窗。保留两格见方的实心浅板，补齐竖框及上口。
    for x in (3806,3809):
        for y in (72,73):
            yield x,y,2904,21,178
    for x in range(3806,3810):
        yield x,74,2904,21,177
    # 中柱间隔断至枋底。两架照明保留，明间两侧绕行口不减。
    for x in range(3805,3844):
        if x not in posts and x not in (3821,3827):
            yield x,78,2904,0,148
    for x in (3820,3828):
        yield x,77,2904,0,177


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R199 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R199 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

"""R183 绮春园。样093-19双口、弧墙及展品三西廊外列。仅在终格按原墙柱补作。"""
# 沿用 studyP 完整状态号。11636 是本廊原有南北相连的红木栏。
AIR, GRASS, COARSE, WOOD, DARK, GRAVEL = 0, 9, 11, 16, 21, 118
CROSS, ALONG, POST = 148, 150, 184
STONE, CUT, CAP, RED_RAIL = 6538, 7, 11165, 11636
GREEN, ROCK, TILE, HALF = 10324, 20940, 23274, 23358


def blocks():
    # 北殿西北弧墙。以原砖脚逐段向下压一皮，不占门中三列和西阶。
    for z, a, b in ((2431,3396,3404),(2432,3391,3391),(2432,3404,3404),
                    (2433,3389,3391),(2434,3389,3389),(2435,3388,3389),
                    (2436,3388,3388),(2437,3387,3388),(2438,3387,3387),
                    (2439,3387,3387),(2440,3387,3387),(2441,3387,3387)):
        for x in range(a,b+1):
            yield x,68,z,GRASS,STONE
    # 收两边墙门交角，内檐下补短抱框，瓦沿还在原位。
    for x in (3392,3396):
        yield x,68,2433,GRASS,CUT
        yield x,69,2433,AIR,STONE
        for y in (70,71):
            yield x,y,2433,AIR,DARK
        yield x,72,2433,HALF if x==3392 else AIR,ALONG
    for x,z in ((3393,2431),(3395,2431),(3393,2433)):
        yield x,68,z,GRASS,CUT

    # 西穿堂南山两廊原有一列露天缝，西接顺水廊，东转后台，朝南仍分开。
    for x in (3376,3379,3382):
        yield x,74,2474,AIR,ALONG
    for x in range(3375,3383):
        yield x,75,2474,HALF if x>=3380 else AIR,HALF if x==3375 else TILE
    for x in (3377,3378,3379):
        yield x,76,2474,AIR,HALF
    for z in (2475,2476):
        for x in (3380,3381,3382):
            yield x,75,z,HALF,TILE

    # 东边一支转向扮戏房。原有两根柱脚压在草土上。
    for x,z in ((3382,2476),(3386,2475)):
        yield x,68,z,GRASS,STONE

    # 展品三 V668–694，G975 北面外凸三小格。以旧廊西沿为内线，
    # 两格干肩落披，外缘只挑半瓦，不落水桩。下檐西列四柱，东列依旧柱。
    spans=(2477,2481,2486,2492)
    for z in range(2477,2493):
        cross=z in spans
        yield 3374,67,z,{2482:ROCK,2484:GRAVEL}.get(z,GRASS),STONE
        yield 3374,68,z,AIR,STONE if cross else CUT
        yield 3374,69,z,AIR,CAP if cross else DARK
        yield 3375,68,z,{2477:6,2478:GRAVEL,2479:COARSE,2481:COARSE,2491:COARSE}.get(z,GRASS),STONE
        yield 3375,69,z,AIR,WOOD
        yield 3374,70,z,AIR,CAP if cross else RED_RAIL
        if cross:
            for y in (71,72):
                yield 3374,y,z,AIR,POST
            yield 3375,73,z,AIR,CROSS
        yield 3374,73,z,AIR,GREEN if cross else ALONG
        yield 3373,74,z,AIR,HALF
        yield 3374,74,z,AIR,TILE
        yield 3375,74,z,AIR,TILE
        if z in (2477,2492):
            yield 3375,70,z,AIR,DARK
        if z in (2481,2486,2492):
            continue
        # 保留三根承柱和北首独立一段栏，横向敞开。
        if z==2477:
            yield 3376,70,z,RED_RAIL,CAP
            for y in (71,72):
                yield 3376,y,z,AIR,POST
            yield 3376,73,z,AIR,GREEN
        else:
            yield 3376,70,z,RED_RAIL,AIR


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R183 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R183 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

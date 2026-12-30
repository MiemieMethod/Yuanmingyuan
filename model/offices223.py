"""宫门两夹道五处职用。弱证可撤换，整包按 studyQ 原状态逐格核验。"""
NAME = '宫门夹道银库、南书房与档案房、造办处与药房'
CASES = [('palace', '东夹道银库', 1455, 2650),
         ('palace', '夹道南书房与档案房', 1531, 2602),
         ('palace', '夹道南书房与档案房', 1524, 2694),
         ('palace', '西夹道造办处与药房', 1137, 2708)]

AIR, STONE, PATH, GRASS, EARTH, SPRUCE, OAK = 0, 6, 7, 9, 11, 16, 21
BRICK, WHITE, TILES, HALF, STEP = 6538, 9216, 23274, 23358, 14010
POST, BEAM, TIE, LIGHT_POST = 149, 148, 150, 163
PLANE, OPEN_L, OPEN_R, LAMP = 9246, 6085, 6069, 18363
CAP, SEAT, CUP, VAT, SHELF, PAPER = 11028, 11030, 8567, 7398, 2096, 10587
CRAFT, SILVER, DARK, HONEY = 4277, 11090, 178, 133
# 书房台面内原有的草、蕨和蒲公英。地下原土及苔面原样托底。
herbs = {(1528,2603):2005,(1529,2605):2006,(1531,2599):2005,
         (1533,2605):2005,(1535,2601):2075,(1535,2604):2005,
         (1536,2604):2005,(1537,2600):2005}


def rooms(cx, cz):
    """推拟。三间南向，用两边既有短座的尺度。中央三格通，窗间实柱。"""
    for a in range(-7, 8):
        x = cx+a
        for b in range(-3, 4):
            z = cz+b
            wall = abs(a)==7 or abs(b)==3
            mouth = b==3 and abs(a)<2
            post = abs(b)==3 and abs(a) in (2,7)
            yield x,69,z,herbs.get((x,z),AIR),BRICK if wall and not mouth else PATH
            if not wall:
                continue
            for h in range(70,75):
                if mouth:
                    if h<74:
                        if a and h<73:
                            yield x,h,z,AIR,OPEN_L if a<0 else OPEN_R
                        continue
                    k=BEAM
                elif post:
                    k=PATH if h==70 else POST
                elif abs(b)==3 and 3<=abs(a)<=6 and (b>0 or h>=72):
                    k={70:BRICK,71:SPRUCE,72:PLANE,73:PLANE,74:BEAM}[h]
                elif abs(a)==7 and b==0:
                    k=BRICK if h==70 else POST
                else:
                    k=BRICK if h<=71 else WHITE
                yield x,h,z,AIR,k
        for b in range(-3,4):
            if abs(b)==3 or abs(a) in (2,7) or b==0:
                yield x,75,cz+b,AIR,BEAM if abs(b)==3 or b==0 else TIE
        for h,w in ((76,3),(77,2),(78,1),(79,0)):
            for b in range(-w,w+1):
                if abs(b)==w:
                    k=TILES
                elif abs(a)==7:
                    k=BRICK if abs(b)==w-1 else WHITE
                elif abs(a)==2:
                    k=TIE
                elif b==0 or abs(b)==w-1:
                    k=BEAM
                else:
                    continue
                yield x,h,cz+b,AIR,k
        yield x,80,cz,AIR,HALF
    for side in (-1,1):
        for h,w in ((76,4),(77,3),(78,2),(79,1)):
            for a in range(-7,8):
                yield cx+a,h,cz+side*w,AIR,HALF
        for b in range(-3,4):
            yield cx+side*8,76+3-abs(b),cz+b,AIR,TILES
        yield cx+side*8,80,cz,AIR,HALF
        yield cx+side*2,74,cz,AIR,LAMP
    for a in (-1,0,1):
        yield cx+a,69,cz+4,AIR,STEP


def desk(x,z,ink=CUP):
    for i,k in ((-1,7727),(0,CAP),(1,7707)):
        yield x+i,70,z,AIR,k
    yield x-1,71,z,AIR,PAPER
    yield x+1,71,z,AIR,ink


def treasury():
    # 银库就南列末座。两头锁柜与验收案，阶口与中央通路均保留。
    for x in (1449,1450,1451,1458,1459,1460):
        yield x,70,2648,AIR,OAK
        yield x,71,2648,AIR,SPRUCE if x in (1450,1459) else DARK
        yield x,72,2648,AIR,SEAT
    yield 1453,74,2650,AIR,LAMP
    yield from desk(1459,2651,SILVER)
    yield 1459,71,2651,AIR,SILVER
    for z in (2650,2651):
        yield 1448,70,z,AIR,SPRUCE
        yield 1448,71,z,AIR,SEAT


def reading():
    yield from rooms(1531,2602)
    yield from desk(1531,2600)
    for x in (1525,1537):
        for z in (2600,2601,2602):
            for y,k in ((70,OAK),(71,SHELF),(72,SHELF),(73,SEAT)):
                yield x,y,z,AIR,k
    yield 1531,70,2601,AIR,SEAT
    yield 1536,70,2604,AIR,SPRUCE
    yield 1536,71,2604,AIR,CUP


def archive():
    # 南折院北墙三间两梢归档，中央已有的门、案凳与站位不改。
    for x,d in ((1516,1),(1532,-1)):
        for z in (2692,2693):
            for y,k in ((70,OAK),(71,SHELF),(72,HONEY if z==2692 else SHELF),(73,SEAT)):
                yield x,y,z,AIR,k
        for i in (1,2,3):
            yield x+i*d,70,2696,AIR,SPRUCE if i!=2 else CAP
            yield x+i*d,71,2696,AIR,PAPER if i!=3 else CUP


def west():
    # 横巷以南。两座同向，以一条短径东接原北口。
    yield from rooms(1130,2698)
    yield from rooms(1130,2717)
    for z,last in ((2704,1152),(2723,1143)):
        for x in range(1129,last+1):
            yield x,68,z,GRASS,PATH if x in (1130,1143) else EARTH
            if x<=1131:
                yield x,68,z-1,GRASS,STONE
    for x in range(1129,1143):
        yield x,68,2705,GRASS,EARTH
    for z in range(2705,2723):
        yield 1143,68,z,GRASS,EARTH
    # 造作的刨案、两张工作台及侧架，均为使用推拟。
    for i in range(-2,3):
        yield 1130+i,70,2697,AIR,CRAFT if abs(i)==2 else HONEY
    yield 1130,71,2697,AIR,SEAT
    for x in (1124,1136):
        for z in range(2696,2699):
            yield x,70,z,AIR,SPRUCE
            yield x,71,z,AIR,SEAT if z==2697 else LIGHT_POST
            if z!=2697:
                yield x,72,z,AIR,LIGHT_POST
            yield x,73,z,AIR,SPRUCE
    # 药房低柜、分药台、罐和空钵，非题名或原器复刻。
    for side in (-1,1):
        for i in range(3,7):
            x=1130+side*i
            for y,k in ((70,OAK),(71,SPRUCE),(72,HONEY),(73,SEAT)):
                yield x,y,2715,AIR,k if i%2 else (LIGHT_POST if y in (71,72) else k)
            yield x,70,2719,AIR,SPRUCE
            yield x,71,2719,AIR,CUP if i in (4,6) else PAPER
    yield from desk(1130,2716)
    yield 1124,70,2717,AIR,VAT


def blocks():
    for section in (treasury,reading,archive,west):
        yield from section()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('offices223 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('offices223 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

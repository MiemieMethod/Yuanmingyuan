"""宫前西垣对街方院与北门。仅在 studyP 各旧构件收尾后施作，状态号同冻结网格。"""

# Y001 方框、样1203西线及横路，门间柱网和收头做法为推拟。
PLANTS = {
    (1023,3006):2005, (1023,3032):2005, (1031,2983):2005,
    (1049,2984):2005, (1050,2984):2075, (1052,2982):2005,
    (1054,2979):2005, (1058,2983):2005, (1060,3065):2005,
    (1064,3065):2005, (1072,2983):2005, (1072,3065):2006,
    (1092,3065):2075, (1094,3065):2006, (1105,2968):2005,
    (1105,3033):2005, (1105,3037):2075, (1105,3040):2005,
}

def blocks():
    # 北侧原有墙的明水段、土岸两肩、跨沟板不动。西山接墙石脚只做在干地。
    for z in range(2861,2958):
        yield 1105,68,z,9,6
    for z in range(2824,2837):
        yield 1151,68,z,22388 if z in (2830,2832) else 9,6538
    for z in (2835,2836):
        yield 1150,68,z,11 if z==2835 else 9,6538

    # 横道保留七格。南续短界止于道南，四边单线。西边墨线内收以让出斜巷。
    wall = {(x,z) for x in (1023,1105) for z in range(2983,3066)}
    wall.update((x,z) for x in range(1024,1105) for z in (2983,3065))
    wall.update((1105,z) for z in range(2965,2983))
    for x,z in sorted(wall):
        if z==2983 and 1049<=x<=1059:
            continue
        pier = x in (1023,1105) and z in (2965,2983,3065) or z==2983 and x in (1048,1060)
        yield x,68,z,9,6
        yield x,69,z,PLANTS.get((x,z),0),6538
        for h in (70,71,72):
            yield x,h,z,0,6538 if pier else 9216
        yield x,73,z,0,23274 if pier else 23358

    # 北墙短框略偏西。中间直行，两次间各从院内进，山面及两侧间北面收住。
    # 基、础、柱、穿枋、檐枋、檩各面接触。门道平过，不设牌额。
    poles = (1049,1052,1056,1059)
    for x in range(1049,1060):
        for z in range(2981,2986):
            post = x in poles and z in (2981,2985)
            gable = x in (1049,1059)
            side = x in (1052,1056)
            screen = z==2981 and abs(x-1054)>2
            yield x,68,z,9,6 if gable or side else 7
            old = PLANTS.get((x,z),0)
            if post or gable or side or screen:
                yield x,69,z,old,7 if post else 6538
                for y in (70,71,72):
                    mat = 149 if post else 6538 if gable else 16 if y==70 else 163 if y==71 else 148 if screen else 150
                    yield x,y,z,0,mat
            elif old:
                yield x,69,z,old,0
            if z in (2981,2985):
                yield x,73,z,0,148
            elif x in poles:
                yield x,73,z,0,150
    for z in (2979,2980,2986,2987):
        for x in range(1053,1056):
            yield x,68,z,9,7 if z in (2980,2986) else 6
            if (x,z) in PLANTS:
                yield x,69,z,PLANTS[x,z],0

    # 一格挑出。双坡檐底连成面，坡间半板落在实瓦上，脊下逐层衬托。
    for x in range(1048,1061):
        for z in range(2980,2987):
            k = abs(z-2983)
            yield x,74,z,0,23274 if k>=2 else 16
            if k==3:
                continue
            yield x,75,z,0,23358 if k==2 else 23274
            if k<2:
                yield x,76,z,0,23358 if k else 23274
            if not k:
                yield x,77,z,0,23358

def apply(A,LOW,x0=0,z0=0):
    pending = []
    for x,y,z,old,new in blocks():
        ijk = (z-z0,y-LOW,x-x0)
        v = int(A[ijk])
        if v==new:
            continue
        if v!=old:
            raise ValueError(('宫前西垣对街方院与北门',x,y,z,v,old))
        pending.append((ijk,new))
    for ijk,v in pending:
        A[ijk]=v
    return len(pending)

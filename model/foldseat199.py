"""宫前西路南围。只收既有两座山面和向街口，无新题额。接在 passage180 等之后。"""

def blocks():
    # 西框贴南线。旧墙帽为下半砖，垫实到南枋，沿外山收两端挑头。
    for x in (755,771):
        yield x,73,2852,23358,23274
        for z in range(2847,2852):
            yield x,74,z,0,150

    # 东框两肩内退，在山面中部收墙。顺旧梁头接山面边枋与垫木。
    for x in (953,989):
        yield x,73,2845,23358,9216
        yield x,74,2845,0,6538
        for z in range(2841,2852):
            yield x,75,z,0,150
        for z in (2844,2846,2848):
            yield x,76,z,0,21
        yield x,77,2846,0,21

    # 两口方向、门框做法均承旧座推拟。门槛与原地面齐平，不拦通行。
    for x in (761,765):
        yield x,69,2853,0,11165
        yield x,69,2852,0,11165
        for y in range(70,73):
            yield x,y,2852,0,21
    for x in range(761,766):
        yield x,73,2852,0,148
    for x in (968,974):
        yield x,68,2853,9,6
        yield x,69,2853,0,11165
        for y in range(70,75):
            yield x,y,2853,0,21
    for x in range(968,975):
        yield x,75,2853,0,148


def apply(A,LOW,x0=0,z0=0):
    pending = []
    for x,y,z,old,new in blocks():
        ijk = (z-z0,y-LOW,x-x0)
        if not all(0 <= i < n for i, n in zip(ijk, A.shape)):
            raise ValueError(('西路南围两座范围不足', x,y,z))
        v = int(A[ijk])
        if v==new:
            continue
        if v!=old:
            raise ValueError(('西路南围两座',x,y,z,v,old))
        pending.append((ijk,new))
    for ijk,v in pending:
        A[ijk]=v
    return len(pending)

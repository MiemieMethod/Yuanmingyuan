"""第90景。按故宫展品三两处北凸及样097-2补小构，按旧廊两柱收角。无额。"""
def blocks():
    # 东北小框压住纵屋北端的西半侧。取四格共一屋，格线作柱网，不隔成四室。
    plants={(2529,3313):2005,(2531,3311):2006,(2533,3308):2005,
            (2535,3309):2005,(2539,3309):2006,(2539,3310):2005}
    for x in range(2528,2541):
        for z in range(3306,3317):
            u,v=x-2534,z-3311
            side=abs(u)==5
            edge=abs(v)==5 or abs(u)==6
            yield x,69,z,plants.get((x,z),0),11165 if edge else 6538
            if u in (-5,0,5) and v in (-4,0,4):
                yield x,70,z,0,11165
                for y in range(71,74):yield x,y,z,0,184
            elif abs(u)<=5 and v==-4:
                # 北槛与两扇格窗
                yield x,70,z,0,6538
                yield x,71,z,0,16
                for y in (72,73):yield x,y,z,0,9246
            elif side and not edge:
                yield x,70,z,0,150
                if v<0:
                    for y in (71,72,73):yield x,y,z,0,9216
            elif v==4 and 0<u<5:
                yield x,70,z,0,148
            if not edge:
                if v in (-4,0,4):yield x,74,z,0,148
                elif u in (-5,0,5):yield x,74,z,0,150
            d=abs(v)
            yield x,75,z,0,23358 if d==5 and not (v==5 and x>=2537) else 23274
            if d<4 or (v==4 and x>=2538):yield x,76,z,0,23358 if d==3 else 23274
            if d<2:yield x,77,z,0,23358 if d==1 else 23274
            if not d:yield x,78,z,0,23358
    for x in range(2530,2534):yield x,69,3317,0,13998

    # 错接点以步梁压在两檐间，两头落在旧北口和新南口的角柱。
    for z in (3316,3317):
        for x in range(2538,2541):
            yield x,76,z,0,23274
            if z==3317:yield x,75,z,0,23274
        yield 2539,74,z,0,150

    # 西北屋背的小凸框。檐低于旧瓦，沿檐下可绕行，保留旧山墙。
    for x in range(2464,2473):
        for z in range(3311,3316):
            u=x-2468
            yield x,69,z,0,11165 if abs(u)==4 or z==3311 else 6538
            if abs(u)==3 and z in (3312,3315):
                yield x,70,z,0,11165
                for y in range(71,74):yield x,y,z,0,184
            elif abs(u)<3 and z==3312:yield x,70,z,0,148
            if z in (3312,3315) and abs(u)<=3:yield x,74,z,0,148
            if z in (3313,3314) and u in (-3,0,3):yield x,74,z,0,150
            yield x,75,z,0,23358 if z==3311 else 23274
            if z>=3313:yield x,76,z,0,23358 if z==3313 else 23274
    for x in range(2464,2473):
        yield x,75,3316,0,23274
        yield x,76,3316,0,23274

    for z in (3313,3314):yield 2463,69,z,0,13998

    # 西折台明缺两行，东折有台无盖，补在旧檐下，东南屋瓦口降一级。
    for a,s in ((2468,-1),(2540,1)):
        for x in (a+s,a+s*2):
            for z in (3445,3446):
                if s<0:yield x,69,z,0,6538
                if x==a+s*2:yield x,74,z,0,150
                elif z==3446:yield x,74,z,0,148
                yield x,75,z,0,23274
                if z==3445 and x==a+s:yield x,76,z,0,23358
            yield x,75,3447,0,23358
        for z in (3445,3446):yield a+s*3,75,z,0,23358
        if s<0:yield a+s*3,75,3447,0,23358

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R205 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R205 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

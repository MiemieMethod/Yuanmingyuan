"""R211 正觉寺。只补同一组造像，不动原额、旧联、供案及四向步道。"""
CASES = [('qichun', '文殊亭', 3316, 3184)]


def image211(x,z):
    # 石台下层束腰仍内收。压边浅刻和台上的莲脚据旧照与图36。
    for s in (-1,1):
        for v in (-8,-6,-4,-2,0):
            yield x+4*s,73,z+v,11167,9096
        for v in (-7,-3):
            a=x+s
            # 足趾前瓣，外瓣和后瓣。四足原石青竖芯不断。
            yield a,74,z+v+1,10580,13986
            yield a+s,74,z+v,0,13986
            yield a,74,z+v-1,0,13986
            for d in (0,s):
                yield a+d,73,z+v,11167,9096
        yield x,74,z+(-7 if s<0 else -3),0,13986
        # 两侍足下仅收窄沿。坐骑侧身金边，鬃毛向耳旁回卷。
        yield x+3*s,74,z-1,0,13986
        yield x+4*s,74,z-2,0,13986
        yield x+4*s,74,z,0,13986
        for v in (-6,-4):
            yield x+2*s,77,z+v,12404,20144
        yield x+2*s,77,z-2,0,12568
        yield x+2*s,78,z-2,0,12568
        yield x+2*s,79,z-2,0,10580
        yield x+2*s,77,z-1,0,12568
        # 张口上下两沿，垂牙及转鬃。红项圈与五处铃位不挪。
        yield x+s,77,z,10574,13984
        yield x+s,78,z,0,12598
        yield x+s,76,z,0,10580
        # 九品莲台前缘错瓣，肩上披帛转卷。正觉寺旧照止于胸部。
        for v in (-5,-4):
            yield x+3*s,78,z+v,0,11102
        yield x+s,78,z-3,0,11102
        yield x+2*s,83,z-5,0,9220
        yield x+2*s,84,z-5,0,2091
        yield x+3*s,84,z-4,0,11102
        # 原十二朵团花在 z-5。背后加一层收放的焰缘，内轮绕肩上收。
        for h,d in ((79,3),(80,3),(81,4),(82,4),(83,4),(84,4),(85,4),(86,4),(87,4)):
            yield x+d*s,h,z-7,0,9220 if h%2 else 2091
            if h in (81,83,85,87):
                yield x+5*s,h,z-7,0,2091
            if h in (82,84,86):
                yield x+5*s,h,z-7,0,11102
        for h,d in ((81,3),(82,3),(83,3),(84,3),(85,2),(86,2),(87,2)):
            yield x+s*d,h,z-5,0,2091 if h!=82 else 9220
    yield x,77,z,19730,12404
    yield x,76,z,0,12598
    yield x,78,z,0,19730
    yield x,78,z-3,0,2091
    for u in (-2,0,2):
        yield x+u,73,z,11167,9096
    for u in (-1,0,1):
        yield x+u,73,z-9,11167,9096
    # 胸前璎珞中坠，头光不臆刻篆字。
    yield x,84,z-3,0,20144
    yield x,82,z-3,0,9220


def apply(A, low, ox=0, oz=0, which=None):
    changes=[]
    for j,fn in enumerate((image211,)):
        if which is not None and j!=which:
            continue
        for x,y,z,o,n in fn(*CASES[j][-2:]):
            p=z-oz,y-low,x-ox
            assert 0<=p[0]<A.shape[0] and 0<=p[1]<A.shape[1] and 0<=p[2]<A.shape[2]
            v=int(A[p])
            if v==n:
                continue
            if v!=o:
                raise ValueError(('qichun211',CASES[j][1],x,y,z,v,o,n))
            changes.append((p,n))
    for p,n in changes:
        A[p]=n
    return len(changes)

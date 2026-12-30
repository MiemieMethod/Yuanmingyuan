"""远瀛观五间房。现成五间轴网、檐端和墙脚为界，只在同高干地续石。"""

NAME = '北墙五间房'
AXES = (4185, 4193, 4200, 4208, 4215, 4223)


def cases(ox=0, oz=0):
    # 两个采集框只有空白中线相交。房中旧路与原墙中段不重写。
    return [('europe', NAME, x-ox, 511-oz) for x in (4189,4219)]


def edits():
    for sign in (-1,1):
        # 北墙两端，五间正后的基础已有。短接至两侧院翼内角对应处。
        for d in range(20,31):
            yield 4204+sign*d,68,504,9,5
        # 檐下散水平接五格既有明间来路。各间界处顺原柱石收头。
        for d in range(3,21):
            x=4204+sign*d
            yield x,68,518,9,537 if x in AXES else 5


def apply(A, low, ox=0, oz=0):
    if not (ox<=4174 and ox+A.shape[2]>4234 and oz<=504 and oz+A.shape[0]>518
            and low<=67 and low+A.shape[1]>77):
        raise ValueError('R210 requires both ends of the five-bay range')
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    changes=[]
    for x,y,z,old,new in edits():
        st=at(x,y,z)
        if st not in (old,new) or at(x,67,z)!=10:
            raise ValueError(('R210 dry base changed',x,y,z,st))
        if z==504:
            if at(x,69,z)!=5 or at(x,70,z) not in (537,11166):
                raise ValueError(('R210 wall foot',x))
        elif any(at(x,h,z) for h in (69,70,71)) or at(x,77,z)!=537 or at(x,68,517)!=new:
            raise ValueError(('R210 eave or paving',x))
        if st==old:
            changes.append((z-oz,y-low,x-ox,new))
    for z,y,x,v in changes:
        A[z,y,x]=v
    return len(changes)

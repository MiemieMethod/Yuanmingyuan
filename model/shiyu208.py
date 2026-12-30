"""大水法鱼侧雕带、观水法盆口。只在末段按冻结实格添石，绝不改喷束。"""
FISH = '大水法墙沿石鱼'
BOWL = '观水法塔旁盆树'
# 以第十五幅鹿角水法轴为基准，向外计。Z 增向南。
# i=27,28 下层就在旧花盆台沿，最后一节止于鱼外，鱼身两格不动。
RIM = ((27,608), (28,608), (29,608), (30,608), (31,608),
       (31,609), (32,609), (33,609), (33,610), (37,610))


def cases(ox=0, oz=0):
    return [('europe', name, 4204+k*r-ox, z-oz)
            for name,r,z in ((FISH,34,611),(BOWL,25,694)) for k in (-1,1)]


def edits():
    for k in (-1,1):
        for i,(r,z) in enumerate(RIM):
            x=4204+k*r
            if r>28:
                if not (k<0 and z==609 and r in (32,33)):
                    yield x,68,z,9,5
                yield x,69,z,0,11167
            # 逆阶向南挑唇，方心为雕刻节奏的缩写。向外一节落到土肩。
            yield x,70,z,0,13462 if i in (1,3,6,8) else 9096
        for r in (21,29):
            x=4204+k*r
            # 第十六幅，只添近沿两角，保留盆腹花心及正中横唇。
            for d in (-1,1):
                yield x+d,73,693,0,13984


def apply(A, low, ox=0, oz=0):
    if not (ox<=4167 and ox+A.shape[2]>4241 and oz<=608 and oz+A.shape[0]>694
            and low<=68 and low+A.shape[1]>74):
        raise ValueError('R208 requires both rims and both pedestals')
    def index(x,y,z):
        return z-oz,y-low,x-ox
    pending=[]
    for x,y,z,old,new in edits():
        p=index(x,y,z)
        before=int(A[p])
        if before not in (old,new):
            raise ValueError(('R208 conflict',x,y,z,old,before))
        if before==old:
            pending.append((p,new))
    for k in (-1,1):
        for r,z in RIM:
            if A[index(4204+k*r,69 if r<=28 else 68,z)] not in (
                    (11167,) if r<=28 else (22388,11) if k<0 and z==609 and r in (32,33) else (9,5)):
                raise ValueError(('R208 sill',k,r,z))
        for r in (21,29):
            if A[index(4204+k*r,72,693)]!=9096:
                raise ValueError(('R208 pedestal',k,r))
    for p,new in pending:
        A[p]=new
    return len(pending)

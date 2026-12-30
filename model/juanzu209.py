"""第十八、十九幅。沿双柱内卷补近面，沿东门两端瓶托补座脚与同高铺边。"""
PAIR = '线法山西麓夹道石柱'
GATE = '螺蛳牌楼'
# From the axis z=648, in each wing's own outward direction.
FOOT = ((4597,17), (4598,17), (4597,18), (4595,20), (4596,20))
CHEEK = ((4597,19), (4595,21), (4596,21))
BAND = ((4596,17), (4596,18), (4596,19), (4595,19), (4594,19),
        (4594,20), (4594,21), (4594,22), (4595,22), (4595,23), (4596,23))
JOIN = (4595,18)


def cases(ox=0, oz=0):
    return [('europe', PAIR, 4403-ox, 648-oz)] + [
        ('europe', GATE, 4596-ox, 648+k*20-oz) for k in (-1,1)]


def edits():
    for k in (-1,1):
        # 双柱卷端朝巷心，仅取内侧一角，靠树篱的一角仍空，卷下不作横槛。
        yield 4402,70,648+3*k,0,13986
        for x,r in FOOT+CHEEK:
            yield x,68,648+k*r,9,5
        for x,r in CHEEK:
            yield x,69,648+k*r,0,13986
        # 在两处瓶托的外弧落砖。最靠路的一侧齐地，保持第332线脚高。
        yield JOIN[0],68,648+k*JOIN[1],9,11167
        for i,(x,r) in enumerate(BAND):
            yield x,68,648+k*r,9,(11167 if i%2==0 else 5)


def apply(A, low, ox=0, oz=0):
    if not (ox<=4402 and ox+A.shape[2]>4598 and oz<=625 and oz+A.shape[0]>671
            and low<=67 and low+A.shape[1]>71):
        raise ValueError('R209 requires both posts and both wings')
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    todo=[]
    for x,y,z,old,new in edits():
        before=at(x,y,z)
        if before not in (old,new):
            raise ValueError(('R209 conflict',x,y,z,old,before))
        if before==old:
            todo.append((z-oz,y-low,x-ox,new))
    for k in (-1,1):
        if (at(4402,69,648+3*k),at(4403,70,648+3*k),
            at(4595,69,648+20*k)) != (5,13462 if k<0 else 13482,11167):
            raise ValueError(('R209 post',k))
        if any(at(x,67,648+k*r)!=10 for x,r in FOOT+CHEEK+BAND+(JOIN,)):
            raise ValueError(('R209 ground',k))
    for z,y,x,new in todo:
        A[z,y,x]=new
    return len(todo)

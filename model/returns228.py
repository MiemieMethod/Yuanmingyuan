"""远瀛观南面两次券外，转入梢间的相对窗面。R228，studyQ。"""
NAME='远瀛观'
SIDES=(-1,1)


def cases(ox=0,oz=0):
    # 以两扇内折窗的中点取样，登记仍为原殿。
    return [('europe',NAME,4204-ox,565-oz)]


def edits():
    for side in SIDES:
        u,v,w=(4204+side*k for k in (12,13,14))
        # 窗下心板、两边卷脚。上带不碰铜出水口，收在窗两边的小柱上。
        for y in (75,86):
            yield u,y,565,0,13482
            yield u,y,566,0,9096
            yield u,y,567,0,13462
        for z in (564,568):
            yield u,86,z,0,13984
            for y in (75,76,84,85):
                yield v,y,z,11166,537 if y in (75,85) else 9096
        # 两门外凹角。以墙内浅壁柱接檐，不另占一列落地。
        for y in range(75,86):
            yield w,y,562,11166,537 if y in (75,85) else 9096 if y in (76,83,84) else 9098
        yield v,83,562,0,13502 if side<0 else 13522
        yield v,84,562,0,9096
        yield v,85,562,0,537


def apply(A,low,ox=0,oz=0):
    if not (ox<=4190 and ox+A.shape[2]>4218 and oz<=561 and
            oz+A.shape[0]>568 and low<=74 and low+A.shape[1]>87):
        raise ValueError('R228 bounds')
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    todo=[]
    for x,y,z,k,new in edits():
        here=get(x,y,z)
        if here==k:
            todo.append((x,y,z,new))
        elif here!=new:
            raise ValueError(('R228 occupied',x,y,z,here))
    for side in SIDES:
        u,v,w=(4204+side*k for k in (12,13,14))
        if not (get(w,74,562) and get(w,86,562)==11167 and get(v,86,562)==11167):
            raise ValueError('R228 corner')
        for z in (565,566,567):
            if not (get(u,76,z)==13986 and get(u,74,z)==11167 and get(v,86,z)==537):
                raise ValueError(('R228 sill',u,z))
        if get(u,87,567)!=21919:
            raise ValueError('R228 outlet')
    for x,y,z,new in todo:
        A[z-oz,y-low,x-ox]=new
    return len(todo)

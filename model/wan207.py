"""方河东北肘与东沟南端。仅补槽内石帮，保留墙脚及全部原地表水界。"""
NAME = '方河北岸转东侧沟'
# X、Z、冻结底 Y67、原顶 Y68、改顶。北段每个折点沿原石顶下收一格。
BEND = ((4961,593,1,1,7), (4962,591,1,1,7), (4963,594,1,6,7),
        (4964,592,20940,1,7), (4964,595,1,1,7), (4965,593,1,6,11165),
        (4966,594,20940,1,7), (4967,595,1,1,11165),
        (4968,597,1,1,1))  # 412号过路石原位保留
BACK = ((4961,594),(4962,590),(4963,595),(4964,591),(4965,592),
        (4966,593),(4967,594),(4968,595),(4969,597))
# 南端与原双线宽相应，留墙前一字横收，墙外曲带另核。
END = ((4966,713,1,7),(4969,713,6,7),
       (4966,714,9,7),(4967,714,9,11165),(4968,714,9,11165),(4969,714,9,7))


def cases(ox=0, oz=0):
    return [('europe', NAME, x-ox, z-oz) for x,z in ((4964,593),(4967,713))]


def edits():
    for x,z,old,cap,new in BEND:
        yield x,67,z,old,80
        if cap != new:
            yield x,68,z,cap,new
    for x,z in BACK + ((4966,714),(4969,714)):
        yield x,66,z,10,6
        yield x,67,z,10,1
    for x,z,cap,new in END:
        yield x,68,z,cap,new


def apply(A, low, ox=0, oz=0):
    if not (ox<=4960 and ox+A.shape[2]>4969 and oz<=590 and oz+A.shape[0]>715
            and low<=66 and low+A.shape[1]>69):
        raise ValueError('R207 requires both east gutter ends')
    def index(x,y,z):
        return z-oz,y-low,x-ox
    pending=[]
    for x,y,z,old,new in edits():
        p=index(x,y,z)
        before=int(A[p])
        if before not in (old,new):
            raise ValueError(('R207 conflict',x,y,z,old,before))
        if before==old:
            pending.append((p,new))
    for x,z,_,cap,new in BEND:
        if A[index(x,68,z)] not in (cap,new) or A[index(x,66,z)]!=6:
            raise ValueError(('R207 uncovered elbow',x,z))
    for x in (4967,4968):
        if A[index(x,67,713)]!=80 or A[index(x,67,714)]!=1:
            raise ValueError(('R207 south gutter change',x))
    for p,new in pending:
        A[p]=new
    return len(pending)

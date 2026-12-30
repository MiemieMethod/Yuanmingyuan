"""绿油门西北小门。占地避让后补回路心两端各两排，原地面等高换材。"""

# Z1810、1811、1821、1822，东西次序。9 草、11 砂土、22388 苔藓块。
_BEFORE = (
    (1810, (9,22388,9,9,9,9,9,9,9)),
    (1811, (22388,11,9,9,9,22388,9,22388,9)),
    (1821, (9,9,9,9,9,9,9,9,9)),
    (1822, (22388,9,9,9,9,9,9,11,9)),
)
# 与 _green_returns127 的门坪相接，6 安山岩收边、118 砂砾居中。
_PATCH = tuple((x,z,before,6 if x in (3348,3356) else 118)
               for z,row in _BEFORE for x,before in enumerate(row,3348))


def apply(A, low, ox=0, oz=0):
    """A[z-oz,y-low,x-ox]。整组核查后再写，重复运行不改格。"""
    if not (0<=3348-ox<=3356-ox<A.shape[2] and 0<=1809-oz<=1823-oz<A.shape[0]
            and 0<=67-low<=71-low<A.shape[1]):
        raise ValueError('R173 需含完整横门南北接路')
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    pending=[]
    for x,z,before,after in _PATCH:
        if at(x,67,z)!=10 or any(at(x,y,z) for y in (69,70,71)):
            raise ValueError(('R173 接路土基或净空不合',x,z))
        if at(x,68,z)==before:
            pending.append((x,z,after))
        elif at(x,68,z)!=after:
            raise ValueError(('R173 待合路面有异',x,z,at(x,68,z)))
        if any(at(x,68,j)!=after for j in (1812,1820)) or any(
                at(x,68,j) not in (1,6,7,6538,11165) for j in (1809,1823)):
            raise ValueError(('R173 旧石路或门坪改变',x,z))
    if len(pending) not in (0,len(_PATCH)):
        raise ValueError('R173 接路部分写入，请先核对')
    for x,z,after in pending:
        A[z-oz,68-low,x-ox]=after
    return len(pending)

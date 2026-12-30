"""方河东阶两肩。把原有倒角压顶接成同高的折线。"""
NAME='方河东端两岸树行与沿石'
NORTH=((4959,601,5),(4960,602,537))
SOUTH=((4959,695,11165),(4960,694,5),(4963,688,11167),(4963,691,6542))
def cases(ox=0,oz=0):
    return [('europe',NAME,4959-ox,z-oz)for z in (601,694)]
def edits():
    return [(x,69,z,0,13986)for x,z,_ in NORTH+SOUTH]
def apply(A,low,ox=0,oz=0):
    if not (ox<=4958 and ox+A.shape[2]>4964 and oz<=600 and oz+A.shape[0]>696 and low<=68 and low+A.shape[1]>70):
        raise ValueError('R229 bounds')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    todo=[]
    for x,z,k in NORTH+SOUTH:
        if get(x,68,z)!=k or get(x,70,z)!=0 or get(x,69,z) not in (0,13986):
            raise ValueError(('R229 occupied',x,z))
        if not get(x,69,z):todo.append((x,z))
    for x,z in todo:A[z-oz,69-low,x-ox]=13986
    return len(todo)

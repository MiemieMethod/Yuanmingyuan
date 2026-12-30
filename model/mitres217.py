"""R217 · relief at each mitre of the octagon, facing the hillside."""
NAME = '山顶八角亭'
# The two strips flanking the visible western face and its lateral returns,
# then the four corresponding details at the rear. No edits to paving or bands.
SPOTS = ((-9,-5),(-9,5),(-5,-9),(-5,9),(5,-9),(5,9),(9,-5),(9,5))
# A short drop below the frieze. Leave Y93..95 free over every plinth.
COURSE = (13984,9096,537)


def cases(ox=0, oz=0):
    return [('europe', NAME, 4476-ox, 648-oz)]


def edits():
    for u, v in SPOTS:
        du,dv=(0,-v//abs(v)) if abs(u)==9 else (-u//abs(u),0)
        for y in (94,95,96):
            yield 4476+u+du, y, 648+v+dv, 537, 9098
        for y, k in enumerate(COURSE,96):
            yield 4476+u, y, 648+v, 0, k


def apply(A, low, ox=0, oz=0):
    if not (ox<=4466 and ox+A.shape[2]>4486 and oz<=638
            and oz+A.shape[0]>658 and low<=91 and low+A.shape[1]>100):
        raise ValueError('R217 bounds')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    for u,v in SPOTS:
        x,z=4476+u,648+v
        if [get(x,y,z) for y in (91,92,99,100)] != [11167,5,9096,537]:
            raise ValueError(('R217 seat or frieze',x,z))
        if any(get(x,y,z) for y in range(93,96)):
            raise ValueError(('R217 plinth',x,z))
        # Require a full backing on both returns, never a diagonal attachment.
        for dx,dz in ((-u//abs(u),0),(0,-v//abs(v))):
            profile=[get(x+dx,y,z+dz) for y in range(93,99)]
            if profile not in ([11167]+[9098]*5,[9096]+[537]*5,[9096]+[9098]*3+[537]*2):
                raise ValueError(('R217 backing',x,z,profile))

    todo=[]
    for x,y,z,old,new in edits():
        have=get(x,y,z)
        if have==old:
            todo.append((x,y,z,new))
        elif have!=new:
            raise ValueError(('R217 occupied',x,y,z,have))
    for x,y,z,new in todo:
        A[z-oz,y-low,x-ox]=new
    return len(todo)


def lay62(A, low, fresh62, ox=0, oz=0):
    """Use the edge62-objects format for the high work above the Y87 capture limit."""
    zone, name, x0, z0 = cases(ox, oz)[0]
    pane = A[z0-15:z0+16,94-low:99-low,x0-15:x0+16]
    if pane.shape != (31,5,31):
        raise ValueError('R217 pane')
    before = pane.copy()
    count = apply(A,low,ox,oz)
    if count:
        rows = []
        for dz,dy,dx in zip(*(pane!=before).nonzero()):
            rows.append([x0+int(dx)-15,94+int(dy),z0+int(dz)-15,
                         int(before[dz,dy,dx]),int(pane[dz,dy,dx])])
        assert len(rows) == count
        fresh62.append([zone,name,rows])
    return count

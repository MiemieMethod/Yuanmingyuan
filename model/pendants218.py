"""R218. Yuan Ying Guan, hanging leaves on the wall and the two plinths."""
NAME = '南面三券与花柱'
SIDES = (-1, 1)


def cases(ox=0, oz=0):
    return [('europe', NAME, 4204-ox, 562-oz)]


def edits():
    for side in SIDES:
        # Small stone bosses stand for the pendants, not a second full-depth column.
        x = 4204 + 5*side
        yield x, 83, 561, 9098, 9096
        for y in range(80, 84):
            yield x, y, 562, 0, 5759
        # Preserve the recess below the lip on each end of the lion plinth.
        # A full core stops the rear undercut becoming a transverse sight hole.
        centre = 4204 + 6*side
        for x in range(centre-1, centre+2):
            yield x, 76, 565, 0, 11167 if x==centre else 13482
            yield x, 76, 569, 0, 13462


def apply(A, low, ox=0, oz=0):
    if not (ox<=4193 and ox+A.shape[2]>4215 and oz<=560
            and oz+A.shape[0]>570 and low<=74 and low+A.shape[1]>85):
        raise ValueError('R218 bounds')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    todo=[]
    for x,y,z,old,new in edits():
        have=get(x,y,z)
        if have==old:
            todo.append((x,y,z,new))
        elif have!=new:
            raise ValueError(('R218 occupied',x,y,z,have))
    for side in SIDES:
        x = 4204 + 5*side
        if [get(x,h,561) for h in range(80,85)] not in (
                [9098]*4+[9096], [9098]*3+[9096]*2):
            raise ValueError(('R218 pilaster',x))
        if get(4204+11*side,76,562)!=5759:
            raise ValueError('R218 south face')
        for y in range(77,86):
            if get(x+side,y,562)!=0:
                raise ValueError(('R218 gap',x+side,y))
        for u in range(x+side-1,x+side+2):
            for z,dz in ((565,1),(569,-1)):
                if (get(u,75,z),get(u,76,z+dz),get(u,77,z))!=(5,537,9096):
                    raise ValueError(('R218 plinth',u,z))
    for x,y,z,new in todo:
        A[z-oz,y-low,x-ox]=new
    return len(todo)

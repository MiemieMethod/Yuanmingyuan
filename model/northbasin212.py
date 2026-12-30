"""第78景。仅在北庭既有池底及圆栏投影处收边，保留喷口、树和铺路。"""
NAME = '北面八角池与圆井'


def cases(ox=0, oz=0):
    # 三片记录窗按东西分开。圆内中心仍按 G794 登记。
    return [('europe', NAME, x-ox, 608-oz) for x in (3978,4012,4046)]


def edits():
    # 对井的内直边，各七格水面和两斜角之间的九格池帮。
    for sign in (-1,1):
        cx=4012+sign*34
        for dz in range(-4,5):
            z=608+dz
            yield cx-sign*(7 if abs(dz)==4 else 8),68,z,5,537
            if abs(dz)<=3:yield cx-sign*7,68,z,5,80
    # 样094-4 图57北列圆栏两耳外展。保留球顶与三带，补末弧四个收头。
    for sign in (-1,1):
        for dz in (-3,3):
            yield 4012+sign*7,68,608+dz,537,11167
            yield 4012+sign*7,69,608+dz,0,13980


def apply(A, low, ox=0, oz=0):
    def at(x,y,z):
        if not(ox <= x < ox+A.shape[2] and oz <= z < oz+A.shape[0] and low <= y < low+A.shape[1]):
            raise ValueError('R212 requires both northern pools and roundel')
        return int(A[z-oz,y-low,x-ox])

    pending=[]
    for x,y,z,before,after in edits():
        got=at(x,y,z)
        if got not in (before,after):
            raise ValueError(('R212 changed context',x,y,z,got))
        if got==before:
            pending.append((z-oz,y-low,x-ox,after))
    for s in (-1,1):
        u=4012+27*s
        # 旧池底、池中相邻水和唇石都在，才可以将压入的一列还水。
        for z in range(605,612):
            if (at(u,67,z),at(u,69,z),at(u+s,68,z),at(u-s,67,z),at(u-s,69,z))!=(10323,0,80,537,13986):
                raise ValueError(('R212 pool',u,z))
        for z in (604,612):
            if (at(u,67,z),at(u,69,z))!=(537,13986):
                raise ValueError(('R212 turn',u,z))
        for dz in (-2,2):
            if at(4012+8*s,69,608+dz)!=13980 or at(4012+7*s,69,608+dz) not in (13512,13532):
                raise ValueError(('R212 wing',s,dz))
    for z,y,x,k in pending:
        A[z,y,x]=k
    return len(pending)

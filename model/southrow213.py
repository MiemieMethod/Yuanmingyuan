"""万花阵南门内外两重剪树。同阵内原有两盘缩写，保留门槛、墙身、梢头与过道。"""
NAME = '万花阵'
XS = (3443, 3458, 3473, 3488, 3512, 3527, 3542, 3557)
INNER = (3449, 3461, 3474, 3487, 3511, 3524, 3537, 3550)
FORMER = (3454, 3468, 3482, 3518, 3532, 3546)
TREE = (9096, 11616, 262, 11616, 290)
COPING = (11102, 0, 0, 0, 0)


def cases(ox=0, oz=0):
    return [('europe', NAME, x - ox, 545 - oz) for x in (3449, 3481, 3519, 3551)]


def rows():
    # 图五以树干止于哪一重压顶分排。第二道原按通用植点取三株，改为两端各留一格。
    for x in FORMER:
        yield x, 540, TREE, COPING
    for z, columns in ((540, INNER), (545, XS)):
        for x in columns:
            yield x, z, COPING, TREE


def edits():
    for x, z, old, new in rows():
        for i, (a, b) in enumerate(zip(old, new)):
            yield x, 71+i, z, a, b


def apply(A, low, ox=0, oz=0):
    if not (ox <= 3442 and ox+A.shape[2] > 3558 and oz <= 539 and oz+A.shape[0] > 546
            and low <= 69 and low+A.shape[1] > 76):
        raise ValueError('R213 needs both sides of the south entrance')

    def column(x, z, y, end):
        return tuple(map(int, A[z-oz, y-low:end-low, x-ox]))

    pending=[]
    for x, z, old, new in rows():
        if column(x,z,69,71) not in ((6538,536),(6538,9096),(6538,11166),(5,537)):
            raise ValueError(('R213 wall',x,z))
        if column(x,z,76,77)!=(0,) or any(column(x+d,z,71,72)==(0,) for d in (-1,1)):
            raise ValueError(('R213 end',x,z))
        got=column(x,z,71,76)
        if got==new:
            continue
        if got!=old:
            raise ValueError(('R213 occupied',x,z,got))
        pending.append((x,z,new))

    for x,z,new in pending:
        A[z-oz,71-low:76-low,x-ox]=new
    return len(TREE)*len(pending)

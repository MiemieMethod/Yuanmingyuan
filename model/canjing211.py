"""湖东线法画。按铜版第二十幅望东右列的遮叠，仅在南四、南五的旧墙内收笔。"""
NAME = '湖东线法画'


def cases(ox=0, oz=0):
    return [('europe', NAME, 5019-ox, 669-oz)]


def edits():
    # 南四两头，保留原小钮、卷端、七窗和三座顶窗。侧面上翻的亮边收在既有瓦厚内。
    for z in (663,679):
        for i in range(3):
            for j in range(3):
                if j<=i:
                    yield 5013+i,81+j,z,23274,11167 if i==j else 537
    # 南五暗山面第三排窗的上缘，从横栏上半格露出。铁条后的实体衬底一直存在。
    for z in (660,662,664):
        yield 5026,72,z,9224,9216
    # 栏栅一直挡到转面小券前。原两柱间的暗色短梃仍留在栏中，
    # 紧靠强制透视的亮墙，背面与转面同列，西面不出挑。
    for z in range(666,672):
        if z in (666,667,669,670):
            yield 5025,70,z,11167 if z%2==0 else 537,6745
            yield 5025,71,z,0 if z%2==0 else 537,6745
        elif z==671:
            for y in (70,71):
                yield 5025,y,z,537,5
        yield 5025,72,z,21 if z==668 else 0 if z%2==0 else 537,14010
    # 亮面前两窗，原最右通长暗窗改作小楼短券与上窗。左沿背光，右沿受光。
    for z in (666,668):
        yield 5025,74,z,11167 if z==666 else 537,9223
        yield 5025,75,z,0,9216
    for z,st in ((669,13382),(671,13402)):
        yield 5025,74,z,537,st
        yield 5025,77,z,537,11166
    yield 5025,73,669,537,9224
    yield 5025,76,669,537,9224
    yield 5025,74,670,11167,0
    yield 5025,75,670,0,9216
    yield 5025,76,670,0,9223
    yield 5025,77,670,0,11166


def apply(A, low, ox=0, oz=0):
    def at(x,y,z):
        if not (ox<=x<ox+A.shape[2] and oz<=z<oz+A.shape[0] and low<=y<low+A.shape[1]):
            raise ValueError('R211 requires both south panels')
        return int(A[z-oz,y-low,x-ox])
    changes=[]
    for x,y,z,old,new in edits():
        k=at(x,y,z)
        if k not in (old,new):
            raise ValueError(('R211 unexpected state',x,y,z,k))
        if k==old:
            changes.append((z-oz,y-low,x-ox,new))
    for z in range(659,672):
        if any(not at(5026,y,z) for y in range(69,78)) or at(5024,71,z):
            raise ValueError(('R211 backing or lane',z))
    for z,y,x,new in changes:
        A[z,y,x]=new
    return len(changes)

"""湖东线法画北五。只校西面七格和转面三格，使用 studyP 的最终方块号。"""
def cases(ox=0, oz=0):
    # 取局部记录窗的中心。保留 G814 物点和落脚。
    return [('europe', '湖东线法画', 5026-ox, 634-oz)]


def edits():
    S, P, C, L, W = 11166, 9098, 9096, 9224, 9216
    # 从方河东望，数组从北向南读。方门的后衬也要移到凹口之后。
    for y in range(69,76):
        if y==75:
            a=[C,S,C,S,C,S,C]
        elif y==74:
            a=[P,0,P,S,L,S,P]
        elif y==73:
            a=[P,0,P,13382,L,13402,P]
        else:
            a=[P,{69:S,70:13980}.get(y,0),P,L,L,L,P]
        b=[{13382:13402,13402:13382}.get(k,k) for k in reversed(a)]
        if y==75:
            b[5]=536   # 小门上的卷花简记一格
        for z,(old,new) in enumerate(zip(a,b),631):
            if old!=new:
                yield 5025,y,z,old,new
        if 70<=y<=74:
            shade=9225 if y==74 else 9223
            yield 5026,y,632,shade,S
            yield 5026,y,636,S,shade

    # 只改最前一层的山花与高钮，柱顶三小钮仍从原横枋起。
    # 17298 连北，17370 连东，17262 独立。北端与邻段相接。
    top=[
        ([17316,6543,17406,13412,W,13392,17262],
         [17298,13412,W,13392,17370,0,17262]),
        ([11102,11120,11102,W,17406,11120,11102],
         [11102,0,C,0,11102,0,11102]),
        ([0,0,11120,6543,11102,0,0],
         [0,0,17262,0,0,0,0]),
        ([0,0,0,11120,0,0,0],
         [0,0,11102,0,0,0,0])]
    for y,(a,b) in enumerate(top,77):
        for z,(old,new) in enumerate(zip(a,b),631):
            if old!=new:
                yield 5025,y,z,old,new

    # 铜版第二十幅靠街侧的转面。暗色小门封底，双框压在原有檐线内。
    for y in range(69,73):
        yield 5027,y,637,S,9223
    yield 5027,73,637,S,537
    for x in range(5026,5029):
        yield x,74,637,S,5
        yield x,75,637,S,537
        yield x,76,637,S if x==5026 else W,S if x==5027 else C


def apply(A, low, ox=0, oz=0):
    rows=[]
    for x,y,z,k,h in edits():
        p=(z-oz,y-low,x-ox)
        if any(i<0 or i>=n for i,n in zip(p,A.shape)):
            raise IndexError((x,y,z))
        v=int(A[p])
        if v not in (k,h):
            raise ValueError(('湖东线法画北五底稿变化',x,y,z,k,v))
        if v!=h:
            rows.append((p,h))
    for p,h in rows:
        A[p]=h
    return len(rows)

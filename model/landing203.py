"""G781 · 仅收月台两端及两肩的斜框。方块号用第66版 studyP。"""


def cases(ox=0, oz=0):
    return [('europe', '阵北三间房与月台', 3500-ox, 383-oz)]


def edits():
    # 337-146号北楼前凸约占总宽的三成。图221两端均出转台约两格。
    # 既有中央七格仍在 Z396 下，左右端石朝南各多伸一格。
    for side in (-1, 1):
        x = 3500 + 4*side
        yield x,68,396,6542,5
        yield x,69,396,13472,11167
        yield x,69,397,0,13472
        for k in (2,3,4):
            yield 3500+k*side,68,397,6542,5 if k==4 else 11166

        # 第五幅两端短栏以内，直框向斜框转折。只作靠转角的一截。
        # 保持栏柱和踏面；向北的倒置半阶在外侧留出阴影，里半承压。
        for k in (8,9,10,11):
            x = 3500 + k*side
            yield x,70,395,11166,11167
            for y in range(71,64+k):
                yield x,y,395,11166,11167 if k==8 else 537
            yield x,64+k,395,11166,11167 if k==8 else 13382


def apply(A, low, ox=0, oz=0):
    rows=[]
    for x,y,z,k,h in edits():
        p=(z-oz,y-low,x-ox)
        if any(i<0 or i>=n for i,n in zip(p,A.shape)):
            raise IndexError((x,y,z))
        v=int(A[p])
        if v not in (k,h):
            raise ValueError(('R203 北楼月台底稿变化',x,y,z,k,v))
        if v!=h:
            rows.append((p,h))
    for p,h in rows:
        A[p]=h
    return len(rows)

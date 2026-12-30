"""R202 西蓄水楼北引水。只补东侧弯头与外岸散石，冻结坐标按 X、Y、Z 读。"""


def cases(ox=0, oz=0):
    # 仅为 lay62 的记录窗，原物点和站位不移。
    return [('europe', '西蓄水楼内岸取水阶', 3439-ox, 566-oz)]


def edits():
    # Y014 图03，第四幅的左岸在实地为东岸。自西板桥南肩向西，
    # 绕过 X3442 原芦草一格再顺弯南收。以下各柱由水线 Y65 往上。
    d, g, a, s, c, h = 10, 9, 6, 1, 14, 13998
    for x,z,before,after in (
        (3446,560,(d,d,g,0),(s,a,a,h)),
        (3445,560,(d,d,g,0),(a,s,c,h)),
        (3444,560,(d,d),(s,a)),
        (3443,560,(d,g,0),(c,s,h)),
        (3443,561,(d,d),(s,a)),
        (3442,561,(d,g,0),(a,c,h)),
        (3441,561,(d,),(a,)),
        (3441,560,(d,g),(a,c)),
        (3440,560,(d,g,0),(s,a,h)),
        (3439,560,(d,d),(a,s)),
        (3438,560,(d,d,11),(s,a,c)),
        (3437,560,(d,d,d,g),(a,s,c,h)),
    ):
        for y,(u,v) in enumerate(zip(before,after),65):
            yield x,y,z,u,v
    # 斜岸原石仅棱接，补在干侧，石冠随相邻旧石的高低收。
    for x,z,cap in ((3436,561,h),(3435,563,c),(3434,565,a),
                    (3433,567,h),(3432,570,c),(3431,573,a)):
        for y,(u,v) in enumerate(zip((d,d,d,g),(a,s,c,cap)),65):
            yield x,y,z,u,v


def apply(A, low, ox=0, oz=0):
    rows=[]
    for x,y,z,k,h in edits():
        p=(z-oz,y-low,x-ox)
        if any(i<0 or i>=n for i,n in zip(p,A.shape)):
            raise IndexError((x,y,z))
        v=int(A[p])
        if v not in (k,h):
            raise ValueError(('R202 引水东岸底稿变化',x,y,z,k,v))
        if v!=h:
            rows.append((p,h))
    for p,h in rows:
        A[p]=h
    return len(rows)

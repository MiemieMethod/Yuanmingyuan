"""R231。檐下竖联、梯回栏、分层戏额与神龛雕木。只在 studyQ 既有构架上落位。"""
CASES=[('west','西穿堂',1889,1292),('west','清音阁',1932,1334),('west','文源阁',1476,744),
       ('north','安佑宫神龛雕龙示段',342,473)]


def labels():
    # 寿台原位保号，额文由 zones/west.py 原生成点修订。这里只追加北向中、上两额。
    return [[1932,85,1318,['','蓬閬咸韺','','']],
            [1932,94,1322,['','清音閣','','']]]


def edits231(only=None):
    if only not in (None,294,295,333,"niche"):raise ValueError(only)
    if only in (None,294):
        # 北壁至原横栏两端。旧格只打开相接的一位连接，保留高度、材质及位置。
        for x in (1880,1902):
            for z in range(1289,1292):
                yield x,78,z,0,11604
            yield x,78,1292,0,11616-8-(16 if x==1880 else 1)
        yield 1881,78,1292,11600,11599
        yield 1901,78,1292,11615,11599
    if only in (None,295):
        for x,y,z,_ in labels():
            yield x,y,z,0,4811
    if only in (None,333):
        # 南檐与内柱各一对，背面贴原柱，联首取一格。保留屏后原物及前次屏联位置。
        for x in (1473,1483):
            for z,top in ((759,76),(751,75)):
                for y in range(72,top+1):
                    yield x,y,z,0,9220 if y==top else 19730

    if only in (None,'niche'):
        # 龙身长有多档，龙头另计。两龛各示一段，不推总数、原长和朝向。
        for x,d in ((340,1),(351,-1)):
            for k,v in enumerate((11066,22,11058,22,11066,9220),-3):
                yield x+d*k,81,473,0,v
            yield x+2*d,80,473,0,11058


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    def key(x,y,z):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R231 window',x,y,z))
        return k
    supports=[]
    if only in (None,294):
        for x in (1880,1902):
            supports.append((x,78,1288,21))
            supports.extend((x,77,z,16)for z in range(1289,1293))
    if only in (None,295):
        supports.extend([(1932,77,1318,4811),(1932,77,1319,19730),
                         (1932,85,1319,19730),(1932,94,1323,19730)])
    if only in (None,333):
        for x in (1473,1483):
            for z,top,block in [(758,76,184),(750,75,178)]:
                supports.extend((x,y,z,block) for y in range(72,top+1))
    if only in (None,'niche'):
        supports.extend((x,81,472,148) for x in (*range(337,343),*range(349,355)))
    for x,y,z,n in supports:
        if int(A[key(x,y,z)])!=n:raise ValueError(('R231 support',x,y,z,n))
    pending=[]
    for x,y,z,old,new in edits231(only):
        k=key(x,y,z)
        if undo:old,new=new,old
        if int(A[k])!=old:raise ValueError(('R231 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    # lay62 的半开上限是 88，额在 94。上额由已验旧值的同一写表补捕，名随原卡。
    first=len(fresh62)
    windows=[CASES[0],(*CASES[1][:2],1932,1321),(*CASES[2][:2],1478,752),CASES[3]]
    n=lay62(windows,work)
    rows=fresh62[first:]
    if [tuple(v[:2])for v in rows]!=[v[:2]for v in CASES]:raise ValueError('R231 groups')
    rows[1][2].extend(list(v) for v in edits231(295) if v[1]>=88)
    if n!=44 or sorted(tuple(t) for row in rows for t in row[2])!=sorted(edits231()):
        raise ValueError('R231 capture')
    return n

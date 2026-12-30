"""绮春园展诗应律。只接原柱网与隔扇，不改仙楼、台口及题额。"""

def blocks():
    # 样093-19。桥东穿堂，南山两口和桥旁柱脚统一按原台明相邻础石收脚。
    for x,z in ((3374,2471),(3375,2473),(3379,2473),(3382,2473)):
        yield x,70,z,184,11165
    for x,z in ((3374,2471),(3374,2455),(3382,2455),(3374,2473),(3382,2473)):
        yield x,75,z,9225,184
    # 样088-9-1及表十。后檐、前金柱西侧和前檐东侧的支摘窗分上下扇。
    # 借尽间现成的横材标高。保留西次、梢两处下层透格。
    inner=(9246,9246,16,9246,9246)
    east=((3425,inner),(3431,(9246,9246,16)))
    for z,rows in (
        (2434,((3407,(16,9246,9246)),(3411,inner))+east),
        (2443,((3407,(11615,9247,9246)),(3411,(9246,9262,11616,9247,9246)))),
        (2446,east)
    ):
        for x,w in rows:
            for j,old in enumerate(w):
                yield x+j,74,z,old,148
    # 明间正中不下压。两边收住原有悬格，改两端栅条靠柱连接状态。
    for x in (3417,3423):
        yield x,77,2443,0,21
    for x,k in ((3418,11592),(3422,11607)):
        yield x,77,2443,k,11591
        yield x,76,2443,0,11058
    # 东尽间罩头收木。两尽间分柱线上接枋，保留东部既有灯座和横梯。
    yield 3435,76,2443,0,148
    yield 3435,77,2443,0,16
    for x in (3406,3434):
        for z in (2435,2444,2445):
            yield x,79,z,0,150
    yield 3406,79,2436,0,150
    for x,z0 in ((3406,2437),(3434,2438)):
        for z in range(z0,2443):
            yield x,79,z,0,150

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R193 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R193 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

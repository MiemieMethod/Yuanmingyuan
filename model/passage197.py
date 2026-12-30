"""G1616 依晚图保留三间。只接现有门阶下口和失承的檐檩，式样推拟。"""
def plan():
    for z in range(1376,1379):
        # 两级石踏下埋脚，外接现成三格宽步面，原脚高不变。
        for x in (93,94,95,96):
            yield x,69,z,9,(6538 if x<95 else 7 if z==1377 else 6)
    # 沿两侧原墙顶纵梁压檐。留两山实砌，原瓦与封山不替换。
    for z in range(1368,1387):
        if z in (1369,1385):continue
        for x,y in ((86,77),(92,77),(88,78),(90,78),(89,78)):
            yield x,y,z,0,150
    for z in (1374,1380):
        for x in (88,89,90):
            yield x,77,z,0,148

def apply(A,low,ox=0,oz=0):
    def idx(x,y,z):
        t=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(t,A.shape)):raise ValueError(('西垣三间越界',x,y,z))
        return t
    for x,y,z,v in ((93,71,1377,7160),(94,70,1377,7160),(97,69,1377,1),
                    (86,76,1377,150),(92,76,1377,150),(89,76,1374,148),(89,76,1380,148),
                    (89,78,1369,9224),(89,78,1385,9224),(89,79,1377,23274)):
        if int(A[idx(x,y,z)])!=v:raise ValueError(('三间原物',x,y,z,v))
    pending=[];done=0
    for x,y,z,v,w in plan():
        a=idx(x,y,z)
        value=int(A[a])
        if value==w:done+=1
        elif value==v:pending.append((a,w))
        else:raise ValueError(('西垣三间前态',x,y,z,value,v))
    if pending and done:raise ValueError('西垣三间局部已改')
    for pos,w in pending:A[pos]=w
    return len(pending)

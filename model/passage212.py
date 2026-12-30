"""柳岸北堍原路缺段。只换干地表材，保留石路、树、地畦及过水。"""
CASES212=(('north','柳岸南北桥',1302,589),
          ('north','柳岸南北桥',1319,618))

def _paving212():
    # 田路向东南切入石径。先顺两侧旧尖头，西缓收，再转到东缘。
    for x,z0,z1 in ((1301,575,600),(1302,575,603),(1306,605,621),(1307,607,618)):
        for z in range(z0,z1+1):
            yield x,68,z,9,118 if (x*5+z*7)%13 in (0,1,3,9) else 11
    # 北堍东行。X1312 Z628 柳干由北绕，过树后才折东南，接回既有土面。
    for x0,x1,z0,z1 in ((1306,1313,626,627),(1314,1316,626,628),
                         (1317,1319,627,629),(1320,1322,628,629),
                         (1323,1324,628,630),(1325,1330,629,630),
                         (1331,1333,629,631)):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                yield x,68,z,9,118 if (x*5+z*7)%13 in (0,1,3,9) else 11

DELTA212=tuple(_paving212())

def apply(A,LOW,X=0,Z=0):
    def key(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('柳岸转路越界',x,y,z))
        return k
    todo=[]
    for x,y,z,b,v in DELTA212:
        k=key(x,y,z)
        if int(A[key(x,67,z)])!=10 or any(int(A[key(x,h,z)])!=0 for h in (69,70)):
            raise ValueError(('柳岸路基或净空变化',x,z))
        t=int(A[k])
        if t==b:todo.append((k,v))
        elif t!=v:raise ValueError(('柳岸草面异态',x,y,z,t,b))
    if todo and len(todo)!=len(DELTA212):raise ValueError('柳岸混合前态')
    for k,v in todo:A[k]=v
    return len(todo)

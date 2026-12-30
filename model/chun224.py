"""R224 天心水面殿南双短跨。坐标按旧铺面与相向水头选取，材、跨、深为可撤换推拟。
Y65 已有水一格不减。两头自然床照旧，先前过路高程和内侧石面不动。
"""
NAMES = ('天心水面殿西南短桥','天心水面殿东南短桥')
CASES = [('qichun',NAMES[0],3457,2836),('qichun',NAMES[1],3510,2838)]


def plan(A, low, ox=0, oz=0):
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    delta = {}
    def put(x,y,z,t):
        b = get(x,y,z)
        if b == t:
            return
        if (x,y,z) in delta or b not in (0,1,6,9,10,11,118,20940,22388):
            raise ValueError(('R224 旧物',x,y,z,b,t))
        delta[x,y,z] = (b,t)

    # 西桥南侧借原折步多让一列。东桥沿原宽道，两桥侧梁收于岸石。
    for mid, south in ((3457,2839),(3510,2840)):
        for x in range(mid-2,mid+3):
            for z in range(2832,south+2):
                if get(x,65,z)==80 and (z<2834 or z>south):
                    continue
                put(x,65,z,80)
                put(x,66,z,0)
                if z<2834 or z>south:
                    put(x,67,z,0)
                    continue
                # 枕梁下通空一层，内侧承旧铺，沿口压半高木缘。
                edge=z in (2834,south)
                put(x,67,z,148 if edge or z==2837 else 0)
                if edge:
                    if get(x,68,z)!=6:  # 旧边石原位压在侧梁上
                        put(x,68,z,148)
                    put(x,69,z,11060)
                elif get(x,68,z) not in (6,6538):
                    put(x,68,z,16)
        for x in (mid-3,mid+3):
            for z in range(2834,south+1):
                for y in range(65,68):
                    put(x,y,z,1 if y==65 else 6)
                if z in (2834,south) and get(x,68,z) not in (6,6538):
                    put(x,68,z,6)
    return sorted([x,y,z,b,t] for (x,y,z),(b,t) in delta.items())


def apply(A,low,ox=0,oz=0):
    from hashlib import sha256
    import numpy as np
    rows=plan(A,low,ox,oz)
    if not rows:
        return 0
    if sha256(np.asarray(rows,dtype='<i4').tobytes()).hexdigest()!='7bb9aa4b7afa3b73669c0728b3ee3c9d34a79746ce90b962a8126881caf36196':
        raise ValueError('R224 天心水面原格或合入顺序有异，核 cells.json')
    for x,y,z,b,t in rows:
        A[z-oz,y-low,x-ox]=t
    return len(rows)

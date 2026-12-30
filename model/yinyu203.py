"""绮春园第100景，R203。北山廊旁一格，东两屋柱枋。仅在最终网格叠入。"""
def blocks():
    # 吟玉轩北山东侧，向游廊开，留旧板门及山脚不动。
    for z in range(2449,2454):
        for x in range(3472,3476):
            edge=z in (2449,2453) or x==3475
            if z!=2453 or x==3475:
                yield x,69,z,0,6538 if edge else 16
                if edge: yield x,70,z,0,11165
            if edge:
                post=x==3475 and z in (2449,2453)
                for y in range(71,74):
                    yield x,y,z,0,184 if post else 9216
            if z in (2449,2451,2453):yield x,74,z,0,148
            elif x==3475:yield x,74,z,0,150
            yield x,75,z,23358 if x==3472 else 0,23274
            if z in (2450,2451,2452):yield x,76,z,0,23274 if z==2451 else 23358
        yield 3476,75,z,0,23358
    for x in range(3473,3476):yield x,75,2448,0,23358
    for x in (3467,3471):
        yield x,70,2449,0,11165
        for y in range(71,74):yield x,y,2449,0,184
    for x in range(3468,3471):yield x,74,2449,0,148
    for y in range(70,74):yield 3471,y,2452,0,21
    for z in (2450,2451):yield 3471,73,z,0,11058
    # 三间北内檐及折廊。门口下留净空。
    for x in range(3455,3470):
        if x not in (3459,3465):yield x,75,2429,0,148
    yield 3470,74,2436,0,150
    for x,z in ((3472,2437),(3474,2442)):yield x,74,z,23358,23274
    yield 3474,73,2442,0,148
    # 五间北出三格，随主屋柱网落中间两缝。
    for x in (3489,3495):
        yield x,69,2430,0,11165
        for y in range(70,74):yield x,y,2430,0,184
        for z in range(2431,2435):yield x,74,z,0,150
    for x in range(3486,3499):
        yield x,74,2430,21,148
        yield x,75,2433,0,148
    for x in (3486,3498):yield x,75,2434,0,21
    yield 3480,75,2444,0,21

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R203 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R203 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

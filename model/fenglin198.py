"""第103景凤麟洲。对第67版实格补北檐台、折墙脚与短桥栏端。"""
def blocks():
    # 展品3北檐矩形按三间面宽比缩。北边收平，半级台面，旧七格阶石不覆盖。
    for z in range(2377,2384):
        for x in range(3931,3942):
            yield x,68,z,9,11165 if z==2377 or z==2378 and abs(x-3936)==5 else 6538
            if 2378<=z<=2382 and not (z==2378 and abs(x-3936)==5) and (z!=2382 or abs(x-3936)>=4):
                edge=abs(x-3936)>=4 or z==2378
                yield x,69,z,2006 if (x,z)==(3937,2378) else 0,11090 if edge else 14010
    # 南院白墙及券脚，折东到套殿山下，西回头接旧廊。院门净洞及原地坪不动。
    for a,b,z in ((3923,3925,2402),(3923,3931,2420),(3941,3948,2420),(3923,3923,2421),(3947,3947,2404)):
        for x in range(a,b+1):
            yield x,68,z,9,6538
    for z in range(2404,2420):
        yield 3948,68,z,9,6538
    for x in (3931,3941):
        for z in (2419,2421):
            yield x,68,z,9,11165
    # 墙外散水随转角收束，仍留草径和旧路的高差。
    for x in (*range(3924,3931),*range(3942,3949)):
        yield x,68,2421,9,6
    for z in range(2404,2422):
        yield 3949,68,z,9,6
    # 两侧既有石带在栏头各出二格低肩，岸内压脚。不向水面伸台或改木桥。
    for x0,z0,s in ((3955,2424,-1),(3973,2426,1)):
        for z in (z0-2,z0+2):
            for i in range(1,5):
                x=x0+s*i
                if i!=1 or s<0:
                    yield x,67,z,10,6
                if i<=2:
                    yield x,69,z,0,11090
        for z in range(z0-1,z0+2):
            yield x0+s,67,z,10,6538




def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R198 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R198 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

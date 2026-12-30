"""绮春园西渠山嘴与东邻小院。第67版分区候选，网格最终层。"""


def blocks():
    # 西渠折岸旧踏带，保留东西两股和最低一层卵石，仅补缺的两个半级。
    for y,z,old,new in ((68,3685,0,13998),(67,3687,0,13968),
                        (67,3684,10,6),(66,3685,10,20940),(66,3686,10,6),
                        (65,3687,10,20940),(65,3688,10,6)):
        yield 2400,y,z,old,new
    # 周廊中段有高差处试用短横栏。两头敞开，前后檐及后壁均不移。
    for sign in (-1,1):
        a=2400+8*sign
        b=2400+5*sign
        for z in range(3664,3671):
            yield a,70,z,0,11444
            yield a,68,z,9,20940
            yield b,68,z,9,6538
        for z in (3663,3671):
            for d in (6,7):
                yield 2400+d*sign,77,z,0,183
        yield b,78,3667,0,184
    # 东邻小院前后两排柱脚。只改已建院墙的底皮，南门整石不换。
    for x in (2440,2445,2449,2455,2459,2464):
        for z in (3657,3667):
            yield x,68,z,9,6538
    for x in (2439,2465):
        for z in range(3656,3679):
            yield x,68,z,9,20940
    for x in range(2440,2465):
        yield x,68,3656,9,20940
    for x in range(2439,2466):
        if abs(x-2452)>2:
            yield x,68,3679,9,20940
    # 三格旧踏跺不改，阶侧收帮与门柱脚的形制均推拟。
    for x in (2450,2454):
        for z in (3668,3678,3680):
            yield x,68,z,9,6
            yield x,69,z,0,14010


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R186 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R186 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

"""R187 西堤北边门、纵房与前后台沿。只改冻底已有设施，不设额。"""


def blocks():
    # G2001 样099-1的短框向东，试将东面木挑檐放宽一格。
    # 墙线、开口、原门枕和中脊不动。上下相贴，北不越过原柱。
    for z in range(3054,3058):
        yield 2661,72,z,0,9945 if z in (3054,3057) else 11058
        yield 2661,73,z,0,23358
    for z in (3053,3058):
        yield 2659,73,z,23358,23274
        for x in (2658,2660):
            yield x,68,z,9,20940
    # 连原砖脚至房山，避开墙角水路。台沿东、西两侧各收一级。
    for z in range(3053,3060):
        yield 2659,67,z,10,20940
    for x in (2657,2662):
        yield x,68,3058,9,6
        yield x,69,3058,0,14010

    # G1145 三间纵房，两侧悬檐各三段，补托木接原挑头。
    # 两次间以横梁、短柱接原脊下纵木，明间中部保持敞开。
    for x in (2655,2663):
        for z in (3062,3063,3067,3068,3069,3073,3074):
            yield x,75,z,0,150
    for z in (3062,3074):
        for x in (2658,2659,2660):
            yield x,75,z,0,162
        yield 2659,76,z,0,163
    # 外台边下草皮、窗槛与内列支座下补托石。保留旧柱网和东西五格原阶。
    for x in (2655,2663):
        for z in range(3059,3078):
            yield x,68,z,9,20940
    for x in (2657,2661):
        for z in (3061,3062,3063,3064,3072,3073,3074,3075):
            yield x,68,z,9,6538
    for x in range(2656,2663):
        yield x,68,3077,9,20940
    # 两檐台边到南肩，保留台南旧路和南北山墙。
    for x in (2655,2663):
        yield x,68,3078,9,6
        yield x,69,3078,0,14010


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R187 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R187 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

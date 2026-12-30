"""R192  惠圃南院。补旧廊的南面两档和东西落地，不改水道、不挂旧水门额。"""

def blocks():
    # 院南弧墙接西廊和东折。沿老柱距，按图所示亮间取两档上亮。
    # 南面西梢靠墙一档留出入，北面保留敞廊。上亮位置和框料均推拟。
    for a,b in ((3315,3320),(3320,3326)):
        for x in range(a+1,b):
            yield x,72,2486,0,(184 if x==3323 else 9246)
            yield x,73,2486,0,183
    # 西边落地的半踏在檐滴之内，保留墙脚与柱顶旧接头。
    for x in (3313,3314):
        yield x,69,2487,0,14010
    for x in range(3318,3327):
        yield x,68,2486,9,6538
    # 弧墙东头与末柱外侧原差一整格。仅转角加一枚踏石，外侧接沿岸路。
    yield 3349,69,2485,0,14010
    for x,z in ((3349,2485),(3350,2485),(3349,2486),(3350,2486)):
        yield x,68,z,9,6
    for x,z in ((3349,2484),(3350,2484),(3346,2486),(3347,2486),(3348,2486)):
        yield x,68,z,9,6538
    # 门限与两梢柱脚连续。门宽不变，止于原墙，不顺岸增铺。
    for x in (3332,3333,3338,3339):
        yield x,68,2497,9,11165 if x in (3333,3338) else 6538

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R192 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R192 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

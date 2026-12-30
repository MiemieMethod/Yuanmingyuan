"""绮春园西外院到六方亭，R195。studyQ 末段，常量为该版完整状态号。"""
def blocks():
    # 图86北后排西侧小口。只拆两列中段，柱根留石，原瓦不断。
    for z in range(2832,2836):
        for y in range(70,73):
            yield 3684,y,z,9216,163 if z in (2832,2835) else 0
        yield 3684,73,z,23274,150
    for z in (2833,2834):
        yield 3684,69,z,6538,0
        for x in range(3683,3686):
            yield x,68,z,9,11165 if x==3684 else 6
    # 小房隔缝，落在北榻和南案之间。原通宽2，不隔死。
    for x in (3721,3722):
        yield x,74,2860,0,148
        yield x,73,2860,0,11058
    # 小房南侧门上收边，顶口与原额枋齐，原门柱、地平不动。
    for z in (2868,2869,2870):
        yield 3718,73,z,21,150
    for z in (2868,2870):
        yield 3718,72,z,0,11058
    # 镜绿亭西三间后缘，南北两折绕回。以坡为台，半砌的院界不占原坡顶步面。
    for z in range(2922,2941):
        opening=2930<=z<=2932
        yield 3696,69,z,9,11165 if opening else 6538
        if opening:
            yield 3697,68,z,9,6
            yield 3697,69,z,0,14010
        else:
            yield 3696,70,z,0,13998
    for z in (2922,2940):
        for x in range(3697,3701):
            yield x,68,z,9,6538
            yield x,69,z,0,13998
    # 西檐明间留原窗和两侧既有夹口。台明差一级，接半踏。
    for z in range(2929,2934):
        yield 3700,68,z,9,6
        yield 3700,69,z,0,14010
    # 踏下旧南肩，顺草坎落级，不削原坡。
    for x in (3695,3696):
        yield x,68,2943,9,6
        yield x,69,2943,0,13998
    # 西房南山至横房隔墙的接线。收在旧砖路两侧，只接勒脚，不压通道。
    for z in (*range(2942,2946),*range(2949,2955)):
        yield 3710,68,z,9,6538
        yield 3710,69,z,0,13998
    # 值房北山的台明高出草脚一格。留在横房南踏转角，不另开门。
    for x in (3690,3691):
        yield x,68,2972,9,6
        yield x,69,2972,0,13998
    # 长排台明西边窄脚，顺山脚缺口落一踏。保留西侧山尾的所有原土石与斜路。
    yield 3689,68,2994,9,6
    yield 3689,69,2994,0,13998
    # 图86横三间及山内三排。按分划合到原柱缝，只做上隔，不另派居住功能。
    for x in (3685,3691):
        for z in range(2954,2961):
            yield x,74,z,0,150
            yield x,73,z,0,21 if abs(z-2957)>=2 else 11058
            if abs(z-2957)==3:
                yield x,72,z,0,11058
    for z,x0,x1 in ((2986,3691,3699),(2992,3706,3712),(3014,3707,3713)):
        for x in range(x0+1,x1):
            yield x,74,z,0,148
            yield x,73,z,0,21 if x in (x0+1,x1-1) else 11058
            if x in (x0+1,x1-1):
                yield x,72,z,0,11058
    # 长排南端末格内短分笔。按内缝作上方分隔，避旧案几及中路。
    for z in range(2993,2998):
        yield 3695,74,z,0,150
        yield 3695,73,z,0,11058

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R195 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R195 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)

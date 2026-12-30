"""西南门外斜路至宫前横路。studyM 的 street160 之后执行，独立小窗亦可。
承用既有路头。故宫书00005462校横街折向，南支沿模型旧口，材料、宽度和弯率推拟。
"""
# XZ。首点沿用 palace.track 的旧端。末端压到既有横石路，已铺面不覆。
TURN=((1040,2897),(1045,2902),(1053,2912),(1063,2925),
      (1067,2937),(1072,2949),(1077,2957),(1082,2961))
SOIL=(11,118,6542)
PAVE=(1,6,7,6538,11165)
# 原位、就近同高草肩、冻结植物状态。只移本段路幅中实际遇到的十五株。
TRANSPLANT=(
    (1063,2920,1064,2918,2005),
    (1064,2921,1066,2921,2005),
    (1062,2922,1065,2919,2005),
    (1067,2926,1069,2926,2006),
    (1064,2927,1068,2924,2006),
    (1061,2929,1059,2930,2006),
    (1067,2934,1071,2933,2005),
    (1069,2936,1072,2936,2005),
    (1068,2937,1072,2935,2005),
    (1067,2938,1062,2938,2078),
    (1064,2939,1062,2939,2006),
    (1073,2946,1076,2945,2005),
    (1070,2948,1067,2950,2005),
    (1075,2952,1079,2951,2075),
    (1074,2953,1070,2956,2006),
)


def apply(A, low, ox=0, oz=0):
    if not (ox<=689 and oz<=2881 and ox+A.shape[2]>1085 and oz+A.shape[0]>2964
            and low<=65 and low+A.shape[1]>71):
        raise ValueError('西南门斜路与横街切片不足')
    edits={}
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    def change(x,y,z,to):
        if at(x,y,z)!=to:
            edits[z-oz,y-low,x-ox]=to
    def need(test,x,z):
        if not test:
            raise ValueError(('西南门斜路地表冲突',x,z))

    # 东沟木桥两端板下。西沟同式干台各两列，东沟现只一列石枕。
    # 向路各添一列，止于端板，窄水、上层桥板和 street160 六处接缝均保留。
    for x,d in ((690,1),(702,-1)):
        for z in range(2881,2888):
            need(at(x,66,z)==10 and at(x,67,z) in (9,11,6)
                 and at(x,68,z)==(148 if z in (2881,2887) else 16)
                 and at(x+d,67,z)==6 and at(x+2*d,65,z)==80,x,z)
            change(x,67,z,6)

    # 南支旧路与后铺横街只差两排。顺旧土径稍向西错肩，不在图上旧丁口再分支。
    for x in (996,997,998):
        need(at(x,68,2899) in SOIL and at(x,68,2902) in (12372,118),x,2900)
    for z,left in ((2899,994),(2900,994),(2901,996)):
        for x in range(left,996 if z==2899 else 999):
            value=6542 if 996<=x<=997 else (118 if x==994 or z==2901 else 11)
            need(at(x,68,z) in (9,value) and at(x,67,z)==10 and at(x,69,z)==0,x,z)
            change(x,68,z,value)

    # 按七格土路的旧端逐段转到横石路北缘。落地前校核两端和坡肩。
    need(at(1040,68,2897) in SOIL and at(1082,68,2961) in PAVE,1040,2897)
    band=set()
    for (a,c),(b,d) in zip(TURN,TURN[1:]):
        n=max(b-a,d-c)
        for j in range(n+1):
            u=a+round((b-a)*j/n)
            v=c+round((d-c)*j/n)
            band.update((u+i,v+k) for i in range(-3,4) for k in range(-3,4)
                        if i*i+k*k<=10)
    plants={(x,z):k for x,z,u,v,k in TRANSPLANT}
    for x,z in sorted(band):
        orig=at(x,68,z)
        need(at(x,67,z)==10 and at(x,69,z) in (0,plants.get((x,z),0))
             and at(x,70,z)==at(x,71,z)==0,x,z)
        if orig in PAVE and z>=2957:
            continue
        if orig in SOIL and z<=2900:
            continue
        s=((x*73856093)^(z*19349663)^((x+z)*83492791>>5))%19
        value=11 if s<5 else 118 if s<8 else 6542
        need(orig in (9,value),x,z)
        change(x,68,z,value)
        change(x,69,z,0)
    for x,z,u,v,k in TRANSPLANT:
        need((x,z) in band and (u,v) not in band and at(u,68,v)==9
             and at(u,70,v)==at(u,71,v)==0 and (at(x,69,z),at(u,69,v)) in ((k,0),(0,k)),u,v)
        change(u,69,v,k)
    for pos,v in edits.items():
        A[pos]=v
    return len(edits)

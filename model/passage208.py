"""第68版　绮春园西爽村宫门东冈夹口。只用现有干岸，留住西面五列原路和旧墙洞。"""
NAME208='西爽村宫门东冈夹口'
CASES208=[('enclosure',NAME208,2316,2608)]

def _changes208():
    # 前态为 studyQ 实格。原纵向道路在 2605 以前东缘至 X2315，此后收一列。
    # 有两处相邻小框。西边墙洞保持原状，东边只表现窄冈之间的短过口。
    out={}
    def set1(x,y,z,before,after):
        if before==after:return
        if (x,y,z) in out:raise ValueError('重复写入夹口')
        out[x,y,z]=(before,after)
    stone,rough,flat,tuff,moss,half=1,6,7,20940,22388,13998
    # 两侧山脚压地。用原坡土作底，北山朝水收两级，南山向南回收。
    for z,x,h,old,cap in (
        (2601,2316,67,1,moss),(2602,2316,68,14,tuff),
        (2603,2316,69,moss,stone),(2603,2317,67,tuff,moss),
        (2604,2316,69,14,moss),(2605,2316,70,6,tuff),
        (2611,2315,69,9,moss),
        (2612,2315,68,9,rough),
        (2613,2315,67,9,moss)):
        if old in (9,moss):set1(x,66,z,old,10)
        for y in range(67,h+1):
            set1(x,y,z,0,cap if y==h else (stone,tuff,rough)[(x+y+z)%3])
    # 东西过口，石脚和两层浅压顶。无扇无额。两块门肩均承压顶。
    for x in (2315,2316):
        for z in (2606,2610):
            set1(x,66,z,moss if (x,z)==(2316,2610) else 9,stone)
            for y in range(67,71):
                set1(x,y,z,0,flat if y in (67,70) else rough)
        for z in range(2606,2611):
            set1(x,71,z,0,stone if z in (2606,2610)else rough)
            set1(x,72,z,0,half if z in (2606,2610)else tuff)
    # 与路的 15/16 高地径相接。门槛外走水西侧原低滩。
    for z,foot in enumerate((9,118,moss),2607):
        set1(2315,66,z,9,rough)
        set1(2315,67,z,0,half)
        set1(2316,66,z,foot,flat)
    # 退回东角门原石坪，保留 X2310、2311 两条老步线。三排对步，不动水缘。
    for z,b in enumerate((6,9,9),2615):
        set1(2314,67,z,9,rough)
        set1(2314,68,z,0,half)
        set1(2315,67,z,9,flat)
        set1(2316,66,z,b,rough)
        set1(2316,67,z,0,half)
    return tuple((*k,*u) for k,u in sorted(out.items()))
DELTA208=_changes208()

def apply(A,LOW,X=0,Z=0):
    seen=[int(A[z-Z,y-LOW,x-X]) for x,y,z,b,v in DELTA208]
    if all(n==v for n,(*_,v) in zip(seen,DELTA208)):return 0
    for n,(x,y,z,b,v) in zip(seen,DELTA208):
        if n!=b:raise ValueError((NAME208,x,y,z,b,n))
    for x,y,z,b,v in DELTA208:A[z-Z,y-LOW,x-X]=v
    return len(DELTA208)

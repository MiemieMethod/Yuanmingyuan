"""studyQ 北垣外东斜水上弯。下口不再造桥。R210/hydro 独立末段。"""
NAME='武圣祠北垣外两水交口与双跨'
# 不重叠的原 lay62 记录窗。北界为土，不将新水柱放至 Z0。
CASES=[('enclosure',NAME,x,15)for x in (2649,2680,2711,2742,2773,2804)]
CASES.append(('enclosure',NAME,2773,46))

# 上弯西侧小水与南侧大水之间是陆肩。大水保留原逐列收分。
HEAD=((2642,6,7),(2646,5,8),(2655,5,9),(2664,6,10),(2677,6,11),
      (2695,7,12),(2711,6,11),(2720,5,11),(2736,5,10),(2746,5,10),
      (2752,6,10),(2758,6,10),(2766,5,10),(2774,4,9),(2783,4,9),
      (2788,4,11),(2790,5,13),(2792,5,17),(2794,6,20),(2797,8,22),
      (2800,10,22),(2802,14,22),(2804,18,22),(2807,21,22),(2809,22,22))
def banks(x):
    for (i,u,v),(j,r,s)in zip(HEAD,HEAD[1:]):
        if i<=x<=j:
            k=(x-i)/(j-i)
            return round(u+(r-u)*k),round(v+(s-v)*k)
    raise ValueError(x)

def plan(A,low,ox=0,oz=0):
    if ox>2634 or oz>0 or low>62 or A.shape[0]+oz<62 or A.shape[2]+ox<2817:
        raise ValueError('R210 须含全窗')
    def at(x,y,z):return int(A[z-oz,y-low,x-ox])
    shape={}
    def p(x,y,z,b):shape[x,y,z]=b
    reach={(x,z)for x in range(2642,2810)for z in range(banks(x)[0],banks(x)[1]+1)}
    lip=set()
    for x,z in reach:
        # 只接到主河第一湿格。深槽两层，边滩一层。
        if at(x,65,z)==80:continue
        deep=x>=2649 and all((x+i,z+j)in reach or at(x+i,65,z+j)==80
                            for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
        y=63 if deep else 64
        p(x,y,z,(10,10,5798,5798,118,10,112,118,5798,1,118)[(x//4+z//3+x*z%3)%11])
        for h in range(y+1,66):p(x,h,z,80)
        for h in range(66,70):p(x,h,z,0)
        for i,j in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+i,z+j)not in reach:lip.add((x+i,z+j))
    for x,z in lip:
        if at(x,65,z)==80 or (2751<=x<=2759 and 4<=z<=12):continue
        if at(x,66,z)==10:
            p(x,66,z,9)
            for y in range(67,70):p(x,y,z,0)
    # 北畦土肩顺水收两级，不削穿两跨间的顶埂。
    for x,z in lip:
        if not (2675<=x<=2798) or 2751<=x<=2759:continue
        for u,v in ((x,z-1),(x,z+1),(x+1,z),(x-1,z)):
            if (u,v) in lip or (u,v)in reach or v in (13,14):continue
            if at(u,68,v)==9:
                p(u,67,v,9);p(u,68,v,0);p(u,69,v,0)
    # 西北短渡。北埂低一格，过渡到夹地时升半阶两次。
    for x in range(2753,2758):
        for z in range(4,13):
            edge=x in (2753,2757)
            if z in (4,5,11,12):
                for y in range(64 if z in (5,11)else 66,67):p(x,y,z,14 if y<66 else 6)
            p(x,67,z,150 if edge and 5<=z<=11 else 16 if 6<=z<=10 else 6)
            p(x,68,z,(6 if z in (4,12)else 11060) if edge else 13998 if z==12 else 0)
            p(x,69,z,0)
    # 东南跨在斜水将尽处，顺已有宽断面。边梁端压石，梁下不置水中石墩。
    for x in range(2778,2785):
        off=abs(x-2781)
        for z in range(15,50):
            reachEnd=min(z-15,49-z)
            if off==3 and reachEnd<4:continue
            if off==2 and reachEnd<2:continue
            if not 23<=z<=41:
                if z in (22,42):
                    for y in range(64,68):p(x,y,z,6 if y==67 else 14)
                else:
                    for y in range(66,68):
                        if at(x,y,z)in (0,9,2005,2006,2075,2085,2088):p(x,y,z,118 if y==66 else 11)
            beam=off==3 and 22<=z<=42
            if beam:p(x,67,z,150)
            p(x,68,z,150 if beam else 16 if 23<=z<=41 else 6 if 20<=z<=44 else 11)
            p(x,69,z,6 if off==3 and z in (21,43) else 11060 if beam else 0)
    # 西来草脊下水头，再沿北埂上一级。只收已有高差。
    for x in (2635,):
        for y,z in ((68,25),(67,12)):
            p(x,y-1,z,118);p(x,y,z,13998)
    p(2692,66,3,118);p(2692,67,3,13998)
    return {k:(at(*k),v)for k,v in shape.items() if at(*k)!=v}
def apply(A,low,ox=0,oz=0):
    p=plan(A,low,ox,oz)
    if not p:return 0
    from hashlib import sha256
    import numpy as np
    diff=np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t) in p.items()),dtype='<i4')
    if sha256(diff.tobytes()).hexdigest()!='2f597d7ed3064270c5a7e43dbf5f4ceee0e3c57de73aa591222d9cb0192b0ccc':
        raise ValueError(('R210 studyQ',len(p)))
    for (x,y,z),(_,t) in p.items():A[z-oz,y-low,x-ox]=t
    return len(p)

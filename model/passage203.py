"""运料门外西侧折界。R203 只续一线，南端接 gate148，北端止于图中分界。
地势由 studyP 沿墙逐列取定，首层砖随地，接旧墙处沿原檐高。
"""
NAME203='运料门外西侧折界'
SPINE203=((1960,3012),(2008,3012),(2008,3123),(2031,3123),(2031,3170),(2027,3170),(2027,3174),(2023,3174),(2023,3178),(2019,3178),(2019,3183))
# 从西北截点数起，地表 Y 的变点由装配复读表生成。
LEVEL203={0:63,2:64,19:65,35:66,52:67,101:66,110:67,124:68,191:67,204:66,218:65,234:64}
GRASS203={38,65,105,110,140,154,167,191}
FERN203={96,112,126,158,173}

def spine203():
    pts=[]
    for (x,z),(i,j) in zip(SPINE203,SPINE203[1:]):
        while (x,z)!=(i,j):
            pts.append((x,z))
            x+=(i>x)-(i<x)
            z+=(j>z)-(j<z)
    pts.append(SPINE203[-1])
    return pts


# 沿墙高差转接，每处一对半级。与墙一同撤除时由 cells.json 按前态恢复。
SHOES203=((2023,65,3171),(2027,66,3158),(2028,67,3145),(2003,67,3062),
          (2027,68,3132),(2010,67,3072),(2033,65,3172),(2033,68,3132),
          (2033,67,3145),(2033,66,3159))


def delta203():
    pts=spine203()
    side={(x+i,z+j) for x,z in pts for i in (-1,0,1) for j in (-1,0,1)}-set(pts)
    for n,(x,z) in enumerate(pts):
        if n in LEVEL203:
            h=LEVEL203[n]
        # 草面及下方一层土换砖基，砖脚上出一层。上端与南方旧檐同高。
        for y in range(h-1,75):
            if y<h:old=10
            elif y==h:old=9
            elif y==h+1 and n in GRASS203:old=2005
            elif y==h+1 and n in FERN203:old=2006
            elif (x,y,z)==(2019,72,3183):old=23356
            else:old=0
            if y<=h+1:new=6538
            elif y<=71:new=9224
            else:new=(7,23274,23769)[y-72]
            yield x,y,z,old,new
    for x,z in sorted(side):
        # 旧墙及两侧已有瓦，紧贴即可。
        if z<3183:
            yield x,72,z,0,23356


    for x,y,z in SHOES203:
        for i in (x,x+1):
            yield i,y-1,z,9,6
            yield i,y,z,0,13998


def cases203():
    # 同一物的互斥采差窗，不用于命名或设站。
    panels={((x-1959)//31,(z-3011)//31) for x,y,z,b,v in delta203()}
    return [('qichun',NAME203,1974+31*i,3026+31*j)for i,j in sorted(panels)]


CASES203=cases203()


def apply(A,low,ox=0,oz=0):
    def pos(x,y,z):
        key=z-oz,y-low,x-ox
        if not all(0<=i<s for i,s in zip(key,A.shape)):
            raise ValueError(('passage203局部越界',x,y,z))
        return key
    for x,y,z,v in [(2019,72,3184,7),(2019,73,3184,23274),(2019,74,3184,23769),
                    (2018,72,3183,23356),(2020,72,3183,23356)]:
        if int(A[pos(x,y,z)])!=v:
            raise ValueError(('翰林园北接点有异',x,y,z))
    for x,y,z in SHOES203:
        for i in (x,x+1):
            if int(A[pos(i,y-2,z)])!=10:
                raise ValueError(('散踏底有异',i,y,z))
    todo=[]
    seen=False
    for x,y,z,b,v in delta203():
        key=pos(x,y,z)
        t=int(A[key])
        if t==b:todo.append((key,v))
        elif t==v:seen=True
        else:raise ValueError(('运料门折界旧态不合',x,y,z,b,t))
    if seen and todo:raise ValueError('运料门折界存在局部改写')
    for key,v in todo:A[key]=v
    return len(todo)

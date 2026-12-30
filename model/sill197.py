"""九洲三木桥，水步与梁脚分层收口。仅在 compose 的 lay62 末段调用。"""
# 地图坐标依 studyP 的旧桥，括号内为桥面最西、最东一列的轴点。
AXES = ((1096,2184,1144,2180), (1092,2040,1136,2064), (1484,2040,1544,2020))
WATER, EARTH, COARSE = 80, 10, 11
PLANK, JOIST, PILE = 16, 21, 134


def axis(row, x):
    l,z,r,v = row
    return z + round((x-l)*(v-z)/(r-l))


def links(row):
    # 仅平跨。引坡随肩石落地，原桩顶横枋已经咬合处不重写。
    l,_,r,_ = row
    ends = (l+round((r-l)/3),r-round((r-l)/3))
    for x in range(l+9,r-7):
        u,v = axis(row,x-1),axis(row,x)
        if v == u:
            continue
        d = v-u
        for i,z in ((x-1,u+3*d),(x,v-3*d)):
            if x not in ends and x-1 not in ends:
                yield i,z,x-1,u+2*d if i==x-1 else u-2*d,x,v+2*d if i==x-1 else v-2*d


def apply(A, low, ox=0, oz=0):
    def cell(x,y,z,*allow):
        key=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(key,A.shape)):
            raise IndexError(('R197 范围', x,y,z))
        state=int(A[key])
        if state not in allow:
            raise ValueError(('R197 旧桥异动', x,y,z,state,allow))
        return state

    changes=[]
    for row in AXES:
        l,_,r,_=row
        for x in (l+round((r-l)/3),r-round((r-l)/3)):
            for dz in (-2,0,2):
                z=axis(row,x)+dz
                for y in range(61,69):
                    cell(x,y,z,PILE)
                cell(x,69,z,JOIST)
        for x,z,i,u,j,v in links(row):
            cell(i,69,u,JOIST)
            cell(j,69,v,JOIST)
            cell(x,70,z,PLANK)
            if cell(x,65,z,EARTH,WATER)==WATER:
                for y in (66,67,68):
                    cell(x,y,z,0)
            changes.append((x,69,z,0,JOIST))

    # 西南桥。西排南桩以西，原来水只到桩侧，桩南与岸仅对角见水。
    cell(1111,64,2186,EARTH)
    cell(1111,70,2186,PLANK)
    for x,z in ((1111,2185),(1112,2186),(1113,2186)):
        cell(x,65,z,WATER)
    for y in (67,68,69):
        cell(1111,y,2186,0)
    changes.extend(((1111,65,2186,EARTH,WATER),(1111,66,2186,COARSE,0)))
    # 与西南桥上岸路相接的两级干坡。利用旧砾面和露石，不在水面起阶。
    for x,y,z,base in ((1110,68,2188,118),(1115,67,2190,6)):
        cell(x,y-1,z,base)
        for h in range(y+1,y+4):
            cell(x,h,z,0)
        changes.append((x,y,z,0,13998))
    count=sum(cell(x,y,z,b,t)==t for x,y,z,b,t in changes)
    if count==len(changes):
        return 0
    if count:
        raise ValueError('R197 旧桥部分改写，停止整包')
    for x,y,z,_,state in changes:
        A[z-oz,y-low,x-ox]=state
    return len(changes)

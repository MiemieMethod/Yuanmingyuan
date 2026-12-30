"""正觉寺北，双池石桥的四角展肩，东口低跨只补干岸收边。"""
STONE='正觉寺北双池石桥'
CASES=[('qichun',STONE,3316,3028),('qichun',STONE,3316,3076),
       ('qichun','正觉寺北双池东口短跨',3401,3055)]


def shoulders212(x,z):
    # 以端柱为准，向陆侧在东西各放四格。踏坡和中路不动。
    t=-1 if z==3028 else 1
    for s in (-1,1):
        for d in range(3,7):
            u=x+s*d
            yield u,67,z+t,10,6538
            if not (s==1 and t==1 and d==4):
                yield u,68,z+t,9,11165 if d<6 else 7
        # 山脚至栏座的翼石咬接。东南角让旧线沿草面进山。
        for d in (4,5):
            u=x+s*d
            for k in (0,1):
                yield u,67,z-k*t,10,6538
                if s==1 and t==1 and d==4:
                    continue
                yield u,68,z-k*t,9,7 if k==0 else 6
        yield x+s*5,69,z,0,11090
        yield x+s*6,67,z,9,6538
        yield x+s*6,68,z,0,7
        yield x+s*7,67,z+t,9,6
        yield x+s*7,68,z+t,0,13998
        yield x+s*6,66,z,10,1
        yield x+s*7,66,z+t,10,1


def neck212(x,z):
    # 东口的东北、东南和西南三角。西北已留踏道。两端随乾岸错收。
    for d,v in ((3,-8),(3,-7),(3,-6),(3,7),(3,8),(-3,6),(-3,7),(-4,7)):
        yield x+d,65,z+v,10,1
        yield x+d,66,z+v,9,7 if abs(v)==7 else 6
    for d,v in ((2,-8),(3,-7),(3,7),(-3,7)):
        yield x+d,67,z+v,0,13998


def apply(A, low, ox=0, oz=0, which=None):
    changes=[]
    for j,fn in enumerate((shoulders212,shoulders212,neck212)):
        if which is not None and j!=which:
            continue
        for x,y,z,o,n in fn(*CASES[j][-2:]):
            p=z-oz,y-low,x-ox
            assert 0<=p[0]<A.shape[0] and 0<=p[1]<A.shape[1] and 0<=p[2]<A.shape[2]
            v=int(A[p])
            if v==n:
                continue
            if v!=o:
                raise ValueError(('qichun212',CASES[j][1],x,y,z,v,o,n))
            changes.append((p,n))
    for p,n in changes:
        A[p]=n
    return len(changes)


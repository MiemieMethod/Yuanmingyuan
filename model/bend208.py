"""北垣外田南横沟近大北门的转弯，按 studyQ 终格核实。属 R208 水系候选。"""
NAME='北垣外田南横沟东弯'
# 末两窗北移，顺田端斜边，与前窗不叠。
CASES=[('enclosure',NAME,1257+31*k,46 if k<18 else 41 if k==18 else 34) for k in range(20)]
# 这里的 Z 值沿原田尾阶差，田间留一条干埂。不挪畦、官河及其坡脚。
EDGES=((1241,41),(1263,42),(1341,43),(1500,44),(1716,45))
def last(x):
    return next(z for i,z in EDGES[::-1] if x>=i)

def contour(x):
    if x>=1818:
        # 在田界开始北收处向东北引，越过末畦后随高地边缘再折向东。
        guide=(47,46,45,44,42,40,38,36,34,32,31,30,29,28,27,26,
               25,25,24,23,23,22,22,21,21,21,20,20,20,20,20)
        lo=guide[x-1818]
        hi=lo+(4 if x<=1820 else 5 if x<=1831 else 3 if x<1845 else 2 if x<1848 else 1)
        return lo,hi
    if x==1242:return 41,45
    if x<=1244:return 44,46
    if 1382<=x<=1385:return 47,48
    z=last(x)
    lo=z+3+int(1307<=x<1355 or 1523<=x<1556 or 1647<=x<1704 or 1731<=x<1751)
    hi=z+6+int(1272<=x<1328 or 1432<=x<1471 or 1541<=x<1593 or 1662<=x<1725 or 1767<=x<1807)
    return lo,hi

def plan(A,low,ox=0,oz=0):
    if ox>1242 or oz>18 or low>64 or A.shape[0]+oz<=54 or A.shape[2]+ox<=1848:
        raise ValueError('R208 窗口不足')
    def at(x,y,z):return int(A[z-oz,y-low,x-ox])
    changes={}
    def p(x,y,z,t):
        b=at(x,y,z)
        if b!=t:changes[x,y,z]=(b,t)
    for x in range(1242,1849):
        lo,hi=contour(x)
        for z in range(lo,hi+1):
            # 仅既有田间空带下给水，西端拾原畦尾。东弯沿田绕出，不开墙。
            lip=(x==1242 and z==42) or x in (1383,1384)
            tail=x==1242 and z==41
            if at(x,68,z) not in ((80,) if tail else (0,9)) or at(x,67,z) not in (10,80):
                raise ValueError(('R208 畦岸有异',x,z))
            deep=(lo<z<hi and hi-lo>=3 and any(u<=x<=v for u,v in
                  ((1261,1318),(1357,1378),(1412,1466),(1500,1526),(1566,1609),
                   (1655,1713),(1770,1816),(1820,1833))))
            h=65 if deep else 66
            if at(x,h,z) not in (1,10,112,118,5798):
                raise ValueError(('R208 沟底有异',x,h,z))
            n=(x//5+z//2+(x*5+z)%3+x//17)%12
            p(x,h,z,(10,10,5798,5798,118,118,10,112,10,1,5798,118)[n])
            if deep:p(x,66,z,80)
            p(x,67,z,80)
            if not tail and not lip:p(x,68,z,0)
            if at(x,69,z):
                if at(x,69,z) not in (2005,2006,2075,2077,2078,2083,2085,2088):raise ValueError((x,z,'非草花'))
                p(x,69,z,0)
    return changes
def apply(A,low,ox=0,oz=0):
    p=plan(A,low,ox,oz)
    if not p:return 0
    from hashlib import sha256
    import numpy as np
    diff=np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t) in p.items()),dtype='<i4')
    if sha256(diff.tobytes()).hexdigest()!='73d4ae28c1446bddb3ed50d7c9d636971bb5ee666db6a2d13864989e96bd45b8':
        raise ValueError(('R208 studyQ',len(p)))
    for (x,y,z),(_,t) in p.items():A[z-oz,y-low,x-ox]=t
    return len(p)

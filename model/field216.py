"""R216 大东门外田界两翼和中围北口。仅在 studyQ 末段按实格补，南段、东段不越工作界。"""
from hashlib import sha256
FIELD = '大东门桥外双折田塍'
FRONT = '大东门外田间围界北口'

# 图71、样1309摹本图72。用直段与圆弯保持折入处的田口。以下为模型取点。
def turn_points():
    return (
        [(5264,1870),(5264,1634),(5265,1634),(5265,1630),(5267,1630),
         (5267,1627),(5270,1627),(5270,1624),(5274,1624),(5274,1622),
         (5279,1622),(5279,1620),(5466,1620),(5466,1621),(5471,1621),
         (5471,1623),(5475,1623),(5475,1626),(5478,1626),(5478,1629),
         (5480,1629),(5480,1633),(5482,1633),(5482,1817),
         (5481,1817),(5481,1821),(5479,1821),(5479,1825),(5476,1825),
         (5476,1829),(5472,1829),(5472,1830),(5395,1830),(5395,1831),
         (5391,1831),(5391,1833),(5388,1833),(5388,1836),(5386,1836),
         (5386,1839),(5384,1839),(5384,1870)],
        [(5629,1620),(5549,1620),(5549,1621),(5544,1621),(5544,1623),
         (5540,1623),(5540,1626),(5537,1626),(5537,1629),(5534,1629),
         (5534,1633),(5532,1633),(5532,1818),(5533,1818),(5533,1822),
         (5535,1822),(5535,1825),(5538,1825),(5538,1829),(5542,1829),
         (5542,1830),(5608,1830),(5608,1831),(5612,1831),(5612,1833),
         (5615,1833),(5615,1836),(5618,1836),(5618,1840),(5620,1840),
         (5620,1870)])
def masks():
    band={}
    for line in turn_points():
        for (x,z),(u,v) in zip(line,line[1:]):
            for i in range(min(x,u),max(x,u)+1):
                for j in range(min(z,v),max(z,v)+1):
                    for r in range(-2,3):
                        for s in range(-2,3):
                            if j+s<=1870 and i+r<=5629 and r*r+s*s<=5:
                                p=(i+r,j+s)
                                band[p]=min(band.get(p,6),r*r+s*s)
    band.pop((5262,1689),None)  # 西边树冠下让出一角
    return band
def plan(A,low,ox=0,oz=0):
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    after={}
    def setb(x,y,z,t):
        after[x,y,z]=t
    def rim(x,z):
        if at(x,64,z) in (0,9,11,118,2005,2006,2075,2077,2078,2083,2085,2088,2089):
            if at(x,64,z) not in (9,11,118):
                herb=at(x,64,z)
                if herb:setb(x,65,z,herb)
                setb(x,63,z,10)
            setb(x,64,z,9)
        else:raise ValueError(('field',x,z,at(x,64,z)))
    for (x,z),d in masks().items():
        rim(x,z)
        # 保持田间草面和原树，仅在埂心显露夯土。没有据图外推灌水。
        if d<=1 and (x+3*z)%7 not in (0,1,2) and not at(x,65,z) and not after.get((x,65,z)):
            setb(x,64,z,11)
    # 桥东原平台和五道天然落差。只在原落差脚下补半级，不铺出一条石道。
    for z in (1485,1486,1487):
        for x in (5230,5243,5254,5266,5279):
            setb(x-int(z==1485 and x==5243),{5230:68,5243:67,5254:66,5266:65,5279:64}[x],z,13998)
    for x in (5289,5290,5291):
        for z in (1522+x-5290,1574,1617,1623):
            setb(x,64,z,13998)
    for z in (1811,1812,1813):
        for x in (5479,5485,5529,5535):
            setb(x,64,z,13998)
    # 北面单线和两折角。样1309摹图北边中央小框作朴素门口，未署额。
    wall={(x,1866) for x in range(5408,5597) if abs(x-5502)>3}
    wall.update((x,z) for x in (5408,5596) for z in range(1867,1871))
    for x,z in wall:
        for y,t in enumerate((1,6,6538,6538,6538,11126),63):setb(x,y,z,t)
    for x in range(5497,5508):
        for z in range(1865,1868):
            setb(x,63,z,6)
            if abs(x-5502) in (4,5):
                for y in range(64,69):setb(x,y,z,6 if y==64 else 6538)
            setb(x,69,z,148 if abs(x-5502)<=4 else 6538)
        for z in range(1864,1869):
            setb(x,70,z,11126 if z in (1864,1868) else 6538)
        setb(x,71,1866,11126)
    # 灰砖檐外挑的半砖下不置立柱，檐口内侧同层搭实。
    return {p:(at(*p),v) for p,v in after.items() if at(*p)!=v}

def cases216():
    bands=set(masks())|{(x,1486) for x in (5230,5243,5254,5266,5279)}
    bands.update((5290,z) for z in (1522,1574))
    bands.update((x,1812) for x in (5479,5485,5529,5535))
    def panes(cols,n):
        return [('enclosure',n,x+15,z+15) for x,z in sorted({(5208+(i-5208)//31*31,1468+(j-1468)//31*31) for i,j in cols})]
    return panes(bands,FIELD)+panes(((x,1866)for x in range(5408,5597)),FRONT)
CASES=cases216()
def apply(A,low,ox=0,oz=0):
    import numpy as np
    delta=plan(A,low,ox,oz)
    if not delta:return 0
    sig=sha256(np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t)in delta.items()),dtype='<i4').tobytes()).hexdigest()
    if sig!='aaae1b56dcb680e5680c3443b99238cb615f91f42ab50747e9d7eaf25aa1596a':raise ValueError(('R216 studyQ',len(delta),sig))
    for (x,y,z),(_,t) in delta.items():A[z-oz,y-low,x-ox]=t
    return len(delta)

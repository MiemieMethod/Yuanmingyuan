"""R217  接大东门桥外两田与方围南口，续过街楼对街东界。只补末层干地。"""
from hashlib import sha256
FIELD='大东门外两田南塍'
FRONT='大东门外田间围界南口及两侧'
LANE='过街楼对街东段界墙与坡道'

def line(points):
    yield points[0]
    for (x,z),(u,v) in zip(points,points[1:]):
        assert (u==x) != (v==z)
        while (x,z)!=(u,v):
            x+=(u>x)-(u<x)
            z+=(v>z)-(v<z)
            yield (x,z)

def turn_points():
    # 衔接 R216 所留三处埂心。小折让原树，南面收圆，东边依图幅截断。
    return ([(5264,1871),(5264,1918),(5267,1918),(5267,1932),(5264,1932),
             (5264,1960),(5262,1960),(5262,1974),(5264,1974),
             (5264,2227),(5265,2227),(5265,2231),(5267,2231),(5267,2234),
             (5270,2234),(5270,2237),(5274,2237),(5274,2239),(5279,2239),
             (5279,2240),(5369,2240),(5369,2239),(5374,2239),(5374,2237),
             (5378,2237),(5378,2234),(5381,2234),(5381,2231),(5383,2231),
             (5383,2227),(5384,2227),(5384,2217),(5378,2217),(5378,2203),
             (5384,2203),(5384,2126),(5381,2126),(5381,2111),(5384,2111),
             (5384,2036),(5387,2036),(5387,2021),(5384,2021),(5384,1871)],
            [(5620,1871),(5620,2227),(5621,2227),(5621,2231),(5623,2231),
             (5623,2234),(5626,2234),(5626,2237),(5629,2237)])
def masks():
    band={}
    for poly in turn_points():
        for x,z in line(poly):
            for i in range(-2,3):
                for j in range(-2,3):
                    d=i*i+j*j
                    if z+j>=1871 and x+i<=5629 and d<=5:
                        p=(x+i,z+j)
                        band[p]=min(band.get(p,6),d)
    return band

def sides():
    return [(5408,1871),(5408,1998),(5409,1998),(5409,2016),(5408,2016),
            (5408,2232),(5596,2232),(5596,2058),(5598,2058),(5598,2012),
            (5596,2012),(5596,1871)]
def south():
    # 从现界东端下一列接出，微退一格绕三树，随原坡五次下跌。
    return [(5101,2330),(5106,2330),(5106,2331),(5169,2331),(5169,2330),
            (5177,2330),(5177,2331),(5186,2331),(5186,2330),(5480,2330),
            (5480,2331),(5494,2331),(5494,2330),(5629,2330)]
def land(x):
    return 68-sum(x>=t for t in (5118,5130,5141,5154,5167))
def rises():
    for x in (5091,5092):
        yield x,68,2287
        yield x,68,2269
        yield x,67,2265
    for z,row in [(2289,(5121,5144,5164,5181)),(2290,(5121,5143,5163,5180))]:
        for i,x in enumerate(row):
            yield x,67-i,z

TREADS=[(5375,2242),(5376,2241),(5617,2190),(5617,2191)]
def plan(A,low,ox=0,oz=0):
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    delta={}
    def put(x,y,z,v):
        b=at(x,y,z)
        if b!=v:
            delta[x,y,z]=(b,v)
    for (x,z),d in masks().items():
        if at(x,64,z)==0:
            put(x,63,z,10)
        elif at(x,64,z) not in (9,11):
            raise ValueError(('R217 田边',x,z,at(x,64,z)))
        put(x,64,z,11 if d<=1 and (x+3*z)%7>2 and not at(x,65,z) else 9)
    # 依据样1309摹图单线和中央短框。门式、宽度取与北口相同的概括值。
    for x,z in line(sides()):
        if z==2232 and abs(x-5502)<=5:
            continue
        for y,t in enumerate((1,6,6538,6538,6538,11126),63):
            put(x,y,z,t)
    for x in range(5497,5508):
        for z in range(2231,2234):
            put(x,63,z,6)
            if abs(x-5502)>=4:
                for y in range(64,69):
                    put(x,y,z,6 if y==64 else 6538)
            put(x,69,z,148 if abs(x-5502)<=4 else 6538)
        for z in range(2230,2235):
            put(x,70,z,11126 if z in (2230,2234) else 6538)
        put(x,71,2232,11126)
    # 东延街南单墙，贴地生根。上坡只在原高差处加踏石，不另画官道。
    for x,z in line(south()):
        for y,t in enumerate((1,6,1,6538,11126),land(x)):
            put(x,y,z,t)
    for x,z in TREADS:
        put(x,64,z,13998)
    for x,y,z in rises():
        put(x,y,z,13998)
    return delta

def cases217():
    def windows(name,points):
        return [('enclosure',name,x+15,z+15)for x,z in sorted({
            (5208+(i-5208)//31*31,1871+(j-1871)//31*31)for i,j in points})]
    return (windows(FIELD,list(masks())+TREADS)+windows(FRONT,line(sides()))+
            windows(LANE,list(line(south()))+[(x,z)for x,y,z in rises()]))
CASES=cases217()
def apply(A,low,ox=0,oz=0):
    import numpy as np
    delta=plan(A,low,ox,oz)
    if not delta:return 0
    sig=sha256(np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t)in delta.items()),dtype='<i4').tobytes()).hexdigest()
    if sig!='da8095f9f151c05e402ac28e6313302327c445dbb5a6445cdbb034fa520922ed':raise ValueError(('R217 studyQ',len(delta),sig))
    for (x,y,z),(_,t) in delta.items():A[z-oz,y-low,x-ox]=t
    return len(delta)

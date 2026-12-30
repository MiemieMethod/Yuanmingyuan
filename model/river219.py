"""第68版 R219。图71、72的两处南门与图72门前两跨。地形与梁架为概括。
限冻结 studyQ 的 compose / lay62 末段，角墙、水头的北两行留总控。
"""
from hashlib import sha256
import math

BEND='近春园东邻西汊南折水尾'
SOUTH='近春园南与东邻门前横水'
DIVIDE='近春园东界南段与两园南墙'
WEST='近春园南向三间门'
EAST='近春园东邻南向三间门'
BW='近春园南门外横水短跨'
BE='近春园东邻南门外横水短跨'
GATES=[(5084,3538),(5549,3532)]
BRIDGES=[(5084,3623),(5549,3620)]
# 两跨口保留原沟宽，微摆避让既有根系。用岸侧土包覆，不挪原树。
AXIS=[(5022,3623),(5096,3623),(5114,3631),(5134,3626),(5167,3622),
      (5188,3629),(5203,3628),(5225,3622),(5269,3610),(5325,3623),(5350,3624),(5377,3628),
      (5405,3623),(5440,3618),(5484,3600),(5495,3600),(5524,3620),(5565,3620),
      (5588,3615),(5610,3615),(5629,3609)]
def axis():
    return {x:round(z+(k-z)*(x-u)/(v-u))for (u,z),(v,k) in zip(AXIS,AXIS[1:]) for x in range(u,v+1)}
def river():
    return {(x,j)for x,z in axis().items() for j in range(z-9,z+11)}
def boundary():
    p={(5367,z)for z in range(3331,3539)}
    p.update((x,3538) for x in range(5020,5367) if abs(x-5084)>14)
    p.update((x,3532) for x in range(5368,5610) if abs(x-5549)>14)
    for x in range(5610,5632):
        z=3532-(x-5609)//3
        p.add((x,z))
        if (x-5609)%3==0:p.add((x,z+1))
    return p
def bend():
    # 只取图72转西至端头。首行照 R218 末断面，二列北接由总控另核。
    dots=[(5447.5,3331),(5447.5,3336),(5446,3346),(5441,3361),
          (5435,3371),(5423,3381),(5411,3387),(5396,3391),(5384,3392)]
    p=set()
    for (x,z),(u,v)in zip(dots,dots[1:]):
        for k in range(41):
            cx=x+(u-x)*k/40;cz=z+(v-z)*k/40
            for i in range(int(cx)-6,int(cx)+7):
                for j in range(max(3331,int(cz)-6),int(cz)+7):
                    if (i-cx)**2+(j-cz)**2<35:p.add((i,j))
    return p

SOIL={1,6,9,10,11,14,112,118,5798,20940,22388}
def distband(mask,n):
    out={p:0 for p in mask};edge=set(mask)
    for k in range(1,n+1):
        edge={q for x,z in edge for q in ((x,z+1),(x,z-1),(x-1,z),(x+1,z)) if q not in out}
        for q in edge:out[q]=k
    return out

def plan(A,low,ox=0,oz=0):
    def old(x,y,z):return int(A[z-oz,y-low,x-ox])
    if all(old(x,y,z)==b for x,y,z,b in ((5367,66,3331,6538),(5447,62,3331,80),
            (5084,68,3623,16),(5549,68,3620,16),(5084,80,3538,23358),
            (5549,80,3532,23358),(5629,65,3609,80),(5022,65,3623,80))):
        return {}
    out={}
    def put(x,y,z,t):
        b=old(x,y,z)
        if b==t:out.pop((x,y,z),None)
        else:out[x,y,z]=(b,t)
    def fill(mask,w):
        # Y65 承西边横河，低水 Y62 承 R218。桥台不侵入明水。
        rings=distband(mask,9 if w==65 else 1)
        inside=distband(set(rings)-mask,7)
        for x,z in sorted(mask):
            depth=inside.get((x,z),8)
            dep=1+int(depth>=3)+int(w==65 and depth>=7 and (x//19+z//15)%4==1)
            t=w-dep
            mat=(5798,10,118,118,10,5798,112,1,5798,118)[((x+7*z)^((x*z)>>4))%10]
            if t<63 and (x+z)%2:mat=old(x,t,z)
            put(x,t,z,mat)
            if t==64:put(x,63,z,10)
            for y in range(t+1,w+1):put(x,y,z,80)
            if w==62:put(x,63,z,0)
        if w==65:
            for (x,z),d in rings.items():
                if not d or not 5020<=x<=5631:continue
                # 桥坡另作踏步。树根保持原地，水侧第一列须满高。
                if any(abs(x-i)<=5 for i,j in BRIDGES):continue
                if old(x,64,z)!=0:
                    if d==1:raise ValueError(('岸口',x,z))
                    continue
                h=65 if d<=3+(x//21)%2 else 64 if d<=7+(x//28)%3 else 63
                if old(x,65,z)!=0:h=min(h,64)
                if d==1:assert h==65
                if h>63:
                    for k in range(63,h):put(x,k,z,10)
                    put(x,h,z,9)
    fill(river(),65)
    fill(bend(),62)
    for x,z in boundary():
        for i,b in enumerate((1,6,1,6538,11126),63):put(x,i,z,b)

    # 门框分为三间。按相对门宽简设木柱、硬山灰顶和两翼，明间开扇退至两旁。
    def gate(x,z):
        def p(u,y,v,t):put(x+u,y,z+v,t)
        for u in range(-14,15):
            for v in range(-6,7):
                p(u,63,v,1);p(u,64,v,6 if abs(v)==6 else 6538)
            if abs(u)<=5:
                for v in (-7,7):p(u,64,v,13998)
            if abs(u)>4:
                for k in range(65,73):p(u,k,0,16 if 65<k<72 else 148)
                p(u,73,0,148)
            for v in (-5,5):p(u,73,v,148)
            if abs(u) in (5,13):
                for v in (-5,0,5):
                    p(u,65,v,6)
                    for k in range(66,73):p(u,k,v,178)
                for v in range(-7,8):p(u,74,v,150)
            if abs(u)==5:
                for v in (-2,-1,1,2):
                    for k in range(65,72):p(u,k,v,16)
            if abs(u)==14:
                for v in range(-5,6):
                    for k in range(65,75):p(u,k,v,6538 if k in (65,73,74) else 6)
        for u in range(-15,16):
            for v in range(-7,8):
                d=7-abs(v);h=76+d//2
                # 上下相邻的瓦带和木底相扣。通长檩下接横梁。
                for y in range(75,h):p(u,y,v,148 if y==75 or y==h-1 else 16)
                p(u,h,v,23274)
                if d%2:p(u,h+1,v,23358)
            p(u,73,0,148)
        # 明间额枋止于柱，不置题名。
        for u in range(-5,6):p(u,72,0,148)
    for x,z in GATES:gate(x,z)
    for x,z in BRIDGES:
        for u in range(-5,6):
            for v in range(-9,11):
                assert out[x+u,65,z+v][1]==80
                if abs(u) in (0,5):put(x+u,67,z+v,150)
                put(x+u,68,z+v,16)
                if abs(u)==5:put(x+u,69,z+v,150)
            for d in (-1,1):
                for k in range(10):
                    j=z+d*(10+k)+int(d>0)
                    h=68-(k+1)//2
                    for i in range(63,h+1):
                        mat=10 if i<65 else 6
                        if not k:mat=6538 if i==67 else 1 if i<66 else 6
                        put(x+u,i,j,mat)
                    if not k and abs(u)==5:put(x+u,69,j,6538)
                    if k%2:put(x+u,h+1,j,13998)
    return out

# 互不重叠的 31 格取窗，按登记名回写本批实际改格。
def pane(x,z):
    if z<3520:
        label=DIVIDE if x==5367 else BEND
        root=5360
        return label,root+31*round((x-root)/31),3504+31*round((z-3504)/31)
    if z<3570:
        i=5084+31*round((x-5084)/31) if x<5390 else 5549+31*round((x-5549)/31)
        return (WEST if i==5084 else EAST if i==5549 else DIVIDE),i,3535
    i=5084+31*round((x-5084)/31) if x<5390 else 5549+31*round((x-5549)/31)
    return (BW if i==5084 else BE if i==5549 else SOUTH),i,3622+31*round((z-3622)/31)

CASES=[]
CASES.extend(('enclosure',BEND,x,z) for x,z in (
    (5391, 3380),(5391, 3411),(5422, 3349),(5422, 3380),(5453, 3318),(5453, 3349),
    (5453, 3380),))
CASES.extend(('enclosure',SOUTH,x,z) for x,z in (
    (5022, 3591),(5022, 3622),(5022, 3653),(5053, 3591),(5053, 3622),(5053, 3653),
    (5115, 3622),(5115, 3653),(5146, 3591),(5146, 3622),(5146, 3653),(5177, 3591),
    (5177, 3622),(5177, 3653),(5208, 3622),(5208, 3653),(5239, 3591),(5239, 3622),
    (5239, 3653),(5270, 3591),(5270, 3622),(5301, 3591),(5301, 3622),(5301, 3653),
    (5332, 3591),(5332, 3622),(5332, 3653),(5363, 3591),(5363, 3622),(5363, 3653),
    (5394, 3591),(5394, 3622),(5394, 3653),(5425, 3591),(5425, 3622),(5425, 3653),
    (5456, 3591),(5456, 3622),(5487, 3591),(5487, 3622),(5518, 3591),(5518, 3622),
    (5518, 3653),(5580, 3591),(5580, 3622),(5611, 3591),(5611, 3622),(5642, 3591),
    (5642, 3622),))
CASES.extend(('enclosure',DIVIDE,x,z) for x,z in (
    (5022, 3535),(5053, 3535),(5115, 3535),(5146, 3535),(5177, 3535),(5208, 3535),
    (5239, 3535),(5270, 3535),(5301, 3535),(5332, 3535),(5360, 3318),(5360, 3349),
    (5360, 3380),(5360, 3411),(5360, 3442),(5360, 3473),(5360, 3504),(5363, 3535),
    (5394, 3535),(5425, 3535),(5456, 3535),(5487, 3535),(5518, 3535),(5580, 3535),
    (5611, 3535),(5642, 3535),))
CASES.extend(('enclosure',WEST,x,z) for x,z in (
    (5084, 3535),))
CASES.extend(('enclosure',EAST,x,z) for x,z in (
    (5549, 3535),))
CASES.extend(('enclosure',BW,x,z) for x,z in (
    (5084, 3591),(5084, 3622),(5084, 3653),))
CASES.extend(('enclosure',BE,x,z) for x,z in (
    (5549, 3591),(5549, 3622),(5549, 3653),))

def apply(A,low,ox=0,oz=0):
    import numpy as np
    delta=plan(A,low,ox,oz)
    if not delta:return 0
    sig=sha256(np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t)in delta.items()),dtype='<i4').tobytes()).hexdigest()
    if sig!='fb8d5141d358401833a6ea87d4f76dd0126d4e01e9e26160427467944980e9b3':raise ValueError(('R219 studyQ',len(delta),sig))
    for (x,y,z),(_,t) in delta.items():A[z-oz,y-low,x-ox]=t
    return len(delta)

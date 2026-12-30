"""R218 近春园北横水和东邻西汊。只供冻结 studyQ 在 lay62 末段使用。
主沟接原高水，东邻溪依本地低地取水位。图72相对次序可读，尺度、桥孔和水深推拟。
"""
import math
from hashlib import sha256

RIVER='近春园北横河东段'
FIRST='近春园东北角外横河西跨'
WALL='近春园北界东段和东折'
CREEK='近春园东邻曲水西汊'
MID='近春园东邻回水南跨'
LOW='近春园东邻西汊下段短跨'

# 样1309摹图北横河沿旧沟向东。边界两格作土肩，未标历史水尾。
RIM=[(5263,2779,2785),(5266,2778,2785),(5274,2776,2790),
     (5283,2779,2795),(5291,2781,2796),(5301,2781,2795),
     (5308,2778,2792),(5318,2774,2787),(5326,2773,2787),
     (5338,2774,2791),(5352,2775,2794),(5388,2775,2794),
     (5431,2773,2793),(5480,2774,2794),(5513,2776,2795),
     (5542,2777,2796),(5558,2785,2802),(5568,2790,2806),
     (5576,2791,2807),(5596,2782,2800),(5612,2776,2795),(5629,2775,2794)]
def band(knots):
    p={}
    for (x,z,t),(u,v,w) in zip(knots,knots[1:]):
        for i in range(x,u+1):
            s=(i-x)/(u-x)
            p[i]=(round(z+s*(v-z)),round(t+s*(w-t)))
    return p

# 下列半宽控制点仅校轮廓和分支。东缘两出口交由有图幅时再处理。
WATER=[
 [(5421,2900,10),(5439,2902,14),(5457,2908,14),(5473,2922,13),
  (5495,2929,13),(5520,2934,13),(5545,2912,14),(5568,2896,13),
  (5590,2904,14),(5607,2917,11),(5605,2940,10),(5610,2957,8),(5631,2965,7)],
 [(5464,2914,12),(5477,2936,9),(5461,2959,8),(5454,2987,7),
  (5458,3018,7),(5466,3040,7),(5461,3062,7),(5450,3088,7),
  (5453,3112,7),(5464,3134,8),(5463,3155,8),(5455,3171,7),
  (5446,3200,6),(5458,3227,6),(5455,3250,6),(5450,3270,6),
  (5450,3317,6),(5447,3330,6)],
 [(5465,3154,7),(5479,3151,6),(5502,3145,6),(5520,3144,6),
  (5543,3146,6),(5565,3137,6),(5598,3137,6),(5608,3131,5),(5630,3131,5)]]

def creek():
    mask=set()
    for poly in WATER:
        for (x,z,r),(u,v,t) in zip(poly,poly[1:]):
            n=2*max(abs(u-x),abs(v-z))
            for j in range(n+1):
                s=j/n
                i=x+s*(u-x);k=z+s*(v-z);rad=r+s*(t-r)
                for a in range(math.ceil(i-rad),min(5629,math.floor(i+rad))+1):
                    b=math.sqrt(max(0,rad**2-(a-i)**2))
                    mask.update((a,c)for c in range(math.ceil(k-b),min(3328,math.floor(k+b))+1))
    return mask

def big():
    return {(x,z)for x,(a,b) in band(RIM).items()for z in range(a,b+1)}
def noise(x,z):
    k=(x*443+z*6371+x*z*11)&0xffffffff
    return (k^(k>>9))%97
def shore(w,n):
    q={k:0 for k in w}
    edge=set(w)
    for j in range(1,n+1):
        edge={p for x,z in edge for p in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)) if p not in q}
        for p in edge:q[p]=j
    return q
GRASSES={2005,2006,2075,2077,2078,2083,2085,2088}
SOIL={1,6,9,10,11,14,112,118,5798,20940,22388}
BRIDGES=[(5367,2784,65,9,5,True),(5589,3137,62,6,3,True),(5450,3304,62,6,3,False)]
def boundary():
    return [(x,2930)for x in range(5020,5368)]+[(5367,z)for z in range(2931,3331)]
def build(A,low,ox=0,oz=0):
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    out={}
    def put(x,y,z,t):out[x,y,z]=t
    def at(x,y,z):return out.get((x,y,z),get(x,y,z))
    def high(x,z):
        return next(y for y in range(70,59,-1) if get(x,y,z)in SOIL)
    def cap(x,z,h):
        top=high(x,z)
        if top>=h or get(x,top+1,z)in range(128,180):return
        for y in range(top,h):put(x,y,z,10)
        put(x,h,z,9)
    def fill(w,y,deep):
        ring=shore(w,12 if deep else 4)
        inv=shore({p for p in ring if p not in w},6)
        for x,z in w:
            if get(x,y,z)==80 and x<5266 and y==65:continue
            d=inv.get((x,z),7)
            # 外河留连续的两层中槽，泥砂砾自然床。东邻水不越北岸。
            dep=1+(d>=3)+(y==65 and d>=7 and ((x//13+z//17)%4==0))
            if y==65 and x<=5268 and 2782<=z<=2785:dep=2
            bed=y-dep
            b=(5798,118,10,5798,118,112,1,5798,10,118)[noise(x,z)%10]
            if y==62 and get(x,bed,z) in (1,10) and noise(x,z)<52:b=get(x,bed,z)
            if bed>=64 and get(x,63,z)==9:put(x,63,z,10)
            put(x,bed,z,b)
            for j in range(bed+1,y+1):put(x,j,z,80)
            for j in range(y+1,high(x,z)+1):put(x,j,z,0)
        if deep:
            for (x,z),d in ring.items():
                if not d or x<5263 or x>5631:continue
                if 5362<=x<=5372 and z in (2764,2805):continue
                if get(x,65,z)==80:continue
                if d<=3+(x//16+z//20)%3:cap(x,z,65)
                elif d<=8+(x//10+z//12)%4:cap(x,z,64)
    fill(big(),65,True)
    # 前版圆头处原有表水。只在旧浅脊续入次层水，不扫平两岸。
    for x in range(5261,5267):
        for z in range(2781 if x==5265 else 2782,2786):
            if at(x,64,z)!=80:
                put(x,63,z,5798 if noise(x,z)<48 else 118)
                put(x,64,z,80)
    fill(creek(),62,False)
    # 北界向东折南。有单线，无已证院门，沿原坡贴地起。
    for x,z in boundary():
        h=high(x,z)
        for i,b in enumerate((1,6,1,6538,11126)):
            put(x,h+i,z,b)
    # 两条岸线各收一列石台，正跨不下水落墩。行向和开度见 BRIDGES。
    def bridge(x,z,water,span,r,ns):
        def p(u,v):return (x+u,z+v)if ns else (x+v,z+u)
        for u in range(-r,r+1):
            for v in range(-span,span+1+int(water==65)):
                i,j=p(u,v)
                assert at(i,water,j)==80,(i,j,water)
                if u in (-r,0,r):
                    put(i,water+2,j,150 if ns else 148)
                put(i,water+3,j,16)
                if abs(u)==r:
                    put(i,water+4,j,150 if ns else 148)
            for d in (-1,1):
                # 长沟偶数宽，另二跨为奇数宽。向两端以半级收地。
                for k in range(10 if water==65 else 5):
                    i,j=p(u,d*(span+1+k)+int(water==65 and d>0))
                    if k==0:
                        for h,b in enumerate((1,6,6538,6),water):
                            put(i,h,j,b)
                        if abs(u)==r:put(i,water+4,j,6538)
                    elif water==62:
                        h=64-int(k>=3)
                        for y in range(63,h+1):put(i,y,j,6)
                        if k in (1,3):put(i,h+1,j,13998)
                    else:
                        h=68-(k+1)//2
                        for y in range(63,h+1):
                            put(i,y,j,10 if y<65 else 6)
                        if k%2:put(i,h+1,j,13998)
    for specification in BRIDGES:
        bridge(*specification)
    # 整株移回旁侧原生草地，水上不悬草。
    cols={(x,z) for x,y,z in out}
    herbs=[]
    for x,z in sorted(cols):
        for y in range(64,71):
            if get(x,y,z) in GRASSES and ((x,y,z) in out or at(x,y-1,z)!=9):
                herbs.append((x,y,z,get(x,y,z)))
                out.setdefault((x,y,z),0)
    sites=set()
    for x,z in sorted({(x+i,z+j) for x,y,z,t in herbs
                        for i in range(-17,18) for j in range(-17,18)}):
        if 5361<=x<=5373 and 2758<=z<=2811:continue
        if noise(x,z)>23:continue
        if (x,z) in cols or not(5020<=x<=5629 and 2571<=z<=3328):continue
        # 河岸自然地，避原水岸、桥坡和草地以上的干木。
        y=high(x,z)+1
        if get(x,y-1,z)==9 and not get(x,y,z) and not get(x,y+1,z):
            sites.add((x,y,z))
    for x,y,z,t in herbs:
        q=min(sites,key=lambda p:((p[0]-x)**2+(p[2]-z)**2,p))
        sites.remove(q)
        put(*q,t)
    return out

def pane(x,z):
    if z<2850:
        i=5367+31*round((x-5367)/31)
        j=2784+31*round((z-2784)/31)
        return (FIRST if i==5367 else RIVER,i,j)
    if x<5400:
        return WALL,5367+31*round((x-5367)/31),2930+31*round((z-2930)/31)
    i=5450+31*round((x-5450)/31)
    j=3304+31*round((z-3304)/31)
    name=CREEK
    if i==5450 and j==3304:name=LOW
    if 5570<=i<=5610 and 3118<=j<=3149:name=MID
    return name,i,j

def plan(A,low,ox=0,oz=0):
    def orig(x,y,z):return int(A[z-oz,y-low,x-ox])
    if all(orig(x,y,z)==t for x,y,z,t in ((5367,68,2784,16),(5367,66,2930,1),
            (5450,65,3304,16),(5589,65,3137,16),(5629,65,2784,80),(5629,62,3131,80))):
        return {}
    delta={}
    for p,t in build(A,low,ox,oz).items():
        b=orig(*p)
        if b!=t:delta[p]=(b,t)
    return delta

CASES=[]
CASES.extend(('enclosure',RIVER,x,z) for x,z in (
    (5274, 2784),(5305, 2784),(5305, 2815),(5336, 2753),(5336, 2784),(5336, 2815),
    (5398, 2753),(5398, 2784),(5398, 2815),(5429, 2753),(5429, 2784),(5429, 2815),
    (5460, 2753),(5460, 2784),(5460, 2815),(5491, 2753),(5491, 2784),(5491, 2815),
    (5522, 2753),(5522, 2784),(5522, 2815),(5553, 2753),(5553, 2784),(5553, 2815),
    (5584, 2784),(5584, 2815),(5615, 2753),(5615, 2784),(5615, 2815),(5646, 2753),
    (5646, 2784),(5646, 2815),))
CASES.extend(('enclosure',FIRST,x,z) for x,z in (
    (5367, 2753),(5367, 2784),(5367, 2815),))
CASES.extend(('enclosure',WALL,x,z) for x,z in (
    (5026, 2930),(5057, 2930),(5088, 2930),(5119, 2930),(5150, 2930),(5181, 2930),
    (5212, 2930),(5243, 2930),(5274, 2930),(5305, 2930),(5336, 2930),(5367, 2930),
    (5367, 2961),(5367, 2992),(5367, 3023),(5367, 3054),(5367, 3085),(5367, 3116),
    (5367, 3147),(5367, 3178),(5367, 3209),(5367, 3240),(5367, 3271),(5367, 3302),
    (5367, 3333),))
CASES.extend(('enclosure',CREEK,x,z) for x,z in (
    (5419, 2901),(5450, 2901),(5450, 2932),(5450, 2963),(5450, 2994),(5450, 3025),
    (5450, 3056),(5450, 3087),(5450, 3118),(5450, 3149),(5450, 3180),(5450, 3211),
    (5450, 3242),(5450, 3273),(5450, 3335),(5481, 2901),(5481, 2932),(5481, 2963),
    (5481, 3025),(5481, 3056),(5481, 3118),(5481, 3149),(5481, 3180),(5512, 2901),
    (5512, 2932),(5512, 3149),(5543, 2901),(5543, 2932),(5543, 3149),(5574, 2870),
    (5574, 2901),(5574, 2932),(5605, 2901),(5605, 2932),(5605, 2963),(5636, 2963),
    (5636, 3118),(5636, 3149),))
CASES.extend(('enclosure',MID,x,z) for x,z in (
    (5574, 3118),(5574, 3149),(5605, 3118),(5605, 3149),))
CASES.extend(('enclosure',LOW,x,z) for x,z in (
    (5450, 3304),))

def apply(A,low,ox=0,oz=0):
    import numpy as np
    delta=plan(A,low,ox,oz)
    if not delta:return 0
    sig=sha256(np.asarray(sorted((x,y,z,b,t)for (x,y,z),(b,t)in delta.items()),dtype='<i4').tobytes()).hexdigest()
    if sig!='a99928b2c6d6e0422b45a779ecc23221363e865c036b4e0a3224d57539f3211f':raise ValueError(('R218 studyQ',len(delta),sig))
    for (x,y,z),(_,t) in delta.items():A[z-oz,y-low,x-ox]=t
    return len(delta)

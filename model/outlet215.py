"""R215 · 东墙两汊桥外合水东段及水北折界。仅接 studyQ 末段。"""
from hashlib import sha256

RUN='东墙两汊桥外合流水道'
EDGE='东垣外折界南沿'
# 旧水停在 X5425。道光图71、样1309摹本图72取合流后向东北收束这一段。
# 原东北角出水的两桥与西段保留。以下数值用于模型，非档案测量。
RIM=((5424,751,755),(5425,751,755),(5427,751,756),(5432,751,758),
     (5437,748,758),(5444,745,758),(5453,741,757),(5464,737,756),
     (5477,731,753),(5486,729,751),(5501,723,748),(5512,721,746),
     (5525,716,743),(5534,714,740),(5548,711,734),(5557,708,730),
     (5569,703,726),(5578,700,722),(5587,699,719),(5597,700,716),
     (5606,701,715),(5616,704,716),(5621,704,714),(5626,705,711),(5629,706,709))
def pair(x):
    for (a,n,s),(b,r,t) in zip(RIM,RIM[1:]):
        if a<=x<=b:
            f=(x-a)/(b-a)
            return round(n+f*(r-n)),round(s+f*(t-s))
    raise ValueError(x)
def surface():
    return {(x,z) for x in range(5424,5630) for n,s in [pair(x)] for z in range(n,s+1)}
def plan(A,low,ox=0,oz=0):
    if ox>5204 or oz>396 or low>61 or A.shape[0]+oz<790 or A.shape[2]+ox<5632 or A.shape[1]+low<70:
        raise ValueError('R215 东墙外窗口不完整')
    def at(x,y,z):return int(A[z-oz,y-low,x-ox])
    delta={}
    def put(x,y,z,k):
        old=at(x,y,z)
        if old!=k:delta[x,y,z]=old,k
    water=surface()
    dirs=((1,0),(-1,0),(0,1),(0,-1))
    # 接冻底浅尾，从 X5423 的 Z753 深槽接向东。保留全部原水列。
    whole=water|{(5423,z) for z in range(751,756)}
    deep=((5455,8,750,2,-2),(5477,10,741,3,-2.2),(5504,13,733,4,-3),
          (5528,11,731,4.5,-1.4),(5554,14,719,3,-2),(5577,12,709,3,-1.5),(5604,8,706,2.1,.4))
    for x,z in water:
        height=1
        if all((x+i,z+j)in whole for i,j in dirs):
            height=2
            if all((x+2*i,z+2*j)in whole for i,j in dirs):
                for u,r,v,w,t in deep:
                    if abs(x-u)>=r:continue
                    s=(x-u)/r
                    if s*s+((z-v-s*t)/w)**2<1:
                        height=3
                        break
        floor=65-height
        tex=((x//6+(z+x//4)//5)+(x+z*3+(x//3)%3)//15)%7
        bed=((118,112,10,118,1,112,118) if height==1 else
             (10,5798,1,5798,118,5798,10) if height==3 else
             (5798,1,10,118,112,5798,118))[tex]
        if x in (5424,5425) and height==1 and at(x,65,z)==80:continue
        for y in range(62,floor):put(x,y,z,10)
        put(x,floor,z,bed)
        for y in range(floor+1,66):put(x,y,z,80)
        if x<5427 and at(x,66,z)==9:put(x,66,z,0)
    # 坡脚距水逐层下降，树窝限高。西首让 X5431 树的北侧，两个岸头都能走。
    h={}; seen=set(water);ring=set(water);slabs=set()
    def land(x,z,v):
        if 5424<=x<=5631 and (x,z) not in water:
            h[x,z]=max(v,h.get((x,z),63))
    for d in range(1,7):
        ring={(x+i,z+j)for x,z in ring for i,j in dirs if 5424<=x+i<=5631}-seen
        seen.update(ring)
        for x,z in ring:
            v=min(66,70-d,5695-x,63+abs(x-5431)+abs(z-747),
                  63+abs(x-5443)+abs(z-764),63+abs(x-5597)+abs(z-723),
                  63+abs(x-5619)+abs(z-698))
            if d==1 and ((x//7+z//8)%3==0 or x<=5438):v=min(v,65)
            land(x,z,v)
    for x in range(5424,5439):
        for z in range(742,744):land(x,z,66)
    for x in (5424,5425,5426):
        for z in range(743,749):land(x,z,66)
    for x in (5437,5438):
        for z in range(743,747):land(x,z,66)
    for x in range(5424,5437):
        for z in (759,760):land(x,z,66)
    for j in range(7):
        for col in ((5588,690+j),(5589,690+j),(5590,690+j),
                    (5567,737-j),(5568,737-j),(5569,737-j)):
            h[col]=63+(j+1)//2
            if j%2:slabs.add(col)
    for x in (5567,5568,5569):
        for z in range(729,732):land(x,z,66)
    for x in (5588,5589,5590):
        for z in (696,697):land(x,z,66)
    for v in (66,65):
        for (x,z),y in list(h.items()):
            if y==v:
                for i,j in dirs:land(x+i,z+j,y-1)
    for (x,z),y in h.items():
        if y==63:continue
        old=max(t for t in range(62,67) if at(x,t,z) in (9,10,11,118,112,1,5798,22388))
        if old>=y and (x,z)not in slabs:continue
        for t in range(old,y):put(x,t,z,10)
        lip=y==65 and any((x+i,z+j)in whole for i,j in dirs)
        put(x,y,z,13998 if (x,z)in slabs else (118 if (x//4+z//2)%3 else 10) if lip else 9)
    # 图71东框折南后转东，图91上缘同侧短折。用低土界落在缓坡。原高地照旧。
    # 踏口只示人行，不定营墙材质、门位和数量。草花随草皮整体抬高。
    def crest(x,z,slab=False):
        if at(x,64,z) in (9,13998):return
        t=at(x,64,z)
        if t:
            assert not slab and t in (2005,2006,2075,2077,2078,2083,2085,2088)
            put(x,65,z,t)
        put(x,63,z,10)
        put(x,64,z,13998 if slab else 9)
    for x in (5204,5205):
        for z in range(396,626):crest(x,z)
    ways=((5377,5380),(5482,5487),(5587,5591),(5628,5631))
    for x in range(5204,5632):
        if not any(l<=x<=r for l,r in ways):
            for z in (626,627):crest(x,z,any(x in (l-1,r+1)for l,r in ways))
    return delta
# 31 格分窗，水段按既有地物登记，土界不与 R214 同名。
CASES=[('enclosure',RUN,x,z) for x in range(5439,5632,31) for z in (699,730,761)
       if not (z==699 and x<5501 or z==761 and x>5532)]
CASES+=[('enclosure',EDGE,5219,z) for z in (442,504,535,566,597)]
CASES+=[('enclosure',EDGE,x,628) for x in range(5219,5632,31) if x!=5312]
def apply(A,low,ox=0,oz=0):
    import numpy as np
    p=plan(A,low,ox,oz)
    if not p:return 0
    key=sha256(np.asarray(sorted((x,y,z,b,t) for (x,y,z),(b,t) in p.items()),dtype='<i4').tobytes()).hexdigest()
    if key!='794ff29842dc2b633adc9565ac82cabd3a44e21bb0504f53b196dbf78e09542c':raise ValueError(('R215 studyQ',len(p),key))
    for (x,y,z),(_,t)in p.items():A[z-oz,y-low,x-ox]=t
    return len(p)

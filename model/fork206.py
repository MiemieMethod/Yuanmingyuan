"""R206/hydro。西北折桥西北斜汊。只适用 cape77/studyQ 完工实格。
窄眼保留干肩，水位与西沟齐，床线和覆面为过水推拟。未动桥台、旧水、园墙及地界。
"""
NAME='西北折角外河西北斜汊'
CASES=[('enclosure',NAME,15,15),('enclosure',NAME,46,15),
       ('enclosure',NAME,15,46),('enclosure',NAME,15,77)]
# Z、西东水线含两端。北端图内浅收。东折不定，止于西沟已有主身。
RIM=((2,48,50),(4,44,51),(8,38,46),(12,30,41),(15,27,36),
     (19,22,31),(23,19,28),(26,16,25),(30,14,22),(34,13,21),
     (36,12,20),(38,13,19),(40,14,18),(41,15,17),(43,15,17),
     (44,14,18),(46,13,19),(50,13,20),(53,14,21),(56,13,20),
     (59,13,19),(61,14,18))
STEPS=((12,41),(11,42),(10,43),(3,51),(3,64))
def limits(z):
    for (n,l,r),(s,u,v) in zip(RIM,RIM[1:]):
        if n<=z<=s:
            f=(z-n)/(s-n)
            return round(l+(u-l)*f),round(r+(v-r)*f)
    raise ValueError(z)

def plan(A,low,ox=0,oz=0):
    if ox>1 or oz>0 or low>61 or A.shape[0]+oz<=66 or A.shape[2]+ox<=55:
        raise ValueError('西北角水线窗口不全')
    out={}
    def at(x,y,z):return int(A[z-oz,y-low,x-ox])
    def put(x,y,z,t):
        key=x,y,z
        old=at(x,y,z)
        if key in out:raise ValueError(('R206 重复',key))
        if old!=t:out[key]=(old,t)
    if all(at(16,y,42)==t for y,t in [(65,80),(66,0),(67,6),(68,11)]):
        if all(at(x,68,z)==13998 for x,z in STEPS) and at(49,65,2)==80:return {}
        raise ValueError('R206 半成品')
    stones=(1,6,2353,20940,22388,14,118,11)
    herbs=(2005,2006,2075)
    def ground(x,z):
        for y in range(70,63,-1):
            if at(x,y,z) in (9,10)+stones:return y
        raise ValueError((x,z))
    channel=set()
    for z in range(2,62):
        l,r=limits(z)
        for x in range(l,r+1):channel.add((x,z))
    def wet(x,z):return (x,z)in channel or at(x,65,z)==80
    def grain(x,z):return (x//3+z//4+(3*x+z)%5+z//11)%10
    # 三列水，覆面仅三步。止口无闸扇、墩、门楼。
    for z in range(41,44):
        for x in range(14,19):
            if x in (14,18):
                for y in (65,66):put(x,y,z,20940 if (x+y+z)%3 else 1)
            else:
                put(x,64,z,(118,5798,1)[(x+z)%3])
                put(x,65,z,80)
                put(x,66,z,0)
            put(x,67,z,6)
            put(x,68,z,11 if z==42 else (9 if x%2==0 else 118))
            if at(x,69,z) in herbs:put(x,69,z,0)
    bank={}
    for x,z in sorted(channel):
        if 41<=z<=43 or at(x,65,z)==80:continue
        core=all(wet(x+i,z+j) for i,j in ((-1,0),(1,0),(0,-1),(0,1)))
        depth=1+int(core and (8<=z<=35 or 50<=z<=57) and x>limits(z)[0]+1 and x<limits(z)[1]-1)
        floor=65-depth
        put(x,floor,z,(118,5798,10,112,118,1,5798,118,6,5798)[grain(x,z)])
        for y in range(floor+1,66):put(x,y,z,80)
        for y in range(66,70):put(x,y,z,0)
        for i in range(-2,3):
            for j in range(-2,3):
                u,v=x+i,z+j
                if v<1 or wet(u,v) or 41<=v<=43 or u>=26 and v>=33:continue
                d=abs(i)+abs(j)
                if d<=2:bank[u,v]=min(65+d,bank.get((u,v),68))
    # 低处随原草坡。水线只收窄肩，不硬铺砌。
    for (x,z),top in sorted(bank.items()):
        if z in (40,44)and x in (13,19):top=67
        y=ground(x,z)
        if top>=y:continue
        seed=grain(x,z)
        t=(6,118,11,20940,118,9,2353,9,9,22388)[seed] if top==66 else 9
        herb=at(x,y+1,z)
        put(x,top,z,t)
        for h in range(top+1,y+2):
            put(x,h,z,herb if h==top+1 and t==9 and herb in herbs else 0)
    for x,z in STEPS:
        if at(x,67,z)!=9 or at(x,68,z):raise ValueError((x,z))
        put(x,67,z,10)
        put(x,68,z,13998)
    return out

def apply(A,low,ox=0,oz=0):
    p=plan(A,low,ox,oz)
    if not p:return 0
    import numpy as np
    from hashlib import sha256
    seq=np.asarray(sorted((x,y,z,b,t) for (x,y,z),(b,t) in p.items()),dtype='<i4')
    if sha256(seq.tobytes()).hexdigest()!='4e4bdbf1ed667e4a183fbcd1712f5fe4c4162537f3bf9668995022e8a80b8b4d':
        raise ValueError(('R206 studyQ',len(p)))
    for (x,y,z),(before,new)in p.items():A[z-oz,y-low,x-ox]=new
    return len(p)

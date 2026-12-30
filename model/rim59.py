"""夹道在内外墙之间取一条连续土径。只在原干地上踏实路肩，坡度据现状地面缓降。"""
import numpy as np
from collections import Counter
from blockstates import NAME,sid
from alleys59 import line,FLORA,SOIL
# 避开树干与北肩低枝，墙线不作局部退让。南口取图73藻园门两门间北框。
west=[(53,2510),(53,2476),(53,2440),(56,2365),(58,2290),(58,2161),(57,2074),(58,1900),(58,1807),(57,1725),(57,1233),(56,1128),(56,1058),(58,955),(58,845),(56,768),(52,708),(52,620),(52,596)]
nw=[(52,596),(52,540),(51,288),(51,180),(52,123),(55,116),(65,111),(115,106),
    (321,97),(466,94),(523,95),(535,95),(669,88),(953,95),(1502,104),(1770,104),(1926,99),(1976,99)]
ne=[(1976,99),(2026,99),(2112,105),(2330,108),(2668,113),(2821,115),(2890,115),(2941,119),(3198,123)]
ru=[(4979,2219),(4968,2219),(4954,2222),(4890,2223),(4875,2224),(4850,2225),(4847,2227),(4847,2232),(4843,2236),(4832,2236)]
tail=[(3406,797),(3404,797),(3404,823),(3403,823),(3403,830)]
plan={'west':west,'northwest':nw,'northeast':ne,'ru':ru,'tail':tail}
def preserve(k,x,z):
    if k=='west':return z>=2486 or z<=627
    if k=='northwest':return z>=569 or x>=1927
    if k=='northeast':return x<=2025 or x>=3197
    if k=='ru':return x>=4973
    if k=='tail':return z<798 or z>822
def target(k,pts,get):
    center=[]
    for x,z in pts:
        h=next((y+1 for y in range(75,64,-1) if get(x,y,z)in SOIL and get(x,y,z)not in ('air','cave_air')),69)
        if preserve(k,x,z) or k in ('ru','tail','northeast'):h=69
        center.append(h)
    assert min(center)>65 and max(center)<=75
    # 每十一格取地面的中位，再作三格均值，压掉草垛尖角。相邻夹道不改桥面和门前阶级。
    a=np.array([sorted(center[max(0,j-5):j+6])[(min(j,5)+min(len(pts)-1-j,5))//2] for j in range(len(pts))])
    t=np.rint(np.convolve(np.pad(a,(2,2),mode='edge'),np.ones(5)*.4,mode='valid')).astype(int)
    for j in range(1,len(t)):t[j]=min(t[j-1]+1,max(t[j-1]-1,t[j]))
    for j in range(len(t)-2,-1,-1):t[j]=min(t[j+1]+1,max(t[j+1]-1,t[j]))
    return (t/2).tolist()
clear=set(FLORA)|{'air','cave_air','dandelion','blue_orchid','lily_of_the_valley','fern'}
soil=SOIL-{'air','cave_air'}
def build(get,put,inspect=False):
    strips={};qty=Counter();reject=[];counts={}
    for k,P in plan.items():
        pts=line(P)
        ht=target(k,pts,get)
        counts[k]=(len(pts),min(ht),max(ht),sum(int(y!=int(y))for y in ht))
        for i,((x,z),h)in enumerate(zip(pts,ht)):
            if preserve(k,x,z):continue
            for a,b in ((0,0),(0,1),(0,-1),(1,0),(-1,0)):
                u=x+a;v=z+b
                if preserve(k,u,v):continue
                d=abs(a)+abs(b)
                if (u,v)in strips and d>=strips[u,v][1]:continue
                strips[u,v]=(h,d,k)
    for (x,z),(y,d,k) in strips.items():
        h=int(y)-1
        a=[get(x,j,z)for j in range(65,77)]
        if a[0]=='water':raise ValueError(('夹道占水',k,x,z))
        floor=next((i+65 for i in range(len(a)-1,-1,-1) if a[i] in soil),0)
        ce=max(h+2+int(y!=int(y)),floor)
        bad=next(((j,get(x,j,z))for j in range(h,ce+1)if not (get(x,j,z)in (soil|clear) or get(x,j,z).endswith('_leaves'))),None)
        if bad or abs(floor-h)>2:
            if not d:reject.append((k,x,z,h,bad,floor))
            else:qty['护肩退让']+=1
            continue
        for j in range(h+1,ce+1):
            v=get(x,j,z)
            if v!='air':
                if v in ('tall_grass','large_fern','peony','lilac','rose_bush','sunflower')and get(x,j+1,z)==v:put(x,j+1,z,'air')
                put(x,j,z,'air')
        for j in range(h-1,64,-1):
            v=get(x,j,z)
            if v in soil:
                if v=='grass_block':put(x,j,z,'dirt')
                break
            if v not in clear:break
            put(x,j,z,'dirt')
        seed=(x*17+z*23+(x*z)%17)%21
        t=('gravel' if seed<4 else 'packed_mud' if seed<11 else 'coarse_dirt'if seed<19 else 'andesite')if not d else ('gravel' if seed<3 else 'coarse_dirt' if seed<12 else 'grass_block')
        if y!=int(y):
            put(x,h,z,'stone_bricks');put(x,h+1,z,'andesite_slab')
            qty['踏石']+=1
        else:put(x,h,z,t)
        qty['地面']+=1;qty['削坡']+=max(0,floor-h);qty['补土']+=max(0,h-floor)
    if inspect:print('block',len(reject),reject[:23]);print(counts)
    else:assert not reject,reject[:10]
    return dict(qty)
def apply(A,low):
    def get(x,y,z):return NAME[A[z,y-low,x]]
    def put(x,y,z,name):A[z,y-low,x]=sid(name)
    return build(get,put)

"""明春门北出水口的西垣。样1203可见两列各压一道，肩石和过水方式推拟。
西侧石道、内侧巡行口分开。东面有题签的五空闸沿用既有结构。
"""
from blockstates import sid,NAME
import numpy as np,math
from collections import Counter
from pathlib import Path
import json
def westlevel(z):
    r=abs(z-851)
    return 72 if r<=5 else 71.5 if r<=8 else 71 if r<=10 else 68+.5*(16-r)
def bed(z):
    # 七条连续的中心水路上方有四格半净高。两端收券不侵入水面。
    d=abs(z-851)
    return 70.5 if d<4 else 70 if d<7 else 69.5 if d<9 else 69 if d<10 else 68.5 if d==10 else 68
def heights(x,z):
    if 3356<=x<=3361 and 831<=z<=871:
        if x==3356 and 832<=z<=836:return 68.5 if z in (832,836)else 68
        if x==3357 and 833<=z<=835:return 68.5
        return max(69,westlevel(z))
    if 3362<=x<=3363 and 837<=z<=865:return westlevel(z)
    if 3365<=x<=3367 and 837<=z<=865 and not(x==3365 and z==837):return westlevel(z)
    return None
def link(x,z0,z1):
    spans=[]
    for a in range(x[0],x[1]+1):
        route=[]
        for b in range(z0,z1+1):
            level=heights(a,b)
            assert level is not None
            route.append([a,level,b])
        spans.append(route)
    return spans
def checkgrade(addr,after,flags):
    row,u=np.divmod(addr,5632)
    near=np.flatnonzero((u>=3356)&(u<=3363)&(row>=831)&(row<=871))
    changes={}
    for j in near:
        x,z=int(u[j]),int(row[j])
        h=heights(x,z)
        if h is None or after[j]==h*32:continue
        assert not flags[j] and h*32>after[j] and h*32<=after[j]+96,(x,z,h,after[j])
        changes[(x,z)]=[float(after[j]/32),h]
        after[j]=int(h*32)
    assert len(changes)==90,len(changes)
    return len(changes)
def apply(A,low,ox=0,oz=0,book=None):
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def nm(x,y,z):return NAME[get(x,y,z)]
    counter=Counter()
    delta={}
    def put(x,y,z,s,part):
        m=sid(s);orig=get(x,y,z)
        if m==orig:return
        assert 3355<=x<=3368 and 831<=z<=871 and 66<=y<=77
        if 840<=z<=862:assert y>=68
        if (x,y,z)not in delta:
            assert NAME[orig] in ('air','stone','andesite','polished_andesite','grass_block','gravel','dirt','tuff','moss_block','smooth_stone','stone_bricks','stone_slab','andesite_slab','smooth_stone_slab','stone_brick_slab','polished_andesite_slab','sugar_cane','oxeye_daisy'),(x,y,z,NAME[orig],s)
            delta[x,y,z]=orig
        A[z-oz,y-low,x-ox]=m
        counter[part]+=1
    seam='polished_andesite';ash='stone_bricks';step='smooth_stone';cap='polished_andesite_slab'
    assert all(nm(3364,y,z)=='light_gray_terracotta'for z in (839,863) for y in range(71,76))
    assert all(nm(x,65,z)=='water' for x in range(3355,3369)for z in range(840,863))
    assert all(nm(x,y,z)=='air' for x in range(3355,3369)for z in range(840,863)for y in range(68,78))
    # 两岸踏跺不要下凹，北头贴旧山路留两道半踏。紧靠北侧房前的末脚不动。
    for z in range(831,872):
        if 837<=z<=865:continue
        for x in range(3356,3362):
            lev=heights(x,z);h=math.floor(lev)
            if x==3356 and 832<=z<=835:continue
            if z==831 and x<3358:continue
            if z>=869 and x==3361:continue
            slab=lev!=h
            if nm(x,67,z) in ('air','grass_block','moss_block')or nm(x,67,z).endswith('_slab'):put(x,67,z,ash,'岸台')
            if not slab and get(x,68,z)and not nm(x,68,z).endswith('_slab'):continue
            if lev==68.5:put(x,68,z,cap,'侧踏')
            else:put(x,68,z,seam if x in (3356,3361)else (step if z in (836,866)else 'andesite'if (x+z)%3 else 'stone'),'接路')
    for z in (839,863):
        for x in (3362,3363):put(x,66,z,ash,'收肩')
        for d0 in range(3):
            zv=z+(d0 if z==863 else -d0)
            for x in (3355,3368):
                for y in range(66 if x==3355 else 69,71-d0):
                    put(x,y,zv,seam if y==70-d0 else ash,'收肩')
                put(x,71-d0,zv,cap,'压石')
    for z in range(837,866):
        water=840<=z<=862
        lev=westlevel(z);h=math.floor(lev);a=abs(z-851)
        for x in range(3355,3369):
            if not water:
                if heights(x,z) is None:continue
                yb=68 if x>=3365 else 67
                if x>=3365 and a==14:continue
                if x<=3363 and yb==67 and not get(x,66,z):raise AssertionError(('土岸缺基',x,z))
                for y in range(yb,h-1):
                    put(x,y,z,ash if x in (3356,3363,3365,3367)or y>67 else 'andesite','岸台')
            else:
                spring=bed(z); yb=math.floor(spring)
                if spring!=yb:
                    put(x,yb,z,'stone_brick_slab[type=top]','券腹');yb+=1
                for y in range(yb,h-1):
                    side=x in (3355,3368)
                    what=seam if side and (y==yb or a==0)else (ash if side or y==yb else 'stone')
                    put(x,y,z,what,'券身')
            if water and x==3364:
                for y in range(h-1,76):
                    put(x,y,z,ash if y<h else seam if y==h else 'light_gray_terracotta','西垣')
                put(x,76,z,'deepslate_tiles','墙帽')
                for i in (-1,1):put(x+i,76,z,'deepslate_tile_slab','墙帽')
                put(x,77,z,'deepslate_brick_slab','墙帽')
            elif water and x in (3355,3368):
                put(x,h-1,z,seam,'栏脚')
                put(x,h,z,ash if a not in (0,5,11)else seam,'矮栏')
                if a in (0,5,11):
                    put(x,h+1,z,'chiseled_stone_bricks','望柱')
                    put(x,h+2,z,cap,'望柱')
                elif h!=lev:put(x,h+1,z,seam,'矮栏')
                else:put(x,h+1,z,cap,'矮栏')
            else:
                paving=seam if x in (3356,3363,3365,3367) or a in (5,11,14) else step if a in (0,9,12,15) else 'andesite' if (x+z*7)%9==1 else 'stone'
                if lev!=h:
                    put(x,h-1,z,ash,'石踏承脚')
                    put(x,h,z,'polished_andesite_slab'if a==15 else 'smooth_stone_slab','横踏')
                else:
                    put(x,h-1,z,paving,'路面')
                    if get(x,h,z):
                        assert nm(x,h,z).endswith('_slab') or nm(x,h,z)in ('grass_block','andesite','stone_bricks','polished_andesite'),(x,h,z,nm(x,h,z))
                        put(x,h,z,'air','先前踏面')
    result=[[x,y,z,p,get(x,y,z)]for (x,y,z),p in sorted(delta.items())if p!=get(x,y,z)]
    if book is not None:book.update(changes=result,parts=dict(counter))
    return dict(blocks=len(result),parts=dict(counter))

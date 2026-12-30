"""树木、庭园花竹与水生植物。模型仅使用 Java 原版方块，冠幅以园林实景为参照。"""
from functools import lru_cache
import math
import random
import numpy as np
import cv2
from blockstates import sid,setprop,lut,WATER,LEAVES
from anvil import LOW
from stage import W,L,ROOT
import json
from earth import noise,dt
from voxel import P
@lru_cache(192)
def tree(kind,variant):
    rng=random.Random(86341+kind*53+variant*311)
    wood,leaf,lo,hi=[
        ('spruce','spruce',18,31),('oak','oak',13,22),('dark_oak','oak',11,17),
        ('acacia','acacia',12,20),('cherry','cherry',9,14),('birch','birch',13,20),
        ('spruce','spruce',22,32),('oak','azalea',9,15),('dark_oak','flowering_azalea',8,14)
    ][kind]
    h=rng.randint(lo,hi); crown=max(3,round(h*(.32 if kind!=2 else .43)))
    log=sid(wood+'_log');leaves=sid(leaf+'_leaves[persistent=true,distance=1]')
    twig=sid(wood+'_wood');cloud={};trunk={}
    def spray(x,y,z,a,b,c,s=leaves):
        for u in range(-math.ceil(a),math.ceil(a)+1):
            for v in range(-math.ceil(b),math.ceil(b)+1):
                for w in range(-math.ceil(c),math.ceil(c)+1):
                    r=(u/a)**2+(v/b)**2+(w/c)**2
                    if r<=1+rng.uniform(-.24,.22):cloud[x+u,y+v,z+w]=s
    def limb(p,q,t=twig):
        dx,dy,dz=[b-a for a,b in zip(p,q)]
        n=max(abs(dx),abs(dy),abs(dz),1)
        last=p
        for k in range(n+1):
            x,y,z=(round(a+d*k/n)for a,d in zip(p,(dx,dy,dz)))
            # Keep diagonal boughs joined even in a face-only voxel graph.
            if x!=last[0]:trunk[x,last[1],last[2]]=t
            if y!=last[1]:trunk[x,y,last[2]]=t
            trunk[x,y,z]=t;last=x,y,z
    if kind==6:
        limb((0,1,0),(0,h,0),log)
        for k in range(h//5,h+1,2):
            r=round(1+(h-k)/h*3.4)
            spray(0,k,0,r,2.6,r)
        cloud[0,h+1,0]=leaves
    elif kind==0:
        bend=rng.choice([-2,-1,0,1,2])
        p=(0,h//2,0)
        limb((0,1,0),p,log)
        limb(p,(bend,h,0),log)
        for j in range(10):
            a=j*2.3999+variant
            k=round(h*(.46+.052*j));r=(1-j*.067)*crown*rng.uniform(.55,1.08)
            x=round(r*math.cos(a)+bend*j/9);z=round(r*math.sin(a))
            limb((round(bend*j/9),k-1,0),(x,k+1,z))
            spray(x,k+1,z,rng.uniform(2.5,3.9),rng.uniform(1.2,2.1),rng.uniform(2.3,3.9))
        spray(bend,h,0,2.8,2.4,2.8)
    else:
        rise=rng.uniform(.36,.54)
        a,b=rng.choice([-1,0,0,1]),rng.choice([-1,0,0,1])
        limb((0,1,0),(0,int(h*rise),0),log)
        limb((0,int(h*rise),0),(a,h-2,b))
        for j in range(7 if kind!=2 else 10):
            ang=math.tau*j/(7 if kind!=2 else 10)+variant
            rad=crown*rng.uniform(.48,.92)
            x,z=round(a+rad*math.cos(ang)),round(b+rad*math.sin(ang))
            tip=rng.randint(int(h*.66),int(h*.94))
            start=(0,int(h*rise),0)
            bend=round(x*.68),max(int(h*rise)+1,tip-2),round(z*.68)
            limb(start,bend);limb(bend,(x,tip,z))
            s=leaves
            if kind==4 and j%4==2:s=sid('flowering_azalea_leaves[persistent=true,distance=1]')
            spray(x,tip,z,rng.uniform(2,3.3),rng.uniform(2,3.6),rng.uniform(2,3.3),s)
        spray(a,h-1,b,3.5,3.4,3.5)
        if kind==2:
            # 柳枝沿冠缘下垂，留出两格通行高度。
            tips={}
            for x,y,z in cloud:
                if x*x+z*z>crown*crown*.62:tips[x,z]=min(tips.get((x,z),100),y)
            for (x,z),y in tips.items():
                if rng.random()<.46:
                    for d in range(rng.randint(3,max(4,y-2))):
                        if y-d>=3:cloud[x,y-d,z]=leaves
    cloud.update(trunk)
    # Keep only foliage attached through a face to this tree. A noisy ellipsoid can leave
    # individual corner voxels, especially at the clipped tip of a narrow conifer.
    attached={(0,1,0)}
    spine=list(attached)
    for x,y,z in spine:
        for p in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            if p not in attached and p in cloud and p[1]>0:
                attached.add(p)
                spine.append(p)
    if len(attached)<len(cloud):cloud={k:v for k,v in cloud.items() if k in attached}
    rows=np.array([(*p,s) for p,s in cloud.items() if p[1]>0],dtype=np.int32)
    return tuple(rows.T)
@lru_cache(None)
def seedbed(key):
    # 保存的是原来参与抽样的位置和抽到的序号，不是强制落地的方块。
    # 遇到新墙、造岸、硬铺地或手植树木，仍按本次地形重新判断能否种植。
    with np.load(ROOT/'data/flora45.npz',allow_pickle=False) as data:
        pos=np.cumsum(data[key+'d'],dtype=np.int64)
        val=data[key+'v']
    assert pos.size==val.size and pos.size and pos[0]>=0 and pos[-1]<W*L and np.all(np.diff(pos)>0)
    return pos,val
def stable(key,x,z,upper,offset=0):
    pos,val=seedbed(key)
    ids=z.astype(np.int64)*W+x
    idx=np.minimum(np.searchsorted(pos,ids),len(pos)-1)
    known=pos[idx]==ids
    pick=val[idx].astype(np.int64)
    # 对旧版没有的点只用此处的序号与地理坐标。新增一株不会重排同一行其余花色。
    if np.any(~known):
        weight=sum((i+7)*ord(c) for i,c in enumerate(key))
        width=np.broadcast_to(upper,ids.shape)[~known]
        for j,h in zip(np.flatnonzero(~known),width):
            pick[j]=int(np.random.default_rng([1860,weight,int(ids[j])]).integers(int(h)))+offset
    return pick

def place_trees(A,g,seed=1953):
    H=g['height']
    rng=np.random.default_rng(seed)
    # Sub-canopy spacing and grove density vary with elevation, wetness, and distance to architecture.
    density=noise(8431,97)
    tone=noise(3141,166)
    step=11
    iz,ix=np.mgrid[15:L-17:step,15:W-17:step]
    ix=ix.ravel()+rng.integers(0,9,ix.size)
    iz=iz.ravel()+rng.integers(0,9,iz.size)
    allow=(g['firm'][iz,ix]>=8)&(g['lane'][iz,ix]>=5)&~g['wet'][iz,ix]
    dens=.38+.18*density[iz,ix]+.12*(H[iz,ix]>70)+.13*(g['inland'][iz,ix]<14)
    dens=np.where(g['garden'][iz,ix]==1,dens,np.where(g['buffer'][iz,ix]<60,dens*.48,dens*.18))
    allow&=(rng.random(ix.size)<dens)
    # Preserve palace parade ground, sight lines, and the long flanks of the racecourse.
    def rect(u,v,U,V):
        x,z=P(u,v);a,c=P(U,V)
        return (ix>=x)&(ix<=a)&(iz>=z)&(iz<=c)
    allow&=~(rect(340,884,439,1062)|rect(374,1061,402,1103)|rect(932,402,1310,473)|rect(1156,820,1193,868)|rect(1006,1090,1044,1148)|rect(128,688,212,901))
    shoreline=(g['inland'][iz,ix]<12)
    choice=rng.choice([0,1,2,3,4,5,6,7,8],size=len(ix),p=[.24,.22,.04,.10,.055,.08,.10,.115,.05])
    choice=np.where(shoreline & (rng.random(len(ix))<.63),2,choice)
    choice=np.where((H[iz,ix]>72)&(rng.random(len(ix))<.59),0,choice)
    choice=np.where((tone[iz,ix]>.45)&(choice==1),7,choice)
    choice=np.where(((rect(272,655,343,742)|rect(247,549,330,650)|rect(1117,667,1170,735)) & (rng.random(len(ix))<.65)),4,choice)
    choice=np.where(rect(119,396,184,491)|rect(509,466,565,537)|rect(875,1060,915,1143),6,choice)
    # All conifers and willow groups have several deterministic silhouettes.
    treeid=np.full(len(ix),-1,dtype='i2')
    treeid[allow]=stable('tree',ix[allow],iz[allow],13)
    for k in range(9):
        for variant in range(13):
            group=np.flatnonzero((choice==k)&(treeid==variant))
            # 耕云堂北檐至外河西北田畦。先分组再让开视线，保持其他园景树形序号。
            v=iz[group]
            a,b=2427-(172-v)*.97,2427-(172-v)*.29
            group=group[~((v>=13)&(v<172)&(ix[group]>=a-11)&(ix[group]<=b+11))]
            if not group.size:continue
            dx,dy,dz,ids=tree(k,variant)
            for batch in np.array_split(group,max(1,len(group)//75)):
                x=ix[batch,None]+dx
                z=iz[batch,None]+dz
                y=H[iz[batch],ix[batch]].astype('i4')[:,None]-LOW+dy
                old=A[z,y,x]
                ok=(old==0)|LEAVES[old]
                A[z[ok],y[ok],x[ok]]=np.broadcast_to(ids,x.shape)[ok]
    return int(allow.sum())
def stable_reeds(i,x,z):
    # 旧地点为 0 或 1。新位置每一级按 85% 概率伸长。
    key='reed'+str(i)
    pos,_=seedbed(key)
    ids=z.astype(np.int64)*W+x
    code=stable(key,x,z,100)
    return np.where(np.isin(ids,pos),code==1,code<85)
def details(A,g):
    rng=np.random.default_rng(1860)
    H=g['height']
    meadow=(~g['wet'])&~g['field']&(g['path']==0)&~g['rock']&(g['firm']>2)
    chance=noise(111,30)
    hit=rng.random(H.shape,dtype='f')
    small=meadow&(hit<(.065+.047*chance))&((g['garden']!=0)|(g['buffer']<100))
    z,x=np.nonzero(small)
    y=H[z,x].astype('i4')+1-LOW
    clear=(A[z,y,x]==0)&(A[z,y-1,x]==sid('grass_block'))
    z,x,y=z[clear],x[clear],y[clear]
    flowers=lut('grass grass grass grass grass fern fern grass grass fern dandelion poppy white_tulip oxeye_daisy blue_orchid lily_of_the_valley')
    j=stable('flower',x,z,np.where(chance[z,x]>.56,len(flowers),11))
    # 北远山村水关后于地形施工。播种时避开该处石岸、台基和造坡面，
    # 先确定随机数再避让，避免重排其余园区的花色。手工植栽与水关保护检查不变。
    from village_gate import _geometry
    gate=_geometry().blocks
    near=np.flatnonzero((x>=2222)&(x<=2362)&(z>=396)&(z<=460))
    taken=np.array([k for k in near if (x[k],y[k]+LOW,z[k]) in gate
                    or (x[k],y[k]+LOW-1,z[k]) in gate],dtype=np.int64)
    small[z[taken],x[taken]]=False
    plant=small[z,x]
    print('水关基址避开随机花草',len(taken),flush=True)
    A[z[plant],y[plant],x[plant]]=flowers[j[plant]]
    # 莲塘采用原版睡莲点叶。福海中央与行舟水道保持开阔。
    z,x=np.nonzero(g['wet']&(H>=62)&(g['firm']>5)&(hit<.083)&(chance>.52))
    clean=(A[z,66-LOW,x]==0)&(A[z,65-LOW,x]==WATER)
    # 两处为船路截面上的装饰叶，不改变护岸和水关构造。见 notes/舟游复核.md。
    clean&=~(((x==4271)&(z==2550))|((x==3349)&(z==846)))
    # 借用确有明水的过河口。只在播种前让开约四格，保留手工植栽、岸脚、石券与水底。
    passages=json.loads((ROOT/'notes/connectors.json').read_text('utf-8-sig'))
    avoid=np.zeros((L,W),'u1')
    for r in passages:
        path=np.array(r['points'],dtype='i4')[:,[0,2]]
        cv2.polylines(avoid,[path],False,1,8,cv2.LINE_8)
    print('不新增航线旁睡莲',int(np.count_nonzero(clean&(avoid[z,x]>0))),flush=True)
    clean&=avoid[z,x]==0
    A[z[clean],66-LOW,x[clean]]=sid('lily_pad')
    # 水边芦苇与溪畔花竹。
    reeds=meadow&(g['inland']==1)&(H==66)&(chance>.36)&(hit<.22)
    z,x=np.nonzero(reeds)
    # 甘蔗只能落在与水同一标高的沙土上。降低自然岸边的草根一格，保留原有明水。
    near=np.zeros(len(x),bool)
    for dx,dz in ((-1,0),(1,0),(0,-1),(0,1)):
        near|=A[z+dz,65-LOW,x+dx]==WATER
    free=(A[z,67-LOW,x]==0)&(A[z,68-LOW,x]==0)&(A[z,69-LOW,x]==0)&(A[z,65-LOW,x]!=WATER)
    eligible=near&free
    A[z[eligible],65-LOW,x[eligible]]=sid('coarse_dirt')
    A[z[eligible],66-LOW,x[eligible]]=sid('sugar_cane')
    for i in range(1,3):
        eligible&=stable_reeds(i,x,z)
        A[z[eligible],66+i-LOW,x[eligible]]=sid('sugar_cane')
    # 近树冠下被叶片覆盖的土径，改用有相近颜色且不会随更新消失的砂土。
    pz,px=np.nonzero((g['path']>0)&(g['path']<=5))
    py=H[pz,px].astype('i4')-LOW
    change=(A[pz,py,px]==sid('dirt_path'))&LEAVES[A[pz,py+1,px]]
    A[pz[change],py[change],px[change]]=sid('coarse_dirt')
    for u,v,r in [(464,732,77),(446,672,45),(261,601,50),(286,578,30),(343,536,44),(501,491,74),(619,653,42),(1053,708,50),(995,699,58),(858,908,57),(897,459,44),(790,970,65),(790,1086,70),(414,798,45)]:
        a,c=P(u,v)
        z,x=np.nonzero(meadow[c-r:c+r,a-r:a+r]&(hit[c-r:c+r,a-r:a+r]<.025))
        z+=c-r;x+=a-r
        ok=((x-a)**2+(z-c)**2<r*r)&(g['firm'][z,x]>4)&(g['lane'][z,x]>3)
        x=x[ok];z=z[ok]
        sizes=stable('b'+str(u)+'_'+str(v),x,z,9,6)
        # 原版竹子不能栽在岸边凝灰岩和安山岩上。
        base=A[z,H[z,x].astype('i4')-LOW,x]
        suitable=np.isin(base,lut('grass_block dirt coarse_dirt podzol rooted_dirt sand gravel moss_block'))
        x=x[suitable];z=z[suitable];sizes=sizes[suitable]
        for j in range(14):
            y=H[z,x].astype('i4')+1+j-LOW
            ok=(j<sizes)&(A[z,y,x]==0)
            if j:ok&=np.isin(A[z,y-1,x],bamboo)
            tip=np.clip(sizes-j-1,0,2)
            A[z[ok],y[ok],x[ok]]=bamboo[tip[ok]]
    return int(small.sum())
bamboo=lut('bamboo[age=1,leaves=large,stage=1] bamboo[age=1,leaves=small] bamboo[age=1]')

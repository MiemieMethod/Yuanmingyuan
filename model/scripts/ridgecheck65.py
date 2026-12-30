"""核对图录588卷首底图所加山体。逐列交叉读取两版发行存档，并保留在各自预测高度上的实际方块。"""
from pathlib import Path
import numpy as np,cv2,json,sys,hashlib,base64,csv
from collections import Counter
import compose as c
from stage import CACHE
from blockstates import NAME,AIR
root=c.ROOT;tmp=root/'tmp'
assert CACHE==tmp/'stage75'
audit=tmp/'audit75'
doc=audit/'六处接岸与湖上行舟'
doc.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def hist(d):return {str(int(h)):int(i)for h,i in zip(*np.unique(d,return_counts=True))}
with np.load(CACHE/'regrade.npz')as p:
    height=p['after'];wet=p['wet'];gard=p['garden'];fixed=p['protected'];path=p['lanes']
with np.load(root/'data/relief60/relief588.npz')as p:
    draws=p['lines'];rock=p['stone']
with np.load(CACHE/'raised588.npz')as p:
    x=p['col'].astype('i4');z=p['row'].astype('i4');old=p['old'];new=p['new']
assert len(x)==len(np.unique(z*5632+x))==1424823
assert np.array_equal(height[z,x],new)
assert (new>old).all() and not np.any(fixed[z,x]|wet[z,x]|(draws[z,x]!=0))
added=new-old
N=len(x)
codes=z//512*11+x//512
order=np.argsort(codes,kind='stable')
bounds=np.searchsorted(codes[order],np.arange(89))
SOILS=np.array([n in 'dirt clay coarse_dirt gravel sand stone grass_block rooted_dirt moss_block cobblestone mossy_cobblestone tuff andesite podzol mud'.split()for n in NAME])
air=np.isin(NAME,['air','cave_air','void_air'])
passable=np.isin(NAME,'air cave_air void_air grass tall_grass fern large_fern azure_bluet cornflower dandelion poppy peony lilac rose_bush lily_of_the_valley allium dead_bush snow vine'.split())
passable|=np.array([k.endswith('_leaves')for k in NAME])
def stats(arr):
    return Counter(NAME[i]for i in arr)
sources=[]
pairs=[]
for edition in (74,75):
    sub=tmp/f'audit{edition}/步行网络'
    meta=read(sub/'Java复读.json')
    assert meta['different']==0 and meta['chunks']=={74:87627,75:87627}[edition] and meta['tag']=='Yuanmingyuan_1860_v'+str(edition-10)
    sources.append(meta['zip'])
    upper,cap,above=[np.zeros(N,dtype='u2')for j in range(3)]
    for row in meta['rows']:
        c.check()
        u=row['x'];v=row['z'];idx=v*11+u
        ii=order[bounds[idx]:bounds[idx+1]]
        if not len(ii):continue
        assert sha(sub/'存档复读'/f'{u}-{v}.deflate')==row['sha']
        tile=c.load_region(u,v,sub/'存档复读')
        xx=x[ii]%512;zz=z[ii]%512;hh=new[ii].astype('i2')-c.LOW
        upper[ii]=tile[zz,hh,xx]
        above[ii]=tile[zz,hh+1,xx]
        cap[ii]=tile[zz,old[ii].astype('i2')-c.LOW,xx]
    pairs.append((upper,above,cap))
    print('edition',edition,stats(upper).most_common(12),stats(above).most_common(10),flush=True)
prev,top=pairs
confirmed=SOILS[top[0]]
changed=confirmed&passable[prev[0]]
bare=confirmed&passable[top[1]]
stone=rock[z,x].astype(bool)
print('山体',int(confirmed.sum()),int(changed.sum()),int(bare.sum()),int(stone.sum()),'细分',hist(added),'分园',hist(gard[z,x]),flush=True)
report=dict(sources=sources,raised=N,predicted=hist(added),material=stats(top[0]),was=stats(prev[0]),upper=stats(top[1]),soils=int(confirmed.sum()),surface=int(bare.sum()),fromOpen=int(changed.sum()),stacks=int(stone.sum()),stoneBlocks=stats(top[0][stone]),fixed=0,lines=0,wet=0)
np.savez_compressed(audit/'raised-game.npz',X=x.astype('u2'),Z=z.astype('u2'),old=old,new=new,before=prev[0],after=top[0],above=top[1],isStone=stone)
# 分开山体高度和图录增量。插图本无等高线，阴影只提示模型坡向。
def landscape():
    c.check()
    h=height.astype('f')
    mask=(gard>0)
    print('范围',mask.sum(),wet.sum(),mask[wet].sum(),int(h.min()),int(h.max()),flush=True)
    shade=cv2.GaussianBlur(h,(9,9),1.6)
    sy,sx=np.gradient(shade)
    light=np.clip((sx*.75+sy*.52)*31,-36,36)
    h[wet]=65
    rel=np.clip((h-68)*.09,0,1)
    green=np.array((215,214,183),'f')
    high=np.array((80,115,86),'f')
    rgb=green+(high-green)*rel[:,:,None]+light[:,:,None]
    rgb[path>0]=[224,203,164]
    rgb[wet]=[104,156,164]
    rgb[(~mask)&~wet]=[235,230,212]
    rgb[(~mask)&wet]=[178,197,187]
    def save(image,tag):
        image=cv2.resize(np.clip(image,0,255).astype('uint8'),(1408,1024),interpolation=cv2.INTER_AREA)
        file=audit/f'terrace-{tag}.webp'
        ok,b=cv2.imencode('.webp',np.ascontiguousarray(image[:,:,::-1]),[cv2.IMWRITE_WEBP_QUALITY,92])
        assert ok
        file.write_bytes(b.tobytes())
        return sha(file)
    a=save(rgb,'height')
    rgb=rgb*.44+np.array([235,230,212],dtype='f')*.56
    t=(added.astype('f')/12)**.62
    rgb[z,x]=np.array([224,176,95])+t[:,None]*np.array([-89,-124,-68])
    rgb[z[stone],x[stone]]=np.array([79,64,70])
    b=save(rgb,'extra')
    return [a,b]
assert N==1424823
empty=np.where(air[top[0]])[0]
untopped=[[int(x[i]),int(z[i]),int(old[i]),int(new[i]),NAME[top[2][i]]]for i in empty]
# 由入口至桥头的择坡和外水疏通位于地形之后。逐列追到最终地面或槽底。
import csv
lower=[]
from functools import lru_cache
fetch=lru_cache(3)(c.load_region)
back=np.flatnonzero(np.isin(np.array(NAME)[top[0]],['air','cave_air','void_air','fern','grass','water']))
for i in sorted(back,key=lambda i:codes[i]):
    xx,zz,h,j=map(int,(x[i],z[i],new[i],old[i]))
    col=fetch(xx//512,zz//512,sub/'存档复读')[zz%512,:,xx%512]
    at=lambda y:NAME[col[y-c.LOW]]
    t=h
    while t>c.LOW and at(t)in ('air','cave_air','void_air','fern','grass'):t-=1
    assert t>c.LOW
    if 51<=xx<=59 and 518<=zz<=2450:k='西垣夹道'
    elif 2198<=xx<=2207 and 2836<=zz<=2846:k='含晖东南闸' if at(t)=='water' else '含晖东南闸护岸'
    elif 1014<=xx<=1050 and 1356<=zz<=1366:k='全璧堂东湾双凹'
    elif 3094<=xx<=3100 and 2227<=zz<=2239:k='松风萝月南水坞'
    elif 3408<=xx<=3420 and 276<=zz<=732:k='西洋楼西夹道'
    elif 3630<=xx<=3808 and 538<=zz<=543:k='方外观北渠岸'
    elif (xx,zz)==(803,1503):k='万方安和东北水缘'
    elif 122<=xx<=136 and 204<=zz<=214:k='西池西北响水'
    elif 2925<=xx<=2935 and 550<=zz<=568:k='三潭南岗鞍口'
    elif xx==2341 and zz in (2614,2615):k='西爽村南岸'
    else:raise ValueError((xx,zz))
    q=t
    if k=='三潭南岗鞍口':
        assert 1<=h-t<=3 and at(t) in ('grass_block','white_tulip','lily_of_the_valley','coarse_dirt')
        if at(t)!='grass_block' and at(t)!='coarse_dirt':assert at(t-1)=='grass_block'
        else:assert at(t-1) not in ('air','cave_air','void_air','water')
    elif k=='含晖东南闸':
        assert t==65 and at(t)=='water'
        while q>c.LOW and at(q)=='water':q-=1
        assert q==63 and at(q) in ('stone','sand','clay','gravel')
    elif k=='西池西北响水':
        assert 0<=h-t<=2 and 66<=t<=70
        while q>c.LOW and at(q)=='water':q-=1
        assert h-4<=q<=h and at(q) in ('andesite','mossy_cobblestone','stone','gravel','cobblestone')
    elif k=='万方安和东北水缘':
        q=t-1;assert t==65 and at(t)=='water' and at(q)=='gravel' and h==68
    elif k=='全璧堂东湾双凹':
        assert 1<=h-t<=3 and at(t)in ('dirt','stone')
        assert at(t-1) in ('dirt','stone')
    elif k=='松风萝月南水坞':
        assert 1<=h-t<=2 and at(t) in ('spruce_planks','polished_andesite','dark_oak_log')
    elif k=='含晖东南闸护岸':
        assert t==h-1 and at(t)in ('stone','tuff','andesite')
    else:
        assert t==h-1 and at(t)in ('grass_block','coarse_dirt','gravel','packed_mud','andesite')
        assert at(t-1) not in ('air','cave_air','void_air','water')
    lower.append([k,xx,zz,j,h,at(h),t,at(t),q,at(q)])
assert sorted(r[1:3]+r[4:] for r in lower)==sorted(read(audit/'ridgeStudy.json'))
assert len(lower)==698
breakdown=Counter(t[0]for t in lower)
assert breakdown=={'西垣夹道':350,'西洋楼西夹道':49,'方外观北渠岸':37,'含晖东南闸':52,'含晖东南闸护岸':8,'全璧堂东湾双凹':50,'松风萝月南水坞':16,'万方安和东北水缘':1,'西池西北响水':21,'三潭南岗鞍口':112,'西爽村南岸':2}
assert Counter(t[-1]for t in lower if t[0]=='含晖东南闸')=={'clay':5,'gravel':31,'stone':13,'sand':3}
paper=doc/'夹道与水口降坡.csv'
with paper.open('w',encoding='utf-8-sig',newline='')as stream:
    o=csv.writer(stream,lineterminator='\n')
    o.writerow(['位置','X','Z','原高','整地标高','标高层实材','成品层','成品材','地面或槽底高','地面或槽底材'])
    o.writerows(lower)
report['regraded']=dict(places=breakdown,blocks=len(lower),loweredDry=sum(v[4]>v[6] and v[7]!='water' for v in lower),depths=Counter(str(v[4]-v[6])for v in lower),sha=sha(paper))
print('调整',report['regraded'],flush=True)
oldreport=read(tmp/'audit74/桃花洞与三园戏台/图录588山地核对.json')
assert oldreport['material']==report['was'] and report['stacks']==oldreport['stacks']==2622
assert len(untopped)==int(air[top[0]].sum()) and report['material']['fern']==1
assert report['soils']>1421000 and report['surface']>1408000 and report['fromOpen']>=0
# 以未签字的整园试装独立复算三层，对比归档区块取出的顶层、顶上一格与原高。
for row in meta['rows']:
    c.check()
    u,v=row['x'],row['z'];idx=v*11+u
    ii=order[bounds[idx]:bounds[idx+1]]
    if not len(ii):continue
    ref=c.load_region(u,v,tmp/'trial75/buffer/grid')
    for k,elevation in enumerate([new[ii].astype('i2'),new[ii].astype('i2')+1,old[ii].astype('i2')]):
        values=ref[z[ii]%512,elevation-c.LOW,x[ii]%512]
        assert np.array_equal(values,top[k][ii]),(k,u,v,len(np.flatnonzero(values!=top[k][ii])))
report['trialSamples']=3*N
assert Counter((u[4]-u[6],u[7])for u in lower if u[0]=='全璧堂东湾双凹')=={(1,'dirt'):25,(2,'dirt'):24,(3,'stone'):1}
# 以旧存档为参照，两个坡脚的改动均在表层，不得侵水。下表含非卷首补高列。
prev=data0=tmp/'audit73/步行网络/存档复读'
cur=tmp/'audit75/步行网络/存档复读'
x0,z0=1000,1330
ba,bb=[c.region_box(x0,z0,1066,1381,h)for h in (prev,cur)]
delta=np.argwhere(ba!=bb)
from blockstates import string
archive=root/'data/relief60/headland64.json'
assert sha(archive)=='513c5a98da7efad1724e37048742fd754c233f563057d3ed2ea2e8bacacb15f9'
record=read(archive)
local=[cell for cell in record['cells']if 1000<=cell[0]<1066 and 1330<=cell[2]<1381]
fresh=[[int(dx)+x0,int(dy)+c.LOW,int(dz)+z0,string(ba[dz,dy,dx]),string(bb[dz,dy,dx])]for dz,dy,dx in delta]
assert len(fresh)==107 and sorted(local)==sorted(fresh)
assert all(71<=h<=73 and 'water'not in [a,b]for xx,h,zz,a,b in fresh)
assert np.array_equal(ba[:,:71-c.LOW,:],bb[:,:71-c.LOW,:])
report['path1747']=dict(changed=len(fresh),heights=Counter(p[1]for p in fresh),steps=448,sha=sha(archive),cells=sorted(fresh))
def section(s,u):
    nz=[s[z-z0,:,u-x0]for z in range(1350,1379)]
    return [max(y+c.LOW for y,v in enumerate(col) if SOILS[v])for col in nz]
report['bays']=[dict(x=u,z0=1350,before=section(ba,u),after=section(bb,u))for u in (1018,1047)]
report['untopped']=untopped
report['images']=landscape()
report['dataSha']=sha(audit/'raised-game.npz')
(doc/'图录588山地核对.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('PASS 588 hills',N,report['soils'],report['surface'],report['fromOpen'],report['stacks'])

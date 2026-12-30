"""步行检查三园底图铺路掩膜的每个相邻格和指定的直桥、斜桥各列桥面，独立解读路径范围内的方块。"""
from pathlib import Path
import os,sys,json,hashlib
from functools import lru_cache
from collections import Counter
import numpy as np
from stage import CACHE,ROOT,W,L
from walkshape import Walkable
from walkroute import verify,guard
from blockstates import NAME,sid
from anvil import LOW,decode_chunk
import compose
def scan(cache,report,doc,source,loader=None):
    # 分组读取，边界处连同目标格的外一列一起检验。58 至 78 层覆盖所有底图铺面及头顶。
    assert source in ('grid','lettergrid','Anvil','ZIP')
    Y0=58;Y1=79
    used=set()
    if loader:
        @lru_cache(1536)
        def part(cx,cz):
            guard()
            used.add((cx,cz))
            if not(0<=cx<W//16 and 0<=cz<L//16):return np.zeros((16,Y1-Y0,16),'u2')
            return decode_chunk(loader(cx,cz))[:,64+Y0:64+Y1,:].copy()
        def board(x,z,X,Z):
            g=np.empty((Z-z,Y1-Y0,X-x),'u2')
            for i in range(x//16,(X-1)//16+1):
                for j in range(z//16,(Z-1)//16+1):
                    a,b=i*16,j*16
                    u,v=max(x,a),min(X,a+16)
                    r,s=max(z,b),min(Z,b+16)
                    g[r-z:s-z,:,u-x:v-x]=part(i,j)[r-b:s-b,:,u-a:v-a]
            return Walkable(g,x,z,Y0)
    else:
        if not hasattr(compose.load_region,'cache_info'):
            compose.load_region=lru_cache(12)(compose.load_region)
        def board(x,z,X,Z):
            return Walkable(compose.region_box(x,z,X,Z,cache/source)[:,Y0-LOW:Y1-LOW,:],x,z,Y0)
    with np.load(cache/'path-grade.npz')as base:
        flat=base['address'];height=base['after'];old=base['before']
        cover=base['canopy'];p,q=base['edges']
    with np.load(cache/'regrade.npz')as top:
        mask=top['lanes']>0
        assert np.array_equal(flat,np.flatnonzero(mask))
        assert not top['wet'][mask].any()
    # 退铺在造地之后完成。这里先校对改作草地或坡脚的全部旧格，再将岸路逐点登记。
    paper=Path(doc).with_name('lanes68.json')
    assert hashlib.sha256(paper.read_bytes()).hexdigest()=='b11bfefac2ea2b75e81dc9ab94ca62f3ac7a726b2e1ef16ea8dbb7215681d8c8'
    survey=json.loads(paper.read_bytes())
    retire=survey['天宇空明']+survey['绮春园宫门']+survey['横街南折院']+survey['前湖退铺']
    assert len(flat)==247794 and len(retire)==len({(x,z)for x,z,*_ in retire})==4095
    heights=np.zeros((L,W),np.uint16)
    heights.ravel()[flat]=height
    for tag in ['天宇空明','绮春园宫门','横街南折院','前湖退铺']:
        items=survey[tag];X,Z=zip(*[item[:2]for item in items])
        x0,z0=min(X)-2,min(Z)-2
        sheet=board(x0,z0,max(X)+3,max(Z)+3)
        for x0i,z0i,h,oldid,newid in items:
            assert mask[z0i,x0i] and heights[z0i,x0i]==h
            assert sheet.A[z0i-z0,(h+31)//32-1-Y0,x0i-x0]==newid,(x0i,z0i,newid)
            if oldid==newid:assert (x0i,z0i) in ((3364,373),(3364,375),(3360,395),(737,2959),(750,2956))
            heights[z0i,x0i]=0
    for trail in survey['岸路'].values():
        assert all(abs(x-X)+abs(z-Z)==1 for (x,y,z),(X,Y,Z)in zip(trail,trail[1:]))
        for xh,yh,zh in trail:
            assert yh*32==int(yh*32) and heights[zh,xh] in (0,yh*32)
            heights[zh,xh]=yh*32
    # 前湖南路逐格登记。独立核对表内的踏步高、路面材料和撤铺区，再汇入全图。
    patches={}
    assert len(survey['前湖南路'])==7521
    assert len(survey['扇面湖横路'])==833
    for xh,zh,h,state in survey['前湖南路']+survey['扇面湖横路']:
        assert 0<=xh<W and 0<=zh<L and heights[zh,xh]==0 and 64*32<=h<=69*32
        heights[zh,xh]=h
        patches.setdefault((xh//128*128,zh//128*128),[]).append([xh,zh,h,state])
    for (x0,z0),strip in patches.items():
        sheet=board(x0,z0,x0+128,z0+128)
        for xh,zh,h,state in strip:
            assert sheet.A[zh-z0,(h+31)//32-1-Y0,xh-x0]==state,(xh,zh,h,state)
    mask=heights>0
    flat=np.flatnonzero(mask).astype('i4')
    height=heights.ravel()[flat]
    assert len(flat)==247794-1833+224-4-1890+410-372+7521+833==252683
    del heights
    src=[];dst=[]
    for off,neighbor in [(1,mask[:,1:]&mask[:,:-1]),(W,mask[1:]&mask[:-1])]:
        z0,x0=np.nonzero(neighbor)
        pos=z0*W+x0
        src.append(np.searchsorted(flat,pos))
        dst.append(np.searchsorted(flat,pos+off))
    p=np.concatenate(src);q=np.concatenate(dst)
    print('复测退铺与土径',len(retire),sum(map(len,survey['岸路'].values())),len(flat),len(p),flush=True)
    assert np.min(height)>=32*(Y0+2)and np.max(height)<=32*(Y1-4)
    n=len(flat);edgeCount=int((mask[:,1:]&mask[:,:-1]).sum()+(mask[1:]&mask[:-1]).sum())
    assert len(p)==len(q)==edgeCount
    assert np.unique((p.astype('i8')*n+q)).size==len(p)
    assert np.all(np.isin(flat[q]-flat[p],[1,W]))
    assert not np.any(((flat[q]-flat[p])==1)&(flat[p]//W!=flat[q]//W))
    x=flat%W;z=flat//W
    usage=Counter()
    S=128;tags=(z//S)*(W//S)+x//S
    inds=np.argsort(tags,kind='stable')
    edge=np.argsort(tags[p],kind='stable')
    uniques,first=np.unique(tags[inds],return_index=True)
    bounds=np.searchsorted(tags[p][edge],uniques)
    bad=[];land=0;ne=0;seen=0;enc=hashlib.sha256()
    def flags(items):
        enc.update(np.ascontiguousarray(items,dtype='<u2').tobytes())
    for j,t in enumerate(uniques):
        guard()
        I=inds[first[j]:first[j+1]if j+1<len(uniques)else n]
        R=edge[bounds[j]:bounds[j+1]if j+1<len(uniques)else edgeCount]
        a,b=int(min(x[I]))-2,int(min(z[I]))-2
        f=board(a,b,int(max(x[I]))+4,int(max(z[I]))+4)
        for k in I:
            u,v,h=int(x[k]),int(z[k]),height[k]/32
            if not any(m==h for m,c in f.at(u,v)):bad.append(('stand',u,v,h,f.at(u,v)))
            state=int(f.A[v-b,int(np.ceil(h))-1-Y0,u-a])
            usage[NAME[state]]+=1
            land+=1
        flags(np.stack([x[I],z[I],height[I],f.A[z[I]-b,(height[I].astype('i4')+31)//32-1-Y0,x[I]-a]],axis=1))
        for k in R:
            i=int(p[k]);r=int(q[k])
            a1=(int(x[i]),height[i]/32.,int(z[i]));a2=(int(x[r]),height[r]/32.,int(z[r]))
            dx=a2[0]-a1[0];dz=a2[2]-a1[2]
            v1=f.step(a1,dx,dz);v2=f.step(a2,-dx,-dz)
            if v1!=a2 or v2!=a1:bad.append(('step',a1,a2,v1,v2))
            ne+=1
        seen+=1
        if j%80==0:print('lane test',seen,land,ne,len(used),'errors',len(bad),flush=True)
        assert len(bad)<20,bad[:4]
    assert not bad,bad[:5]
    assert land==n and ne==edgeCount
    routes=json.loads(Path(doc).read_bytes())
    lengths=columns=0
    for t in routes:
        guard()
        # 斜桥端点有向。按每条桥道实际经过的格取包围盒，包含折转处和两侧。
        assert len(t['columns'])==t['width']-2
        xs,ys,zs=zip(*(p for column in t['columns'] for p in column))
        assert min(ys)>Y0 and max(ys)+2<Y1
        f=board(min(xs)-8,min(zs)-8,max(xs)+9,max(zs)+9)
        for row in t['columns']:
            P=[tuple(a)for a in row]
            assert not verify(f,P,-1) and not verify(f,P[::-1],-1)
            lengths+=len(P)-1;columns+=1
            flags(P)
    stats=dict(retired=len(retire),shore=sum(len(survey['岸路'][k])for k in ['沿纵房','折入南岸']),westCourt=410,frontLake=7521,fanRoad=833,source=source,nodes=land,edges=ne,directed=2*ne,failures=len(bad),chunks=len(used),crossings=len(routes),
               strips=columns,stripSteps=lengths*2,surface=usage,sha256=enc.hexdigest())
    report.mkdir(exist_ok=True,parents=True)
    goal=report/('roads-'+source+'.json')
    goal.write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n','utf8')
    print('PASS streets',stats)
    return stats
def main():
    import volume
    d=ROOT/'data/relief60/bridge-decks64.json'
    if len(sys.argv)<2:scan(CACHE,volume.audit,d,'lettergrid')
    elif len(sys.argv)==2:
        assert sys.argv[1]=='Anvil'
        scan(CACHE,volume.audit,d,'Anvil',lambda i,j:volume.read_chunk(volume.folder,i,j))
    else:
        s,loader=volume.unpack(*sys.argv[1:])
        try:scan(CACHE,volume.audit,d,'ZIP',loader)
        finally:s.close()
if __name__=='__main__':main()

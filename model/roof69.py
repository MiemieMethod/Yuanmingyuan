"""中式瓦作。将同一铺瓦面的相邻瓦垄分出半格高差。只在最终状态表上工作。"""
from pathlib import Path
import json, hashlib
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
import blockstates as bs

HERE=Path(__file__).resolve().parent
ROOT=Path(bs.__file__).resolve().parent
# 面瓦、半瓦、原有收边材料。琉璃色按本屋保留。
FAMILIES=(
 ('灰','deepslate_tiles','deepslate_tile','polished_deepslate','deepslate_brick'),
 ('绿','dark_prismarine','dark_prismarine','prismarine_bricks','prismarine_brick'),
 ('黄','cut_sandstone','cut_sandstone','yellow_terracotta','sandstone'),
 ('黑','polished_blackstone_bricks','polished_blackstone_brick','polished_blackstone','blackstone'),
 ('蓝','warped_planks','warped','blue_terracotta','warped'),
 ('砖红','bricks','brick','none','brick'),
 ('木色桥顶','spruce_planks','spruce','none','spruce'),
 ('浅竹色亭顶','bamboo_mosaic','bamboo_mosaic','none','bamboo_mosaic'))
W=5632
L=4096

def _guard(check):
    if any((p/'PAUSE').exists() for p in (Path('.'),ROOT,ROOT.parent)):
        raise InterruptedError('PAUSE')
    if check is not None: check()

def _tables():
    fam=np.zeros(bs.N,'i1')
    kind=np.zeros(bs.N,'i1')
    # 1 下半砖，2 整瓦，3 收脊，4 楼梯，5 墙，6 上半砖（仅作参照）
    for j,(_,full,base,edge,other) in enumerate(FAMILIES,1):
        for name in (edge,edge+'_slab',edge+'_stairs',edge+'_wall',
                     other+'_slab',other+'_stairs',other+'_wall',
                     base+'_wall',base+'_stairs',base+'_slab',full):
            if name not in bs.SPAN:continue
            for i in range(bs.SPAN[name].start,bs.SPAN[name].stop):
                p=bs.PROP[i]
                if p.get('waterlogged')=='true':continue
                fam[i]=j
                kind[i]=(2 if name==full else 4 if name.endswith('_stairs') else
                         5 if name.endswith('_wall') else
                         6 if p.get('type')=='top' else 1 if name==base+'_slab' and
                         p.get('type')=='bottom' else 3)
    for name in ('deepslate_bricks',):
        fam[bs.SPAN[name]]=1
        kind[bs.SPAN[name]]=3
    half=np.array([p is not None and p.get('type')=='bottom' and n.endswith('_slab')
                   for n,p in zip(bs.NAME,bs.PROP)],'i1')
    return fam,kind,half
FAM,KIND,HALF=_tables()

def _collect(regions,low,check):
    points=[]
    for ox,oz,A in regions:
        _guard(check)
        start=max(3,67-low)
        # 包括高低两层檐。临空面上要再有一格净空，免与罩棚或额枋粘连。
        a=A[:,start:-2,:]
        z,y,x=np.nonzero((a!=0)&(A[:,start+1:-1,:]==0))
        y+=start
        v=A[z,y,x]
        f=FAM[v];X=x+ox;Z=z+oz;Y=y+low
        # 三处非通用色的屋盖只在实测范围内认定，其他砖地、木构和编竹棚不入表。
        q=((f>0)&(f<=5))|((f==6)&(abs(X-2708)<=18)&(Z>=1282)&(Z<=1292)&(Y>=78)&(Y<=82))
        q|=(f==7)&(abs(X-1886)<=4)&(Z>=473)&(Z<=505)&(Y>=77)&(Y<=79)
        q|=(f==8)&(abs(X-1076)<=7)&(abs(Z-482)<=7)&(Y>=77)&(Y<=81)
        x,y,z=x[q],y[q],z[q]
        points.append(np.column_stack((x+ox,y+low,z+oz,v[q],A[z,y-1,x],
                                      A[z,y-2,x],A[z,y-3,x],A[z,y+2,x])).astype('u2'))
    return np.vstack(points)

class Field:
    """稀疏表每行一个瓦顶。四邻依次为西、东、北、南，缺位统一指向空哨兵。"""
    def __init__(self,points,check=None):
        p=np.vstack((points,np.zeros((1,8),'u2')))
        self.x,self.y,self.z,self.v,self.under,self.b2,self.b3,self.above=p.T.astype('i4')
        self.n=len(p)
        self.f=FAM[self.v]
        self.k=KIND[self.v]
        self.h=2*self.y+2-HALF[self.v]
        self.u=self.x+self.z*W
        self.ID=np.arange(len(p),dtype='i4')
        self.links=self._links(check)
        self.dt=self.h[self.links]-self.h
        self.dt[self.links==self.n-1]=0

    def _links(self,check):
        # 跨分片同一世界坐标。重檐同一投影有多层，优先取得同材且最接近的一层。
        u=self.u
        N=self.n-1
        order=np.argsort(u,kind='stable').astype('i4')
        s=u[order]
        start=np.flatnonzero(np.r_[True,s[1:]!=s[:-1]])
        depth=np.diff(np.r_[start,self.n])
        layers=[]
        for j in range(depth.max()):
            a=np.full(W*L+W+1,N,'i4')
            pick=order[start[depth>j]+j]
            a[u[pick]]=pick
            layers.append(a)
        out=[]
        for d in (-1,1,-W,W):
            _guard(check)
            best=np.full(self.n,N,'i4')
            cost=np.full(self.n,6,'i4')
            for a in layers:
                n=a[u+d]
                c=np.abs(self.h[n]-self.h)
                ok=(c<cost)&(self.f[n]==self.f)&(n!=N)
                best[ok]=n[ok]
                cost[ok]=c[ok]
            out.append(best)
        return np.stack(out)

    def clusters(self,mask=None,lim=4):
        a=self.links
        ok=(a!=self.n-1)&(np.abs(self.dt)<=lim)
        if mask is not None:ok&=mask&mask[a]
        i,j=np.nonzero(ok)
        mat=csr_matrix((np.ones(len(i),'?'),(j,a[i,j])),shape=(self.n,self.n))
        return connected_components(mat,directed=False)[1]

# 西式建筑群、石屏、展示实体净空。西洋楼地带只放行四间独立中式灰瓦房的面瓦。
def _reserve(a):
    x,y,z=a.x,a.y,a.z
    def box(l,t,r,b):return (x>=l)&(x<=r)&(z>=t)&(z<=b)
    core=(box(3401,138,3591,877)|box(3592,557,4110,717)|
          box(4040,461,4359,718)|box(4360,568,5084,721))
    houses=(a.f==1)&((box(3593,587,3611,609)|box(3593,687,3611,709))|
                       (box(5039,589,5077,607)|box(5039,689,5077,707)))
    block=core&~houses
    for l,t,r,b,high in (
        (1275,2685,1317,2695,86),(298,882,383,963,85),
        (2902,496,2919,517,75),(1456,734,1499,776,88),
        (1505,961,1513,968,75),(1723,1292,1726,1295,75),
        (1926,1326,1940,1338,78),(2728,1375,2758,1388,78),
        (4290,1498,4320,1567,82),(1264,2410,1268,2429,80),
        (217,2376,225,2380,78),(259,2376,267,2380,78)):
        block|=box(l,t,r,b)&(y<=high)
    # 铺市黑色山墙盖脊和正脊横穿连续开间。
    block|=(a.f==4)&box(4275,1273,4390,1570)
    return block

def _analyze(a,check=None):
    k=a.k
    stairmap=np.array([(bs.NAME[i] in ('deepslate_tile_stairs','bamboo_mosaic_stairs') and
                        bs.PROP[i]['half']=='bottom' and bs.PROP[i]['shape']=='straight')
                       for i in range(bs.N)])
    stair=stairmap[a.v]
    a.reserved=_reserve(a)
    # 低垣与低房两边伸出的底半瓦。纳入的只限下面临空、同材成片、顶面有空的支檐。
    a.low=(a.y==70)&(a.v==bs.sid('deepslate_tile_slab'))&(a.under==0)&(a.above==0)
    base=((a.y>=71)|a.low)&~a.reserved
    # 部分窄垣与廊顶用上半砖挑檐，完整顶面上可以落一片薄瓦。
    a.topTile=base&(a.v==bs.sid('deepslate_tile_slab[type=top]'))&(a.above==0)
    tile=base&((k==1)|(k==2)|stair|a.topTile)
    ridge=base&((k==3)|(k==5))
    n=a.links
    h=a.h
    d=a.dt
    # 由水平等高线与局部坡降定流水轴，三格圆转卷棚按两坡的共同方向延伸。
    flat=[]
    rise=[]
    for j in range(4):
        _guard(check)
        p=n[j]
        line=np.zeros(a.n,'i2')
        grade=np.zeros(a.n,'i2')
        ok=tile.copy()
        for step in range(1,6):
            ok&=tile[p]&(np.abs(h[p]-h)<=2*step)
            line+=np.where(ok&(h[p]==h),6-step,0).astype('i2')
            grade+=np.where(ok&(h[p]!=h),5-step,0).astype('i2')
            p=n[j,p]
        flat.append(line)
        rise.append(grade)
    fx,fz=flat[0]+flat[1],flat[2]+flat[3]
    gx,gz=rise[0]+rise[1],rise[2]+rise[3]
    # 正值为南北向落水。等高线横跨两格以上时优先连续同向。
    score=(fx-fz)*2+gz-gx
    good=tile[n]&(np.abs(d)<=2)
    near=good&(d==0)
    for i in range(2):
        score=(score*3+(score[n]*(good+near.astype('i2'))).sum(axis=0,dtype='i2'))
        score=np.clip(score,-240,240)
    zflow=score>=0
    axis=np.where(zflow,2,0)
    def pair(v):
        return v[axis,a.ID],v[axis+1,a.ID]
    prev,nex=pair(n)
    left,right=n[2-axis,a.ID],n[3-axis,a.ID]
    dp,dn=pair(d)
    # 瓦脊只作边界，挂牌、挑梁、同色彩画不能单独生成坡。
    along=(tile[prev]&(abs(dp)<=2))|(tile[nex]&(abs(dn)<=2))
    cross=(tile[left]&(h[left]==h))|(tile[right]&(h[right]==h))
    grade=((tile[prev]|ridge[prev])&(abs(dp)>0)&(abs(dp)<=2))|(
           (tile[nex]|ridge[nex])&(abs(dn)>0)&(abs(dn)<=2))
    # 正脊、凸起山梢及戗脊。原脊材与压在原脊上的半瓦不动。
    peak=(dp<0)&(dn<0)
    side_peak=((h[left]<h)&(h[right]<h))&((left!=a.n-1)|(right!=a.n-1))
    seat=(KIND[a.under]==3)&(FAM[a.under]==a.f)
    hip=(~cross)&(side_peak|peak)&((dp<0)|(dn<0))&(
          (h[left]<h)|(h[right]<h))
    edge=side_peak&~cross&((left==a.n-1)|(right==a.n-1))
    a.ridge=ridge|(tile&(peak|seat|hip|edge))
    # 离散反阶出现“整、同高下半、上一级整、同高下半”连续两组才修。
    # 分开跨过横脊的两个坡面，在已确定的坡向内检测。
    fix=np.zeros(a.n,bool)
    late=np.zeros(a.n,bool)
    slope=np.full(a.n,-1,'i1')
    for j in range(4):
        i1=n[j]
        i2=n[j,i1]
        i3=n[j,i2]
        group=tile&(a.f==1)&(k==2)&(k[i1]==1)&(h[i1]==h-1)&cross
        seq=group&group[i2]&(h[i2]==h+2)&(zflow==(j>=2))
        for ii in [a.ID,i1,i2,i3]:
            fix[ii[seq]]=True
            slope[ii[seq]]=j
        ext=n[j,i3]
        tail=seq&tile[ext]&(k[ext]==2)&(h[ext]==h+4)
        late[ext[tail]]=True
        slope[ext[tail]]=j
    fix|=late
    early=np.zeros(a.n,bool)
    for j in range(4):
        j1=n[j]
        first=(tile&(k==1)&(h[j1]==h+3)&(slope[j1]==j)&fix[j1]&
               (n[j^1]==a.n-1)&cross)
        early|=first
        slope[first]=j
    a.early=early
    fix|=early
    a.ridge&=~fix
    a.fix=fix
    a.lift=fix&(k==1)
    a.fixdir=slope
    # 先以实瓦和真正的坡降筛选，数百米连墙不能替孤立装饰取得资格。
    c=a.clusters(tile,2)
    a.c=c
    count=np.bincount(c)[c]
    seed=tile&grade&cross&along&~a.ridge
    support=np.bincount(c[seed],minlength=c.max()+1)[c]
    pitched=((count>=8)&(support>=3))|fix
    a.tile=tile
    a.pitched=tile&pitched
    a.zflow=zflow
    a.up=np.where(dp>dn,axis,axis+1)
    # 缓坡等高时沿两侧继续找较高一列。可接住次檐的异色剪边。
    p1,p2=prev,nex
    tie=(dp==dn)&(dp==0)&tile
    for _ in range(4):
        a.up[tie&(p1==a.n-1)&(p2!=a.n-1)]=axis[tie&(p1==a.n-1)&(p2!=a.n-1)]+1
        a.up[tie&(p2==a.n-1)&(p1!=a.n-1)]=axis[tie&(p2==a.n-1)&(p1!=a.n-1)]
        tie&=(p1!=a.n-1)&(p2!=a.n-1)
        p1=n[axis,p1];p2=n[axis+1,p2]
        a.up[tie]=axis[tie]+(h[p2[tie]]>=h[p1[tie]])
        tie&=(h[p1]==h[p2])&(h[p1]==h)
    a.eave=(((~tile[prev])&(dn>=0)&tile[nex])|
            ((~tile[nex])&(dp>=0)&tile[prev]))&along
    a.face=tile&pitched&~a.ridge&(along|cross)&(a.above==0)
    a.face&=cross|((tile[prev]&tile[nex])&~side_peak)
    a.face|=fix&(a.above==0)
    zflow[fix]=slope[fix]>=2
    a.up[fix]=slope[fix]
    a.run=np.where(zflow,a.x,a.z)
    a.raised=a.face&((a.run&1)==0)
    # 缓坡与垣帽：原来高出板瓦半格的一字通脊，完整抬半格，仍须压住两坡筒瓦。
    peakline=peak&(dp==-1)&(dn==-1)&tile&pitched&~fix&~stair&~a.topTile&(
             a.above==0)&tile[prev]&tile[nex]&cross
    contiguous=peakline&((peakline[left]&(h[left]==h))|(peakline[right]&(h[right]==h)))
    a.crest=contiguous&~fix
    a.pair=(prev,nex,left,right)
    a.seed=seed
    a.score=score
    return _extend(a,check)

def _extend(a,check):
    """识别垣上双坡压顶和多色剪边，给面瓦加到原望板的露头以上。"""
    n,h,k=a.links,a.h,a.k
    good=~a.reserved&(a.above==0)&(a.y>=71)
    def lined(mask,axis):
        p,q=n[axis],n[axis+1]
        eq=mask&(h[p]==h)&(h[q]==h)&mask[p]&mask[q]
        return mask&(eq|eq[p]|eq[q])
    empty=lambda:np.zeros(a.n,bool)
    a.coping=empty()
    a.capridge=empty()
    a.trim=empty()
    a.solo=empty()
    a.topwing=a.topTile&a.face
    a.singleBrick=empty()
    a.smallWall=empty()
    def assign(ids,j,which):
        a.face[ids]=True
        a.pitched[ids]=True
        a.ridge[ids]=False
        a.crest[ids]=False
        a.zflow[ids]=j>=2
        a.up[ids]=j
        which[ids]=True
    masonry=bs.mask(lambda name:name in ('stone_bricks','andesite','polished_andesite',
             'light_gray_terracotta','red_terracotta','white_terracotta','smooth_stone'))
    center=good&(a.v==bs.sid('deepslate_brick_slab'))&(a.under==bs.sid('deepslate_tiles'))&masonry[a.b2]
    lip=good&(a.v==bs.sid('polished_deepslate_slab[type=top]'))
    solidcap=good&(a.v==bs.sid('deepslate_brick_slab'))&(a.under==bs.sid('polished_deepslate'))&masonry[a.b2]
    stonewing=good&(a.v==bs.sid('polished_deepslate_slab'))&(a.under==bs.sid('stone_bricks'))
    for axis in (0,2):
        p,q=n[axis],n[axis+1]
        # 砖压石墙。独脊与两面挑檐分开，窄垣原脊下连续石面承瓦。
        a.singleBrick|=lined(solidcap&(p==a.n-1)&(q==a.n-1),2-axis)
        wing=lined(solidcap&stonewing[p]&stonewing[q]&(h[p]==h-2)&(h[q]==h-2),2-axis)
        top=lined(good&(k==1)&(a.under==bs.sid('deepslate_tiles'))&
                  a.topTile[p]&a.topTile[q]&(h[p]==h-1)&(h[q]==h-1),2-axis)
        a.crest|=top
        a.ridge|=top
        a.face[top]=False
        for j,i in ((axis+1,p),(axis,q)):
            assign(i[wing|top],j,a.coping)
            a.smallWall[i[wing|top]]=True
            a.topwing[i[top]]=True
            a.eave[i[wing|top]]=True
        # 院垣：正中完整脊，两边各出半瓦，纵向变高不破脊。
        short=lined(center&(k[p]==1)&(k[q]==1)&((h[p]==h-2)|(h[p]==h-4))&(h[q]==h[p])&
                    good[p]&good[q],2-axis)
        # 外垣：由墙心向两边各挑一整一上半，原顶面足承一片底半瓦。
        u,v=n[axis,p],n[axis+1,q]
        wide=lined(center&(k[p]==2)&(k[q]==2)&(h[p]==h-1)&(h[q]==h-1)&
                   lip[u]&lip[v]&(h[u]==h-3)&(h[v]==h-3)&good[p]&good[q]&
                   masonry[a.under[p]]&masonry[a.under[q]],2-axis)
        a.capridge|=wide
        for j,i,b in ((axis+1,p,u),(axis,q,v)):
            assign(i[short|wide],j,a.coping)
            assign(b[wide],j,a.coping)
            a.topwing[b[wide]]=True
            a.eave[i[short]]=True
            a.eave[i[wide]]=False
            a.eave[b[wide]]=True
        solo=(a.tile&~a.pitched&good&(k==1)&masonry[a.under]&
              (p==a.n-1)&(q==a.n-1))
        a.solo|=lined(solo,2-axis)
    # 外垣曲折部位连上同高脊线，不沿门洞或柱头外扩。
    crown=center&(a.b2==bs.sid('stone_bricks'))&(a.y==79)
    for _ in range(12):
        old=int(a.capridge.sum())
        a.capridge|=crown&np.any(a.capridge[n]&(a.dt==0),axis=0)
        if int(a.capridge.sum())==old:break
    a.crest|=a.capridge
    _guard(check)
    # 异色剪边是一行外缘，要求与里层同高或低一档，且至少三格连直。
    src=a.face&~a.coping
    ids=np.flatnonzero(src)
    key=_key(a.x[ids],a.y[ids],a.z[ids])
    order=np.argsort(key)
    key,ids=key[order],ids[order]
    for j,offset in enumerate((-256,256,-256*W,256*W)):
        pos=np.flatnonzero(good&a.tile&(k==1)&~a.pitched&~a.ridge&
                           (n[j]==a.n-1)&(n[j^1]==a.n-1))
        if not len(ids):break
        match=empty()
        for dy in (0,1):
            find=_key(a.x[pos],a.y[pos],a.z[pos])+offset+dy
            ix=np.minimum(np.searchsorted(key,find),len(ids)-1)
            nb=ids[ix]
            ok=(key[ix]==find)&(a.f[pos]!=a.f[nb])&(h[nb]>=h[pos])&(
                h[nb]<=h[pos]+2)&(a.up[nb]==j)
            match[pos[ok]]=True
        band=lined(match,2-(j//2)*2)
        assign(band,j,a.trim)
        a.eave[band]=True
    # 不割木梁。邻瓦下望板在下半瓦上露头时，先填上半部，筒瓦再补一片。
    wood=bs.mask(lambda name:name.endswith(('_planks','_log','_wood','_stem','_hyphae')))
    dy=a.y[n]-a.y
    back=np.where(dy==1,a.under[n],np.where(dy==2,a.b2[n],np.where(dy==3,a.b3[n],0)))
    exposed=(k==1)&a.face&~a.fix&np.any(wood[back]&(FAM[back]!=a.f)&(h[n]>h),axis=0)
    a.exposed=exposed
    a.cover=empty()
    for axis in (0,2):
        cross=2-axis
        p,q=n[cross],n[cross+1]
        here=exposed&(a.zflow==(axis==2))
        parallel=here&((here[p]&(h[p]==h))|(here[q]&(h[q]==h)))
        # 万方安和十字相交处短至一格的斜角也收住。
        a.cover|=parallel|(here&(abs(a.x-786)<=46)&(abs(a.z-1570)<=46))
    a.lift|=a.cover
    a.run=np.where(a.zflow,a.x,a.z)
    a.raised=a.face&((a.run&1)==0)
    axis=np.where(a.zflow,2,0)
    a.pair=tuple(n[d,a.ID] for d in (axis,axis+1,2-axis,3-axis))
    return _diagonal(a)

def _diagonal(a):
    """单座斜脊。沿等高线把相邻两格归为一垄，每前行一行转一次直角。"""
    d=a.x-a.z-304
    s=a.x+a.z
    dist=np.abs(d)
    level=np.array([160,159,158,156,157,156,154,155,154])
    mask=(dist<=8)&(s>=6039)&(s<=6069)&(a.h==level[dist.clip(max=8)])&(
          a.above==0)&(a.f==1)&~a.reserved
    cap=mask&(d==0)&(a.v==bs.sid('polished_deepslate'))
    slope=mask&(d!=0)&a.tile
    a.diagonal=np.zeros(a.n,bool)
    a.slantCrest=np.zeros(a.n,bool)
    # 不在改动过的原型上套用这套等高线。
    if cap.sum()!=15 or slope.sum()!=248:return a
    a.diagonal=slope
    a.slantCrest=cap
    a.pitched|=cap|slope
    a.ridge[slope]=False
    a.crest|=cap
    a.face|=slope
    a.eave[slope]=dist[slope]==8
    a.zflow[slope]=False
    a.raised[slope]=(s[slope]-6039)%4<2
    a.lift|=slope&np.isin(dist,(3,6))
    a.fix|=slope&np.isin(dist,(3,6))
    p,n,l,t=a.pair
    # 上下两邻均取同一垄，左右两邻沿斜脊相距一格。
    j=np.flatnonzero(slope)
    east=(s[j]%2)==1
    v=a.links
    p[j]=np.where(east,v[1,j],v[2,j])
    n[j]=np.where(east,v[3,j],v[0,j])
    a.up[j]=np.where(d[j]>0,np.where(east,3,0),np.where(east,1,2))
    l[j]=v[0,v[2,j]]
    t[j]=v[1,v[3,j]]
    return a


# 瓦色。筒瓦同色稍分光泽，瓦当与正脊端头加一线亮边，禁用会脱落的挂件。
MATERIAL=(
 ('polished_deepslate','polished_deepslate_slab','polished_deepslate','polished_deepslate_slab'),
 ('dark_prismarine','dark_prismarine_slab','prismarine_bricks','prismarine_brick_slab'),
 ('smooth_sandstone','smooth_sandstone_slab','cut_sandstone','cut_sandstone_slab'),
 ('polished_blackstone','polished_blackstone_slab','polished_blackstone','polished_blackstone_slab'),
 ('warped_planks','warped_slab','warped_planks','warped_slab'),
 ('bricks','brick_slab','bricks','brick_slab'),
 ('spruce_planks','spruce_slab','spruce_planks','spruce_slab'),
 ('bamboo_mosaic','bamboo_mosaic_slab','bamboo_mosaic','bamboo_mosaic_slab'))

def _prepare(a):
    idx=np.flatnonzero(a.raised|a.crest|(a.lift&a.face))
    # 四类：1 筒瓦，2 出檐瓦当，3 连续收脊，4 反阶找坡。
    kind=np.select((a.cover[idx],a.coping[idx],a.trim[idx],a.lift[idx],a.crest[idx],a.eave[idx]),
                   (6,7,8,4,3,2),default=1)
    mat=np.array([[bs.sid(n) for n in row] for row in MATERIAL],dtype='u2')
    f=a.f[idx]-1
    lift=a.lift[idx]
    seat=(a.k[idx]!=2)&~a.topwing[idx]&~a.slantCrest[idx]
    ledge=a.eave[idx]|a.crest[idx]
    state=mat[f,(~seat).astype('i1')+2*ledge]
    # 抬低处先补足本格，再放上格瓦；所有新增半瓦都落在整面上。
    first=np.where(lift,bs.sid('deepslate_tiles'),state)
    # 斜置反阶原身为实瓦，直接在原身上按垄高找坡。
    cornerlift=lift&a.diagonal[idx]
    first=np.where(cornerlift,np.where(a.raised[idx],bs.sid('polished_deepslate'),
                   bs.sid('deepslate_tile_slab')),first)
    lift=lift&~cornerlift
    high=np.where(a.raised[idx],bs.sid('polished_deepslate'),bs.sid('deepslate_tile_slab'))
    high=np.where(a.early[idx],np.where(a.raised[idx],bs.sid('polished_deepslate_slab'),0),high)
    base=np.asarray([bs.sid(row[1]) for row in FAMILIES])[f]
    first=np.where(a.capridge[idx],bs.sid('deepslate_bricks'),first)
    first=np.where(a.cover[idx],base,first)
    high=np.where(a.cover[idx],np.where(a.raised[idx],mat[f,1],0),high)
    # 顺水的直楼梯提前半格搭上更高一档。只用直段，不在斜脊转向。
    uphill=a.links[a.up[idx],idx]
    ramp=(~seat)&~a.diagonal[idx]&~a.coping[idx]&~a.crest[idx]&~a.fix[idx]&a.raised[uphill]&(
          a.h[uphill]>a.h[idx])&(a.h[uphill]<=a.h[idx]+2)&(a.zflow[uphill]==a.zflow[idx])
    stairs=np.array([[bs.sid(m+'_stairs[facing='+f+']') for f in ('west','east','north','south')]
                    for m in ('polished_deepslate','dark_prismarine','smooth_sandstone','polished_blackstone','warped','brick','spruce','bamboo_mosaic')])
    first=np.where(ramp,stairs[f,a.up[idx]],first)
    lift=lift&(high!=0)
    ids=np.r_[idx,idx[lift]]
    out=np.column_stack((a.x[ids],np.r_[a.y[idx]+~seat,a.y[idx[lift]]+1],a.z[ids],
             np.r_[np.where(seat,a.v[idx],0),np.zeros(lift.sum(),'i4')],
             np.r_[first,high[lift]],np.r_[kind,kind[lift]],a.f[ids],a.up[ids],ids)).astype('i4')
    return _corners(a,out)

def _corners(a,q):
    # 已逐座核对的老戗外端。一阶概括兽首与伏身，保留既有翘角和梁头。
    seats=((1275,1317,2659,2681,81,'polished_deepslate','polished_deepslate'),
           (1257,1335,2401,2439,85,'polished_deepslate','polished_deepslate'),
           (293,387,465,511,93,'cut_sandstone_slab','smooth_sandstone'),
           (4201,4263,1471,1497,86,'yellow_terracotta','smooth_sandstone'),
           (3154,3198,483,511,94,'blue_terracotta','warped'))
    used=np.zeros(a.n,bool)
    used[q[:,-1]]=True
    extra=[]
    for l,r,t,b,y,expected,stair in seats:
        ids=np.flatnonzero(((a.x==l)|(a.x==r))&((a.z==t)|(a.z==b))&(a.y==y)&
                           (a.v==bs.sid(expected))&(a.above==0)&~used&~a.reserved)
        if len(ids)!=4:continue
        for i in ids:
            side=0 if a.x[i]==l else 1
            old=a.v[i] if HALF[a.v[i]] else 0
            state=bs.sid(stair+'_stairs[facing='+('west','east')[side]+']')
            extra.append([a.x[i],y+int(old==0),a.z[i],old,state,5,a.f[i],side,i])
    return np.vstack((q,np.asarray(extra,'i4').reshape(-1,9)))

BASE=ROOT/'data'
MANIFEST='895c3975f655b3764fd25d99966c24a0753316b5340c4432464617a94f5be9b4'
def _key(x,y,z):
    return (z.astype('i8')*W+x)*256+y

def _walk(check):
    """直接读取从上一版路线、到访点、游览点和题额抽取的网格坐标。"""
    _guard(check)
    data=ROOT/'data'/'roof-walk69.npz'
    if hashlib.sha256(data.read_bytes()).hexdigest()!='7e00876f7339c9d486c298e8d5a956394d90ac5e3465df4ec3771381da3262f5':raise ValueError(data.name)
    with np.load(data,allow_pickle=False)as f:
        keys=f['keys'];signs=f['signs'];stats=f['counts']
    names=('lines','steps','register','places','visits','plaques','unique')
    counts=dict(zip(names, map(int,stats)))
    assert counts['unique']==len(keys) and counts['plaques']==len(signs)
    return keys,signs,counts

def _protection(q,check):
    path,signs,counts=_walk(check)
    x,y,z=q[:,:3].T
    keys=_key(x,y,z)
    # 站面下承一格至头顶以上一格。额签留出含承墙的一圈。
    walk=np.zeros(len(q),bool)
    for delta in (-2,-1,0,1):
        walk|=path[np.minimum(np.searchsorted(path,keys+delta),len(path)-1)]==keys+delta
    plaque=np.zeros(len(q),bool)
    for xx,yy,zz in signs:
        plaque|=(abs(x-xx)<=1)&(abs(z-zz)<=1)&(abs(y-yy)<=1)
    return walk,plaque,counts

def _neighbor(A,low,a,idx):
    x,y,z=a.x[idx],a.y[idx]-low,a.z[idx]
    if not ((x>0)&(x<W-1)&(z>0)&(z<L-1)).all():
        raise ValueError('roof69 boundary')
    return np.stack([A[z+dz,y+dy,x+dx] for dy in (0,1) for dx,dz in
                     ((-1,0),(1,0),(0,-1),(0,1))])

def _filter(a,q,hood,check=None):
    x,y,z,old,new,kind,f,direction,idx=q.T
    walk,plaque,counts=_protection(q,check)
    _guard(check)
    # 目标周边不能因形状变化触发接墙、连栅、红石更新或贴附体的依附更新。
    sensitive=bs.mask(lambda n:n.endswith(('_wall','_pane','_fence','_gate','_sign','_button',
                         '_torch','_rail','_trapdoor','_door','_banner','_head','_skull')) or n in {
                         'water','lava','bubble_column','chain','barrier','iron_bars','lantern',
                         'soul_lantern','ladder','vine','torch','lever','tripwire','tripwire_hook',
                         'scaffolding','redstone_wire','rail','light','repeater','comparator'})
    sensitive|=bs.BE_MASK
    sensitive|=np.array([p is not None and p.get('waterlogged')=='true' for p in bs.PROP])
    oldstairs=KIND[old]==4
    # 夹镜鸣琴北檐下额签偏后、低一层。原半瓦只填上半部，不改变下皮、匾格和承墙。
    plaque&=~((abs(x-2644)<=1)&(y==80)&(z==1845)&(old==bs.sid('deepslate_tile_slab'))&
               (a.under[idx]==bs.sid('deepslate_tiles'))&np.isin(kind,(1,6)))
    sides=hood[np.arange(4)[:,None]+4*(old==0),np.arange(len(idx))]
    # 既有上半砖仅在其上表面承重。下半砖或楼梯改成整格只增不减。
    under=a.under[idx]
    side_blocked=np.any(sensitive[sides],axis=0)|(sensitive[under]&(old!=0))
    # 引胜轩转廊的栅格西邻。底半瓦不提供连接整面，保持栅栏西侧原状。
    beside=(x==1204)&(y==76)&(z==1102)&(old==0)&(sides[1]==bs.sid('dark_oak_fence[east=true]'))&(
            ~sensitive[sides[[0,2,3]]].any(axis=0))&(a.v[idx]==bs.sid('deepslate_tiles'))
    side_blocked&=~beside
    q[beside,4]=bs.sid('polished_deepslate_slab')
    incompatible=np.zeros(len(idx),bool)
    if oldstairs.any():
        facing=np.array([0 if not n.endswith('_stairs') else (1 if p['facing'] in ('north','south') else 2)
                         for n,p in zip(bs.NAME,bs.PROP)],'i1')
        straight=np.array([p is None or p.get('shape','straight')=='straight' for p in bs.PROP])
        incompatible=oldstairs&np.any((facing[sides]!=0)&((facing[sides]!=facing[old])|
                                    ~straight[sides]),axis=0)
        # 涌金桥南临水敞厅，两山原东、西向直梯贴着前后坡横梯。横梯前邻改整格
        # 后仍为直段；转角两侧另由连接规则逐格复算。
        flatturn=np.isin(x,(3074,3078))&(y==79)&np.isin(z,(626,638))&oldstairs&(
            facing[old]==2)&straight[sides].all(axis=0)&(bs.STAIR[sides].sum(axis=0)==2)
        # 同屋出檐及藻园一处弯头。只在四邻均是原有直段、三边有阶时补实肩头。
        bend=((np.isin(x,(3074,3078))&np.isin(z,(625,639))&(y==79)&(facing[old]==1))|
              ((x==262)&(z==2393)&(y==75)&(facing[old]==2)))
        flatturn|=bend&oldstairs&straight[sides].all(axis=0)&(bs.STAIR[sides].sum(axis=0)==3)
        incompatible&=~flatturn
    # 新楼梯周围遇原有梯或异向搭接时退成半瓦，避免更新时生成转角。
    ramp=np.array([n.endswith('_stairs')for n in bs.NAME])[new]
    if ramp.any():
        clash=bs.mask(lambda n:n.endswith('_stairs'))[sides].any(axis=0)
        # 相邻的异色瓦不在同一坡向图中，在真实格上再合看四邻。
        ids=np.flatnonzero(ramp)
        world=_key(x[ids],y[ids],z[ids])
        order=np.argsort(world)
        coords=world[order]
        for off in (-256,256,-W*256,W*256):
            j=order[np.minimum(np.searchsorted(coords,world+off),len(order)-1)]
            clash[ids]|=(world[j]==world+off)&((direction[ids[j]]//2)!=(direction[ids]//2))
        back=ramp&clash
        q[back,4]=np.array([bs.sid(m[1])for m in MATERIAL])[f[back]-1]
    absent=bs.mask(lambda n:n in ('air','cave_air','void_air','water','lava') or n.endswith((
                       '_leaves','_sign','_button','_banner','_carpet','_sapling','_torch','_flower')))
    hold=~absent[under]&(HALF[under]==0)
    support=hold|np.any(~absent[hood[:4]]&(KIND[hood[:4]]!=6),axis=0)
    reason={'walk':walk,'plaque':plaque,'adjacent':side_blocked,'stair':incompatible,'contact':~support}
    bad=np.logical_or.reduce(list(reason.values()))
    ok=np.ones(a.n,bool)
    ok[idx[bad]]=False
    # 同一找坡断面上的上下格同时生效。
    # 角部四隅须一起成立，遇到碰撞不得单边增饰。
    special=np.flatnonzero(kind==5)
    for pack in special.reshape(-1,4):
        if not ok[idx[pack]].all() or not ramp[pack].all() or (clash[pack]).any():
            ok[idx[pack]]=False
    out=q[ok[idx]]
    counts.update(rejected={k:int(v.sum())for k,v in reason.items()},excluded=int(len(q)-len(out)))
    return out,counts

def _stats(a,q,counts):
    x,y,z,old,new,kind,f,direction,idx=q.T
    keys=_key(x,y,z)
    if len(np.unique(keys))!=len(q) or (old==new).any() or (new==0).any():
        raise AssertionError('非单一差分')
    if (bs.BE_MASK[old]|bs.BE_MASK[new]|a.reserved[idx]).any():
        raise AssertionError('保护区或实体')
    if np.any((old!=0)&~np.isin(KIND[old],(1,4))&~a.capridge[idx]&~a.smallWall[idx]):
        raise AssertionError('承重整格不可替换')
    if np.any((old==0)&(KIND[a.v[idx]]!=2)&~a.lift[idx]&~a.topwing[idx]&~a.slantCrest[idx]&(kind!=5)):
        raise AssertionError('新增上盖没有整格承托')
    for i in np.unique(new):
        b=bs.PROP[i]
        assert not b.get('waterlogged')=='true'
        assert b.get('type','bottom')=='bottom' and b.get('half','bottom')=='bottom'
        assert b.get('shape','straight')=='straight'
        assert bs.sid(bs.string(i))==i
    actual=np.zeros(a.n,bool)
    actual[idx]=True
    high=actual&a.raised
    p,n,l,r=a.pair
    def paired(j):
        return a.face[j]&(a.zflow[j]==a.zflow)&(a.h[j]==a.h)&(high[j]!=high)
    pair=a.face&(paired(l)|paired(r))
    # 仅在同层连续四个实瓦格内检查对角交错。
    e,s=a.links[1],a.links[3]
    se,es=a.links[1,s],a.links[3,e]
    square=a.face&a.face[e]&a.face[s]&a.face[es]&(es==se)
    checker=square&(high==high[es])&(high[e]==high[s])&(high!=high[e])
    if checker.any():raise AssertionError(('交错',int(checker.sum())))
    def count(mask):return int(np.count_nonzero(mask))
    def group(m):
        return dict(pitched=count(m&a.pitched),ridge=count(m&a.pitched&a.ridge),
                    eligible=count(m&a.face),paired=count(m&pair),raised=count(m&high),
                    eave=count(m&high&a.eave),slopeX=count(m&a.face&~a.zflow&~a.diagonal),diagonal=count(m&a.diagonal),
                    slopeZ=count(m&a.face&a.zflow),delta=count(m[idx]))
    length=count(a.face)
    details=dict(total=group(a.ID<a.n-1),
                 families={v[0]:group(a.f==j)for j,v in enumerate(FAMILIES,1)},
                 uphill={name:group(a.up==j)for j,name in enumerate(('W','E','N','S'))})
    slopes={'gentle':0,'half':1,'steep':2,'joint':3}
    grade=np.maximum(abs(a.h[p]-a.h)*(p!=a.n-1),abs(a.h[n]-a.h)*(n!=a.n-1))
    details['grade']={k:group(np.minimum(3,grade)==j)for k,j in slopes.items()}
    details['pairedPercent']=round(100*count(pair)/max(1,length),3)
    details['actualRaisedPercent']=round(100*count(high)/max(1,count(a.raised)),3)
    details['checker']=dict(windows=count(square),violations=count(checker))
    details['faceColumns']=dict(accepted=count(actual),omitted=count(a.raised&~actual))
    details['types']={name:count(kind==j)for j,name in enumerate(
                          ('筒瓦','檐口','收脊','反阶搭接','兽首','遮护望板','墙帽','异色剪边'),1)}
    details['special']={k:group(v) for k,v in [('diagonal',a.diagonal),('coping',a.coping),('trim',a.trim),('cover',a.cover),
                        ('exposed',a.exposed),('steps',a.k==4),('regrade',a.fix)]}
    details['flatSingleKept']=count((a.solo|a.singleBrick)&~a.face)
    details['guards']=counts
    details['before']={bs.string(i,True):int(c)for i,c in zip(*np.unique(old,return_counts=True))}
    details['after']={bs.string(i,True):int(c)for i,c in zip(*np.unique(new,return_counts=True))}
    details['bounds']=[q[:,:3].min(axis=0).tolist(),q[:,:3].max(axis=0).tolist()]
    details['regions']=np.bincount(z//512*11+x//512,minlength=88).reshape(8,11).tolist()
    details['baseManifest']=MANIFEST
    details['count']=len(q)
    return details

def _digest(edits):
    return hashlib.sha256(np.ascontiguousarray(edits,dtype='<u2').tobytes()).hexdigest()

def _run(points,adjacent,commit,cache,check):
    _guard(check)
    a=_analyze(Field(points,check),check)
    q=_prepare(a)
    hood=adjacent(a,q[:,-1])
    q,guards=_filter(a,q,hood,check)
    del hood
    _guard(check)
    # 固定按 z,y,x 排序，便于逐分片和独立批次比较。
    q=q[np.lexsort((q[:,0],q[:,1],q[:,2]))]
    info=_stats(a,q,guards)
    changes=q[:,:5].astype('<u2')
    meta=np.column_stack((q[:,5:8],a.y[q[:,8]],a.v[q[:,8]])).astype('<u2')
    info['sha256']=_digest(changes)
    info['format']={'edits':['x','y','z','old','new'],
                    'meta':['kind','family','uphill','base_y','base_state']}
    _guard(check)
    out=Path(cache) if cache is not None else HERE
    if out.resolve().is_relative_to(BASE.resolve()):out=HERE
    out.mkdir(exist_ok=True,parents=True)
    real=commit(changes)
    if not np.array_equal(changes,real):raise AssertionError('实写与计划不一致')
    info['verified']=len(real)
    _guard(check)
    np.savez_compressed(out/'roof69.npz',edits=real,meta=meta)
    (out/'roof69.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
    return info

def apply(A,low,cache,check):
    """最后一次装配后调用一次。A[z,y-48,x] 原位修改，返回摘要，差分写 cache。"""
    if int(low)!=48 or A.shape!=(L,144,W) or A.dtype!=np.uint16 or not A.flags.writeable:
        raise ValueError('需要可写 uint16 [4096,144,5632]，low=48')
    regions=((x,z,A[z:z+512,:,x:x+512]) for z in range(0,L,512)for x in range(0,W,512))
    def commit(edits):
        x,y,z,before,after=edits.T
        pos=z,y-low,x
        old=A[pos]
        if not np.array_equal(before,old):raise AssertionError('瓦面预检发生变化')
        _guard(check)
        A[pos]=after
        return np.column_stack((x,y,z,old,A[pos]))
    return _run(_collect(regions,low,check),lambda a,i:_neighbor(A,low,a,i),commit,cache,check)


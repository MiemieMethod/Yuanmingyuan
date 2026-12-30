"""把旧手画水面带来的 Y61 水下平台接回两侧天然湖床。保留后建实体和另设护底。"""
from pathlib import Path
import numpy as np,cv2
from blockstates import sid,NAME
from collections import Counter
water=sid('water')
natural={sid(k)for k in ('clay','gravel','sand','stone','dirt','andesite')}
def field_maps(folder):
    with np.load(folder/'bank-fringe.npz')as data:custom=data['custom']
    with np.load(folder/'regrade.npz')as data:wet=data['wet'];height=data['before']
    return custom,wet,height
def soft(wet):
    L,W=wet.shape
    def noise(seed,period):
        rng=np.random.default_rng(seed)
        return cv2.resize(rng.standard_normal((max(2,L//period),max(2,W//period)),dtype=np.float32),(W,L),interpolation=cv2.INTER_CUBIC)
    dep=cv2.distanceTransform(wet.astype('u1'),cv2.DIST_L2,5)
    n=noise(740,63)*.65+noise(1720,27)*.32+noise(191,10)*.11
    return np.rint(np.clip(64-np.minimum(7,dep*.123)+n*.65,56,64)).astype('u1')
def design(A,LOW,custom,wet,height):
    H=soft(wet)
    mask=custom&wet&(H<61)&(height==61)
    # 只承认仍保持原始水下结构的柱。不能用船体、荷叶、亭台投影判定受影响的位置。
    z,x=np.nonzero(mask)
    ok=(A[z,62-LOW,x]==water)&np.isin(A[z,61-LOW,x],list(natural))
    for h in range(55,61):ok&=A[z,h-LOW,x]==sid('stone' if h<=58 else'dirt')
    pick=np.zeros_like(mask)
    pick[z[ok],x[ok]]=True
    # 旧楼、石阶与护底原样不动。对完整水柱只处理原土，石基周边留斜坡，不能在水下留下直壁。
    support=np.zeros_like(mask)
    support[z[~ok],x[~ok]]=True
    dst=H.copy()
    if support.any():
        dis=cv2.distanceTransform((~support).astype('u1'),cv2.DIST_L2,5)
        z,x=np.where(pick)
        # 仅向支承圈内一侧收坡。限制靠近原水面绘图边界的过渡，避免造成新的格网直切。
        edge=cv2.distanceTransform(custom.astype('u1'),cv2.DIST_L2,5)
        crest=61-np.floor((dis[z,x]+1.5)/2.75).astype('i2')
        tops=np.minimum(crest,H[z,x]+np.floor(edge[z,x]*.43))
        dst[z,x]=np.maximum(H[z,x],tops).astype('u1')
    # 固定边界取完工格网中实际的床面，非原状梁趾或护床不改。只沿十字邻接回推，最多抬至原来的六十一层。
    if pick.any():
        z,x=np.nonzero(pick)
        assert x.min()>=1 and z.min()>=1 and x.max()<wet.shape[1]-1 and z.max()<wet.shape[0]-1
        edge=((cv2.dilate(pick.view('u1'),np.asarray([[0,1,0],[1,1,1],[0,1,0]],'u1'))!=0)&~pick)
        i,j=np.where(edge)
        sea=A[i,55-LOW:66-LOW,j]==water
        hs=sea.argmax(axis=1)
        grid=np.zeros_like(dst,dtype='i2')
        grid[i,j]=np.where(hs>0,hs+54,0)
        grid[z,x]=dst[z,x]
        for _ in range(8):
            rim=np.maximum.reduce([grid[z+dz,x+dx]for dz,dx in ((0,1),(0,-1),(1,0),(-1,0))])
            final=np.minimum(61,np.maximum(grid[z,x],rim-1))
            if np.array_equal(final,grid[z,x]):break
            grid[z,x]=final
        dst[z,x]=grid[z,x]
    return mask,pick,dst
def apply(A,LOW,folder,check=None,out=None):
    custom,wet,height=field_maps(folder)
    mask,pick,dst=design(A,LOW,custom,wet,height)
    z,x=np.nonzero(pick&(dst<61));dep=dst[z,x].astype('i2')
    top=A[z,61-LOW,x].copy()
    assert 56<=dep.min()<=dep.max()<=60
    # 水底用与全园天然湖床相同的深水色带和随机序列。土层厚度随床面下降，避免露出花纹土带。
    rr=np.random.default_rng(1790).integers(0,256,wet.shape,'u1')[z,x]
    table=np.asarray([sid(n)for n in 'clay clay stone gravel clay stone stone andesite'.split()],'u2')
    bottom=table[rr%len(table)]
    count=0;tiles=Counter()
    for y in range(55,62):
        if check:check()
        old=A[z,y-LOW,x]
        new=np.where(y>dep,water,np.where(y==dep,bottom,np.where(dep-y<=2,sid('dirt'),sid('stone')))).astype('u2')
        fresh=old!=new
        if out is not None:out(z[fresh],x[fresh],y,old[fresh],new[fresh])
        count+=int(fresh.sum())
        A[z,y-LOW,x]=new
        assert np.array_equal(A[z,y-LOW,x],new)
    assert np.all(A[z,62-LOW,x]==water)
    assert np.all(A[z,dep-LOW,x]==bottom)
    assert np.all(A[z,dep-LOW+1,x]==water)
    return dict(候选=int(mask.sum()),保护=int((mask&~pick).sum()),落坡=len(z),增加水格=int(np.sum(61-dep)),层深=Counter((65-dep).tolist()),变更=count)

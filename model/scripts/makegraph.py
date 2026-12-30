"""Extract the actual walkable components that contain at least one stop or a guided route."""
from finalgraph import *
from collections import Counter
import numpy as np
import zlib,struct,base64,time,json,hashlib
from pathlib import Path
def keep(k):
 a,m=start(k)
 g=n.Graph()
 assert not g.badEdges
 sets,c,groups=g.components('walk')
 b=w.read(m/'walk.json')
 assert len(b)<255
 live=np.full(g.N,255,'u1')
 for j,row in enumerate(b):live[row['k']]=j
 near=live[sets]
 take=np.flatnonzero(near!=255).astype('i4')
 N=len(take)
 assert N==sum(t['count']for t in b)
 index=np.full(g.N,-1,'i4')
 index[take]=np.arange(N,dtype='i4')
 xy=g.xz[take].astype('i4')
 Y=g.p[take,0];bits=g.p[take,2]
 mat=g.p[take,1]
 height=int(Y.min())
 print('standing',N,'height',height/32,'to',int(Y.max())/32,flush=True)
 assert np.all(index[list(g.d)]>=0) and np.all(index[list(g.rnodes.values())]>=0)
 cost=g.costs()[take]
 # A registered foot trail under dense trees outranks loose ground with no evidence of a path.
 cost[g.tag[take]>0]=np.minimum(7,cost[g.tag[take]>0])
 assert min(cost)>=6 and max(cost)<255
 shift=[];jumps=0
 for h,offset in enumerate((1,n.WIDTH,-1,-n.WIDTH)):
    code=(bits>>(4*h))&15
    origin=np.flatnonzero(code)
    nxt=g.i[xy[origin]+offset]+code[origin]-1
    dst=index[nxt]
    valid=dst>=0
    dst=dst[valid];origin=origin[valid]
    assert np.array_equal(xy[origin]+offset,xy[dst])
    assert np.all(near[take[origin]]==near[take[dst]])
    diff=(dst-origin)*(1 if h<2 else -1)
    assert min(diff)>0 and max(diff)<(256 if h%2==0 else 65536)
    values=np.zeros(N,'u1' if h%2==0 else '<u2')
    values[origin]=diff
    jumps+=len(origin)
    print('edges',h,len(origin),min(diff),max(diff),flush=True)
    shift.append(values)
 for i in (0,1):
    u=np.flatnonzero(shift[i])
    assert np.array_equal(shift[i][u],shift[i+2][u+shift[i][u]])
 delta=np.diff(xy,prepend=xy[0]).astype('i4')
 print('steps',jumps,'first',xy[0],'maxSkip',max(delta),flush=True)
 assert min(delta)>=0
 # Disk uses byte planes to compress common high bits in vertical offsets.
 D=bytearray(struct.pack('<6I',N,n.WIDTH,n.DEPTH,int(xy[0]),height,jumps))
 for buf in (Y-height,shift[1],shift[3],shift[0],shift[2],cost,near[take],np.minimum(255,delta)):
    if buf.dtype.itemsize==1 or buf is not delta and buf.dtype==np.int32:
        D.extend(buf.astype('u1').tobytes())
    else:
        assert max(buf)<65536
        D.extend((buf&255).astype('u1').tobytes());D.extend((buf>>8).astype('u1').tobytes())
 D.extend(delta[delta>=255].astype('<u4').tobytes())
 packet=zlib.compress(D,6)
 assert zlib.decompress(packet)==D
 (m/'线路网.deflate').write_bytes(packet)
 print('bytes',len(D),len(packet),flush=True)
 def coord(p):
    j=int(index[g.node(p)])
    assert j>=0 and xy[j]==p[2]*n.WIDTH+p[0] and Y[j]==int(32*p[1]),p
    return j
 gpts=[];tr=[]
 path=root/f'tmp/edition{k}/圆明三园·复原游览/datapacks/three_gardens/data/ymy/functions/geo'
 for i,p in n.places.items():
    t=n.station[i-1];pt=coord(p)
    addr=(path/f'g{i:04d}.mcfunction').read_text('utf8').splitlines()[0].split()
    assert addr[:2]==['tp','@s'] and [float(j)for j in addr[2:5]]==[p[0]+.5,p[1],p[2]+.5]
    gpts.append([i,t['name'],t['parent'],t['kind'],pt,t['status'],t['note'],t['basis']])
 for r in n.routes:
    assert not any(r['jumps'])
    p=r['paths'][0];first=last=coord(p[0]);E=[]
    for step,t in enumerate(p[1:],1):
        u=coord(t)
        h=n.DIRS.index((t[0]-p[step-1][0],t[2]-p[step-1][2]))
        assert int(shift[h][last])*(1 if h<2 else -1)==u-last,(r['no'],step)
        E.append(str(h));last=u
    tr.append([r['no'],r['name'],r['ends'],r['ids'],first,last,''.join(E),r['tips'],r['note']])
 assert len(tr)==len(n.routes)
 fmeta=dict(rows=gpts,tracks=tr,sizes=[[len(t['station']),len(t['routes']),t['count']]for t in b])
 n.save(m/'路签.json',fmeta)
 stats=dict(cells=N,edges=jumps,groups=len(b),sites=len(gpts),walks=len(tr),steps=sum(len(q[6])*2 for q in tr),bytes=len(packet),raw=len(D),sha256=hashlib.sha256(packet).hexdigest())
 print('PASS WALK PACK',stats,flush=True)
 n.save(m/'网格验证.json',stats)
 from scipy.spatial import cKDTree
 xyz=np.stack([xy%n.WIDTH,Y.astype('f4')/32,xy//n.WIDTH],axis=1)
 key=near[take]
 clusters=[np.flatnonzero(key==i)for i in range(len(b))]
 closest=[]
 for i,arr in enumerate(clusters):
    compose.check()
    if len(arr)<2 and i==len(b)-1:continue
    tree=cKDTree(xyz[arr],leafsize=48)
    for j,other in enumerate(clusters):
        if j<=i:continue
        d,winner=tree.query(xyz[other],k=1,workers=1)
        b0=int(np.argmin(d))
        closest.append([i,j,int(arr[winner[b0]]),int(other[b0]),int(round(d[b0]*100))])
 assert len(closest)*2==len(b)*(len(b)-1)
 n.save(m/'近邻.json',closest)
 print('PASS cuts',len(closest))
if __name__=='__main__':keep(int(sys.argv[1]))

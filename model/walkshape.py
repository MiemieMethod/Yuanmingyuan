"""Java 1.20.1 静态玩家通行检查。以格心为节点，沿方块东西/南北轴线扫过所有碰撞面。
脚底必须有支撑，身宽按 0.6，高 1.8。上阶和下行均限制在 0.6 以内，不借助跳跃。
现状以空世界静态方块和普通玩家站姿为限，不能代替客户端实走、涉水或实体碰撞检查。
"""
import os,json
from pathlib import Path
from collections import deque
from functools import lru_cache
import numpy as np
from blockstates import NAME,sid
from anvil import LOW

ROOT=Path(__file__).resolve().parent
RAD=.300001
HIGH=1.800001
UP=.60000001
EPS=1e-7

@lru_cache(1)
def catalog():
    # 以数值区间读入三园步行使用的支撑与避让条件。可传入外部碰撞实测表进行复核。
    if not os.getenv('YMY_SHAPE'):
        import hashlib
        file=ROOT/'data/walk-bounds.npz'
        assert hashlib.sha256(file.read_bytes()).hexdigest()=='9e5cc5f6eb644ee5d051b2ad2e1b29e4440c77e9ea4fec9525f794d827c49670'
        with np.load(file,allow_pickle=False)as f:
            index=f['lookup'];coords=f['bounds'];offset=f['starts']
        assert len(index)==len(NAME)and coords.shape==(689,6)
        table=[tuple(map(tuple,coords[i:j].tolist()))for i,j in zip(offset,offset[1:])]
        return tuple(table[r] for r in index)
    sh=[]
    source=ROOT/os.getenv('YMY_SHAPE','tmp/shape27/collision.tsv')
    for line in source.read_text('utf-8').splitlines():
        idx,name,*vs=line.split('\t')
        assert len(sh)==int(idx) and sid(name)==int(idx),(idx,name)
        boxes=[tuple(map(float,vs[k:k+6])) for k in range(0,len(vs),6)]
        if NAME[int(idx)] in {'water','lava','bubble_column','scaffolding','powder_snow','sweet_berry_bush',
          'fire','soul_fire','cobweb','ladder','pointed_dripstone','cactus','magma_block','campfire','soul_campfire'}:
            # 用不止一个方块高的阻挡体排除流体和危险、攀爬等特殊格的路径。
            boxes=[(0.,-0.02,0.,1.,1.99,1.)]
        sh.append(tuple(boxes))
    assert len(sh)==len(NAME)
    return tuple(sh)

@lru_cache(4096)
def spans(state,axis):
    # 各向水平面扫过方块中线时的投影碰撞区间。偏移块亦检查。
    r=[]
    for x,y,z,a,b,c in catalog()[state]:
        if axis:x,z,a,c=z,x,c,a
        for delta in (-1,0,1):
            if z+delta<.5+RAD and c+delta>.5-RAD:
                r.append((delta,x-.5-RAD,a-.5+RAD,y,b))
    return r

@lru_cache(4096)
def closed_floor(t):
    # 格底有完整水平挡面，液面及其上方的脚面分开检验。悬空或有洞的挡面不计。
    return any(x<=0 and z<=0 and X>=1 and Z>=1 and y==0 and Y>0 for x,y,z,X,Y,Z in catalog()[t])

@lru_cache(524288)
def poses(boxes):
    if not boxes:return ()
    # 先做垂直区间并集，再保留净高足以站人的落脚面和上方限高。
    out=[]
    end=-999
    for a,b in boxes:
        if end>-900 and a-end>=HIGH:out.append((end,a))
        end=max(b,end)
    out.append((end,9999))
    # 禁行格的虚拟顶面始终在格底以上 1.99 格。只用它挡路，不可把它当作踏步。
    return tuple((floor,ceil) for floor,ceil in out if abs(floor%1-.99)>1e-7)

class Walkable:
    def __init__(self,A,x0=0,z0=0,low=LOW):
        self.bounds=x0,z0,x0+A.shape[2]-1,z0+A.shape[0]-1
        self.cols={}
        self.tracks={}
        self.points={}
        self.A,self.low=A,low

    def col(self,x,z):
        tag=x,z
        if tag not in self.cols:
            X,Z,x2,z2=self.bounds
            if x<X or z<Z or x>x2 or z>z2:return ()
            strip=self.A[z-Z,:,x-X]
            self.cols[tag]=tuple((int(i)+self.low,int(strip[i]))for i in np.flatnonzero(strip))
        return self.cols[tag]

    def track(self,x,z,axis):
        """Return all constant-occupancy intervals, from the centre of a block to the next."""
        tag=x,z,axis
        if tag in self.tracks:return self.tracks[tag]
        cells=[]
        lines={0.,1.}
        for cross in (-1,0,1):
            for u in (-1,0,1,2):
                X,Z=(x+cross,z+u) if axis else (x+u,z+cross)
                strip=self.col(X,Z)
                for j,(y,id_) in enumerate(strip):
                    covered=(NAME[id_]=='water' and j+1<len(strip) and strip[j+1][0]==y+1 and closed_floor(strip[j+1][1]))
                    for row,a,b,lo,hi in spans(id_,axis):
                        # 防止水面处被视作可行走，不让此排除体延伸到有实底的桥面之上。
                        if covered:hi=min(hi,1.)
                        if row!=cross:continue
                        a+=u;b+=u
                        if a>=1-EPS or b<=EPS:continue
                        if 0<a<1:lines.add(a)
                        if 0<b<1:lines.add(b)
                        cells.append((a,b,y+lo,y+hi))
        def supports(q):
            return poses(tuple(sorted(set((lo,hi) for a,b,lo,hi in cells if a+EPS<q<b-EPS))))
        lines=sorted(lines)
        packed=[]
        for q in [0.]+[(a+b)*.5 for a,b in zip(lines,lines[1:]) if b-a>EPS*3]+[1.]:
            vals=supports(q)
            if not packed or vals!=packed[-1]:packed.append(vals)
        self.tracks[tag]=packed
        self.points[x,z]=packed[0]
        self.points[x+int(not axis),z+axis]=packed[-1]
        return packed

    def at(self,x,z):
        if (x,z) not in self.points:self.track(x,z,0)
        return self.points[x,z]

    def step(self,p,dx,dz):
        assert abs(dx)+abs(dz)==1
        x,y,z=p
        seq=self.track(x+min(dx,0),z+min(dz,0),abs(dz))
        if dx+dz<0:seq=seq[::-1]
        caps=[]
        for poses_ in seq:
            cand=[(top-y,top,cap)for top,cap in poses_ if abs(top-y)<=UP]
            if not cand:return None
            _,top,cap=min(cand,key=lambda value:abs(value[0]))
            if not caps and abs(top-y)>EPS:return None
            peak=max(top,y)+HIGH
            if peak>cap+EPS or caps and peak>caps[-1]+EPS:return None
            y=top
            caps.append(cap)
        return (x+dx,y,z+dz)

    def line(self,points):
        q=points[0]
        trail=[q]
        assert any(abs(v-q[1])<EPS for v,c in self.at(q[0],q[2])),(q,self.at(q[0],q[2]))
        for X,Y,Z in points[1:]:
            x,y,z=q
            assert x==X or z==Z
            u,v=map(int,np.sign([X-x,Z-z]))
            for j in range(abs(X-x)+abs(Z-z)):
                next_=self.step(q,u,v)
                if not next_:raise ValueError(('不通',q,(u,v),self.at(q[0]+u,q[2]+v)))
                q=next_
                trail.append(q)
            if Y is not None and abs(q[1]-Y)>EPS:raise ValueError(('高程不符',q,Y))
        return trail

    def between(self,start,end,bounds=None,maxlen=20000):
        x0,z0,x1,z1=bounds or self.bounds
        if not any(abs(v-start[1])<EPS for v,c in self.at(start[0],start[2])):return []
        seen={start:None}
        jobs=deque([start])
        while jobs and len(seen)<=maxlen:
            p=jobs.popleft()
            if p==end:
                trail=[]
                while p is not None:
                    trail.append(p);p=seen[p]
                return trail[::-1]
            for dx,dz in ((0,-1),(0,1),(1,0),(-1,0)):
                if not (x0<=p[0]+dx<=x1 and z0<=p[2]+dz<=z1):continue
                q=self.step(p,dx,dz)
                if q and q not in seen:
                    seen[q]=p
                    jobs.append(q)
        return []

    def reverse(self,path):
        for a,b in zip(path,path[1:]):
            if self.step(b,a[0]-b[0],a[2]-b[2])!=a:return False
        return True

def corners(points):
    if len(points)<3:return points
    return [points[0]]+[b for a,b,c in zip(points,points[1:],points[2:]) if
         any(c[k]+a[k]!=2*b[k] for k in range(3))]+[points[-1]]

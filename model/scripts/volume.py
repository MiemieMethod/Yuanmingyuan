"""从交付的原版存档回读局部格网。坐标一律左闭右开，数组顺序为 Z, Y, X。"""
from pathlib import Path
import io,os,sys,hashlib,zipfile,zlib,nbtlib,numpy as np
from functools import lru_cache
from anvil import read_chunk,decode_chunk,WORLD,LOW
from stage import ROOT,CACHE
from compose import check,region_box
from blockstates import NAME,PROP,sid,string
n=CACHE.name.removeprefix('stage')
tmp=ROOT/'tmp'
folder=tmp/('edition'+n)/WORLD
audit=tmp/('audit'+n)
def unpack(source,tag):
    z=zipfile.ZipFile(source)
    @lru_cache(4)
    def region(rx,rz):
        check()
        return z.read(f'{tag}/region/r.{rx}.{rz}.mca')
    def data(cx,cz):
        buf=region(cx//32,cz//32)
        offset=4*((cz&31)*32+(cx&31))
        pos=int.from_bytes(buf[offset:offset+3],'big')*4096
        assert pos and buf[pos+4]==2,(cx,cz,pos)
        size=int.from_bytes(buf[pos:pos+4],'big')
        file=io.BytesIO(zlib.decompress(buf[pos+5:pos+4+size]))
        doc=nbtlib.File.parse(file)
        assert not file.read() and int(doc['xPos'])==cx and int(doc['zPos'])==cz
        return doc
    return z,data
class Volume:
    def __init__(self,x,y,z,X,Y,Z,source=None,tag=None,compare=True):
        self.bounds=(x,y,z,X,Y,Z)
        self.grid=g=np.zeros((Z-z,Y-y,X-x),dtype='u2')
        a=b=0
        pack=None
        if source:pack,fetch=unpack(source,tag)
        else:fetch=lambda i,j:read_chunk(folder,i,j)
        self.chunks=0
        try:
            for i in range(x//16,(X-1)//16+1):
                check()
                for j in range(z//16,(Z-1)//16+1):
                    u,v=i*16,j*16
                    p,q=max(u,x),min(u+16,X)
                    r,s=max(v,z),min(v+16,Z)
                    g[r-z:s-z,:,p-x:q-x]=decode_chunk(fetch(i,j))[r-v:s-v,y+64:Y+64,p-u:q-u]
                    self.chunks+=1
        finally:
            if pack:pack.close()
        self.sha=hashlib.sha256(g.tobytes()).hexdigest()
        if compare:
            ref=region_box(x,z,X,Z,CACHE/'lettergrid')[:,y-LOW:Y-LOW,:]
            if not np.array_equal(ref,g):
                dz,dy,dx=np.argwhere(ref!=g)[0];key=(dz,dy,dx)
                raise AssertionError((x+dx,y+dy,z+dz,NAME[ref[key]],NAME[g[key]],int((ref!=g).sum())))
    def cut(self,x,y,z,X,Y,Z):
        a,b,c,d,e,f=self.bounds
        assert a<=x<X<=d and b<=y<Y<=e and c<=z<Z<=f
        return self.grid[z-c:Z-c,y-b:Y-b,x-a:X-a]
    def val(self,x,y,z):return int(self.cut(x,y,z,x+1,y+1,z+1)[0,0,0])
    def block(self,*args):return NAME[self.val(*args)]
    def cells(self,box,label):
        return int(sum(count for v,count in zip(*np.unique(self.cut(*box),return_counts=True)) if NAME[v]==label))
    def report(self):return dict(bounds=self.bounds,chunks=self.chunks,cells=int(self.grid.size),sha256=self.sha)
    def image(self,out,eye,aim,w,h,limits=None,**kwargs):
        """只剪切回读副本，完全不操作存档与工程。画面没有生物和实体。"""
        check()
        import view
        fn=view.region_box
        def crop(x,z,X,Z,folder):
            g=np.zeros((Z-z,384,X-x),dtype='u2')
            p,q,r,P,Q,R=limits or self.bounds
            lo,hi=max(x,p),min(X,P)
            left,right=max(z,r),min(Z,R)
            g[left-z:right-z,q-LOW:Q-LOW,lo-x:hi-x]=self.cut(lo,q,left,hi,Q,right)
            return g
        view.region_box=crop
        try:
            view.render(out,eye,aim,w,h,folder=tmp/'section-no-maps',threads=5,radius=100,fog=0.,**kwargs)
        finally:view.region_box=fn

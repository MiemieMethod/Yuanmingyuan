"""从已写入 Java 世界的 Anvil 文件读回路径范围，避免仅验证中间栅格。"""
from functools import lru_cache
from pathlib import Path
from walkroute import AUDIT,DEST,WORLD,read,generate,Walkable,guard
from anvil import decode_chunk,read_chunk
import numpy as np
import sys,json,hashlib,zipfile,io,zlib,nbtlib
def source_zip(filename,folder):
    z=zipfile.ZipFile(filename)
    @lru_cache(6)
    def buf(rx,rz):
        return z.read(f'{folder}/region/r.{rx}.{rz}.mca')
    def data(cx,cz):
        a=buf(cx//32,cz//32)
        offset=4*((cz&31)*32+(cx&31))
        pos=int.from_bytes(a[offset:offset+3],'big')*4096
        assert pos and a[pos+4]==2
        n=int.from_bytes(a[pos:pos+4],'big')
        stream=io.BytesIO(zlib.decompress(a[pos+5:pos+4+n]))
        doc=nbtlib.File.parse(stream)
        assert not stream.read() and int(doc['xPos'])==cx and int(doc['zPos'])==cz
        return doc
    return data
fromzip=len(sys.argv)==3
fetch=source_zip(*sys.argv[1:]) if fromzip else lambda cx,cz:read_chunk(WORLD,cx,cz)
scanned=set()
@lru_cache(1024)
def part(cx,cz):
    guard()
    scanned.add((cx,cz))
    return decode_chunk(fetch(cx,cz))[:,124:183,:].copy()
class RouteWindow:
    """按实际取样位置读区块，避免沿夹道绕角时把矩形内的大片园外空白也读进来。
    碰撞计算、桥头复核和实物点验用同一入口。任何被访问的区块缺失时仍然报错。
    """
    def __init__(self,x,z,X,Z):
        self.x,self.z=int(x),int(z)
        self.shape=(int(Z-z+1),59,int(X-x+1))
    def __getitem__(self,indices):
        i,y,j=indices
        assert 0<=i<self.shape[0] and 0<=j<self.shape[2]
        x,z=self.x+int(j),self.z+int(i)
        return part(x//16,z//16)[z%16,y,x%16]
def load(x,z,X,Z):
    return Walkable(RouteWindow(x,z,X,Z),x,z,60)
routes=read(AUDIT/'walk-all.json')
actual=generate(load=load)
assert actual==routes
from bankwalk import verify_links
verify_links('ZIP' if fromzip else 'Anvil',load)
d=dict(source='ZIP/Anvil' if fromzip else 'Anvil',chunks=len(scanned),paths=len(actual)*2,steps=sum(t['steps']for t in actual)*2,jumps=sum(len(seg) for t in actual for seg in t['jumps']),sha256=hashlib.sha256((AUDIT/'walk-all.json').read_bytes()).hexdigest())
print('PASS',d)
(AUDIT/('walk-packed.json'if fromzip else 'walk-anvil.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')

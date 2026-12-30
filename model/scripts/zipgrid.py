"""从原版 ZIP 逐区块复读游戏层。无已保存区块的位置不纳入寻路。"""
from pathlib import Path
import sys,os,hashlib,json,zlib,zipfile,io,time,concurrent.futures
import numpy as np
import nbtlib
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'scripts')]
import compose as c
from anvil import decode_chunk,LOW
from blockstates import NAME
from collections import Counter
from stage import CACHE
v=CACHE.name.removeprefix('stage')
source=root/'output'/sys.argv[1]/'圆明三园·Java 1.20.1.zip'
tag=sys.argv[2]
audit=root/f'tmp/audit{v}/步行网络'
folder=audit/'存档复读'
def digest(a):return hashlib.sha256(a).hexdigest()
from functools import lru_cache
@lru_cache(1)
def packedSource():return zipfile.ZipFile(source,"r")
def run(ij):
    x,z=ij;c.check()
    raw=packedSource().read(f'{tag}/region/r.{x}.{z}.mca')
    A=c.load_region(x,z,CACHE/'lettergrid')
    B=np.zeros_like(A)
    live=np.zeros((512,512),bool);m=0
    for j in range(32):
        c.check()
        for i in range(32):
            p=4*(j*32+i)
            start=int.from_bytes(raw[p:p+3],'big')*4096
            if not start:continue
            size=int.from_bytes(raw[start:start+4],'big')
            assert start>=8192 and raw[start+4]==2
            r=io.BytesIO(zlib.decompress(raw[start+5:start+4+size]))
            file=nbtlib.File.parse(r)
            assert int(file['xPos'])==32*x+i and int(file['zPos'])==32*z+j and not r.read()
            u=i*16;v=j*16
            block=decode_chunk(file)[:,LOW+64:LOW+64+c.NY,:]
            B[v:v+16,:,u:u+16]=block
            live[v:v+16,u:u+16]=True;m+=1
    delta=(A!=B)&live[:,None,:]
    count=int(delta.sum())
    coords=np.transpose(np.nonzero(delta))
    changes=Counter((int(a),int(b))for a,b in zip(A[delta],B[delta]))
    dst=folder/f'{x}-{z}.deflate'
    packed=zlib.compress(B.tobytes(),1)
    c.check()
    if not dst.exists():dst.write_bytes(packed)
    assert digest(dst.read_bytes())==digest(packed)
    return dict(x=x,z=z,n=m,bytes=len(packed),sha=digest(packed),region=digest(raw),changed=count,
        swaps=[[a,b,NAME[a],NAME[b],n]for (a,b),n in changes.most_common()],
        samples=[[int(i+512*x),int(j+LOW),int(k+512*z)]for k,j,i in coords[:5]])
if __name__=='__main__':
    c.check();folder.mkdir(exist_ok=True,parents=True)
    assert tag.startswith('Yuanmingyuan_1860_v')and source.exists()
    keys=[(i,j)for j in range(c.L//512)for i in range(c.W//512)]
    s=time.time();rows=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=12)as pool:
        for i,t in enumerate(pool.map(run,keys),1):
            rows.append(t)
            if i%11==0 or t['changed']:print(i,t['n'],t['changed'],t['swaps'][:3],round(time.time()-s,1),flush=True)
    src=root/f'tmp/edition{v}'
    first=json.loads((src/'summary.json').read_bytes())
    second=json.loads((src/'independent.json').read_bytes())
    vanilla=(root/f'tmp/vanilla{v}.log').read_text('utf-8-sig')
    line=next(r for r in vanilla.splitlines()if r.startswith('PASS version='))
    actual=dict(pair.split('=',1)for pair in line.split()[1:])
    assert sum(t['n']for t in rows)==first['chunks']==second['chunks']==int(actual['chunks'])
    assert len(keys)==first['regions']==second['regions']==int(actual['regions'])
    assert tag=='Yuanmingyuan_1860_v'+str(int(v)-10)
    if int(v)==68:assert first['chunks']==87113 and len(keys)==88
    if int(v)==69:assert first['chunks']==87407 and len(keys)==88
    if int(v)==70:assert first['chunks']==87588 and len(keys)==88
    info=dict(zip=digest(source.read_bytes()),tag=tag,regions=len(keys),chunks=sum(t['n']for t in rows),missing=1024*len(keys)-sum(t['n']for t in rows),
        size=sum(t['bytes']for t in rows),different=sum(t['changed']for t in rows),layers=[LOW,LOW+c.NY-1],rows=rows)
    (audit/'Java复读.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
    print('PASS',info['zip'],info['regions'],info['chunks'],info['different'],info['size'])

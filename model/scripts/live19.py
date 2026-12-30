"""Rebuild the three amended GMV1 volumes from their known quantities and bounded field reads.
All inputs are prior project construction files, own receipts and Studio API observations.
"""
from pathlib import Path
import gzip,hashlib,struct,json,sys,collections
import numpy as np
sys.path.insert(0,'.')
from blockstates import sid
L=Path('tmp/live')
O=Path('output/桌面总装续建')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def guard():
    if Path('PAUSE').exists():raise InterruptedError()
def write(p,d):
    guard()
    p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def sha(b):return hashlib.sha256(b).hexdigest()
def ceildelta():
    d=read(O/'17 正大光明殿原态与增修.json')
    vals={tuple(r[:3]):r[3] for r in d['expected']}
    for x,y,z,X,Y,Z,p in d['boxes']:
        new=d['palette'][p]
        if new.startswith('spruce_slab['):new='spruce_slab[type=top,waterlogged=false]'
        if new.startswith('spruce_stairs['):new='spruce_stairs[facing='+new.split('facing=')[1].split(']')[0]+',half=top,shape=straight,waterlogged=false]'
        for i in range(x,X+1):
            for j in range(y,Y+1):
                for k in range(z,Z+1):yield (i,j,k,vals.pop((i,j,k)),new)
    assert not vals
def gates(m):
    tab={218:'19 出入贤良门',230:'18 大宫门'}
    a=read(O/(tab[m]+'原态与增修.json'))['cells']
    forms={tuple(t[:3]):t[3:] for t in read(L/('form%d.json'%m))}
    for x,y,z,o,t in a:
        if (x,y,z) in forms:
            v,new=forms.pop((x,y,z))
            assert t==v and sid(v)==sid(new)
            t=new
        yield (x,y,z,o,t)
    assert not forms
def alias(s):return 'minecraft:short_grass' if s=='minecraft:grass' else s.replace('minecraft:chain','minecraft:iron_chain') if s.startswith('minecraft:chain[') or s=='minecraft:chain' else s
def dump_table(t):
    b=[s.encode('utf8') for s in t]
    return struct.pack('<H',len(b))+b''.join(struct.pack('<H',len(d))+d for d in b)
def update(u,z,obs,delta,out_dir='s19'):
    key=u['id']
    raw=(Path(u['folder'])/(key+'.gmv.gz')).read_bytes()
    assert u['digest']==sha(raw)
    a=gzip.decompress(raw)
    assert a[:4]==b'GMV1'
    head=4
    def word():
        nonlocal head
        v=struct.unpack_from('<H',a,head)[0];head+=2
        return v
    def table():
        nonlocal head
        s=[]
        for _ in range(word()):
            size=word();s.append(a[head:head+size].decode('utf8'));head+=size
        return s
    mat=table();parts=table()
    n=struct.unpack_from('<I',a,head)[0]
    runs=np.frombuffer(a,dtype='<u2',offset=head+4).reshape(n,6)
    mn=z['territory'][0]['min'];mx=z['territory'][0]['max']
    assert mn==z['origin']
    sx,sy,sz=[b-a+1 for a,b in zip(mn,mx)]
    cells=np.zeros((sy,sz,sx),dtype=np.uint32)
    for x,y,r,l,m,k in runs.tolist():
        cells[y,r,x:x+l]=((k+1)<<16)+(m+1)
    assert np.count_nonzero(cells)==u['cells']
    seen=set()
    for X,Y,Z,s,t in delta:
        x,y,r=[c-o for c,o in zip((X,Y,Z),mn)]
        assert 0<=x<sx and 0<=y<sy and 0<=r<sz and (x,y,r)not in seen
        seen.add((x,y,r))
        a=int(cells[y,r,x])
        old=mat[(a&65535)-1].removeprefix('minecraft:')if a else 'air'
        assert sid(old)==sid(s) and sid(old)!=sid(t),(key,X,Y,Z,old,s,t)
        if t=='air':cells[y,r,x]=0;continue
        new='minecraft:'+t
        if new not in mat:mat.append(new)
        cells[y,r,x]=((a&0xffff0000)or 65536)+(mat.index(new)+1)
    hist=np.bincount((cells&65535).ravel(),minlength=len(mat)+1)[1:]
    count=int(hist.sum())
    assert count==obs['count'],(key,count,obs['count'])
    field=collections.Counter()
    remap={}
    for m,v in enumerate(hist):
        if v:
            name=alias(mat[m]);field[name]+=int(v)
            remap[m]=len(remap)
    assert field==obs['materials'],(key,field-collections.Counter(obs['materials']),collections.Counter(obs['materials'])-field)
    for q in u['saved']:
        x,y,r=[c-o for c,o in zip(q['p'],mn)]
        val=int(cells[y,r,x])&65535
        assert val and alias(mat[val-1])==q['state'],(key,q,val)
    out=[]
    for y,r in zip(*np.nonzero(np.any(cells,axis=2))):
        a=cells[y,r]
        cuts=[0]+(np.where(a[:-1]!=a[1:])[0]+1).tolist()+[sx]
        for x,X in zip(cuts,cuts[1:]):
            val=int(a[x])
            if not val:continue
            out.append((x,y,r,X-x,remap[(val&65535)-1],(val>>16)-1))
    assert len(parts) and all(k[-1]<len(parts) for k in out)
    data=b'GMV1'+dump_table([mat[i] for i in remap])+dump_table(parts)+struct.pack('<I',len(out))+np.asarray(out,dtype='<u2').tobytes()
    payload=gzip.compress(data,compresslevel=7,mtime=0)
    path=L/out_dir
    guard();path.mkdir(exist_ok=True)
    (path/(key+'.gmv.gz')).write_bytes(payload)
    u.update(folder=path.as_posix(),cells=count,materials=dict(field),digest=sha(payload))
    return len(delta)
def main():
    guard()
    orig=read(L/'studio16.json');st=read(O/'19 总装布局.json')
    observed=read(L/'sum19.json')
    assert st['siteRev']==19 and orig['stage']['plan']==st['plan']
    vols={t['id']:t for t in st['plan']['units']}
    assert len(vols)==len(observed)==len(orig['series'])==7
    diffs={'m201':list(ceildelta()),'m218':list(gates(218)),'m230':list(gates(230))}
    assert [len(v)for v in diffs.values()]==[1950,1200,222]
    assert sum(len(v)for v in diffs.values())==3372
    for u in orig['series']:
        guard()
        key=u['id'];o=observed[key]
        assert not o['drift'] and key in vols and st['units'][key]==(3 if key in diffs else 2)
        if key in diffs:update(u,vols[key],o,diffs[key])
        assert u['cells']==o['count'] and o['materials']==u['materials'],key
        print(key,o['count'],len(o['materials']),u['digest'],flush=True)
    assert sum(u['cells']for u in orig['series'])==2865801
    write(L/'studio19.json',{'stage':st,'series':orig['series']})
if __name__=='__main__':main()

"""Verify owned Studio slots against the last archived project, propose only matching slots.
No direct Studio storage access. Inputs are observed metadata and our own generated GMV1 files.
"""
from live19 import L,O,read,guard,write,sha,alias
from pathlib import Path
from collections import Counter
import json,sys,struct,gzip
import numpy as np
from blockstates import sid
def expand(entry,cell,origin,folder):
    key=cell['id']
    raw=(Path(folder)/(key+'.gmv.gz')).read_bytes()
    assert sha(raw)==entry['digest']
    buf=gzip.decompress(raw)
    assert buf[:4]==b'GMV1'
    cursor=4
    def table():
        nonlocal cursor
        def u():
            nonlocal cursor
            n=struct.unpack_from('<H',buf,cursor)[0];cursor+=2
            return n
        out=[]
        for _ in range(u()):
            t=u();out.append(buf[cursor:cursor+t].decode('utf8'));cursor+=t
        return out
    mat,parts=table(),table()
    size=struct.unpack_from('<I',buf,cursor)[0];cursor+=4
    rows=np.frombuffer(buf,dtype='<u2',offset=cursor).astype('i4').reshape(size,6)
    bounds=cell['territory'][0];assert len(cell['territory'])==1 and bounds['min']==origin
    nx,ny,nz=(b-a+1 for a,b in zip(origin,bounds['max']))
    grid=np.zeros((ny,nz,nx),dtype='u2')
    x,y,z,len_,m,ps=rows.T
    assert np.all((x+len_<=nx)&(y<ny)&(z<nz)&(len_>0)&(m<len(mat))&(ps<len(parts)))
    for x1,y1,z1,l,v,j in rows.tolist():grid[y1,z1,x1:x1+l]=v+1
    assert np.count_nonzero(grid)==len_.sum()==entry['cells']
    material=Counter()
    for j,c in enumerate(np.bincount(grid.ravel())[1:]):
        if c:material[alias(mat[j])]+=int(c)
    samples=[]
    for it in entry.get('probes',[]):
        i,j,k,s=it
        assert alias(mat[int(grid[j,k,i])-1])==alias(s) and grid[j,k,i]>0
        samples.append(dict(p=[i+origin[0],j+origin[1],k+origin[2]],state=alias(s),unitId=key))
    small=np.asarray([0]+[sid(s.removeprefix('minecraft:'))for s in mat],dtype='u2')
    assert len(small)==len(mat)+1 and not (small[1:]==0).any()
    simple=small[grid]
    return simple,dict(id=key,cells=entry['cells'],folder=str(folder).replace('\\','/'),digest=sha(raw),materials=dict(material),saved=samples)
def analyze(n,rev):
    guard()
    prev=read(L/f'studio{rev}.json')
    slots={v['id']:v for v in prev['stage']['plan']['units']}
    active=Path('tmp/edition'+n)/'units'
    new=read(active/'site.json')
    heads={v['id']:v for v in new['units']}
    raw=read(active/'units.json')
    assert new['id']==prev['stage']['plan']['id']
    receipts={v['id']:v for v in map(json.loads,(L/'receipts.jsonl').read_text('utf-8-sig').splitlines())}
    summary={};future={}
    for e in prev['series']:
        guard()
        key=e['id']
        oldslot=slots[key];slot=heads[key]
        for attr in ('origin','territory','projectId','kind','air'):assert oldslot.get(attr)==slot.get(attr),(attr,oldslot,slot)
        origin=slot['origin']
        old,obs=expand(e,oldslot,origin,e['folder'])
        assert obs['materials']==e['materials']
        target,record=expand(raw[key],slot,origin,active.as_posix())
        assert len(record['saved'])==20
        diff=old!=target
        removed=int(np.count_nonzero(diff & (target==0)))
        added=int(np.count_nonzero(diff & (old==0)))
        total=int(diff.sum())
        replaced=total-removed-added
        assert e['cells']+added-removed==record['cells']
        indices=np.flatnonzero(diff.ravel())
        check=[]
        if len(indices)>0:
            for p in indices[np.linspace(0,len(indices)-1,16,dtype=int)]:
                y,z,x=np.unravel_index(p,diff.shape)
                check.append([int(x)+origin[0],int(y)+origin[1],int(z)+origin[2],int(old[y,z,x]),int(target[y,z,x])])
        summary[key]=dict(id=key,projectId=receipts[key]['projectId'],source=rev,unitRev=prev['stage']['units'][key],volume=oldslot['territory'][0],origin=origin,
            oldDigest=e['digest'],oldCells=e['cells'],digest=record['digest'],cells=record['cells'],added=added,replaced=replaced,removed=removed,changed=total,check=check)
        print(key,e['cells'],'to',record['cells'],'added',added,'replaced',replaced,'removed',removed,len(record['materials']),'states',flush=True)
        future[key]=record
    write(L/f'compare{n}.json',summary)
    write(L/f'future{n}.json',future)
if __name__=='__main__':analyze(sys.argv[1],int(sys.argv[2]))

"""Validated local export. No external publishing, server launch, or user-save modification."""
import os,sys
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_MAX_THREADS'):os.environ[key]='1'
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import json,time,collections,io,struct,zlib
import numpy as np
from anvil import WORLD,write_region,level_dat,read_chunk,decode_chunk,NY,LOW,HIGH
from compose import load_region,check
from stage import ROOT,CACHE,ZONES,arrays,data,W,L
from siteio import parts_for_region,save_index,BASE,jsonout
from blockstates import *
from tour import prepare,pack,guide
OUT=ROOT/'output'
def render(arg):
    rx,rz,dest,cache,dots,labels,world,sites=arg
    check()
    root=dest/WORLD
    a=load_region(rx,rz,cache)
    changed=np.any(a!=BASE[None,:,None],axis=1)
    tile=changed.reshape(32,16,32,16).any(axis=(1,3))
    offsets=np.pad(tile,1)
    chunks=np.lib.stride_tricks.sliding_window_view(offsets,(3,3)).any(axis=(2,3))
    if world and dest.name.startswith('edition') and dest.name[7:].isdigit() and int(dest.name[7:])>=78:chunks[:]=True
    if not chunks.any():
        if (root/'region'/f'r.{rx}.{rz}.mca').exists():raise ValueError('Stale file in staging directory')
        return rx,rz,[],(0,0,0),0
    marks={(v[1]//16,v[3]//16)for v in dots if v[1]//512==rx and v[3]//512==rz}
    for cx,cz in marks:chunks[cz%32,cx%32]=True
    info=(0,0,0)
    nverified=0
    if world:
        info=write_region(root,rx,rz,a,labels=labels,chunks=chunks)
        cells=np.argwhere(chunks)
        for j in np.linspace(0,len(cells)-1,min(8,len(cells)),dtype=int):
            v,u=cells[j]
            marks.add((int(u)+rx*32,int(v)+rz*32))
        for cx,cz in sorted(marks):
            doc=read_chunk(root,cx,cz)
            got=decode_chunk(doc)[:,LOW+64:HIGH+65,:]
            x,z=(cx%32)*16,(cz%32)*16
            if not np.array_equal(got,a[z:z+16,:,x:x+16]):
                raise ValueError(('存档方块不一致',cx,cz))
            nverified+=1
    units=parts_for_region(dest/'units',rx,rz,a,dots) if sites else []
    return rx,rz,units,info,nverified
def export(dest,cache=CACHE/'grid',workers=9,world=True,sites=True):
    start=time.monotonic()
    dest.mkdir(parents=True,exist_ok=True)
    if sites:(dest/'units').mkdir(exist_ok=True)
    dots=json.loads((cache/'visits.json').read_text('utf8'))
    points=prepare(cache)
    plaques=cache/'plaques.json'
    if plaques.exists(): labels={(x,y,z):lines for x,y,z,lines in json.loads(plaques.read_text('utf8'))}
    else: labels={(x,y,z):lines for key in ZONES for x,y,z,lines in data(key).get('labels',[])}
    label_rows=[[x,y,z,hi]for (x,y,z),hi in labels.items()]
    jsonout(dest/'plaque.json',label_rows)
    if world:
        pack(dest/WORLD,points)
        guide(points,dest)
    rows={}
    params=[(x,z,dest,cache,dots,labels,world,sites)for z in range(L//512)for x in range(W//512)]
    check()
    with ProcessPoolExecutor(workers) as ex:
        jobs=[ex.submit(render,p)for p in params]
        try:
            for future in as_completed(jobs):
                check()
                x,z,units,counters,verified=future.result()
                rows[z,x]=dict(units=units,counters=counters,verified=verified)
                print('%4d/88 %2d,%2d   %d chunks   %d units   %4.1f s'%(len(rows),x,z,counters[0],len(units),time.monotonic()-start),flush=True)
        except BaseException:
            for f in jobs:f.cancel()
            raise
    if sites:
        rec=[entry for k in sorted(rows) for entry in rows[k]['units']]
        save_index(dest/'units',rec)
    if world:
        home=points[0]
        level_dat(dest/WORLD,(home['x'],home['y'],home['z']),home['yaw'],True)
    state=dict(regions=sum(bool(r['counters'][0])for r in rows.values()),chunks=sum(r['counters'][0]for r in rows.values()),
               block_entities=sum(r['counters'][1]for r in rows.values()),bytes=sum(r['counters'][2]for r in rows.values()),
               verified_chunks=sum(r['verified']for r in rows.values()),markers=len(points),labels=len(labels))
    if sites:
        state.update(units=len(rec),cells=sum(r['cells']for u,r in rec),smallest=min(r['cells']for u,r in rec),largest=max(r['cells']for u,r in rec))
    jsonout(dest/'summary.json',state)
    print('EXPORT',state,flush=True)
if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else OUT
    cache=CACHE/'lettergrid' if 'tablets'in sys.argv else CACHE/'grid'
    export(dest,cache=cache,workers=int(os.environ.get('BUILD_WORKERS',9)),world='nojava'not in sys.argv,sites='nosite'not in sys.argv)

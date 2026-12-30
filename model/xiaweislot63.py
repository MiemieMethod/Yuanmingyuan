"""霞蔚楼上层。总装保留格沿，书面使用实体地图的 Java 版留出同一挂图面。"""
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
import json,zlib,os
from blockstates import AIR,sid,NAME
def slots(plan):
    out=[]
    for row in plan.get('panels',[]):
        if not row['text'].startswith('霞蔚楼 · '):continue
        x,y,z=row['p']
        if not 79<=y<=82:continue
        assert row['base']=='bookshelf' and row['tiles']==1
        face=row['side']
        dx,dz={'west':(-1,0),'north':(0,-1),'south':(0,1)}[face]
        state=sid('dark_oak_trapdoor[half=bottom,facing='+face+']')
        out.append([x,y,z,state,x-dx,z-dz,row['first']])
    assert len(out)==len(set(tuple(q[:3]) for q in out))==192
    assert len(set(q[-1] for q in out))==192
    assert Counter(v[1]for v in out)=={79:48,80:48,81:48,82:48}
    return out
def place(root,plan):
    from compose import load_region,check,LOW
    work=slots(plan)
    cases=defaultdict(list)
    for x,y,z,c,a,b,reg in work:
        assert (x//512,z//512)==(a//512,b//512)
        cases[x//512,z//512].append((x,y,z,c,a,b,reg))
    assert set(cases)=={(8,2),(8,3)}
    check()
    layer=root/'lettergrid'
    changes={}
    for (u,v),batch in cases.items():
        data=load_region(u,v,layer).copy()
        for x,y,z,c,a,b,reg in batch:
            assert NAME[data[b%512,y-LOW,a%512]]=='bookshelf'
            assert data[z%512,y-LOW,x%512]in (c,AIR) and load_zone(x,y,z,c,u,v,root)
            data[z%512,y-LOW,x%512]=AIR
        path=layer/f'{u}-{v}.deflate'
        changes[path]=zlib.compress(data.tobytes(order='C'),1)
    changes[root/'tablets/xiawei-slots63.json']=json.dumps(work,separators=(',',':')).encode()
    for p,b in changes.items():
        check()
        assert p.resolve()==p and p.is_relative_to(root)
        if p.exists() and p.read_bytes()==b:continue
        t=p.with_name(p.name+'.books63')
        with t.open('xb')as f:f.write(b)
        assert t.read_bytes()==b
        os.replace(t,p)
    original.cache_clear()
    print('上层架面木格与挂图分置',len(work))
from functools import lru_cache
@lru_cache(maxsize=2)
def original(u,v,root):
    from compose import load_region
    return load_region(u,v,root/'grid')
def load_zone(x,y,z,c,u,v,root):
    from compose import LOW
    return original(u,v,root)[z%512,y-LOW,x%512]==c
def shade(array,file,x0,z0,x1,z1,low):
    work=json.loads(file.read_bytes())
    assert len(work)==192
    for x,y,z,c,*_ in work:
        if x0<=x<x1 and z0<=z<z1:
            ix=(z-z0,y-low,x-x0)
            assert array[ix] in (c,AIR)
            array[ix]=AIR

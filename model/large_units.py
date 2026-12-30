"""Larger editable desktop units. Reserve known live units; no change to any occupied placement.
The fine-grained 298-unit archive still uses the same integer block grid.
"""
import json,sys
from pathlib import Path
from compose import CACHE,ROOT,check,jsonout
from concurrent.futures import ThreadPoolExecutor
from packsite import one
from anvil import LOW
from stage import W,L
import numpy as np
PREVIOUS={'g50211','m201','m218','m222','m230','m235','m251'}
PRIORITY=[
    ('h01','勤政亲贤 · 洞天深处 · 如意馆',1408,2256,2080,2544),
    ('h02','九洲清晏 · 慎德堂 · 镂月开云',1120,1856,1696,2256),
    ('h03','长春仙馆 · 墨池云',576,2224,1120,2816),
    ('h04','东朝房外 · 东夹道',1552,2544,2080,2816),
    ('h05','御道东岸 · 官署',1536,2816,2080,3232),
]
def district(k,name,left,top,right,bottom):
    assert left%16==top%16==right%16==bottom%16==0
    assert left<right<=W and top<bottom<=L and max(right-left,bottom-top)<=768
    p=[left,48,top]
    return dict(id=k,name=name,projectId='yuanmingyuan-'+k,origin=p,
                territory=[dict(min=p,max=[right-1,127,bottom-1])],kind='building',air='keep')
def build(dest,plan,groups):
    units=plan['units']+[district(*row)for row in groups]
    seen=np.zeros((L//16,W//16),'u1')
    for u in units:
        x,y,z=u['origin'];X,Y,Z=u['territory'][0]['max']
        seen[z//16:Z//16+1,x//16:X//16+1]+=1
    assert seen.max()==1
    dest.mkdir(parents=True,exist_ok=True)
    marks=json.loads((CACHE/'grid/visits.json').read_text('utf8'))
    with ThreadPoolExecutor(4)as pool:
        records=list(pool.map(lambda u:one(dest,CACHE/'grid',u,marks),units))
    plan['units']=sorted([r[0]for r in records],key=lambda x:x["id"])
    jsonout(dest/'site.json',plan)
    jsonout(dest/'units.json',{r[0]['id']:r[1]for r in records})
    for unit,m in records:
        print(unit['id'],unit['name'],m['cells'],m['bytes'])
if __name__=='__main__':
    folder=Path(sys.argv[1])
    plan=json.loads((ROOT/'tmp/edition03/units/site.json').read_text('utf8'))
    plan['units']=[u for u in plan['units']if u['id']in PREVIOUS]
    assert len(plan['units'])==len(PREVIOUS)
    build(folder,plan,PRIORITY)

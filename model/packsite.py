"""Populate a fixed layout, validating Site earthwork overlays against the Java voxel grid."""
import os,sys,json,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from compose import W,L,CACHE,ROOT,LOW,NY,check,region_box
from siteio import BASE,unit,unit_name,jsonout
from landbase69 import diff,surface,bake
from blockstates import sid,DIRT,NAME,BE
def one(folder,cache,u,marks,rename=False):
    check()
    code=u['id'];x,y,z=u['origin']
    X,Y,Z=[v+1 for v in u['territory'][0]['max']]
    assert x%16==z%16==X%16==Z%16==0 and y==LOW
    A=region_box(x,z,X,Z,cache)
    assert not A[:,Y-LOW:,:].any(),('地界超高',code,Y)
    A=A[:,:Y-LOW,:]
    edit=diff(A,x,z,BASE)
    if rename and code.startswith('m'):
        u['name']=code[1:]+'  '+unit_name(x,z,X-x,Z-z,marks)
    if rename:
        # Only current names change. IDs and territories retain their relation to the first subdivision.
        fixed={'m251':'251  大影壁西 · 南栅','m253':'253  大影壁东 · 扇面湖北岸','g50211':'F03·11  宫前石路与东水口'}
        if code in fixed:u['name']=fixed[code]
    res=unit(folder,code,u['name'],x,z,edit,u)
    if not res:raise ValueError('空单元 '+code)
    top=surface(x,z,X-x,Z-z)
    # Reconstruct the volume with the Site preset, parcel fill and sparse project combined.
    for j in range(66-LOW):
        row=edit[:,j,:]
        val=np.where(top<j+LOW,0,np.where(top==65,DIRT,BASE[j])) if j+LOW>=63 else BASE[j]
        if not np.array_equal(A[:,j,:],np.where(row!=0,row,val)):raise ValueError(('底层不一致',u['id'],j+LOW))
    return res
def full(cache,plan_path,dest,rename=False):
    st=time.monotonic()
    dest.mkdir(exist_ok=True,parents=True)
    plan=json.loads(plan_path.read_text('utf8'))
    assert bake(json.loads(json.dumps(plan)))==plan
    marks=json.loads((cache/'visits.json').read_text('utf8'))
    seen=np.zeros((L//16,W//16),'u1')
    for u in plan['units']:
        x,y,z=[t//16 for t in u['origin']]
        X,Y,Z=[(t+1)//16 for t in u['territory'][0]['max']]
        seen[z:Z,x:X]+=1
    assert (seen==1).all(),np.unique(seen,return_counts=True)
    def run(u):return one(dest,cache,u,marks,rename)
    with ThreadPoolExecutor(int(os.environ.get('PACK_WORKERS','7')))as ex:
        records=[]
        for j,res in enumerate(ex.map(run,plan['units'])):
            records.append(res)
            if not j%20:print(j,'/',len(plan['units']),round(time.monotonic()-st,1),flush=True)
    plan['units']=[r[0]for r in records]
    jsonout(dest/'site.json',plan)
    summary={m['id']:info for m,info in records}
    jsonout(dest/'units.json',summary)
    print('verified',len(summary),sum(f['cells']for f in summary.values()),sum(f['bytes']for f in summary.values()),'bytes',max(f['cells'] for f in summary.values()),'maximum',flush=True)
if __name__=='__main__':
    full(CACHE/'grid',Path(sys.argv[1]),Path(sys.argv[2]),'rename'in sys.argv)

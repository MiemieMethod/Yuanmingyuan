"""Reproduce the earlier Lanting interval count, using only this edition's ZIP as input."""
import sys,json,functools
from pathlib import Path
import walkshape,lansteps
from walkshape import HIGH
from lanplate import work,save,check
from volume import Volume
from stage import CACHE
@functools.lru_cache(131072)
def legacy(boxes):
    if not boxes:return ()
    out=[];end=-999
    for a,b in boxes:
        if end>-900 and a-end>=HIGH:out.append((end,a))
        end=max(b,end)
    out.append((end,9999))
    return tuple(out)
def main(src,tag):
    check()
    v=Volume(1664,60,1260,1762,119,1437,src,tag)
    saved={}
    measured=json.loads((work/'risers.json').read_bytes())
    normal=walkshape.poses
    prevV,prevSave=lansteps.Volume,lansteps.save
    def count(mode):
        walkshape.poses=legacy if mode=='prior'else normal
        lansteps.Volume=lambda *args:v
        lansteps.save=lambda f,d:saved.__setitem__(mode,json.loads(json.dumps(d)))
        lansteps.main(src,tag)
    try:
        count('prior');count('current')
        now=saved['current'];old=saved['prior']
        assert now==measured
        assert all(old[k]==now[k] for k in old if k!='intervals')
        routes=json.loads((work.parent/'walk-all.json').read_bytes())
        w1=walkshape.Walkable(v.grid,1664,1260,60)
        w2=walkshape.Walkable(v.grid,1664,1260,60)
        diffs=[];a1=a2=steps=0
        for rid in [443,92]:
            for direct,route in enumerate(routes[rid-1]['paths']):
                for k,(a,b) in enumerate(zip(route,route[1:])):
                    x,h,z=a;u,_,t=b;arg=(min(x,u),min(z,t),abs(z-t));steps+=1
                    walkshape.poses=legacy;seg1=w1.track(*arg)
                    walkshape.poses=normal;seg2=w2.track(*arg)
                    reduced=[]
                    for seg in seg1:
                        filtered=tuple(p for p in seg if abs(p[0]%1-.99)>1.e-7)
                        if not reduced or reduced[-1]!=filtered:reduced.append(filtered)
                    assert reduced==seg2,(rid,direct,k)
                    a1+=len(seg1);a2+=len(seg2)
                    if len(seg1)!=len(seg2):
                        diffs.append(dict(route=rid,reverse=bool(direct),step=k+1,origin=a,end=b,prior=len(seg1),current=len(seg2),
                                          excluded=sorted({round(h,2)for seg in seg1 for h,_ in seg if abs(h%1-.99)<=1.e-7})))
        assert a1==old['intervals'] and a2==now['intervals'] and steps==584
        if CACHE.name=='stage63':assert (a1,a2)==(836,820)
        save(work/'水面排除与踏面核对.json',dict(volume=now['grid'],steps=steps,prior=a1,current=a2,footContactsEqual=True,stairsEqual=True,maximum=now['maximum'],head=now['head'],changed=diffs))
        print('PASS Lanting intervals',steps,a1,a2,len(diffs),now['grid']['sha256'])
    finally:
        walkshape.poses=normal
        lansteps.Volume=prevV;lansteps.save=prevSave
if __name__=='__main__':main(*sys.argv[1:])

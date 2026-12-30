"""阶前两器。方块总装保留，Java 仅换器物本体，原铺方、阶口、石屏与角塔不动。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
import json,hashlib
OX,OZ=4204,683
centers=(OX+17,OX-17)
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'urn'
model=tab/'urn.json'
proofile=tab/'urn-lattice.tsv'
reference=ROOT/'data'/'urn55'
manifest=reference/'occupancy.json'
def cells():return json.loads(manifest.read_text('utf8'))
def footprint():
    import voxel
    from zones.europe import Site,gs_vessel
    b=voxel.B()
    for x in centers:gs_vessel(Site(b,x,OZ,2))
    return b.blocks
def compare(master):
    out=[];fixed=[]
    for (x,y,z),part in sorted(footprint().items()):
        val=master[z%512,y-LOW,x%512]
        m=string(val)
        assert NAME[val]==NAME[sid(part)],(x,y,z,m,part)
        if y==68:
            fixed.append([x,y,z,m]);continue
        a=min(abs(x-c)for c in centers)
        b=abs(z-OZ)
        assert a<=3 and b<=3 and 69<=y<=80 and NAME[val]not in ('water','air','cave_air','barrier')
        core=(max(a,b)<=1 and y<=72) or (a==b==0 and y in (73,76,77))
        out.append([x,y,z,m,'barrier'if core else'air'])
    assert len(fixed)==98 and len(out)==390,(len(fixed),len(out))
    assert sum(q[-1]=='barrier' for q in out)==78
    return out,fixed
def seal(master=None):
    check();reference.mkdir(exist_ok=True)
    a,base=compare(load_region(8,1,CACHE/'grid') if master is None else master)
    for where,what in [(manifest,a),(reference/'paving.json',base)]:
        if where.exists():assert json.loads(where.read_text('utf8'))==what
        else:save(where,what)
    print('SEALED urn',len(a),len(base),Counter(r[-1]for r in a))
def prepare():
    check();work.mkdir(parents=True,exist_ok=True)
    folder=CACHE/'lettergrid'
    master=load_region(8,1,CACHE/'grid');a=load_region(8,1,folder).copy()
    src,base=compare(master)
    assert src==cells() and base==json.loads((reference/'paving.json').read_text('utf8'))
    mask={tuple(q[:3]) for q in src+base}
    from huntbase import cells as h
    from spirebase import cells as p
    from cascadebase import cells as c
    from screenbase import cells as s
    assert all((x,y,z)not in mask for x,y,z,*_ in h()+p()+c()+s())
    for x,y,z,w in base:assert a[z%512,y-LOW,x%512]==sid(w)
    num=0
    for x,y,z,w,end in src:
        pos=z%512,y-LOW,x%512
        assert a[pos] in (master[pos],sid(end)) and master[pos]==sid(w),(x,y,z,w,string(a[pos]))
        num+=int(a[pos]!=sid(end))
        a[pos]=sid(end)
    assert num in [0,len(src)]
    if num:
        t=folder/'urn.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    save(work/'换格记录.json',src)
    print('PASS urn clearance',len(src),len(base),num)
if __name__=='__main__':
    import sys
    if '--seal'in sys.argv:seal()
    else:prepare()

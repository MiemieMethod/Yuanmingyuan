"""十六图斜口和南墙门。总装保留方块版。Java 仅置换四个门体。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
from zones.baroque57 import OX,DZ,GX,DECK,BX,BZ,TOP,uv
import json,hashlib
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'baroque'
model=tab/'baroque.json'
proofile=tab/'baroque-lattice.tsv'
reference=ROOT/'data'/'baroque57'
manifest=reference/'occupancy.json'
def cells():return json.loads(manifest.read_text('utf8'))
def footprint():
    import voxel
    from zones import baroque57 as z
    b=voxel.B();z.fronts(b);z.backs(b)
    return b.blocks
def compare(master):
    out=[];fixed=[]
    # 白石表面按逐格记录复读，几何占位仍取原有构件的实底。
    surface={(x,y,z):sid(w)for x,y,z,w,e in cells()}
    for (x,y,z),part in sorted(footprint().items()):
        val=master[z%512,y-LOW,x%512];m=string(val)
        assert val==surface[x,y,z] and NAME[val]not in ('water','air','cave_air','barrier'),(x,y,z,m,part)
        k=1 if x>OX else -1
        if z<BZ-7:
            a,v=map(abs,uv(k,x,z));h=y-DECK
            # 斜格半对角在两个轴上的投影均为 0.7。只取石身所包的整格。
            core=(2.7<=a<=3.89 and v<=.69 and 0<=h<=5)or(2.7<=a<=3.89 and v<=.56 and 6<=h<=8)or(a<=4.2 and v<=.56 and h==9)
        else:
            a=abs(x-OX-BX*k);v=abs(z-BZ);h=y-TOP
            core=(2<=a<=5 and v<=1 and 0<=h<=5)or(a<=5 and v<=1 and h in (6,7,8))
        if h==0 and v<1.95:
            u=master[z%512,y-1-LOW,x%512]
            assert NAME[u] not in ('air','barrier','water','cave_air'),(x,y,z,string(u))
            fixed.append([x,y-1,z,string(u)])
        out.append([x,y,z,m,'barrier'if core else'air'])
    assert len(out)==1344,len(out)
    assert len(fixed)==len({tuple(p[:3])for p in fixed})
    return out,fixed
def seal(master=None):
    check();reference.mkdir(exist_ok=True)
    a,base=compare(load_region(8,1,CACHE/'grid') if master is None else master)
    for where,what in [(manifest,a),(reference/'paving.json',base)]:
        if where.exists():assert json.loads(where.read_text('utf8'))==what
        else:save(where,what)
    print('SEALED baroque',len(a),len(base),Counter(r[-1]for r in a))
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
    from urnbase import cells as u
    from obeliskbase import cells as o
    assert all((x,y,z)not in mask for x,y,z,*_ in h()+p()+c()+s()+u()+o())
    for x,y,z,w in base:assert a[z%512,y-LOW,x%512]==sid(w)
    num=0
    for x,y,z,w,end in src:
        pos=z%512,y-LOW,x%512
        assert a[pos] in (master[pos],sid(end)) and master[pos]==sid(w),(x,y,z,w,string(a[pos]))
        num+=int(a[pos]!=sid(end))
        a[pos]=sid(end)
    assert num in [0,len(src)]
    if num:
        t=folder/'baroque.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    save(work/'换格记录.json',src)
    print('PASS baroque clearance',len(src),len(base),num)
if __name__=='__main__':
    import sys
    if '--seal'in sys.argv:seal()
    else:prepare()

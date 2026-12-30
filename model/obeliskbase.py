"""观水法。两塔四盆共分两台，台下只保留原地面。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
import json,hashlib
OX,OZ=4204,694
centers=(OX+25,OX-25)
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'obelisk'
model=tab/'obelisk.json'
proofile=tab/'obelisk-lattice.tsv'
reference=ROOT/'data'/'obelisk56'
manifest=reference/'occupancy68.json'
def cells():return json.loads(manifest.read_text('utf8'))
def footprint():
    import voxel
    from zones.europe import Site,gs_obelisk
    b=voxel.B()
    for x in centers:gs_obelisk(Site(b,x,OZ,2))
    return b.blocks
def compare(master):
    out=[];fixed=[]
    for x0 in centers:
        pad=x0+(-1 if x0>OX else 1)
        for x in range(pad-2,pad+3):
            for z in range(OZ-1,OZ+2):
                v=master[z%512,68-LOW,x%512]
                assert NAME[v]=='grass_block'
                fixed.append([x,68,z,string(v)])
    for (x,y,z),part in sorted(footprint().items()):
        val=master[z%512,y-LOW,x%512]
        m=string(val)
        assert NAME[val]==NAME[sid(part)] and NAME[val]not in ('water','air','cave_air','barrier'),(x,y,z,m,part)
        a=min(abs(x-c)for c in centers)
        b=abs(z-OZ)
        assert a<=5 and b<=4 and 69<=y<=82
        pad=centers[0]-1 if x>OX else centers[1]+1
        u=abs(x-pad)
        core=(b<=1 and ((u<=2 and 69<=y<=70)or(u<=3 and y==71)))or(max(a,b)<=1 and 72<=y<=73)or(a==b==0 and 75<=y<=79)
        end='barrier' if core else 'air'
        if b<=1 and u==3 and y==70:
            assert m.startswith('smooth_sandstone_stairs') and 'half=top'in m and 'shape=straight'in m
            assert ('facing=east'if x<pad else 'facing=west')in m
            end=m.replace('smooth_sandstone','polished_diorite')
        out.append([x,y,z,m,end])
    assert len(fixed)==30 and len(out)==502,(len(fixed),len(out))
    assert sum(q[-1]=='barrier' for q in out)==148
    assert sum(q[-1].startswith('polished_diorite_stairs')for q in out)==12
    # 粗格盆唇随盆身一并替换，保留盆花展示件的四角卷口。
    import shiyu208
    assert out==json.loads((reference/'occupancy49.json').read_text('utf8'))
    keys={tuple(row[:3])for row in out}
    for x,y,z,w,new in shiyu208.edits():
        if z!=693:continue
        assert w==0 and (x,y,z)not in keys and y==73 and master[z%512,y-LOW,x%512]==new
        out.append([x,y,z,string(new),'air'])
    assert len(out)==510
    return out,fixed
def seal(master=None):
    check();reference.mkdir(exist_ok=True)
    a,base=compare(load_region(8,1,CACHE/'grid') if master is None else master)
    for where,what in [(manifest,a),(reference/'paving49.json',base)]:
        if where.exists():assert json.loads(where.read_text('utf8'))==what
        else:save(where,what)
    print('SEALED obelisk',len(a),len(base),Counter(r[-1]for r in a))
def prepare():
    check();work.mkdir(parents=True,exist_ok=True)
    folder=CACHE/'lettergrid'
    master=load_region(8,1,CACHE/'grid');a=load_region(8,1,folder).copy()
    src,base=compare(master)
    assert src==cells() and base==json.loads((reference/'paving49.json').read_text('utf8'))
    mask={tuple(q[:3]) for q in src+base}
    from huntbase import cells as h
    from spirebase import cells as p
    from cascadebase import cells as c
    from screenbase import cells as s
    from urnbase import cells as u
    assert all((x,y,z)not in mask for x,y,z,*_ in h()+p()+c()+s()+u())
    for x,y,z,w in base:assert a[z%512,y-LOW,x%512]==sid(w)
    num=0
    for x,y,z,w,end in src:
        pos=z%512,y-LOW,x%512
        assert a[pos] in (master[pos],sid(end)) and master[pos]==sid(w),(x,y,z,w,string(a[pos]))
        num+=int(a[pos]!=sid(end))
        a[pos]=sid(end)
    assert num in [0,len(src)]
    if num:
        t=folder/'obelisk.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    save(work/'换格记录.json',src)
    print('PASS obelisk clearance',len(src),len(base),num)
if __name__=='__main__':
    import sys
    if '--seal'in sys.argv:seal()
    else:prepare()

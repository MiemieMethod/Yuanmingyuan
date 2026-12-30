"""图48方心宽及水下承托不随展示精度变化。范围仅取同底座两次输出的差格。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
from zones.spire51 import ORIGINS,OZ,nozzles
import hashlib,json
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'spires'
model=tab/'spires.json'
proofile=tab/'spires-lattice.tsv'
reference=ROOT/'data'/'spire51'
manifest=reference/'occupancy68.json'
def cells():return json.loads(manifest.read_text('utf8'))
def core(u,v,y):
    # 屏障格完全包在主体内侧，低口踏面与水面留原状。
    r=max(abs(u),abs(v))
    return (69<=y<=74 and r<=2)or(75<=y<=85 and r<=1)or(86<=y<=94 and r==0)
def compare():
    import voxel
    from zones.europe import waterworks
    a,b=voxel.B(),voxel.B()
    b.hide_spires=True
    waterworks(a);waterworks(b)
    assert set(b.blocks)<=set(a.blocks)
    out=[]
    for p,w in sorted(a.blocks.items()):
        if w==b.blocks.get(p,'air'):continue
        assert p not in b.blocks,(p,w,b.blocks.get(p))
        x,y,z=p
        xc=min(ORIGINS,key=lambda i:abs(x-i))
        u,v=x-xc,z-OZ
        assert u*u+v*v<=15*15 and 69<=y<=103 and not any(t in w for t in ['water','air','barrier']),(p,w)
        out.append([x,y,z,string(sid(w)),'barrier' if core(u,v,y)else'air'])
    assert len(out)==len(a.blocks)-len(b.blocks)==3614,len(out)
    for xc in ORIGINS:
        assert sum(abs(p[0]-xc)<=15 for p in out)==1807
        for n,j,u,v in nozzles():
            assert b.blocks[xc+u,68,OZ+v]==('waxed_exposed_copper' if n==8 else 'chiseled_quartz_block')
            assert a.blocks[xc+u,73 if n!=8 else 80,OZ+v]=='white_stained_glass'
        for z in range(-3,4):
            for x in range(-3,4):assert b.blocks[xc+x,68,OZ+z]=='cut_sandstone'
    # 画稿两可见面的唇口和挑角。展示塔原有四面卷草和兽面，替换实体时一同收走对应的粗格。
    assert out==json.loads((reference/'occupancy.json').read_text('utf8'))
    import towerlip219
    items={tuple(row[:3]):row for row in out}
    edits=list(towerlip219.edits())
    assert len(edits)==58
    for x,y,z,w,new in edits:
        old=items.get((x,y,z),[x,y,z,'air','air'])
        assert sid(old[3])==w and old[4]=='air' and 73<=y<=75
        items[x,y,z]=[x,y,z,string(new),'air']
    assert len(items)==3666
    return [items[key]for key in sorted(items)]
def seal():
    check();a=compare()
    if manifest.exists():assert a==cells()
    else:save(manifest,a)
    print('SEALED towers',len(a),Counter(r[-1]for r in a))
def prepare():
    check();work.mkdir(parents=True,exist_ok=True)
    folder=CACHE/'lettergrid'
    master=load_region(8,1,CACHE/'grid')
    a=load_region(8,1,folder).copy()
    old=a.copy()
    src=compare()
    assert src==cells()
    for x,y,z,w,end in src:
        p=z%512,y-LOW,x%512
        assert master[p]==sid(w),(x,y,z,w,string(master[p]))
        assert a[p] in (master[p],sid(end)),(x,y,z,w,string(a[p]))
        a[p]=sid(end)
    num=int((a!=old).sum())
    assert num in [0,len(src)]
    for xc in ORIGINS:
        for yy in (67,68):
            for x in range(xc-21,xc+22):
                for z in range(OZ-21,OZ+22):
                    p=z%512,yy-LOW,x%512
                    assert old[p]==a[p]==master[p]
    if num:
        t=folder/'spires.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    save(work/'换格记录.json',src)
    print('PASS tower clearance',len(src),num)
if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:seal()
    else:prepare()

"""鹿犬池。只移去同一底盘两次生成相异且地层为气的部件。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
import hashlib,json
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'hunt'
model=tab/'hunt.json'
proofile=tab/'hunt-lattice.tsv'
reference=ROOT/'data'/'hunt50'
manifest=reference/'occupancy.json'
def cells():return json.loads(manifest.read_text('utf8'))
def compare():
    import voxel
    from zones.europe import waterworks
    a,b=voxel.B(),voxel.B()
    b.hide_dog_pool=True
    waterworks(a);waterworks(b)
    assert set(b.blocks)<=set(a.blocks)
    parts=[]
    for p,w in sorted(a.blocks.items()):
        v=b.blocks.get(p,'air')
        if w==v:continue
        x,y,z=p
        assert v=='air' and 4167<=x<=4241 and 609<=z<=639 and 69<=y<=96,(p,w,v)
        assert 'water' not in w and 'air' not in w.split('_') and 'barrier' not in w
        # 屏障只置于雕像实心内部。保留水格、叠岩、下承石和四周原有踏面。
        barrier=False
        if x==4204 and 625<=z<=628 and 72<=y<=74:barrier=True
        if y==70 and z==611 and abs(x-4204)==34:barrier=True
        parts.append([x,y,z,w,'barrier' if barrier else 'air'])
    assert len(parts)>930 and len(set(tuple(q[:3])for q in parts))==len(parts)
    return parts
def canonical(src,master):
    # 总装后围栏连边和阶角按相邻格重新计算。只允许这两种状态派生。
    diff=Counter()
    for row in src:
        x,y,z,was,end=row
        raw=string(sid(was));sample=string(master[z%512,y-LOW,x%512])
        if raw!=sample:
            typ=NAME[sid(was)]
            if typ=='dark_oak_fence':
                assert sample.startswith('dark_oak_fence[') and 'waterlogged=false' in sample
                assert raw==sample.replace('=true','=false')
            elif typ=='smooth_quartz_stairs':
                assert (x,y,z) in [(4170,70,610),(4238,70,610)]
                assert raw.replace('shape=straight','shape=outer_'+('left' if x==4170 else 'right'))==sample
            else:raise ValueError((x,y,z,raw,sample))
            diff[typ]+=1
        row[3]=sample
    assert diff==dict(dark_oak_fence=22,smooth_quartz_stairs=2),diff
    return src
def seal():
    check();src=canonical(compare(),load_region(8,1,CACHE/'grid'))
    save(manifest,src)
    print(len(src),Counter(r[-1]for r in src))
def prepare():
    check()
    folder=CACHE/'lettergrid'
    master=load_region(8,1,CACHE/'grid')
    a=load_region(8,1,folder).copy()
    old=a.copy()
    expected=cells()
    source=canonical(compare(),master)
    assert len(source)==len(expected)
    for orig,row in zip(source,expected):
        x,y,z,was,end=orig
        p=z%512,y-LOW,x%512
        assert row==[x,y,z,string(sid(was)),end]
        assert master[p]==sid(was),(orig,string(master[p]))
        assert a[p] in (master[p],sid(end)),(x,y,z,was,string(a[p]))
        a[p]=sid(end)
    num=int((a!=old).sum())
    assert num in [0,len(source)]
    if num:
        t=folder/'hunt.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    work.mkdir(parents=True,exist_ok=True)
    save(work/'换格记录.json',expected)
    print('PASS hunt clearance',len(source),num)
if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:seal()
    else:prepare()

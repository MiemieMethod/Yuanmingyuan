"""观水法座屏组。保留台面、原池、两侧方塔、兽足盖器和登座脚位。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
import json,hashlib
OX,OZ=4204,696
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'screen'
model=tab/'screen.json'
proofile=tab/'screen-lattice.tsv'
reference=ROOT/'data'/'screen53'
manifest=reference/'occupancy.json'
def cells():return json.loads(manifest.read_text('utf8'))
def face(x):
    a=abs(x)
    return max(.24,.24*a-.72,.48*a-3.6)
def core(x,z,h):
    a=abs(x)
    d=z-face(x)
    if a<=20 and -.85<=d<=.54 and h<=17:return True
    if a==21 and z in (5,6) and h<=17:return True
    if a<=2 and z==5 and h<=5:return True
    if a<=3 and z in (6,7,8) and h<=1:return True
    if a==4 and z in (7,8,9) and h<=1:return True
    if a==6 and z==8 and h==0:return True
    if 8<=a<=14 and z==7 and h<=int(a in (8,14)):return True
    if a==8 and z in (4,5,6) and h<=int(z==4):return True
    return False
def footprint():
    import voxel
    from zones.europe import Site,fountain_screen,gs_rails,gs_seat,crane_canopy
    b=voxel.B();s=Site(b,OX,OZ,2)
    fountain_screen(s)
    for k in (-1,1):gs_rails(s,k)
    gs_seat(s);crane_canopy(s)
    return b.blocks
def tread(u,v,h):
    return (v==11 and abs(u)<=2 and h==0) or (v==10 and u==0 and h==0) or (v==9 and u==0 and h==1) or (6<=v<=8 and abs(u)<=2 and h==2)
def compare(master):
    out=[];keep=[];fixed=0
    # 白石表面按逐格记录复读，几何占位仍取原有构件的实底。
    surface={(x,y,z):sid(w)for x,y,z,w,e in cells()}
    for (x,y,z),part in sorted(footprint().items()):
        if y<71:continue
        val=master[z%512,y-LOW,x%512]
        m=string(val)
        assert (val==surface[x,y,z] if (x,y,z) in surface else NAME[val]==NAME[sid(part)]),(x,y,z,m,part)
        if NAME[val]=='air':continue
        u,v,h=OX-x,OZ-z,y-71
        if tread(u,v,h):
            keep.append((u,v,h));continue
        if sid(part)!=val:fixed+=1
        assert NAME[val]not in ('water','air','cave_air','barrier')
        out.append([x,y,z,m,'barrier' if core(u,v,h)else'air'])
    assert len(keep)==22 and len(out)==3840,(len(keep),len(out))
    return out
def seal():
    check();reference.mkdir(exist_ok=True)
    a=compare(load_region(8,1,CACHE/'grid'))
    if manifest.exists():assert cells()==a
    else:save(manifest,a)
    print('SEALED screen',len(a),Counter(r[-1]for r in a))
def prepare():
    check();work.mkdir(parents=True,exist_ok=True)
    folder=CACHE/'lettergrid'
    master=load_region(8,1,CACHE/'grid');a=load_region(8,1,folder).copy()
    src=compare(master)
    assert src==cells()
    mask={(x,y,z) for x,y,z,*_ in src}
    from huntbase import cells as h
    from spirebase import cells as p
    from cascadebase import cells as c
    assert all((x,y,z)not in mask for x,y,z,*_ in h()+p()+c())
    num=0
    for x,y,z,w,end in src:
        pos=z%512,y-LOW,x%512
        assert a[pos] in (master[pos],sid(end)) and master[pos]==sid(w),(x,y,z,w,string(a[pos]))
        num+=int(a[pos]!=sid(end))
        a[pos]=sid(end)
    assert num in [0,len(src)]
    import numpy as np
    low=np.s_[166:191,66-LOW:71-LOW,85:131]
    if int(CACHE.name[5:])>=55:
        from urnbase import cells as vessels
        changed={tuple(q[:3]):sid(q[-1])for q in vessels() if q[1]<71}
        for z,y,x in np.argwhere(a[low]!=master[low]):
            assert changed.get((int(x)+4181,int(y)+66,int(z)+678))==a[low][z,y,x]
    else:assert (a[low]==master[low]).all()
    if num:
        t=folder/'screen.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    save(work/'换格记录.json',src)
    print('PASS screen clearance',len(src),num)
if __name__=='__main__':
    import sys
    if '--seal'in sys.argv:seal()
    else:prepare()

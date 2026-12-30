"""七级水帘前壁。总装保留整格叠盘，Java 保持原池、两翼和无水核心供碰撞。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
import hashlib,json
OX,OZ=4204,605
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'cascade'
model=tab/'cascade.json'
proofile=tab/'cascade-lattice.tsv'
reference=ROOT/'data'/'cascade52'
manifest=reference/'occupancy.json'
def cells():return json.loads(manifest.read_text('utf8'))
def core(u,v,y):
    a=abs(u)
    # 只收在模型实体内。石壁背面至原界，柱心过水面。中央凹龛留出吐口和七级盘。
    if -6<=v<=-3:
        if y<=75:return True
        if a<=6 and y<=90:return True
        if 13<=a<=17 and y<=89:return True
    if 13<=a<=17 and -2<=v<=1 and y<=89:return True
    if a<=7 and v in (-2,-1,0) and y<=75:return True
    if a<=6 and 0<=v<=6 and y==69:return True
    if a<=3 and -2<=v<=4 and y<=72:return True
    return False
def compare():
    import voxel
    from zones.europe import waterworks
    a=voxel.B()
    a.hide_dog_pool=True;a.hide_spires=True;waterworks(a)
    out=[];pins=[]
    for (x,y,z),w in sorted(a.blocks.items()):
        u,v=x-OX,z-OZ
        if abs(u)>18 or not 599<=z<=619 or not 69<=y<=109:continue
        s=string(sid(w))
        if abs(u)==15 and y==82 and z==608:
            assert s.startswith('diorite_wall[') and 'north=none' in s
            pins.append(x);s=s.replace('north=none','north=tall')
        if s=='air':continue
        assert s.split('[')[0]not in ['air','water','barrier','cave_air'],s
        out.append([x,y,z,s,'barrier' if core(u,v,y)else'air'])
    assert len(out)==7710 and pins==[4189,4219],(len(out),pins)
    return out
def seal():
    check();a=compare()
    if manifest.exists():assert a==cells()
    else:save(manifest,a)
    print('SEALED cascade',len(a),Counter(r[-1]for r in a))
def prepare():
    check();work.mkdir(parents=True,exist_ok=True)
    folder=CACHE/'lettergrid'
    master=load_region(8,1,CACHE/'grid')
    a=load_region(8,1,folder).copy()
    old=a.copy()
    src=compare()
    assert src==cells()
    mask={(x,y,z)for x,y,z,*_ in src}
    from huntbase import cells as huntmask
    from spirebase import cells as spiremask
    assert all((x,y,z)not in mask for x,y,z,*_ in huntmask()+spiremask())
    for x,y,z,w,end in src:
        p=z%512,y-LOW,x%512
        assert master[p]==sid(w),(x,y,z,w,string(master[p]))
        assert a[p] in (master[p],sid(end)),(x,y,z,w,string(a[p]))
        a[p]=sid(end)
    assert all(master[z%512,y-LOW,x%512]==sid('air')for x in range(4186,4223)for z in range(599,620)for y in range(69,110)if (x,y,z)not in mask)
    num=int((a!=old).sum())
    assert num in [0,len(src)]
    assert (a[87:110,67-LOW:69-LOW,90:127]==master[87:110,67-LOW:69-LOW,90:127]).all()
    for x in range(4196,4213):
        assert all(NAME[master[z%512,68-LOW,x%512]]=='water'for z in range(615,620))
    if num:
        t=folder/'cascade.part'
        t.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(t.read_bytes())==a.tobytes()
        check();t.replace(folder/'8-1.deflate')
    save(work/'换格记录.json',src)
    print('PASS cascade clearance',len(src),num)
if __name__=='__main__':
    import sys
    if '--seal' in sys.argv:seal()
    else:prepare()

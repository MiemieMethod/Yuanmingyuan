"""海晏堂西池保留 Archivox 方块稿。只在 Java 专用格网中逐件给展示实体让位。"""
from moonbase import ROOT,CACHE,load_region,check,NAME,LOW,sid,AIR,string
from pathlib import Path
import numpy as np,json,zlib
directory=ROOT/'tmp'/('audit'+CACHE.name[5:])/'zodiac'
source=ROOT/'data/zodiac43.json'
records=json.loads(source.read_text('utf8'))
animals=sorted(records['slots'],key=lambda r:r['order'])
tab=CACHE/'tablets'
def keep(f,a):
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(a,separators=(',',':'),ensure_ascii=False,allow_nan=False),'utf8')
def mask():
    assert ''.join(r['branch']for r in animals)=='子丑寅卯辰巳午未申酉戌亥'
    assert ''.join(r['name']for r in animals)=='鼠牛虎兔龙蛇马羊猴鸡狗猪'
    ans=[]
    for i,p in enumerate(animals):
        u=i//2
        X,Y,Z=p['seat'];assert (X,Y,Z)==(3889-u*3,71,648+(7+3*u)*(-1 if i%2 else 1))
        for kind in ('standingBody','replaceOnly'):
            for x,y,z,block,*_ in p[kind]:
                assert y>=72 and y<=77 and abs(x-X)<=2 and abs(z-Z)<=1
                ans.append([x,y,z,block,p['name'],kind])
    assert len(ans)==299
    for x,y,z in records['jet']['lockedCells']:
        assert 3864<=x<=3878 and y in (74,75) and 650<=z<=664
        ans.append([x,y,z,'light_blue_stained_glass','马','water'])
    assert len(ans)==len(set(tuple(v[:3]) for v in ans))==326
    return ans
def prepare():
    check()
    folder=CACHE/'lettergrid'
    a=load_region(7,1,folder).copy()
    master=load_region(7,1,CACHE/'grid')
    out=mask();c=0
    for x,y,z,original,*_ in out:
        pos=z%512,y-LOW,x%512
        assert string(master[pos])==original and a[pos]in(AIR,master[pos]),(x,y,z,original,string(a[pos]))
        if a[pos]!=AIR:c+=1
        a[pos]=AIR
    assert c in (0,len(out))
    for animal in animals:
        X,Y,Z=animal['seat']
        assert string(a[Z%512,Y-LOW,X%512])=='chiseled_quartz_block'
        for z in range(Z-1,Z+2):
            for x in range(X-2,X+3):
                assert (a[z%512,72-LOW:77-LOW,x%512]==AIR).all(),(x,z)
    if c:
        stage=folder/'zodiac.tmp'
        stage.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(stage.read_bytes())==a.tobytes()
        check();stage.replace(folder/'7-1.deflate')
    keep(directory/'像与水弧.json',out)
    print('PASS Zodiac platform',len(out),c,flush=True)
if __name__=='__main__':prepare()

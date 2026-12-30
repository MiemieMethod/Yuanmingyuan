"""用十五个粗格校准样007-18。总装保留粗格，Java导出版保留座架占地与实体。"""
from moonbase import ROOT,CACHE,check,LOW,load_region,string,sid,NAME,AIR,zlib
import json
tab=CACHE/'tablets'
fanDir=ROOT/'tmp'/('audit'+CACHE.name[5:])/'fan'
model=tab/'feather.json'
def save(file,g):
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False),'utf8')
def cells():
    x,z=1509,964
    for X in range(1506,1509):yield X,70,z,'chain','air'
    for dz,names in [(0,['waxed_cut_copper_stairs']*2+['chain','waxed_cut_copper_stairs'])]+[(s,['dark_oak_fence','bamboo_mosaic_stairs','bamboo_mosaic_slab','mangrove_trapdoor'])for s in (-1,1)]:
        for i,b in enumerate(names):
            yield x,70+i,z+dz,b,'barrier'if dz==0 and i<=1 else'air'
def prepare():
    check()
    folder=CACHE/'lettergrid'
    a=load_region(2,1,folder).copy()
    master=load_region(2,1,CACHE/'grid')
    log=[];c=0
    for x,y,z,old,new in cells():
        p=z%512,y-LOW,x%512
        assert NAME[master[p]]==old and a[p] in (master[p],sid(new)),(x,y,z,old,string(master[p]),string(a[p]))
        log.append([x,y,z,string(master[p]),new])
        if a[p]!=sid(new):c+=1
        a[p]=sid(new)
    assert len(log)==15 and c in (15,0)
    assert NAME[a[964%512,69-LOW,1509%512]]=='stripped_mangrove_log'
    assert all(NAME[a[z%512,69-LOW,x%512]]=='oak_trapdoor' for x in (1508,1510)for z in (963,965))
    if c:
        tmp=folder/'fan.tmp'
        tmp.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(tmp.read_bytes())==a.tobytes()
        check();tmp.replace(folder/'2-1.deflate')
    save(fanDir/'扇架换格.json',log)
    print('PASS Feather platform',len(log),c,flush=True)
if __name__=='__main__':prepare()

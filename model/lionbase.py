"""大宫门。总装保留石座上南向的整格铜像，Java 交付版以展示部件细作。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from collections import Counter
from pathlib import Path
import json
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'lion'
model=tab/'lion.json'
proofile=tab/'lion-lattice.tsv'
reference=ROOT/'data'/'lion47'

def cells():
    yield from json.loads((reference/'occupancy.json').read_text('utf-8'))
def prepare():
    check()
    folder=CACHE/'lettergrid'
    a=load_region(2,5,folder).copy()
    master=load_region(2,5,CACHE/'grid')
    log=[];c=0
    seen=set()
    for x,y,z,old,new in cells():
        assert (x,y,z) not in seen and min(abs(x-1312),abs(x-1280))<3 and abs(z-2689)<4 and 71<=y<=75
        seen.add((x,y,z))
        p=z%512,y-LOW,x%512
        assert NAME[master[p]]==old and a[p]in (master[p],sid(new)),(x,y,z,old,string(master[p]),string(a[p]))
        log.append([x,y,z,string(master[p]),new])
        if a[p]!=sid(new):c+=1
        a[p]=sid(new)
    assert len(log)==130 and Counter(q[-1]for q in log)=={'barrier':76,'air':54}
    for X in (1280,1312):
        for z in range(2686,2693):
            for x in range(X-2,X+3):
                for y in range(71,77):
                    p=z%512,y-LOW,x%512
                    used=(x,y,z)in seen
                    assert used or (NAME[a[p]]==NAME[master[p]]=='air'),(x,y,z,string(master[p]))
                for y in (69,70):
                    p=z%512,y-LOW,x%512
                    assert a[p]==master[p]
    if c:
        tmp=folder/'lion47.tmp'
        tmp.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(tmp.read_bytes())==a.tobytes()
        check();tmp.replace(folder/'2-5.deflate')
    work.mkdir(parents=True,exist_ok=True)
    save(work/'换格记录.json',log)
    print('PASS pair, original stone seats retained',len(log),c,flush=True)
if __name__=='__main__':prepare()

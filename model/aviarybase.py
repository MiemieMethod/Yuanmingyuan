"""养雀笼穿堂铁扇。总装保留开启式方块示意，Java 版在同一处安装铰接细件。"""
from pathlib import Path
import os,json,zlib,hashlib
import numpy as np
from compose import check,load_region
from blockstates import AIR,NAME,string
from stage import CACHE,ROOT
from anvil import LOW
def prepare():
    check()
    src=CACHE/'grid'
    dst=CACHE/'lettergrid'
    raw=load_region(7,1,src)
    old=load_region(7,1,dst)
    a=old.copy()
    clear=[]
    for z,d in [(645,1),(651,-1)]:
        for x in range(3588,3591):
            for y in range(69,77):
                clear.append([x,y,z])
        clear.append([3588,72,z+d])
    changed=[]
    assert len(clear)==50
    for x,y,z in clear:
        k=z%512,y-LOW,x%512
        code=raw[k]
        assert NAME[code] in ('iron_bars','polished_blackstone_brick_wall','waxed_weathered_cut_copper','waxed_weathered_cut_copper_slab','waxed_weathered_cut_copper_stairs','stone_button'),(x,y,z,NAME[code])
        assert a[k]==code or a[k]==AIR
        changed.append([x,y,z,string(code)])
        a[k]=AIR
    q=int(np.count_nonzero(old!=a))
    assert q in (0,len(clear))
    assert not np.any(a[645-512:652-512,69-LOW:77-LOW,3588-3584:3591-3584])
    if q:
        out=dst/'7-1.deflate'
        pending=dst/'bend.tmp'
        check()
        pending.write_bytes(zlib.compress(a.tobytes(),1))
        assert hashlib.sha256(zlib.decompress(pending.read_bytes())).digest()==hashlib.sha256(a.tobytes()).digest()
        pending.replace(out)
    report=ROOT/'tmp'/('audit'+CACHE.name.removeprefix('stage'))/'aviary'
    report.mkdir(exist_ok=True,parents=True)
    (report/'替换清单.json').write_text(json.dumps(changed,ensure_ascii=False,indent=1),'utf8')
    print('PASS Java aviary, unchanged Archivox',len(clear),q)
if __name__=='__main__':prepare()

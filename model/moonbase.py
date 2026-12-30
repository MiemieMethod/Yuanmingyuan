"""三塔水上石件与底脚。式样保留在总装，Java 位置按同一组中心。"""
import json,zlib,numpy as np
from stage import ROOT,CACHE
from compose import check,load_region
from blockstates import AIR,NAME,sid,string
from anvil import LOW
towers=[(2904,505),(2916,498),(2916,514)]
name=['西塔','东北塔','东南塔']
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'moons'
def prepare():
    check()
    work.mkdir(exist_ok=True,parents=True)
    barrier=sid('barrier')
    submerged=sid('polished_diorite_slab[type=bottom,waterlogged=true]')
    replace=[]
    for rx,rz in [(5,0),(5,1)]:
        check()
        base=load_region(rx,rz,CACHE/'grid')
        old=load_region(rx,rz,CACHE/'lettergrid')
        a=old.copy()
        count=0
        for x,z in towers:
            if z//512!=rz:continue
            for dx in range(-1,2):
                for dz in range(-1,2):
                    cells=[(66,barrier,('polished_diorite_slab' if dx and dz else 'polished_diorite_stairs' if dx or dz else 'quartz_pillar'))]
                    if dx and dz:
                        cells.append((65,submerged,'polished_diorite'))
                    if not dx and not dz:
                        cells.extend((y,barrier,'chiseled_quartz_block' if y%2 else 'diorite_wall')for y in range(67,71))
                    for y,to,expect in cells:
                        at=(z+dz)%512,y-LOW,(x+dx)%512
                        before=base[at]
                        assert NAME[before]==expect and old[at] in (before,to)
                        a[at]=to
                        replace.append([x+dx,y,z+dz,string(before),string(to)])
                        count+=1
        assert count==(34 if rz==0 else 17) and int(np.count_nonzero(a!=old))in (0,count)
        if np.any(a!=old):
            folder=CACHE/'lettergrid'
            tmp=folder/'moon.tmp'
            tmp.write_bytes(zlib.compress(a.tobytes(),1))
            assert zlib.decompress(tmp.read_bytes())==a.tobytes()
            check()
            tmp.replace(folder/f'{rx}-{rz}.deflate')
    assert len(replace)==51 and len(set(tuple(r[:3])for r in replace))==51
    (work/'替换清单.json').write_text(json.dumps(replace,ensure_ascii=False,indent=1),'utf8')
    print('PASS Moon base',len(replace),sum(t[4]=='barrier'for t in replace))
if __name__=='__main__':prepare()

"""安佑宫华表的实体碰撞格。总装仍保留可独立查验的斗座、盘龙角、云眼和石兽。"""
import json,zlib
import numpy as np
from moonbase import ROOT,CACHE,NAME,LOW,check,sid,AIR,string,load_region
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'columns'
tab=CACHE/'tablets'
pillars=((302,886,1,1),(378,886,-1,1),(302,958,1,-1),(378,958,-1,-1))
names=['西北','东北','西南','东南']
centres=[[x+.5+s/2,69.,z+.5+d/2] for x,z,s,d in pillars]
# 地下的平石可直接承重。柱座落在六格见方的石坪上，明处绝不补异地低栏。
def positions():
    for x,z,s,d in pillars:
        for y in range(69,85):
            p=[(0,0),(1,0),(0,1),(1,1)]
            if y in (69,70,71,82):p+=[(i,j)for i in (-1,2)for j in (0,1)]+[(i,j)for i in (0,1)for j in (-1,2)]
            elif y==79:p+=[(-1,0),(2,0),(3,0)]
            elif y==80:p+=[(-2,0),(-1,0),(3,0)]
            elif y==81:p+=[(2,0),(3,0)]
            elif y==83:p=[(0,0),(1,0),(0,1)]
            elif y==84:p=[(0,0),(1,0)]
            for i,j in p:yield x+s*i,y,z+d*j
def prepare():
    check();work.mkdir(exist_ok=True,parents=True)
    folder=CACHE/'lettergrid'
    base=load_region(0,1,CACHE/'grid')
    a=load_region(0,1,folder).copy()
    replace=[];count=0
    for x,z,s,d in pillars:
        patch=base[(z%512)-4:(z%512)+5,69-LOW:85-LOW,x-4:x+5]
        assert np.sum(patch!=AIR)==101
        assert (base[(z%512)-1:z%512+2,80-LOW,x+s*2]==AIR).all()
    barrier=sid('barrier')
    for x,y,z in positions():
        at=z%512,y-LOW,x
        before=base[at]
        assert NAME[before] in ('chiseled_quartz_block','quartz_pillar','quartz_bricks','quartz_stairs','polished_diorite_stairs','smooth_quartz_slab','smooth_quartz','quartz_slab')
        assert a[at] in (before,barrier)
        if a[at]!=barrier:count+=1
        a[at]=barrier
        replace.append([x,y,z,string(before),'barrier'])
    assert len(replace)==len(set(positions()))==404 and count in (0,404)
    if count:
        tmp=folder/'columns.tmp'
        tmp.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(tmp.read_bytes())==a.tobytes()
        check()
        tmp.replace(folder/'0-1.deflate')
    (work/'替换清单.json').write_text(json.dumps(replace,ensure_ascii=False,indent=1),'utf8')
    print('PASS collision',len(replace),count,centres)
if __name__=='__main__':prepare()

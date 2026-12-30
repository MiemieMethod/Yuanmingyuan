"""文源阁。总装保留书衣格，Java 细作保留原架底、抽匣、支撑与通道。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from collections import Counter
from pathlib import Path
import json
tab=CACHE/'tablets'
wdir=ROOT/'tmp'/('audit'+CACHE.name[5:])/'wen'
model=tab/'wen.json'
proofile=tab/'wen-lattice.tsv'
colors=['cyan','red','white','gray']
names='经史子集'
levels=[71,79,86]
levelNames=['底层','夹层','上层']
reference=ROOT/'data'/'wen46'
def shelves():
    result=[];cnt=Counter()
    for row in json.loads((reference/'shelves.json').read_text('utf8')):
        x,y,z=row['take']
        assert row['button']==[x,y+1,z]
        col=colors.index(row['color'].split('_')[0])
        sign=-1 if x in [1459,1467,1485,1493]else 1
        X=x-sign
        assert X==[1460,1468,1486,1494][col]+int(sign==1)
        cnt[col]+=1
        result.append(dict(no=len(result)+1,take=[x,y,z],anchor=[X+.5,y,z],face=sign,level=levels.index(y),dep=col,num=cnt[col],tone=colors[col]))
    assert list(cnt.values())==[20,33,22,28] and len(result)==103
    assert len({tuple(t['anchor'])for t in result})==103
    return result
def desks():
    return [dict(level=j,dep=d,tone=colors[d],center=[x+.5,y+1,z+.5])for j,(y,z)in enumerate([(71,750),(79,753),(86,753)])for d,x in enumerate([1461,1469,1487,1495])]
def terrace():
    for x in (1468,1484):
        z=765
        for u,v in ((-1,-1),(1,-1),(0,1)):
            yield x+u,72,z+v,'warped_fence','barrier'
        for u in (-1,0,1):
            for v in (-1,0,1):yield x+u,73,z+v,'waxed_oxidized_cut_copper'if u or v else 'cauldron','barrier'
        for u in (-1,1):yield x+u,74,z,'warped_fence','air'
        z=771
        for v in (-1,1):yield x,72,z+v,'warped_fence','barrier'
        for v in (-1,0,1):yield x,73,z+v,'waxed_weathered_cut_copper','barrier'
        yield x,74,z+1,'waxed_weathered_copper','air'
        yield x,74,z+2,'waxed_weathered_cut_copper_slab','air'
        for u in (-1,0,1):yield x+u,75,z+1,'warped_fence','air'
        for u in (-1,1):yield x+u,76,z+1,'lightning_rod','air'
def cells(seats=None):
    yield from terrace()
    for r in (shelves() if seats is None else seats):
        a,y,z=r['anchor'];x=int(a)
        for j,t in enumerate([['spruce_slab',r['tone']+'_wool','spruce_slab'],['bookshelf','smooth_sandstone','spruce_slab']]):
            for k,s in enumerate(t):yield x,y+k+2,z+j-1,s,'barrier' if k<2 else 'air'
    for v in desks():
        x,y,z=v['center']
        yield int(x),y,int(z),v['tone']+'_carpet','air'
    yield 1478,72,740,'white_carpet','air'
    yield 1479,72,740,'red_carpet','air'
    for x in range(1476,1481):
        for z in (740,741):yield x,71,z,'dark_oak_planks','barrier'
    yield 1476,72,741,'lantern','light[level=13]'
    yield 1480,72,741,'flower_pot','air'
def prepare():
    check()
    folder=CACHE/'lettergrid'
    a=load_region(2,1,folder).copy()
    master=load_region(2,1,CACHE/'grid')
    seats=shelves()
    for r in seats:
        x,y,z=r['take'];X=int(r['anchor'][0])
        def b(x,y,z):return NAME[a[z%512,y-LOW,x%512]]
        assert b(x,y+1,z)=='dark_oak_button',(r,b(x,y+1,z))
        assert b(x,y,z)=='air'
        assert all(b(X,y,c)=='dark_oak_planks'and b(X,y+1,c)=='stripped_spruce_log'for c in (z-1,z))
    log=[];c=0
    for x,y,z,old,new in cells(seats):
        p=z%512,y-LOW,x%512
        assert NAME[master[p]]==old and a[p]in (master[p],sid(new)),(x,y,z,old,string(master[p]),string(a[p]))
        log.append([x,y,z,string(master[p]),new])
        if a[p]!=sid(new):c+=1
        a[p]=sid(new)
    assert len(log)==len({tuple(m[:3])for m in log})==696 and c in (696,52,0)
    if c:
        tmp=folder/'shelves.tmp'
        tmp.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(tmp.read_bytes())==a.tobytes()
        check();tmp.replace(folder/'2-1.deflate')
    save(wdir/'换格记录.json',log)
    save(wdir/'架位.json',seats)
    print('PASS 103 shelves',len(log),c,flush=True)
if __name__=='__main__':prepare()

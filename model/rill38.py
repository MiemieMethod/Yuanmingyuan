"""只读复查兰亭与草堂。由主工程目录执行，参数取新冻结格网的实际目录。"""
from pathlib import Path
import os,sys,json
from collections import Counter
here=Path(__file__).resolve().parent
root=Path.cwd()
assert not (root/'PAUSE').exists() and not Path('./PAUSE').exists()
sys.path.insert(0,str(root))
from stage import ROOT,CACHE
import compose
from anvil import LOW
from walkshape import Walkable
from blockstates import NAME,PROP,WATER,SOLID
L,T=1696,1262
def check(a):
 def at(x,h,z):return int(a[z-T,h-LOW,x-L])
 def wet(i):return i==WATER or PROP[i].get('waterlogged')=='true'
 walk=Walkable(a,L,T,LOW)
 pts=[tuple(t) for t in json.loads((ROOT/'data/rill38.json').read_text('utf8'))['waypoints']]
 p=walk.line(pts)
 assert len(p)==315 and walk.line(pts[::-1])==p[::-1] and walk.reverse(p)
 assert all(NAME[at(x,int(y-.01),z)]!='water'for x,y,z in p)
 for x,z in [(1717,1300),(1718,1300),(1724,1307),(1725,1304),(1725,1307)]:
    i=at(x,69,z)
    if int(CACHE.name[5:])>=48:
        j=at(x,70,z)
        assert i==WATER and NAME[j]=='spruce_trapdoor'and PROP[j]['half']=='bottom'and PROP[j]['open']=='false'
    else:assert NAME[i]=='smooth_stone_slab'and PROP[i].get('type')=='top' and wet(i)
 for x in (1723,1724,1725):
    assert NAME[at(x,70,1294)]=='smooth_quartz_slab'
    assert SOLID[at(x,69,1295)]
 result={}
 modern=int(CACHE.name[5:])>=75
 goal=[(69,155),(68,2),(67,9),(66,2),(65,371)]if modern else [(69,155 if int(CACHE.name[5:])>=48 else 153),(68,0),(67,6),(65,None)]
 pool=set()
 for h,expect in goal:
    cells={(x,z)for x in range(1710,1752)for z in range(1265,1320)if wet(at(x,h,z))}
    result[str(h)]={'湿格':len(cells)}
    print('y',h,'cells',len(cells))
    if expect is not None:assert len(cells)==expect
    if not cells: continue
    if h==65:
        assert all((x,z)in cells for z,x in ((1280,1737),(1284,1737),(1294,1740),(1304,1739),(1315,1740),(1316,1740)))
        for u,z in ((1736,1284),(1738,1304)):
            assert all(NAME[at(i,y,z)]in ('air','cave_air')for i in range(u,u+4)for y in (66,67))
        start=(1737,1280)
    else:start=min(cells)
    pool.update((x,h,z)for x,z in cells)
    seen={start};stack=[start]
    for x,z in stack:
        for u,k,v in ((x-1,h,z),(x+1,h,z),(x,h,z-1),(x,h,z+1),(x,h-1,z)):
            i=at(u,k,v)
            if h!=65:assert wet(i) or SOLID[i],(u,k,v,NAME[i])
            if (u,v) in cells and (u,v) not in seen:
                stack.append((u,v));seen.add((u,v))
    result[str(h)]['所在连片']=len(seen)
    if h==65:assert (1740,1316)in seen
    if modern:
        if h in [66,67,68]:
            groups={(1735,1279)}
            if h==68:groups.add((1732,1311))
            elif h==66:groups.add((1734,1314))
            else:groups|={(1732,z)for z in range(1311,1314)}|{(1733,1313),(1734,1313),(1733,1314),(1734,1314),(1735,1314)}
            assert cells==groups and len(seen)==len(cells)-1
        else:assert seen==cells
    elif h!=65:assert seen==cells
 if modern:
    # 东汊在北口从高槽连入宽池，南口经层石下的两折水眼回接。只查同面会把两眼误判为孤水。
    def flood(cut):
        seq=[(1735,69,1279)];seen=set(seq)
        for x,y,z in seq:
            for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
                u=x+dx,y+dy,z+dz
                if u in pool and u not in seen and u not in cut:seq.append(u);seen.add(u)
        return seen
    gates=[(1735,68,1279),(1732,68,1311)]
    assert len(pool)==539 and flood(set())==pool
    assert all(len(flood({k}))==538 for k in gates)
    assert len(flood(set(gates)))==155
    result['分水与回水']={'北口':list(gates[0]),'南口':list(gates[1]),'六邻湿格':len(pool),'单封连通':538,'双封上池':155}
 print('PASS new rill and dry route, 314 steps each way')
 return {'正反步数':[len(p)-1,len(p)-1],'水槽':result}
def test(folder):
    return check(compose.region_box(L,T,1808,1355,folder))

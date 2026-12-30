"""从实际 Anvil 世界加载法慧寺，检查地盘、檐层、匾额、步级和上下楼通路。"""
from pathlib import Path
import numpy as np,json,sys,hashlib
from anvil import WORLD,read_chunk,decode_chunk
from blockstates import NAME,PROP
from stage import ROOT,CACHE
from walkshape import Walkable
from compose import check
n=CACHE.name.removeprefix('stage')
world=ROOT/'tmp'/('edition'+n)/WORLD
out=ROOT/'tmp'/('audit'+n)/'fahui.json'
x0,z0,x1,z1=3680,736,3888,864
sys.path.insert(0,str(ROOT/'scripts'))
from volume import Volume
box=Volume(x0,60,z0,x1,124,z1,*sys.argv[1:])
a=box.grid
def block(x,y,z):
    return NAME[a[z-z0,y-60,x-x0]]
m=Walkable(a,x0,z0,60)
trace={}
for tag,start,end,amount in [
    ('正殿',(3844,69,802),(3844,73,794),8),
    ('倒座',(3844,69,821),(3844,72.5,828),7),
    ('西配楼',(3826,69,810),(3820,72,810),6),
    ('东配楼',(3862,69,810),(3868,72,810),6)]:
    line=m.line([start,end])
    assert m.reverse(line)
    assert np.allclose(np.diff([p[1] for p in line]),[.5]*amount)
    for x,y,z in line[1:]:
        assert block(x,int(np.ceil(y))-1,z) in ('polished_andesite','polished_andesite_slab')
    trace[tag]=line
columns={}
for tag,z,f in [('法慧寺',793,73),('福佑大千',829,73),('光明性海',765,73)]:
    # 统计外檐柱，不把额枋、窗扇立边、墙头计入。
    xs=[x for x in range(3824,3865) if block(x,f+3,z)=='stripped_mangrove_log']
    assert xs==[3824,3832,3840,3848,3856,3864],(tag,xs)
    columns[tag]=xs
stairs={}
for tag,p,q in [('东楼',(3875,72,823),(3875,80,833)), ('西楼',(3813,72,797),(3813,80,787)),
    ('倒座',(3836,72.5,837),(3826,80,837)),('正殿',(3851,73,788),(3860,81,788)),('后殿',(3827,73,759),(3836,81,759)),
    ('工字殿一层',(3844,73,789),(3844,73,763)),('工字殿二层',(3844,81,785),(3844,81,761)),
    ('塔院南廊',(3796,69,791),(3796,74,774)),('书屋前后',(3821,69,774),(3821,70,750)),
    ('塔与书屋',(3820,69,769),(3803,72,769))]:
    route=m.line([p,q])
    assert m.reverse(route)
    stairs[tag]=route
top=max(y for y in range(69,124) if block(3796,y,769)!='air')
assert top==118 and block(3796,top,769)=='lightning_rod'
assert all(block(3796,y,769)!='air'for y in range(72,119))
eaves=[]; profile={}
# 分核四个方向。南北两面三层中央为凸筒瓦，东西向保留低檐。
for y,rad,material in ((82,6,'dark_prismarine_slab'),(85,5,'cut_sandstone_slab'),(94,5,'prismarine_brick_slab'),
                       (97,4,'purpur_slab'),(105,4,'dark_prismarine_slab'),(108,3,'cut_sandstone_slab'),(110,2,'blue_terracotta')):
    for dx,dz in ((0,1),(1,0),(0,-1),(-1,0)):
        row=[block(3796+dx*k,y,769+dz*k) for k in range(8)]
        target={82:'dark_prismarine',85:'smooth_sandstone',105:'prismarine_bricks'}.get(y,material) if dz else material
        profile.setdefault(str(y),[]).append([dx,dz,target])
        assert row[rad]==target and row[rad+1:]==['air']*(7-rad) and 'air' not in row[:rad],(y,rad,dx,dz,row)
        if y==110:assert block(3796+dx*2,111,769+dz*2)=='prismarine_brick_stairs'
    eaves.append([y,rad,material])
assert [e[1]*2+1 for e in eaves]==[13,11,11,9,9,7,5]
corridor={}
for side,dx,dz in [('东',1,0),('南',0,1),('西',-1,0),('北',0,-1)]:
    for offset in [11,14]:
        span=sorted(k for k in range(-offset,offset+1) if block(3796+dx*offset-dz*k,74,769+dz*offset+dx*k)=='stripped_mangrove_log')
        assert span==([-14,-11,-6,-2,2,6,11,14] if offset==14 else [-11,-6,-2,2,6,11]),(side,offset,span)
        corridor[side+str(offset)]=span
    piers=[k for k in range(-5,6) if block(3796+dx*5-dz*k,74,769+dz*5+dx*k)=='quartz_pillar']
    assert piers==([-5,-3,3,5] if side=='南' else [-5,-3,-1,1,3,5]),(side,piers)
    corridor[side+'石栏']=piers
assert block(3796,112,769)=='dark_prismarine' and block(3796,117,769)=='gold_block'
labels=json.loads((CACHE/'tablets/tablets.json').read_text('utf8'))
names=['普香界','法慧寺','光明性海','福佑大千','靜娛書屋']
plaques=[(q['no'],q['text'],q['p'],q['tiles'])for q in labels['tablets']if q['text']in names]
assert len(plaques)==5 and all(r[3]==5 for r in plaques)
assert [x[2] for x in plaques if x[1]=='普香界']==[[3708,75,804]]
assert labels['shrines']['count']==276
summary=dict(grid='Java 1.20.1 Anvil',area=[x0,z0,x1-1,z1-1],trace=trace,columns=columns,links=stairs,
    tower=dict(centre=[3796,769],floor=72,top=top,height=top+1-72,eaves=eaves,axis=profile,corridor=corridor),
    plates=plaques,tiles=labels['shrines']['count'],sha256=hashlib.sha256(a.tobytes()).hexdigest())
if len(sys.argv)==3:
    assert json.loads(out.read_text('utf8'))==json.loads(json.dumps(summary))
    out=out.with_name('fahui-zip.json')
out.write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
print('PASS Fahui',len(trace),len(columns),len(stairs),summary['tower'],plaques)

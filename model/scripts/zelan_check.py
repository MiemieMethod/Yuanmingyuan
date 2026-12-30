"""从最终世界区块逐列核实泽兰堂到熙春洞，并核实鉴园船坞西岸下水阶。"""
from pathlib import Path
from collections import Counter
import numpy as np,json,hashlib,sys
from anvil import WORLD,read_chunk,decode_chunk
from blockstates import NAME,PROP
from stage import ROOT,CACHE,data
from walkshape import Walkable,corners
from compose import check
n=CACHE.name.removeprefix('stage')
world=ROOT/'tmp'/('edition'+n)/WORLD
out=ROOT/'tmp'/('audit'+n)/'zelan.json'
def cut(x0,z0,x1,z1):
    assert not any(t%16 for t in [x0,z0,x1,z1])
    a=np.zeros((z1-z0,64,x1-x0),dtype='u2')
    for cx in range(x0//16,x1//16):
        check()
        for cz in range(z0//16,z1//16):
            z=cz*16-z0;x=cx*16-x0
            a[z:z+16,:,x:x+16]=decode_chunk(read_chunk(world,cx,cz))[:,124:188,:]
    return a,Walkable(a,x0,z0,60)
x0,z0=4096,704
a,w=cut(x0,z0,4272,976)
b,w2=cut(5024,1920,5056,1936)
def block(x,y,z):return NAME[a[z-z0,y-60,x-x0]]
columns={}
for label,xs,z,y,wood in [
 ('堂前檐',[-19,-11,-4,4,11,19],751,77,'spruce'),
 ('堂后檐',[-19,-11,-4,4,11,19],733,77,'spruce'),
 ('爱山楼下',[-16,-10,-4,4,10,16],788,77,'mangrove'),
 ('爱山楼上',[-16,-10,-4,4,10,16],788,85,'mangrove'),
 ('轩南檐',[-10,-4,4,10],867,91,'mangrove')]:
    x=[u+4212 for u in xs]
    got=[u for u in range(min(x),max(x)+1)if block(u,y,z)=='stripped_'+wood+'_log']
    assert x==got,(label,x,got)
    columns[label]=dict(y=y,z=z,x=got,width=list(map(int,np.diff(x))))
for title,x in [('浮玉',4185),('素怀',4239)]:
    zs=[z for z in range(867,886)if block(x,73,z)=='stripped_mangrove_log']
    assert zs==[867,873,879,885],(title,zs)
    columns[title]=dict(x=x,y=73,z=zs,width=list(map(int,np.diff(zs))))
r={}
def track(name,*points,test=w):
    p=test.line(points)
    assert test.reverse(p)
    r[name]=dict(turns=corners(p),steps=len(p)-1,start=p[0],end=p[-1],height=[min(y for x,y,z in p),max(y for x,y,z in p)])
    return p
north_runs={}
for label,s,folds in [('西',-1,[6,13]),('东',1,[13])]:
    traces=[];details=[]
    grade=[74.,74.,73.5,73.,73.,72.5,72.,72.,71.5,71.,71.,70.5,70.,70.,70.,69.]
    for z in range(727,732):
        A,B=(4212+s*4,74,z),(4212+s*19,69,z)
        p=w.line([A,B])
        assert w.reverse(p) and [v[1]for v in p]==grade,(z,p)
        if z==728:track('北台'+label+'下',A,B)
        details.append([[int(x),float(y),int(q)]for x,y,q in p])
        cells=[];steps=[]
        for n,(x,y,q)in enumerate(p[1:]):
            j=int(y-.25)
            state=a[z-z0,j-60,x-x0];mat=NAME[state];pr=PROP[state]
            assert mat in ('polished_andesite','smooth_stone','polished_andesite_slab','polished_andesite_stairs')
            cells.append(dict(x=int(x),z=z,y=float(y),block=mat,props=pr))
            if mat.endswith('_stairs'):
                steps.append(n)
                assert pr['facing']==('east' if s<0 else 'west')and pr['half']=='bottom'and pr['shape']=='straight'
        assert steps==folds,(label,z,steps)
        traces.append(cells)
    north_runs[label]=dict(split=folds,bands=15+len(folds),length=15,width=5,traces=traces,paths=details)
arc=[]
for j in range(-8,9):
    x=4212+j
    ends=[k for k in range(719,727)if block(x,74,k)=='diorite_wall']
    z=720 if abs(j)>=7 else 721 if abs(j)>=5 else 722
    assert min(ends)==z and block(x,73,z)=='polished_diorite',(x,z,ends)
    arc.append([x,z])
for label,s in [('西',-1),('东',1)]:
    g=w.line([(4212+19*s,69,728),(4212+22*s,69,728),(4212+22*s,69,716)])
    assert w.reverse(g) and all(y==69 for x,y,z in g)
    assert all(block(x,68,z)in ('polished_andesite','smooth_stone')for x,y,z in g)
    north_runs[label]['approach']=g
for name,A,B,steps in [
 ('前台',(4212,74,757),(4212,72,761),4),
 ('爱山楼南',(4212,74,789),(4212,69,799),10)]:
    p=track(name,A,B)
    assert np.allclose(np.diff([s[1]for s in p]),[-.5]*steps),(name,p)
track('楼内转梯',(4201,74,783),(4197,77,783),(4197,82,777))
track('楼外单梯',(4226,74,773),(4214,82,773),(4214,82,778))
track('中桥穿洞',(4212,69,898),(4212,69,879),(4212,69,800),(4212,74,781))
track('轩上南北',(4212,88,868),(4212,88,851))
track('天关环碧亭',(4116,69,800),(4172,69,800))
for i in [-1,1]:
    at=lambda x:4212+x*i
    track('西桥上山'if i<0 else'东桥上山',(at(32),70,876),(at(18),70,876),(at(18),76,868),
        (at(16),76,868),(at(16),82,861),(at(17),82,861),(at(17),88,854),(at(12),88,854))
    track('西北登轩'if i<0 else'东北登轩',(at(17),69,827),(at(17),75,835),(at(15),75,835),
        (at(15),82,843),(at(11),82,843),(at(11),88,851))
water={(x,z)for x,z,u,v in data('changchun')['water']if x==u and z==v and 4183<=x<=4241 and 858<=z<=891}
assert len(water)==465
seen=set();stack=[(4212,888)]
while stack:
    x,z=stack.pop()
    if (x,z) not in water or (x,z) in seen:continue
    assert block(x,65,z)=='water' and block(x,66,z) in ['air','cave_air'],(x,z,block(x,65,z),block(x,66,z))
    seen.add((x,z))
    stack.extend([(x-1,z),(x+1,z),(x,z-1),(x,z+1)])
assert seen==water,(len(seen),len(water))
for x,z in [(4189,876),(4235,876),(4212,888)]:
    assert (x,z) in seen and block(x,69,z) in ('polished_diorite','polished_andesite')
for z in (1927,1928,1929):
    for i in range(3):
        j=5037+i-5024
        assert NAME[b[z-1920,8-i,j]]=='stone_brick_stairs'
        for y in range(69-i,69):assert NAME[b[z-1920,y-60,j]]=='cave_air'
    track(f'鉴园坞西阶{z}',(5036,69,z),(5039,67,z),test=w2)
labels=json.loads((CACHE/'tablets/tablets.json').read_text('utf8'))
names=['澤蘭堂','天關','愛山樓','熙春洞','翠交軒','履信思順','浮玉','素懷']
plaques=[(d['no'],d['text'],d['p'],d['side'],d['tiles']) for d in labels['tablets']if d['text']in names]
assert [d[0]for d in plaques]==[228,297,298,299,300,301,302,303]
assert [d[1]for d in plaques]==names
assert [d[3]for d in plaques]==['south','west','south','south','south','south','east','west']
rack=labels['copper']
for i in range(45):
    z,y=745-i%9,79-i//9
    assert block(4181,y,z)=='dark_oak_planks' and block(4182,y,z) in ['air','cave_air']
assert rack['count']==45
book=json.loads((CACHE/'tablets/copper.json').read_text('utf8'))
assert book['sha']==rack['bookSha'] and len(book['plates'])==20
for x in (4203,4204,4205):
    for z in (743,744):
        for y in (74,75):
            assert block(x,y,z) in ('air','cave_air'),('茶案',x,y,z,block(x,y,z))
        assert block(x,73,z)=='spruce_planks'
for y in (90,91):
    for z in range(858,861):
        assert block(4222,y,z)=='smooth_sandstone' and block(4221,y,z)=='air'
assert labels['amaranth']['count']==6
limits={}
for name,lo,hi in [('堂至楼',742,781),('楼至轩',781,859),('堂至南麓',742,922),('堂至图上岸线取点',742,958),('堂至首格水面',742,961)]:
    limits[name]=dict(x=4212,startZ=lo,endZ=hi,cells=hi-lo,metres=(hi-lo)/2)
assert block(4212,69,922) in ('tuff','stone','andesite','cobblestone')
assert block(4212,69,923) in ('air','cave_air')
assert block(4212,68,958) not in ('air','water')
assert all(block(4212,65,z)!='water' for z in range(923,961)) and block(4212,65,961)=='water'
limits['南岸中心线过渡']=[(z,block(4212,68,z),block(4212,65,z))for z in range(954,965)]
summary=dict(north=north_runs,arc=arc,axis=limits,amaranth=labels['amaranth'],grid='Java 1.20.1 Anvil',columns=columns,tests=r,wet=len(seen),plaques=plaques,copper=rack,leaves=20,display=[9,5],
    area=[4096,704,4271,975],bank=[5024,1920,5055,1935],sha256=hashlib.sha256(a.tobytes()+b.tobytes()).hexdigest())
out.write_text(json.dumps(summary,ensure_ascii=False,indent=1,default=lambda a:a.item()),'utf8')
print('PASS Zelan',len(columns),'rows',len(r),'traces',len(seen),'wet',len(plaques),'plaques',rack['count'],'rack',summary['sha256'])

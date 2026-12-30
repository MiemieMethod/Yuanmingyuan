"""直接用发行 ZIP 解码后的区块核验坡口、桥洞、低梁与马道。"""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import json,hashlib,csv
import numpy as np
import compose as c,walkroute as w
from blockstates import NAME
from scipy.ndimage import label
root=w.ROOT
d=w.AUDIT/'六处接岸与湖上行舟'
assert w.v=='75'
sub=w.AUDIT/'步行网络'
e=w.read(sub/'Java复读.json')
assert e['different']==0 and e['chunks']==87627 and e['zip']==w.read(w.AUDIT/'总目复核.json')['sha256']
raw=sub/'存档复读'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for g in e['rows']:
    w.guard()
    assert sha(raw/f"{g['x']}-{g['z']}.deflate")==g['sha']
c.load_region=lru_cache(8)(c.load_region)
def at(x,y,z):return NAME[c.load_region(x//512,z//512,raw)[z%512,y-c.LOW,x%512]]
def step(x,z,X,Z):return w.Walkable(c.region_box(x,z,X+1,Z+1,raw)[:,60-c.LOW:119-c.LOW],x,z,60)
def both(f,P,key):
    for seq in (P,P[::-1]):
        assert not w.verify(f,seq,key)
def out(k,heads,rows):
    p=d/k
    with p.open('w',encoding='utf-8-sig',newline='')as f:
        t=csv.writer(f,lineterminator='\n');t.writerow(heads);t.writerows(rows)
    return sha(p)
data=root/'data/relief60'
report=dict(zip=e['zip'])
seen=set();ramps=[]
shoulders=[a for v in (68,69,70) for a in w.read(data/f'shoulders{v}.json')]
current={1163:(0,-1),1416:(0,-1),1789:(0,-1),1793:(0,1),1795:(-1,0),1797:(0,-1),1805:(1,0),1806:(-1,0),1814:(1,0),1815:(0,-1),1817:(-1,0)}
cross=[]
for a in shoulders:
    w.guard()
    if 'walk'in a:
        dx,dz=current[a['g']]
        path=[tuple(t) for t in a['walk']]
        assert list(path[0])==a['start'] and list(path[-1])==a['end']
        xs,ys,zs=zip(*path)
        f=step(min(xs)-4,min(zs)-4,max(xs)+4,max(zs)+4)
        both(f,path,a['g'])
        cross.append([a['g'],len(path)-1])
    else:dx,dz=a['up']
    for x,y,z,previous,air,block in a['steps']:
        f=step(x-4,z-4,x+4,z+4)
        p=(x,y+.5,z)
        p0=f.step(p,-dx,-dz);p1=f.step(p,dx,dz)
        if a['g']==1795:
            # 高水闸外侧有高差。两片石均从沿沟方向落步再向西转。
            assert p0 is None
            p0=f.step(p,0,1 if z==3477 else -1)
        assert p0 and p1 and p0[1] in (y,y+1)and p1[1] in (y,y+1)
        P=[p0,p,p1]if p0[1]<=p1[1]else[p1,p,p0]
        if (x,z)in {(3054,2781),(3055,2781)}:
            assert P[0][1]==P[2][1]==y and a['g']==1503 # 券桥北两格滩上踏石
        else:assert (P[0][1],P[2][1])==(y,y+1),(P,a)
        both(f,P,a['place'])
        assert at(x,y,z)==block and (x,z)not in seen
        seen.add((x,z))
        ramps.append([a['place'],a['g'],*P[0],*P[1],*P[2],block,at(x,y-1,z)])
assert len(ramps)==131 and len(shoulders)==43
assert len(cross)==11
report['added']=dict(lines=cross,moves=2*sum(t[1] for t in cross))
def checkstairs():
    from blockstates import PROP
    stairs=w.read(data/'climbs68.json')
    courses=[];runs=[]
    for a in stairs:
        w.guard()
        dx,dz=a['up']
        face={(1,0):'east',(-1,0):'west',(0,1):'south',(0,-1):'north'}[dx,dz]
        cells={(x,z):y for x,y,z,*_ in a['steps']}
        assert len(cells)==len(a['steps'])
        for x,y,z,previous,air,block in a['steps']:
            assert at(x,y,z)==block.split('[')[0] and (x,z)not in seen
            seen.add((x,z))
            code=c.load_region(x//512,z//512,raw)[z%512,y-c.LOW,x%512]
            assert PROP[code]['facing']==face and PROP[code]['half']=='bottom' and PROP[code]['shape']=='straight'
            courses.append([a['place'],a['g'],x,y,z,face,block,at(x,y-1,z)])
            if (x-dx,z-dz)in cells:continue
            P=[(x-dx,y,z-dz)]
            u,v=x,z
            while (u,v) in cells:
                P.append((u,cells[u,v]+1,v))
                u+=dx;v+=dz
            # G1541 原坡南面旧级现止于圆台。分别记录八级及东转，拒绝把台脚算作通行。
            if a['g']==1541:
                assert u in (249,250) and v==1132 and P[-1]==(u,73,1133)
                assert [at(249,h,1132)for h in (73,74)]==['andesite','stone_bricks']
                assert at(250,72,1132) in ('coarse_dirt','grass_block','andesite')
                if u==249:P.append((250,73,1133))
                P.append((250,73,1132))
                report.setdefault('retiredEnd',[]).append(dict(g=1541,ascent=P,wall=[249,73,1132],via=1405))
            else:P.append((u,P[-1][1],v))
            f=step(x-12,z-12,x+12,z+12)
            both(f,P,a['place'])
            runs.append(len(P)-2-int(a['g']==1541 and u==249))
    assert sum(runs)==len(courses)==24 and len(stairs)==5
    report['stairs']=dict(spots=len(stairs),blocks=len(courses),moves=2*(sum(runs)+len(runs)),courses=runs,sha=out('成组石阶.csv',['位置','关联地物号','X','Y','Z','朝上方向','楼梯方块','底材'],courses))
    print('PASS stairs',report['stairs'])
checkstairs()
shore=w.read(data/'shore62.json')
assert len(shore['steps'])==10
for x,y,z,base,foundation,h in shore['steps']:
 tile=c.load_region(x//512,z//512,raw)
 assert list(tile[z%512,y-c.LOW-1:y-c.LOW+1,x%512])==[foundation,h]
 assert NAME[h].endswith('_slab')
shifts=[]
newrows=w.read(w.AUDIT/'walk-all.json')
for id0,(key,count) in enumerate([('pool',193),('spur',39),('sluice',60)],1544):
 p=list(map(tuple,shore['parts'][key]));assert len(p)==count+1
 rec=newrows[id0-1]
 assert rec['no']==id0 and len(rec['paths'][0])==len(p)
 current=list(map(tuple,rec['paths'][0]))
 for i,(a0,b0) in enumerate(zip(p,current)):
    if a0!=b0:
        assert a0[::2]==b0[::2] and id0==1544 and a0[0]==3487 and b0[1]-a0[1]==.0625
        assert at(b0[0],int(b0[1])-1,b0[2]) in ('dirt','coarse_dirt','gravel','grass_block','andesite','packed_mud','stone','cobblestone','moss_block'),(a0,b0,at(b0[0],int(b0[1])-1,b0[2]))
        shifts.append([i,*a0])
 p=current
 x,y,z=zip(*p)
 both(step(min(x)-4,min(z)-4,max(x)+4,max(z)+4),p,key)
assert len(shifts)==5 and shifts==w.read(root/'tmp/trial73/check/grade-actions63.json')['touched']['1544']
report['shore62']=dict(slabs=10,moves=584,shift=shifts)
report['ramps']=dict(shore=2,transition=len(ramps)-2,spots=len(shoulders),blocks=len(ramps),moves=len(ramps)*4,sha=out('坡口半阶.csv',['位置','关联地物号，0为无','低X','低Y','低Z','中X','中Y','中Z','对端X','对端Y','对端Z','半阶','基底'],ramps))
print('PASS shoulders',report['ramps'])
ru=w.read(data/'ru-bank67.json')
assert len(ru)==57 and {(x,z)for x,z,*_ in ru}=={(x,z)for x in range(4719,4738) for z in range(2246,2249)}
beams=Counter();ruBed=Counter()
for x,z,prior,bed in ru:
    assert at(x,67,z)==bed and at(x,68,z)==at(x,69,z)=='air'
    if at(x,70,z)=='dark_oak_log':beams[x]+=1
    else:assert at(x,70,z)=='air'
    ruBed[bed]+=1
assert len(beams)==5 and all(a==3 for a in beams.values())
f=step(4715,2241,4741,2253)
for z in range(2246,2249):
    both(f,[(x,68,z)for x in range(4719,4738)],'横屋下东西')
for x in range(4719,4738):
    both(f,[(x,68,z)for z in range(2246,2249)],'横屋下南北')
report['ru']=dict(cols=len(ru),beams=sorted(beams),floor=ruBed,walkY=68,head=2)
print('PASS Ru',report['ru'])
f=step(2278,2768,2646,2791)
track=Counter()
for z in range(2775,2786):
    both(f,[(x,69,z)for x in range(2284,2640)],'马道横向')
    for x in range(2284,2640):
        assert at(x,69,z)==at(x,70,z)=='air'
        track[at(x,68,z)]+=1
for x in range(2284,2640):
    both(f,[(x,69,z)for z in range(2775,2786)],'马道纵向')
assert sum(track.values())==3916
report['ride']=dict(first=[2284,69,2775],last=[2639,69,2785],size=[356,11],floor=track,moves=2*(11*355+356*10))
print('PASS horse road',report['ride'])
# 环翠门外短桥。水位从发行档取，净空只量梁底到水面。
f=step(2680,2875,2757,2893)
sections=[]
for x in range(2724,2750):
    for z in range(2881,2888):
        y=65
        while at(x,y,z)=='water':y-=1
        t=66
        while t<72 and at(x,t,z)in ('air','cave_air'):t+=1
        if 2732<=x<=2741:
            assert y<65 and t==69 and at(x,t,z)=='polished_andesite'
        if x in (2731,2742)and z in (2881,2887):
            assert all(at(x,h,z)=='stone_bricks'for h in range(60,66))
        sections.append([x,z,65-y,at(x,y,z),t-66,at(x,t,z)])
for z in range(2882,2887):
    # 门西仅有三格正路。进门后向两旁展开，直到东桥过岸收窄。
    v=max(2883,min(2885,z))
    P=[(x,70,v)for x in range(2685,2691)]
    if v!=z:
        assert at(2688,68,z)in ('grass_block','dirt','coarse_dirt','moss_block','andesite','gravel')
        P.append((2690,70,z))
    for x in range(2691,2750):
        p=f.step(P[-1],1,0)
        assert p is not None and p[0]==x and p[2]==z,(x,z,p)
        P.append(p)
    if v!=z:P.append((2749,69,v))
    P.extend((x,69,v)for x in range(2750,2755))
    both(f,P,'环翠门与桥')
report['bridge']=dict(clear=[2732,2741,2881,2887],headroom=3,wet=sum(a[2]>0 for a in sections),lanes=5,approach=3,
    sha=out('环翠门东桥纵横.csv',['X','Z','水深','底材或墩脚','水位线之上空格数','梁或台脚'],sections))
print('PASS east span',report['bridge'])
water=np.array([[at(x,65,z)=='water'for x in range(2152,2193)]for z in range(2683,2851)])
components,n=label(water)
ix=components[2769-2683,2170-2152]
assert ix!=0
j,i=np.where(components==ix)
bounds=[int(i.min())+2152,int(j.min())+2683,int(i.max())+2152,int(j.max())+2683]
# 检验两处东水口。在限界框内检验东界两段，另见完整水网的六面测试。
print(bounds,len(i),j[i==40]+2683,flush=True)
assert i.min()>0 and i.max()==40 and j.min()>0 and j.max()<167
assert set(j[i==40]+2683)==set(range(2697,2702))|set(range(2836,2841))
report['west']=dict(box=bounds,water=len(i))
print('PASS west stream',report['west'])
w.guard()
(d/'坡口与梁下校验.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('PASS east and west',sha(d/'坡口与梁下校验.json'))

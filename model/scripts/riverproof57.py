"""第 56、57 版压缩存档同坐标核对河床、明水、桩脚与闸底。"""
from pathlib import Path
import numpy as np, cv2,json,csv,hashlib,sys
from collections import Counter
import compose as c
from functools import lru_cache
c.load_region=lru_cache(maxsize=6)(c.load_region)
from blockstates import NAME,sid
from bankfringe import narrow
from stage import CACHE
root=c.ROOT
tmp=root/'tmp'
def read(path):return json.loads(path.read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
assert CACHE==tmp/'stage67'
a=tmp/'audit67'
sub=a/'含晖马道与曲院西堤';sub.mkdir(exist_ok=True)
src=[tmp/f'audit{v}/步行网络'for v in [66,67]]
meta=[read(p/'Java复读.json') for p in src]
grids=[p/'存档复读'for p in src]
for v,r in enumerate(meta):
    assert r['different']==0 and r['chunks']==87041 and r['tag']=='Yuanmingyuan_1860_v'+str(v+56)
    for row in r['rows']:
        assert sha((grids[v]/('{}-{}.deflate'.format(row['x'],row['z']))).read_bytes())==row['sha']
# 狮子林清淑斋北磴道的七个净空位曾被自动岸土盖住。复查两份发行档与本版总装。
slots=[(x,68,811)for x in range(4865,4870)]+[(4866,67,811),(4867,67,811)]
slotRows=[]
for x,h,z in slots:
    c.check()
    materials=[NAME[c.load_region(x//512,z//512,p)[z%512,h-c.LOW,x%512]] for p in [grids[0],CACHE/'grid',CACHE/'lettergrid',grids[1]]]
    assert materials==['air']*4,(x,h,z,materials)
    slotRows.append([x,h,z,*materials])
(a/'stone-slots.json').write_text(json.dumps(dict(sources=['v56-zip','v57-stage','v57-signed','v57-zip'],rows=slotRows),indent=1),'utf8')
with np.load(CACHE/'bank-fringe.npz') as q:
    gained,old,wet,built,local,forced,rake=[q[k]for k in ('gained','before','after','built','pad','custom','shrink')]
    assert np.all(~gained|q['native'])
assert not np.any(gained&(built|old|forced)) and np.array_equal(old|gained,wet)
thin=narrow(wet)
rows=[];counts=Counter();prev=Counter();bottom=Counter();depth=Counter()
wlabel,segments,stats,_=cv2.connectedComponentsWithStats(gained.astype(np.uint8),connectivity=8)
remaining=thin&~built&local
residual=[]
for v in range(8):
    for u in range(11):
        c.check()
        sl=np.s_[512*v:512*v+512,512*u:512*u+512]
        z,x=np.where(gained[sl])
        if not x.size and not remaining[sl].any():continue
        past,raw=[c.load_region(u,v,p)for p in grids]
        for j,i in zip(z,x):
            col=raw[j,:,i]
            at=lambda h:NAME[int(col[h-c.LOW])]
            orig=NAME[int(past[j,65-c.LOW,i])]
            line=at(65);counts[line]+=1;prev[orig]+=1
            y=65
            while y>=c.LOW and at(y)in ('water','seagrass','tall_seagrass','kelp','kelp_plant'):y-=1
            X=int(u*512+i);Z=int(v*512+j)
            assert y>=c.LOW and y<65 and at(y)in {'gravel','sand','clay','stone','dirt'},(X,Z,y,at(y))
            assert at(66)in ('air','lily_pad') and at(67)=='air'
            bottom[at(y)]+=1;depth[65-y]+=1
            rows.append([X,Z,orig,line,y,at(y),at(66),at(67),65-y,int(segments[Z,X])])
        for j,i in zip(*np.where(remaining[sl])):
            residual.append([int(u*512+i),int(v*512+j),[NAME[int(t)]for t in raw[j,65-c.LOW:70-c.LOW,i]]])
assert len(rows)==int(gained.sum())==2077 and wlabel==292
assert counts=={'water':2077} and prev=={'water':2076,'dirt':1}
assert bottom=={'clay':737,'sand':189,'gravel':778,'dirt':170,'stone':203}
assert [int((narrow(old)&~built&local).sum()),len(residual)]==[1034,0]
with (sub/'水下逐列.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','56版Y65','57版Y65','底材层Y','底材','Y66','Y67','水深格数','连片号'])
    t.writerows(rows)
trial=tmp/'trial67/check'
results=read(trial/'water-tests.json')
assert not results['bad'] and results['columns']==len(rows) and results['bed']==dict(bottom)
assert results['thin']==[1034,0] and results['source']==[int(old.sum()),int(wet.sum())]
assert sorted(r[:8]for r in rows)==sorted(results['rows'])
changed=[r for r in rows if r[2]!=r[3]]
assert len(changed)==1 and len(set(r[9]for r in changed))==1
assert all(r[2:4]==['dirt','water']for r in changed)
# 分辨局部回填范围和天然沟床。每个坐标只统计一次。
with (sub/'本版清退的土块.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','56版Y65','57版Y65','底材层Y','底材','Y66','Y67','水深格数','连片号'])
    t.writerows(changed)
field={}
for label in ('ways','wetL','railL'):
    data=[read(trial/f'{k}-{label}.json')for k in ('trial','stage','signed','game')]
    assert all(x==data[0]for x in data)
    field[label]=data[-1]
wetL=field['wetL']
assert wetL['galleryPiles']==15 and wetL['court']==186 and len(wetL['clearance'])==202
assert wetL['arch']==list(range(1695,1715)) and wetL['total']==1628
assert sum(wetL['marketBed'].values())==92 and sum(r[2]for r in wetL['rails'])==306 and all(k[3]==k[2]for k in wetL['rails'])
assert sum(n['contacts']for n in field['railL'])==442
assert field['ways']['tiles']==1677 and sum(field['ways']['relocated'].values())==76
rowsBR=[['秀清村门外横沟',3173,2056,3195,2062],['窄水北出口',2772,2088,2784,2092],['西渠北口',2999,2078,3009,2082],
    ['西渠船坞',2987,2166,3011,2198],['烟雨楼岛东桥',3044,2310,3070,2318],['烟雨楼岛南桥',3021,2344,3029,2372],
    ['敷春堂东二孔闸',4163,2918,4183,2926],['绮春园东墙五孔闸',4179,3090,4199,3110],
    ['四宜书屋大角门外石券桥',3040,2784,3092,2863],['翠潋水关',3123,2849,3149,2859],['正觉寺北双池桥',3308,3043,3324,3061],
    ['买卖街西口木桥',1784,1070,1803,1074],['平湖秋月西板桥',2306,769,2351,775]]
rowsBR.extend([
    ['含晖园东墙南水口',2686,3028,2697,3054],
    ['西爽村南墙水口',2310,2654,2331,2666],
    ['环翠门桥',2727,2881,2746,2887],
    ['招凉榭东桥',2241,2957,2255,2963],
    ['招凉榭东北桥',2290,2844,2296,2863],
    ['招凉榭西北桥',2117,2922,2139,2928],
    ['含晖园西夹墙内',2157,2693,2190,2844],
    ['曲院风荷西堤与荷湖北口',1800,1910,1899,2130],
    ['如园过街楼西沟桥',4681,2290,4706,2302],
    ['顺木天西桥',704,312,723,320],
    ['北田横河短渡',1284,348,1289,386],
    ['长春仙馆入岛桥',840,2274,882,2301],
    ['长春仙馆北堤桥',907,2173,936,2189],
    ['紫碧山房南溪短桥',285,317,323,351]])
spans=[]
for name,x,z,X,Z in rowsBR:
    c.check()
    slab=[c.region_box(x,z,X+1,Z+1,p)[:,65-c.LOW,:]for p in grids]
    counts2=[int(np.count_nonzero(t==sid('water')))for t in slab]
    after=dict(Counter(NAME[i] for i in slab[1].reshape(-1)))
    spans.append(dict(name=name,box=[x,z,X,Z],surface=counts2,materials=after,edgeWater=int(gained[z:Z+1,x:X+1].sum())))
    if name=='买卖街西口木桥':
        assert after.get('water')==92 and sum(n for o,n in after.items()if o.endswith('_log'))==8,after
# 平湖秋月西板桥的中孔，按水面所在的连续两排桩间检查。
xx=2329
H=c.region_box(2310,764,2346,790,grids[1])
at=lambda x,h,z:NAME[H[z-764,h-c.LOW,x-2310]]
for z in range(766,789):
    for x in range(xx-5,xx+5):
        assert at(x,65,z)=='water' and all(at(x,h,z)=='air' for h in range(66,69)),(x,z)
for z in (770,774):
    for x in (2314,2322,2334,2342):
        assert all(at(x,h,z)=='dark_oak_log'for h in range(62,69))
leg=next(r for r in read(a/'shortlegs.json')['routes']if r['name']=='平湖秋月至北远山村')
turn=leg['route']['segments'][3]
assert turn['start']==[2329,66,788] and turn['end']==[2329,66,766]and turn['radius']==5 and turn['headroom']==3 and leg['passed']
doc=dict(version=[56,57],archives=[r['zip']for r in meta],columns=len(rows),patches=wlabel-1,before=prev,after=counts,bed=bottom,depth=depth,
    mask=[int(old.sum()),int(wet.sum())],thin=[1034,len(residual)],remaining=residual,csvSHA=sha((sub/'水下逐列.csv').read_bytes()),
    clearanceCount=len(changed),changedPatches=len(set(r[9]for r in changed)),repairedSHA=sha((sub/'本版清退的土块.csv').read_bytes()),field=field,boat=turn,spans=spans)
(sub/'两版水位校验.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
print('PASS water',len(rows),wlabel-1,len(changed),bottom,depth,flush=True)
print('Spans',spans)

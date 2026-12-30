"""第 54、55 版发行存档同坐标复查，指认保留的木桩、岸脚和水下底材。"""
from pathlib import Path
import numpy as np, cv2,json,csv,hashlib,sys
from collections import Counter
import compose as c
from blockstates import NAME,sid
from bankfringe import narrow
from stage import CACHE
root=c.ROOT
tmp=root/'tmp'
def read(path):return json.loads(path.read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
assert CACHE==tmp/'stage65'
a=tmp/'audit65'
sub=a/'稻田桥路与杏花春馆';sub.mkdir(exist_ok=True)
src=[tmp/f'audit{v}/步行网络'for v in [64,65]]
meta=[read(p/'Java复读.json') for p in src]
grids=[p/'存档复读'for p in src]
for v,r in enumerate(meta):
    assert r['different']==0 and r['chunks']==87041 and r['tag']=='Yuanmingyuan_1860_v'+str(v+54)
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
(a/'stone-slots.json').write_text(json.dumps(dict(sources=['v54-zip','v55-stage','v55-signed','v55-zip'],rows=slotRows),indent=1),'utf8')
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
assert len(rows)==int(gained.sum())==1793 and wlabel==245
assert counts=={'water':1793} and prev=={'water':1761,'dirt':32}
assert bottom=={'clay':637,'sand':156,'gravel':684,'dirt':148,'stone':168}
assert [int((narrow(old)&~built&local).sum()),len(residual)]==[792,0]
with (sub/'水下逐列.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','54版Y65','55版Y65','底材层Y','底材','Y66','Y67','水深格数','连片号'])
    t.writerows(rows)
trial=tmp/'trial65/check'
results=read(trial/'water-tests.json')
assert not results['bad'] and results['columns']==len(rows) and results['bed']==dict(bottom)
assert results['thin']==[792,0] and results['source']==[int(old.sum()),int(wet.sum())]
assert sorted(r[:8]for r in rows)==sorted(results['rows'])
changed=[r for r in rows if r[2]!=r[3]]
assert len(changed)==32 and len(set(r[9]for r in changed))==31
assert [r[:2] for r in changed if r[9]==93]==[[4453,1768],[4495,1768]]
# 分辨局部回填范围和天然沟床。每个坐标只统计一次。
with (sub/'本版清退的土块.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','54版Y65','55版Y65','底材层Y','底材','Y66','Y67','水深格数','连片号'])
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
rowsBR=[['花神庙西南桥',975,1040,983,1063],['稻香亭北桥',1317,1042,1325,1063],['田字房东桥',1679,1166,1699,1174],
    ['天神坛东桥',1276,1315,1299,1323],['田字房西南桥',1310,1287,1318,1307],['田字房东南斜桥',1651,1202,1677,1231],
    ['买卖街西口木桥',1784,1070,1803,1074],['杏花春馆前池',955,1665,1125,1724],['杏花春馆东口桥',1101,1672,1114,1686],
    ['平湖秋月西板桥',2306,769,2351,775]]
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
doc=dict(version=[54,55],archives=[r['zip']for r in meta],columns=len(rows),patches=wlabel-1,before=prev,after=counts,bed=bottom,depth=depth,
    mask=[int(old.sum()),int(wet.sum())],thin=[792,len(residual)],remaining=residual,csvSHA=sha((sub/'水下逐列.csv').read_bytes()),
    clearanceCount=len(changed),repairedSHA=sha((sub/'本版清退的土块.csv').read_bytes()),field=field,boat=turn,spans=spans)
(sub/'两版水位校验.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
print('PASS water',len(rows),wlabel-1,len(changed),bottom,depth,flush=True)
print('Spans',spans)

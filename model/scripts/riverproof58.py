"""第 57、58 版压缩存档同坐标核对河床、明水、桩脚与闸底。"""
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
assert CACHE==tmp/'stage68'
a=tmp/'audit68'
sub=a/'随墙角门与苏堤桥廊';sub.mkdir(exist_ok=True)
src=[tmp/f'audit{v}/步行网络'for v in [67,68]]
meta=[read(p/'Java复读.json') for p in src]
grids=[p/'存档复读'for p in src]
for v,r in enumerate(meta):
    assert r['different']==0 and r['chunks']==[87041,87113][v] and r['tag']=='Yuanmingyuan_1860_v'+str(v+57)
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
(a/'stone-slots.json').write_text(json.dumps(dict(sources=['v57-zip','v58-stage','v58-signed','v58-zip'],rows=slotRows),indent=1),'utf8')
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
assert len(rows)==int(gained.sum())==2162 and wlabel==296
assert counts==prev=={'water':2162}
assert bottom=={'clay':767,'sand':192,'gravel':810,'dirt':180,'stone':213}
assert [int((narrow(old)&~built&local).sum()),len(residual)]==[1046,0]
with (sub/'水下逐列.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','57版Y65','58版Y65','底材层Y','底材','Y66','Y67','水深格数','连片号'])
    t.writerows(rows)
trial=tmp/'trial68/check'
results=read(trial/'water-tests.json')
assert not results['bad'] and results['columns']==len(rows) and results['bed']==dict(bottom)
assert results['thin']==[1046,0] and results['source']==[int(old.sum()),int(wet.sum())]
assert sorted(r[:8]for r in rows)==sorted(results['rows'])
changed=[r for r in rows if r[2]!=r[3]]
sx,sz,xe,ze=1720,1748,1800,1780
before,after=[c.region_box(sx,sz,xe,ze,g) for g in grids]
w0,w1=[q[:,65-c.LOW,:]==sid('water') for q in (before,after)]
print('苏堤',int(w0.sum()),int(w1.sum()),int((w1&~w0).sum()),int((w0&~w1).sum()),flush=True)
berth=[]
for j,i in zip(*np.where(w1&~w0)):
    h=65
    def item(y):return NAME[after[j,y-c.LOW,i]]
    while item(h)=='water':h-=1
    berth.append([int(sx+i),int(sz+j),NAME[before[j,65-c.LOW,i]],item(65),int(h),item(h),item(66),item(67),int(65-h)])
print('苏堤底',Counter(p[2]for p in berth),Counter(p[5]for p in berth),Counter(p[6]for p in berth),Counter(p[7]for p in berth),flush=True)
assert not changed
assert (int(w0.sum()),int(w1.sum()),len(berth),int((w0&~w1).sum()))==(1966,1953,16,29)
assert all(r[2:4]==['dirt','water'] and r[6:8]==['air','air'] for r in berth)
with (sub/'桥廊下恢复水面的十六格.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','57版Y65','58版Y65','底材层Y','底材','Y66','Y67','水深格数'])
    t.writerows(berth)
# 苏堤桥廊。沾水部分含承柱，逐列向下追至河床，不能只比对水域蒙版。
pilings=Counter()
coarse=Counter()
transition=Counter()
waterfeet=[]
for j in range(ze-sz):
    for i in range(xe-sx):
        new=NAME[after[j,65-c.LOW,i]];prior=NAME[before[j,65-c.LOW,i]]
        transition[prior+'>'+new]+=1
        if new=='dirt':
            assert prior=='dirt'
            continue
        assert new in {'water','spruce_log'}
        h=65
        def item(y):return NAME[after[j,y-c.LOW,i]]
        while h>c.LOW and item(h)==new:h-=1
        assert item(h) in {'stone','sand','clay','dirt','gravel'},(sx+i,sz+j,h,item(h))
        if new=='spruce_log':
            assert h<=62 and item(66)==item(67)==new and item(69)=='spruce_planks'
            assert item(68)==('spruce_log' if i+sx in (1733,1739) and j+sz in (1759,1769)else 'dark_oak_log')
            pilings[item(h)]+=1
        else:
            assert item(66) in ['air','lily_pad'] and item(67) in ('air','spruce_stairs')
            coarse[item(h)]+=1
        waterfeet.append([sx+i,sz+j,prior,new,h,item(h),65-h,*[item(k)for k in range(66,70)]])
assert Counter(t[8]for t in waterfeet if t[3]=='water')=={'air':1933,'spruce_stairs':20}
assert sum(pilings.values())==36 and sum(coarse.values())==1953 and len(waterfeet)==1989
assert transition['water>spruce_log']==29 and transition['spruce_log>spruce_log']==6 and transition['dirt>spruce_log']==1
with (sub/'苏堤桥廊水底与承木.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','57版Y65','58版Y65','接底层Y','接底材','水下格数含水面','Y66','Y67','Y68','Y69'])
    t.writerows(waterfeet)
cm=read(trial/'bridge68-game.json')
for k in ['stage','signed']:
    assert read(trial/f'bridge68-{k}.json')==cm
assert cm['status']=='passed' and len(cm['reinstated'])==35 and sum(p[-1]for p in cm['feet'])==282 and len(cm['boats'])==4
cover=[]
for k in ['stage','signed','game']:
    q=read(trial/f'overburden-{k}.json')
    assert q['source']==k and not q['groups'] and not q['samples']
    cover.append([q['stats'],q['sha256']])
assert cover[0]==cover[1]==cover[2] and cover[0][0]==dict(water=5343999,soil=0,stone=447,open=5293795,pads=48368)
sudi=dict(knees=20,uprights=4,columns=len(waterfeet),water=int(w1.sum()),transition=transition,newWater=len(berth),bed=coarse,foot=pilings,sha=sha((sub/'苏堤桥廊水底与承木.csv').read_bytes()))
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
rowsBR.extend([
    ['苏堤春晓桥廊',1720,1748,1799,1779],
    ['安澜北溪洲西桥',2518,310,2540,316],
    ['安澜北溪洲东桥',2613,331,2638,337],
    ['武圣祠南洲西北直桥',2769,263,2775,305],
    ['武圣祠南洲西南斜桥',2714,358,2755,401],
    ['元光门水券',1750,2234,1776,2244],
    ['西南门东沟口',654,2572,668,2586],
    ['天宇空明东沟',3306,269,3336,325],
    ['万花阵东沟小跨',3565,330,3571,358],
    ['西蓄水楼取水阶',3416,589,3437,609],
    ['安澜园北水小屿',2655,264,2685,294],
    ['东夹道外北院东池',1630,2630,1747,2750]])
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
eastleg=next(r for r in read(a/'shortlegs.json')['routes']if r['name']=='北远山村至若帆之阁')
eastpass=next(r for r in eastleg['route']['segments']if r['end']==[2622,66,323])
assert eastleg['passed'] and eastpass['start']==[2621,66,340] and eastpass['headroom']==3 and eastpass['radius']==1.5
doc=dict(version=[57,58],sudi=sudi,underground=cover[0],inlet=cm,east=eastpass,archives=[r['zip']for r in meta],columns=len(rows),patches=wlabel-1,before=prev,after=counts,bed=bottom,depth=depth,
    mask=[int(old.sum()),int(wet.sum())],thin=[1046,len(residual)],remaining=residual,csvSHA=sha((sub/'水下逐列.csv').read_bytes()),
    clearanceCount=len(changed),changedPatches=len(set(r[9]for r in changed)),repairedSHA=sha((sub/'桥廊下恢复水面的十六格.csv').read_bytes()),field=field,boat=turn,spans=spans)
(sub/'两版水位校验.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
print('PASS water',len(rows),wlabel-1,len(changed),bottom,depth,flush=True)
print('Spans',spans)
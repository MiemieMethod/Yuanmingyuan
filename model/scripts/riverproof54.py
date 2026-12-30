"""第 53、54 版发行存档同坐标复查，指认保留的木桩、岸脚和水下底材。"""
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
assert CACHE==tmp/'stage64'
a=tmp/'audit64'
sub=a/'溪口与三园通路';sub.mkdir(exist_ok=True)
src=[tmp/f'audit{v}/步行网络'for v in [63,64]]
meta=[read(p/'Java复读.json') for p in src]
grids=[p/'存档复读'for p in src]
for v,r in enumerate(meta):
    assert r['different']==0 and r['chunks']==87041 and r['tag']=='Yuanmingyuan_1860_v'+str(v+53)
    for row in r['rows']:
        assert sha((grids[v]/('{}-{}.deflate'.format(row['x'],row['z']))).read_bytes())==row['sha']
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
assert len(rows)==int(gained.sum())==1761 and wlabel==213
assert counts=={'water':1761} and prev=={'dirt':1761}
assert bottom=={'clay':629,'sand':156,'gravel':666,'dirt':146,'stone':164}
assert [int((narrow(old)&~built&local).sum()),len(residual)]==[790,32]
with (sub/'水下逐列.csv').open('w',encoding='utf-8-sig',newline='')as fd:
    t=csv.writer(fd,lineterminator='\n')
    t.writerow(['X','Z','53版Y65','54版Y65','底材层Y','底材','Y66','Y67','水深格数','连片号'])
    t.writerows(rows)
# 水木明瑟。校高程的截面，进水两路的桩位以及上层是否改动。
chart=read(root/'data/relief60/shuimu64.json')
both=[c.region_box(1487,947,1524,991,p)for p in grids]
posts=chart['posts'];assert len(posts)==15
for cube in both:
    for x,z in posts:
        assert all(NAME[int(cube[z-947,y-c.LOW,x-1487])]=='stripped_spruce_log'for y in range(61,68))
def deck(cube):return cube[9:26,65-c.LOW,1:34]
def crown(cube):return cube[9:26,68-c.LOW:,1:34]
wetCounts=[int((deck(t)==sid('water')).sum())for t in both]
assert wetCounts==[546,88] and np.array_equal(crown(both[0]),crown(both[1]))
topHash=sha(crown(both[1]).tobytes())
# 题牌、扇架等小件在 Java 放入展示实体，比较两种介质各自的上部和替换坐标。
site=[c.region_box(1487,947,1524,991,tmp/f'stage{i}/grid')for i in (63,64)]
assert np.array_equal(crown(site[0]),crown(site[1]))
assert all(sha(crown(t).tobytes())==chart['blockstateTopHash']for t in site)
replacements=[[1488+int(x),68+int(y),956+int(z),NAME[int(crown(site[0])[z,y,x])],NAME[int(crown(both[0])[z,y,x])]]for z,y,x in np.transpose(np.where(crown(site[0])!=crown(both[0])))]
assert Counter(t[4]for t in replacements)=={'air':15,'barrier':2}
assert [t[:3]for t in replacements if t[4]=='barrier']==[[1509,70,964],[1509,71,964]]
def m(x,y,z):return NAME[int(both[1][z-947,y-c.LOW,x-1487])]
for x in (1511,1512):
    for z in range(954,991):assert m(x,65,z)=='water' and m(x,66,z)=='air'
assert chart['waterAt65']=={str(z):[x for x in range(1506,1517) if m(x,65,z)=='water']for z in range(955,989)}
spans=[]
for name,x,z,X,Z in [['湛清轩东岛桥',3158,3072,3205,3089],['澄心堂东木桥',2925,3376,2987,3398],['南湖西岸石桥',2686,3066,2770,3096],['水木明瑟',1487,947,1523,990],['濂溪乐处西河',811,890,902,1007],['上下天光西河桥',1084,1640,1169,1670],['杏花春馆南河桥',981,1740,1012,1841]]:
    slab=[c.region_box(x,z,X+1,Z+1,p)[:,65-c.LOW,:]for p in grids]
    counts2=[int(np.count_nonzero(t==sid('water')))for t in slab]
    spans.append(dict(name=name,box=[x,z,X,Z],surface=counts2,regained=int(gained[z:Z+1,x:X+1].sum())))
doc=dict(version=[53,54],archives=[r['zip']for r in meta],columns=len(rows),patches=wlabel-1,before=prev,after=counts,bed=bottom,depth=depth,
    mask=[int(old.sum()),int(wet.sum())],thin=[790,len(residual)],remaining=residual,csvSHA=sha((sub/'水下逐列.csv').read_bytes()),
    stream=dict(deck=chart['deck'],wet=wetCounts,unchangedAboveY67=topHash,siteAboveY67=chart['blockstateTopHash'],replaced=replacements,pileCount=len(posts),pileRows=7,clear=chart['lanes'],range=chart['lanesZ'],openings=[4,5]),
    spans=spans)
(sub/'两版水位校验.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
print('PASS water',len(rows),wlabel-1,wetCounts,bottom,depth,flush=True)
print('Spans',spans)

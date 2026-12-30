"""从两版压缩存档复读水下每列实际接底材质，区分明水、人工铺底、结构。"""
from collections import Counter
from pathlib import Path
import compose,walkroute as w
import hashlib,csv,json
from blockstates import NAME
root=w.ROOT
from blockstates import WATER,sid,PROP
import numpy as np,cv2,math
assert w.v=='73'
D=w.AUDIT/'两垣过水与横河院落'
R=w.read(D/'两版水位校验.json')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
water=np.array([v in ('water','seagrass','tall_seagrass','kelp','kelp_plant','bubble_column') for v in NAME])
earth={'gravel','sand','clay','dirt','stone','tuff','andesite','cobblestone','mossy_cobblestone','coarse_dirt','mud','muddy_mangrove_roots','granite','rooted_dirt','moss_block','diorite'}
test=np.array([v in earth for v in NAME])
def render(g):
 mold=np.zeros([w.L,w.W],'u2')
 depth=np.zeros([w.L,w.W],'u1')
 top=np.zeros_like(mold)
 fl=np.zeros_like(depth)
 sp=np.zeros_like(mold)
 for u in range(11):
  for v in range(8):
    compose.check()
    A=compose.load_region(u,v,g)
    dz=512*v;dx=512*u;lo=compose.LOW
    j,i=np.nonzero(water[A[:,65-lo,:]])
    if not j.size:continue
    B=A[j,65-lo::-1,i]
    gap=np.argmax(~water[B],axis=1)
    assert gap.min()>0
    H=B[np.arange(len(gap)),gap]
    r=j+dz;c=i+dx
    mold[r,c]=H
    depth[r,c]=gap
    top[r,c]=A[j,66-lo,i]
    fl[r,c]=((A[j,66-lo:69-lo,i]>0).any(axis=1)).astype('u1')
    sp[r,c]=B[np.arange(len(gap)),gap+1]
 return dict(floor=mold,depth=depth,cover=fl,top=top,second=sp)
def counts(M):
 a,b=np.unique(M,return_counts=True)
 o=Counter()
 for v,d in zip(a,b):o[str(NAME[v])]+=int(d)
 return dict(o.most_common())
def stats(label,B):
 wet=B['depth']>0;bed=B['floor']
 odd=wet&~test[bed]
 k=odd&(B['cover']==0)
 groups={}
 for typ,mask in [('all',odd),('open',k)]:
    n,lab,bbox,ctr=cv2.connectedComponentsWithStats(mask.astype('u1'),8)
    rows=[]
    for i in range(1,n):
        l,t,wide,tall,s=map(int,bbox[i])
        sl=np.s_[t:t+tall,l:l+wide]
        q=(lab[sl]==i)
        rows.append([s,[l,t,l+wide-1,t+tall-1],counts(bed[sl][q]),counts(B['second'][sl][q])])
    groups[typ]=sorted(rows,reverse=True,key=lambda p:p[0])
 st=dict(columns=int(wet.sum()),unnatural=int(odd.sum()),open=int(k.sum()),floor=counts(bed[wet]),rare=counts(bed[odd]),exposed=counts(bed[k]),groups=groups)
 print(label,st['columns'],st['unnatural'],st['open'],list(st['rare'].items())[:7],len(groups['all']),flush=True)
 return st
s=[];retired=[];checks=[]
for v in [72,73]:
 g=root/f'tmp/audit{v}/步行网络/存档复读'
 inf=w.read(g.parent/'Java复读.json')
 assert R['archives'][v-72]==inf['zip']and inf['different']==0
 for t in inf['rows']:
    compose.check()
    assert t['sha']==sha(g/f"{t['x']}-{t['z']}.deflate")
 B=render(g)
 r=stats(v,B);s.append(r)
 if v==72:old=B
 else:
    nw=B['depth']>0;ow=old['depth']>0
    k=nw&~test[B['floor']]&(~ow|(B['floor']!=old['floor']))
    r['added']=int((nw&~ow).sum());r['retired']=int((~nw&ow).sum());r['newBed']=counts(B['floor'][nw&~ow]);r['changes']=counts(B['floor'][k])
    j,i=np.where(k);r['diff']=[[int(x),int(z),int(65-B['depth'][z,x]),NAME[B['floor'][z,x]]]for x,z in zip(i,j)]
    assert not r['changes'] and not r['diff']
    historical=w.read(root/'tmp/audit72/前湖石岸与长春园环路/两版全域水底.json')['detail']
    assert len(historical)==19
    from blockstates import string
    from functools import lru_cache
    tiles=lru_cache(8)(compose.load_region)
    evidence=[]
    def block(x,h,z,v):
        return tiles(x//512,z//512,root/f'tmp/audit{v}/步行网络/存档复读')[z%512,h-compose.LOW,x%512]
    assert test[B['floor'][nw&~ow]].all()
    for x,z,y,*_ in historical:
        assert ow[z,x] and nw[z,x] and old['depth'][z,x]==B['depth'][z,x] and 62<=y<=64
        ids=[block(x,y,z,v)for v in (72,73)]
        assert ids[0]==ids[1] and NAME[ids[1]]=='spruce_log' and PROP[ids[1]]['axis']=='y'
        surface=[NAME[block(x,65,z,v)] for v in (72,73)]
        assert surface==['water']*2
        assert all(block(x,t,z,72)==block(x,t,z,73)for t in range(y+1,69))
        assert all(NAME[block(x,t,z,73)]=='water'for t in range(y+1,66))
        assert all(NAME[block(x,t,z,73)]=='air'for t in range(66,69))
        assert NAME[block(x,y-1,z,73)] in ('dirt','sandstone','stone')
        loc='上下天光' if x>1100 else '坦坦荡荡'
        why=loc+'旧址埋桩示意，顶面齐原河床，非实测桩位'
        evidence.append([x,z,y,*[string(t)for t in ids],*surface,why])
    assert sum('上下天光'in k[-1]for k in evidence)==13
    for z,x in zip(*np.where(ow&~test[old['floor']]&nw&test[B['floor']])):
        retired.append([int(x),int(z),65-int(old['depth'][z,x]),NAME[old['floor'][z,x]],'water',65-int(B['depth'][z,x]),NAME[B['floor'][z,x]],int(B['depth'][z,x])])
    assert sorted(retired)==sorted(R['bedRepairs'])
    assert not (ow&~test[old['floor']]&~nw).any()
    for z,x in zip(*np.where(nw&~test[B['floor']])):
        checks.append([int(x),int(z),65-int(B['depth'][z,x]),int(B['depth'][z,x]),NAME[B['floor'][z,x]],NAME[B['second'][z,x]],NAME[B['top'][z,x]],int(B['cover'][z,x])])
measured=w.read(root/'tmp/trial73/check/bed-metrics.json')
# 试装检查记的是水底之上的首格水位，逐列表记接底块本身的 Y。
for row in measured[1]['diff']:row[2]-=1
assert s==measured
assert len(checks)==5204 and s[1]['added']==6819 and s[1]['retired']==539
f=D/'存档人工水底逐列.csv'
with f.open('w',encoding='utf-8-sig',newline='')as fp:
 t=csv.writer(fp,lineterminator='\n')
 t.writerow(['X','Z','接底层Y','含水面深','底材','承底材','Y66','Y66至68有覆盖'])
 t.writerows(checks)
extra=D/'旧桩齐底十九列.csv'
with extra.open('w',encoding='utf-8-sig',newline='')as fp:
 t=csv.writer(fp,lineterminator='\n')
 t.writerow(['X','Z','接底格Y','62版接底','63版接底','62版Y65','63版Y65','原因'])
 t.writerows(evidence)
q=dict(detail=evidence,detailSHA=sha(extra),zips=R['archives'],stats=s,removed=retired,sha=sha(f))
(D/'两版全域水底.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf8')
print('PASS 两版全域水底',s[0]['columns'],s[1]['columns'],len(checks),len(retired),s[1]['newBed'],q['sha'])

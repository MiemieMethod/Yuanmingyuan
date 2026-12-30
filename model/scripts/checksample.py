"""复核地图寻路选项所出折线，独立使用 Java 方块碰撞盒再逐格前行及折返。"""
from pathlib import Path
import json,hashlib,sys,csv
from functools import lru_cache
import compose as c,walkroute as w
from blockstates import NAME
from collections import Counter
v=int(w.v)
root=w.ROOT;a=w.AUDIT/'步行网络';d=a/'Java';g=a/'存档复读'
c.load_region=lru_cache(7)(c.load_region)
register={q['id']:tuple(q['place'][:3])for q in w.read(w.AUDIT/'register.json')if q.get('place')}
s=w.read(d/'样本.json')
def verify(seq,key):
   assert len(set(seq))==len(seq)
   for i in range(0,len(seq),192):
      w.guard()
      part=seq[i:i+193]
      if len(part)<2 and i:continue
      xx,yy,zz=zip(*part)
      l=max(min(xx)-4,0);r=min(w.W,max(xx)+5);u=max(min(zz)-4,0);b=min(w.L,max(zz)+5)
      vox=c.region_box(l,u,r,b,g)[:,60-c.LOW:119-c.LOW]
      obj=w.Walkable(vox,l,u,60)
      for pt in part:
        x,y,z=pt
        assert any(abs(y-t[0])<1e-7 for t in obj.at(x,z)),(key,i,pt,obj.at(x,z))
      for trail in (part,part[::-1]):
        assert not w.verify(obj,trail,key),(i,key,part[:2])
   return len(seq)-1
results=[]
for r in s:
   k=r['a'],r['b'],r['plain']
   p=list(map(tuple,r['points']))
   assert p[0]==register[k[0]] and p[-1]==register[k[1]],k
   n=verify(p,k)
   if k[2]:
     assert results[-1]['steps']>=n
   results.append(dict(start=k[0],end=k[1],shortest=k[2],steps=n,highest=max(t[1] for t in p)))
   print(k,n,flush=True)
t=w.read(w.AUDIT/'walk-all.json')
export=[]
if 'csv1001' in sys.argv:
  assert v==65
  file=root/f'tmp/field{v}/check1001.csv'
  with file.open('r',encoding='utf-8-sig',newline='')as f:
      rows=list(csv.reader(f))
  assert rows[0]==['步数','X','脚面Y','Z','下一步']
  seq=[]
  for j,row in enumerate(rows[1:]):
      assert int(row[0])==j
      seq.append((int(row[1]),float(row[2]),int(row[3])))
  def cue(p,q):
      x,h,z=p;X,H,Z=q
      side={(0,-1):'北',(0,1):'南',(-1,0):'西',(1,0):'东'}[(X-x,Z-z)]
      return '向'+side+('行'if h==H else'上阶'if h<H else'下阶')
  assert all(row[-1]==cue(a1,b1)for row,a1,b1 in zip(rows[1:],seq,seq[1:]))and rows[-1][-1]=='到达'
  route=next(q for q in t if q['no']==1001)
  assert len(seq)==1913 and seq[0]==(1860,71,1205)and seq[-1]==(824,69,1143)
  assert seq==[tuple(q)for q in route['paths'][1]]
  export.append(dict(guide=1001,returnSteps=verify(seq,'CSV1001'),sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
if 'csv'in sys.argv:
  file=root/f'tmp/field{v}/check950.csv'
  with file.open('r',encoding='utf-8-sig',newline='') as f:
      rows=list(csv.reader(f))
  p=[]
  for j,row in enumerate(rows[1:]):
      assert int(row[0])==j
      p.append((int(row[1]),float(row[2]),int(row[3])))
  route=next(q for q in t if q['no']==950)
  assert len(p)==288 and p[0]==(1194,69,1647) and p[-1]==(972,69,1666)
  assert p==[tuple(q)for q in route['paths'][1]]
  export.append(dict(guide=950,returnSteps=verify(p,'CSV950'),sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
q=dict(edition=v-10,grid=w.read(a/'Java复读.json')['chunks'],tests=len(results),steps=sum(q['steps']for q in results),samples=results,downloads=export)
(d/'抽走.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf-8')
print('PASS',len(results),q['steps'],export)

"""复核非整格浸水状态。对桨叶按六个面接触逐格追至露出水面的船上木件。"""
from pathlib import Path
from functools import lru_cache
from collections import Counter,deque
import walkroute as w,compose as c,numpy as np,hashlib,json,csv
from blockstates import NAME,PROP,WATER,string
a=w.AUDIT;tmp=w.ROOT/'tmp'
v=int(w.v)
base=a/'步行网络/存档复读'
r=w.read(a/'检查船底-zip.json')
c.load_region=lru_cache(7)(c.load_region)
def at(x,y,z):return c.load_region(x//512,z//512,base)[z%512,y-c.LOW,x%512]
def off(p):
 x,y,z=p
 for i in [-1,1]:
    yield (x+i,y,z)
    yield (x,y,z+i)
    yield (x,y+i,z)
def wood(pt):
 k=NAME[at(*pt)]
 return k.startswith(('dark_oak_','spruce_','stripped_','mangrove_','oak_'))
def trace(pt):
 d={pt:None};q=deque([pt])
 while q:
    p=q.popleft()
    if p[1]>=66:
        path=[]
        while p!=None:
            path.append([*p,string(at(*p))]);p=d[p]
        return path[::-1]
    for t in off(p):
        if t not in d and t[1]>=63 and wood(t):d[t]=p;q.append(t)
 return []
routes=[]
for p in r['paddles']:
 x,h,z,mat=p[0];path=trace((x,h,z))
 assert at(x,h+1,z)==at(x,h-1,z)==WATER
 y=h-1
 while NAME[at(x,y,z)]in('water','seagrass','kelp','kelp_plant','tall_seagrass'):y-=1
 routes.append(dict(x=x,z=z,path=path,bed=y,mat=NAME[at(x,y,z)]))
 print(x,z,len(path),y,NAME[at(x,y,z)],flush=True)
yes=np.array([p.get('waterlogged')=='true'for p in PROP])
no=np.array([p.get('waterlogged')=='false' and p.get('type')!='double'for p in PROP])
wet=(np.array([n in ('water','seagrass','tall_seagrass','kelp','kelp_plant')for n in NAME])|yes)
allrows=[];first=Counter();second=Counter();sealed=Counter()
for ry in range(8):
 for rx in range(11):
    w.guard()
    A=c.load_region(rx,ry,base)
    part=A[:,55-c.LOW:66-c.LOW,:]
    I=no[part]|yes[part]
    J=np.nonzero(I)
    for j,k,i in zip(*J):
        t=part[j,k,i];x,y,z=map(int,(i+512*rx,55+k,j+512*ry))
        touch=[p for p in off((x,y,z)) if min(p)>=0 and p[0]<w.W and p[2]<w.L and wet[at(*p)]]
        if not touch:continue
        nt=len(touch);up=(x,y+1,z)in touch;down=(x,y-1,z)in touch
        if yes[t]:sealed[NAME[t]]+=1
        else:
            first[(NAME[t],y)]+=1
            if up or down:second[(NAME[t],y)]+=1
            allrows.append([x,y,z,string(t),nt,int(up),int(down),NAME[at(x,y+1,z)],NAME[at(x,y-1,z)]])
print('水中含水件',sealed.most_common(25))
print('邻水未含水',len(allrows),first.most_common(28))
print('上下见水',sum(second.values()),second.most_common(25))
f=tmp/f'field{v}'
(f/'wetparts.json').write_text(json.dumps(dict(paddles=routes,rows=allrows,contains=sealed),ensure_ascii=False),'utf8')

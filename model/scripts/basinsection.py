"""从本批相对地势原始格网制作本地交互断面。"""
from pathlib import Path
import numpy as np,json,base64,gzip,hashlib
from stage import CACHE,ROOT
from compose import check
from walkroute import AUDIT
check()
n=int(CACHE.name[5:])
def read(f):return json.loads(f.read_bytes())
r=read(ROOT/'data/relief60/shoulders.json')
for v in r:v[-1]=[[round((x-64)*4),round((z-288)*4)]for x,z in v[-1]]
assert all(0<=x<5632 and 0<=z<4096 for v in r for x,z in v[-1])
with np.load(CACHE/'regrade.npz')as q:
 g=q['garden'];w=q['wet'];p=q['protected'];old=q['before'];t=q['after']
d=read(CACHE/'terrain-difference.json')
assert t.shape==old.shape==(4096,5632)
assert (old[p]==t[p]).all()and d['fixedChanged']==0
assert np.sum((g==1)&~w)==d['whole']['columns']
assert np.sum(t>old)==d['raised'] and np.sum(t<old)==d['cut']
a=np.where(w,1,np.where(g>0,t,0)).astype('u1')
b=np.where(w,1,np.where(g>0,old,0)).astype('u1')
assert a[(a>1)].min()>=65 and b[b>1].min()>=65
a[(a>1)&p]+=128
b[(b>1)&(g==2)]+=128
check()
raw=a.tobytes()+b.tobytes()
data=gzip.compress(raw,compresslevel=5,mtime=0)
assert gzip.decompress(data)==raw
text=(ROOT/'web/basinsection.html').read_text('utf8')
for k,v in {'VERSION':n-10,'N':len(r),'CELLS':format(d['whole']['columns'],','),'AXES':json.dumps(r,ensure_ascii=False,separators=(',',':')),'ZIP':base64.b64encode(data).decode('ascii')}.items():
 token='__'+k+'__'
 assert text.count(token)==1,k
 text=text.replace(token,str(v))
path=AUDIT/'地势/三园山水自选断面.html'
check();path.write_text(text,'utf8',newline='\n')
print('PASS',len(r),len(raw),len(data),hashlib.sha256(path.read_bytes()).hexdigest())

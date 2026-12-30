"""逐条从实际存档和压缩包检索两种方向的两套环行脚位、入口与进度。"""
import sys,json,hashlib,zipfile,io,gzip
from pathlib import Path
from circuit62 import course,build,entry,test,guard,idx,line,time,pt,oriented,directions
from walkroute import ROOT,AUDIT,WORLD,read
from nbtlib import File
from collections import Counter
zipmode=len(sys.argv)>1
if zipmode:
 z=zipfile.ZipFile(ROOT/'output'/sys.argv[1]/'圆明三园·Java 1.20.1.zip')
 prefix=sys.argv[2]+'/'
 fetch=lambda k:z.read(prefix+k)
else:fetch=lambda k:(WORLD/k).read_bytes()
data=course(AUDIT,True)
rows,callbacks,summary=build(data)
home='datapacks/three_gardens/data/'
def get(n,k):return fetch(home+n+'/functions/'+k+'.mcfunction').decode('utf8')
inv={}
for i,(key,txt)in enumerate(rows.items()):
 if not i%250:guard()
 actual=get('ymy',key)
 assert actual==txt,key
 inv[key]=actual
pulse=get('ywalk','pulse').splitlines();menu=get('ymy','menu').splitlines()
assert menu.count(entry())==1 and all(pulse.count(row)==1 for row in callbacks)
assert sum('function ymy:circuit/' in row for row in pulse)==4
report=json.loads(json.dumps(test(data,inv,callbacks,summary)))
assert report==read(AUDIT/'circuit.json')
assert report==read(ROOT/'tmp/trial72/check/circuit.json')
assert get('ywalk','stop') and get('ywalk','go/2729') and get('ywalk','go/3092')
assert '1546 段双向路标'in '\n'.join(menu)
f=File.parse(io.BytesIO(gzip.decompress(fetch('level.dat'))))
assert f['Data']['LevelName']=='圆明园三园 · 前湖石岸与长春园环路'
checks=[]
for key,edition,back,marker in directions:
 pts,mk=oriented(data[edition],back)
 n=len(pts)-1
 step=next(t for t,name in mk if name=='五孔闸北岸')
 assert pts[step]==[3395,69,831]and step==(n-1760 if back else 1760)
 # 每种正反行程都逐一点验每处落脚，从最近折返点转向，避免越过末步。
 assert len(set(map(tuple,pts[:-1])))==n and pts[0]==pts[-1]
 for i,a in enumerate(pts[:-1]):
    b=pts[i+1]
    assert abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1
    assert all(sum((aa-bb)**2 for aa,bb in zip(a,q))>.94**2 for q in pts[i+1:i+10])
 checks.append([key,n,step,len(mk)])
audit={'summary':checks,'world':str(f['Data']['LevelName']),'hash':report['hash'],'zip':zipmode,'total':sum(v[1]for v in checks),'launches':sum(v[3]for v in checks)}
guard()
(AUDIT/('环路成品读回.json'if zipmode else '环路组装读回.json')).write_text(json.dumps(audit,indent=1,ensure_ascii=False),'utf8')
print('PASS',audit)

"""逐条从实际存档和压缩包检索两种方向的两套环行脚位、入口与进度。"""
import sys,json,hashlib,zipfile,io,gzip
from pathlib import Path
from circuit62 import course,build,entry,test,guard,idx,line,time,pt,oriented,directions
from walkroute import ROOT,AUDIT,WORLD,read
from nbtlib import File
import crossing63 as west
import re
from collections import Counter
zipmode=len(sys.argv)>1
if zipmode:
 z=zipfile.ZipFile(ROOT/'output'/sys.argv[1]/'圆明三园·Java 1.20.1.zip')
 prefix=sys.argv[2]+'/'
 fetch=lambda k:z.read(prefix+k)
else:fetch=lambda k:(WORLD/k).read_bytes()
records,observed,rows,callbacks,links=west.assemble(AUDIT)
data=west.oldloops(observed)
past,old_callbacks,summary=build(data)
assert len(past)==4851 and len(rows)==6521
guard()
for k,value in records.items():
 assert json.loads(json.dumps(value))==read(AUDIT/(k+'.json'))==read(ROOT/'tmp/trial73/check'/(k+'.json')),k
home='datapacks/three_gardens/data/'
def get(n,k):return fetch(home+n+'/functions/'+k+'.mcfunction').decode('utf8')
inv={}
for i,(key,txt)in enumerate(rows.items()):
 if not i%250:guard()
 actual=get('ymy',key)
 assert actual==txt,key
 inv[key]=actual
pulse=get('ywalk','pulse').splitlines();menu=get('ymy','menu').splitlines()
assert all(menu.count(k)==1 for k in links) and all(pulse.count(row)==1 for row in callbacks)
assert sum('function ymy:circuit/' in row for row in pulse)==4
assert sum('function ymy:crossing/' in row for row in pulse)==10
assert len(callbacks)==14
report=json.loads(json.dumps(test(data,{k:inv[k] for k in past},old_callbacks,summary)))
west_data=west.course(observed,records['route-key'])
built,cb,stat=west.build(west_data)
wr=west.test(west_data,{k:inv[k]for k in built},cb,stat)
assert wr==records['crossing'] and json.loads(json.dumps(wr))==read(AUDIT/'crossing.json')
lanes={k:v for k,v in inv.items() if k=='lanes'or k.startswith('lanes/')}
assert west.digest(sorted(lanes.items()))==records['lanes']['sha']
segments={int(n)for v in lanes.values() for n in re.findall(r'/function ywalk:go/(\d+)',v)}
assert segments==set(range(3093,3315))
for k in sorted(segments):
 text=get('ywalk',f'go/{k}')
 assert f'run function ywalk:begin/{k}' in text
 v=get('ywalk',f'begin/{k}')
 assert f'function ywalk:renew/{k}' in v
 assert f'ywalk:light/{k}' in get('ywalk',f'renew/{k}')
 assert get('ywalk',f'light/{k}')
for nm,step in [('outer',428),('short',49),('wall',403)]:
 key='crossing/'+nm+'/at/'+str(step)
 assert inv[key] and inv[key]==get('ymy',key)
assert len(lanes)==29 and len(built)==1641
assert report==read(AUDIT/'circuit.json')
assert report==read(ROOT/'tmp/trial72/check/circuit.json')
assert get('ywalk','stop') and get('ywalk','go/2729') and get('ywalk','go/3092')
assert '1657 段双向路标'in '\n'.join(menu)
f=File.parse(io.BytesIO(gzip.decompress(fetch('level.dat'))))
assert f['Data']['LevelName']=='圆明园三园 · 两垣过水与横河院落'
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
audit.update(crossingSteps=wr['steps'],crossingLaunches=wr['launches'],crossingHash=wr['hash'],functions=len(inv),lanes=records['lanes']['sha'],clicks=len(segments))
guard()
(AUDIT/('环路成品读回.json'if zipmode else '环路组装读回.json')).write_text(json.dumps(audit,indent=1,ensure_ascii=False),'utf8')
print('PASS',audit)

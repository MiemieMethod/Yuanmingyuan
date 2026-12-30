"""逐条从实际存档和压缩包检索两种方向的两套环行脚位、入口与进度。"""
import sys,json,hashlib,zipfile,io,gzip
from pathlib import Path
from circuit62 import course,build,entry,test,guard,idx,line,time,pt,oriented,directions
from walkroute import ROOT,AUDIT,WORLD,read
from nbtlib import File
import crossing63 as west
import sail65 as fresh
import re
from collections import Counter
zipmode=len(sys.argv)>1
if zipmode:
 zfile=zipfile.ZipFile(ROOT/'output'/sys.argv[1]/'圆明三园·Java 1.20.1.zip')
 prefix=sys.argv[2]+'/'
 fetch=lambda k:zfile.read(prefix+k)
else:fetch=lambda k:(WORLD/k).read_bytes()
records,observed,rows,callbacks,links=fresh.assemble(AUDIT)
data=west.oldloops(observed)
past,old_callbacks,summary=build(data)
assert len(past)==4851 and len(rows)==7482
guard()
for k,value in records.items():
 assert json.loads(json.dumps(value))==read(AUDIT/(k+'.json'))==read(ROOT/'tmp/trial75/check'/(k+'.json')),k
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
assert len(callbacks)==42
assert sum('function ymy:peach/'in row for row in pulse)==2
assert sum('function ymy:edges/'in row for row in pulse)==10
assert len({re.search(r'ym16_line=(-?\d+)',v).group(1)for v in callbacks})==42
report=json.loads(json.dumps(test(data,{k:inv[k] for k in past},old_callbacks,summary)))
west_data=west.course(observed,records['lane-key'])
built,cb,stat=west.build(west_data)
wr=west.test(west_data,{k:inv[k]for k in built},cb,stat)
assert wr==records['crossing'] and json.loads(json.dumps(wr))==read(AUDIT/'crossing.json')
lanes={k:v for k,v in inv.items() if k=='lanes'or k.startswith('lanes/')}
assert west.digest(sorted(lanes.items()))==records['lanes']['sha']
segments={int(n)for v in lanes.values() for n in re.findall(r'/function ywalk:go/(\d+)',v)}
assert segments==set(range(3093,3315))
panels={k:v for k,v in inv.items()if k=='visits'or k.startswith('visits/')}
assert west.digest(sorted(panels.items()))==records['visits']['sha']
new={int(n) for v in panels.values() for n in re.findall(r'/function ywalk:go/(\d+)',v)}
assert new==set(range(3315,3513))
assert len(panels)==26
for name in ['peach','edges']:
 part={k:v for k,v in inv.items()if k==name or k.startswith(name+'/')}
 assert west.digest(sorted(part.items()))==records[name]['hash']
 assert len(part)==records[name]['functions']
 assert f'/function ymy:{name}' in '\n'.join(menu)
assert records['peach']['lights']==439
assert sum(q['steps']for q in records['edges']['modes'].values())==1734
for k in ('south','north'):
 start=get('ymy','peach/'+k+'/start').splitlines()[0]
 assert start==('tp @s 1010.5 66 1056.5 0 41'if k=='south'else'tp @s 908.5 67 1397.5 -90 54')
assert get('ymy','edges/stand').splitlines()[0].startswith('tp @s 3412.5 69 464.5 ')
for q in read(AUDIT/'register.json'):
 if not q.get('place'):continue
 x,y,z,alpha,pitch=q['place']
 assert get('ymy',f"geo/g{q['id']:04d}").splitlines()[0]==f'tp @s {x+.5} {y} {z+.5} {alpha} {pitch}',q['id']
# 新水陆接驳要从实际数据包核对，包括登船点、反向续行和步行到岸时的提示。
assert sum('function ymy:sail/'in s for s in pulse)==16
pan65={k:v for k,v in inv.items()if k=='ashore'or k.startswith('ashore/')}
routes65={int(n)for v in pan65.values()for n in re.findall(r'/function ywalk:go/(\d+)',v)}
assert routes65==set(range(3513,3731))and len(pan65)==27
assert west.digest(sorted(pan65.items()))==records['ashore']['sha']
river={k:v for k,v in inv.items()if k=='sail'or k.startswith('sail/')}
assert len(river)==records['sail']['functions']==453
assert west.digest(sorted(river.items()))==records['sail']['sha']
ports=records['sail']['landings']
for k,n in [*ports.items(),('barge',27)]:
 assert get('ywalk','finish/'+str(n*2)).endswith('function ymy:sail/shore/'+k+'\n')
 assert '/function ywalk:light/'+str(ports[k]*2-1)+'"' in river['sail/shore/'+k]
raw=read(ROOT/'tmp/trial75/check/sail-trial.json')
assert raw==read(ROOT/'tmp/trial75/check/sail-signed.json')
for i,leg in enumerate(raw['routes']):
 k=leg['key'];start=leg['launch'];end=leg['landing']
 assert river['sail/'+k+'/start'].splitlines()[0]==f"tp @s {pt(start['feet'])} {start['yaw']} {start['pitch']}"
 assert river['sail/'+k+'/end'].endswith('function ymy:sail/shore/'+leg['dest']+'\n')
 assert ('ym16_line '+str(-6501-i)+'\n')in river['sail/'+k+'/here']
 assert leg['length']==records['sail']['routes'][k]['length']
 assert river['sail/'+k+'/here'].count('schedule function ywalk:pulse')==1
 assert 'tp 'not in river['sail/'+k+'/resume']
assert sum(body.count('tp @s ')for body in river.values())==14
assert all(not any(t in body for t in ('setblock ','summon ','kill ','fill ','ride '))for body in river.values())
assert sum(len([p for p in body.splitlines()if 'particle ' in p])for body in river.values())>=4048
assert records['sail']['transfer']==167
for k in sorted(segments|new|routes65):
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
assert '1865 段双向路标'in '\n'.join(menu)
f=File.parse(io.BytesIO(gzip.decompress(fetch('level.dat'))))
assert f['Data']['LevelName']=='圆明园三园 · 六处接岸与湖上行舟'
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
audit.update(crossingSteps=wr['steps'],crossingLaunches=wr['launches'],crossingHash=wr['hash'],functions=len(inv),lanes=records['lanes']['sha'],clicks=len(segments),visits=records['visits']['sha'],newDirections=len(new),peach=records['peach']['hash'],edges=records['edges']['hash'],walkingSpurs=1734,lights=439,places=1935,sail=records["sail"]["sha"],lightsLake=records["sail"]["lights"],waterDirections=14,ashore=records["ashore"]["sha"],newLand=len(routes65),transfer=167)
guard()
(AUDIT/('环路成品读回.json'if zipmode else '环路组装读回.json')).write_text(json.dumps(audit,indent=1,ensure_ascii=False),'utf8')
print('PASS',audit)

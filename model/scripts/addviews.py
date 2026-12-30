"""复原对读另附的四处特写。先从 Java 压缩存档读回所站平台和通道。"""
from volume import *
from walkshape import Walkable
from view import render
import math,json
source,tag=sys.argv[1:]
src=ROOT/'data/screen54/near.json'
dest=tmp/('guide'+n)/'校订'
dest.mkdir(exist_ok=True)
rows=json.loads(src.read_text('utf8'))
for row in rows:
    check()
    k=row['id'];trial=row['trial'];x,y,z=trial['eye'];u,v,w=trial['aim']
    left,top=min(x,u)-14,min(z,w)-14
    box=Volume(left,60,top,max(x,u)+15,105,max(z,w)+15,source,tag)
    step=Walkable(box.grid,left,top,60)
    clear=next((d-c for c,d in step.at(x,z) if abs(y-c)<1e-5),0.)
    assert clear>=1.8,(k,x,y,z,clear)
    yaw=round(math.degrees(math.atan2(x-u,w-z)),1)
    pitch=round(math.degrees(math.atan2(y+1.62-v,math.hypot(x-u,z-w))),1)
    assert row['cmd']==f'/tp @s {x+.5} {y} {z+.5} {yaw} {pitch}'
    if row['steps']:
        a=step.line([tuple(t)for t in row['route']])
        assert a and a[0]==tuple(trial['access'])and a[-1]==(x,y,z) and step.reverse(a) and len(a)==row['steps']+1
    file=dest/f'近看{k}.webp'
    render(file,[x+.5,y+1.62,z+.5],[u+.5,v,w+.5],w=1344,h=840,ss=2,radius=168,threads=8,
           fov=67 if k==444 else 77,folder=CACHE/'lettergrid',night=.02)
    row.update(report=box.report(),floor=box.block(x,y-1,z),headClear=clear,digest=hashlib.sha256(file.read_bytes()).hexdigest())
    print(k,row['floor'],clear,row['steps'])
(audit/'校订近景.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
print('PASS extra stations',len(rows),sum(t['steps']for t in rows))

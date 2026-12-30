"""书架图平面与厅心至各架的步测。"""
from volume import *
from walkshape import Walkable
import json
P=audit/'books'
poses=json.loads((P/'readback.json').read_text('utf8'))['poses']
V=Volume(4128,60,1488,4336,106,1584)
w=Walkable(V.grid,4128,1488,60)
paths=[];levels=[]
def intervals(a,b):
    x,h,z=a;dx=b[0]-x;dz=b[2]-z
    spans=w.track(x+min(0,dx),z+min(0,dz),abs(dz))
    if dx+dz<0:spans=spans[::-1]
    sequence=[h]
    for supports in spans:
        h=min((u for u,v in supports),key=lambda u:abs(u-h))
        assert abs(h-sequence[-1])<=.6
        if h!=sequence[-1]:sequence.append(h)
    assert h==b[1]
    return sequence

for i,r in enumerate(poses):
    dest=tuple(r['pose'][:3])
    p=w.between((4310,70,1532),dest,(4287,1498,4317,1566))
    assert p[0]==(4310,70,1532) and p[-1]==dest and w.reverse(p)
    assert len(p)==r['steps']+1
    paths.append(p)
    levels.append([intervals(a,b) for a,b in zip(p,p[1:])])
(P/'treads.json').write_text(json.dumps(levels),'utf8')
(P/'paths.json').write_text(json.dumps(paths),'utf8')
for y in (70,78):
    V.image(P/f'平面{y}.webp',(4298,167,1532.000001),(4298,y,1532),1216,1216,limits=(4260,60,1494,4336,y+4,1570),ortho=76,ss=2,sun=(-.41,.85,.58))
    print(y,'PASS',len(paths),flush=True)

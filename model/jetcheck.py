"""Check projected paths and all mouths against the final construction tiles."""
import sys,json,zlib
from pathlib import Path
from math import dist
import numpy as np
from blockstates import NAME
from compose import check
from jets import stream,label,ANIMALS
def audit(grid):
    check()
    layer=np.frombuffer(zlib.decompress((grid/'7-1.deflate').read_bytes()),'<u2').reshape(512,-1,512)
    def block(p):
        x,y,z=map(int,p)
        assert 3584<=x<4096 and 512<=z<1024
        return NAME[layer[z-512,y-48,x-3584]].removeprefix('minecraft:')
    rows=[]
    for i in range(12):
        check()
        path=list(stream(i))
        assert max(dist(a,b)for a,b in zip(path,path[1:]))<.51
        first=path[0];mouth=(first[0]+.6,first[1],first[2])
        if ANIMALS[i]=='猪':mouth=(first[0]+1.4,first[1],first[2])
        head=(3920.5-31-3*(i//2),first[1],first[2])
        collisions=[(j,[round(t,2)for t in p],block(p))for j,p in enumerate(path) if block(p)not in ('air','cave_air','light_blue_stained_glass')]
        own=block(mouth)
        record=dict(index=i+1,title=label(i),head=block(head),mouth=own,start=first,target=path[-1],points=len(path),conflicts=collisions)
        rows.append(record)
        print(label(i),block(head),own,len(collisions),collisions[:1])
    passed=all(not r['conflicts']and r['mouth']!='air' and r['head']!='air' for r in rows)
    return dict(passed=passed,paths=rows,samples=sum(q['points']for q in rows))
if __name__=='__main__':
    root=Path(__file__).resolve().parent/'tmp'
    result=audit(root/('stage'+sys.argv[1])/'grid')
    (root/('audit'+sys.argv[1])/'fountains.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    if not result['passed']:raise SystemExit(1)

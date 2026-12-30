from live19 import L,read,write,guard,alias
from live_rebase import expand
from collections import Counter
import numpy as np,sys
from pathlib import Path
from blockstates import sid
n=sys.argv[1];rev=int(sys.argv[2]);prev=read(L/f'studio{rev}.json')
slots={v['id']:v for v in prev['stage']['plan']['units']}
active=Path('tmp/edition'+n)/'units'
raw=read(active/'units.json')
comp=read(L/f'compare{n}.json')
import live_rebase as lb
result={}
for e in prev['series']:
    guard()
    k=e['id']
    catalog={'air':0}
    lb.sid=lambda s:catalog.setdefault(alias('minecraft:'+s),len(catalog))
    old,_=expand(e,slots[k],slots[k]['origin'],e['folder'])
    new,_=expand(raw[k],slots[k],slots[k]['origin'],active.as_posix())
    exact=int((old!=new).sum())
    names=list(catalog)
    orig=np.array([sid(s)for s in names],dtype='u2')
    same=(old!=new)&(orig[old]==orig[new])
    count=int(same.sum())
    assert exact-count==comp[k]['changed']
    pairs=Counter((names[i],names[j])for i,j in zip(old[same],new[same]))
    print(k,exact,count,pairs.most_common(3))
    result[k]=dict(changed=exact,translated=count,replaced=exact-comp[k]['added']-comp[k]['removed'],states=[[x,y,l]for (x,y),l in pairs.items()])
write(L/f'spelling{n}.json',result)

"""Compile isolated garden modules into checked block buffers. No world writes here."""
import importlib, os, sys, time, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import voxel
from blockstates import sid, NAME, PROP, setprop
ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'tmp'/os.environ.get('YMY_BUILD','build')
CACHE.mkdir(exist_ok=True,parents=True)
W,L=5632,4096
ZONES=('palace','lake','west','north','fuhai','changchun','europe','qichun')
def zonefile(name):return CACHE/(name+'.npz')
def slug(name):return CACHE/(name+'.json')
def data(name):return json.loads(slug(name).read_text(encoding='utf-8'))
def arrays(name):
    with np.load(zonefile(name))as d:return tuple(d[k] for k in ['x','y','z','i'])
def compile_zone(name):
    if (ROOT/'PAUSE').exists():return
    t=time.monotonic()
    b=voxel.B()
    fn=importlib.import_module(('zones.' if name in ZONES else '')+name)
    if not hasattr(fn,'build'):return print('pending',name,flush=True)
    fn.build(b)
    names=set(b.blocks.values());errors=[]
    codes={}
    for n in sorted(names):
        try:
            i=sid(n)
            if NAME[i].endswith('_leaves') and PROP[i]['persistent']=='false':i=setprop(i,persistent='true')
            codes[n]=i
        except ValueError as e:errors.append(str(e))
    if errors:
        raise ValueError(str((name,errors)))
    coords=np.asarray(list(b.blocks),dtype=np.int32)
    x,y,z=coords.T
    bounds=[coords.min(0).tolist(),coords.max(0).tolist()]
    if x.min()<0 or z.min()<0 or x.max()>=W or z.max()>=L or y.max()>191 or y.min()<48:
        raise ValueError((name,'out of bounds',bounds))
    states=np.fromiter((codes[v]for v in b.blocks.values()),count=len(b.blocks),dtype='u2')
    info=dict(key=name,count=len(b.blocks),filled=int(np.count_nonzero(states)),bounds=bounds,marks=b.marks,water=b.waters,land=b.lands,palette=sorted(names),labels=[[*p,v] for p,v in getattr(b,'labels',{}).items()])
    b.blocks.clear()
    ix=np.lexsort((x,z,y))
    temp=zonefile(name).with_suffix('.part.npz')
    np.savez_compressed(temp,x=x[ix].astype('u2'),y=y[ix].astype('u1'),z=z[ix].astype('u2'),i=states[ix])
    temp.replace(zonefile(name))
    slug(name).write_text(json.dumps(info,ensure_ascii=False,indent=1,default=int),encoding='utf8')
    print(name,len(states),info['filled'],len(info['marks']),bounds,len(names),round(time.monotonic()-t,1),flush=True)
def safely(name):
    try:return compile_zone(name)
    except Exception:
        import traceback
        traceback.print_exc()
        return name
if __name__=='__main__':
    jobs=sys.argv[1:]or list(ZONES)
    with ProcessPoolExecutor(min(6,len(jobs))) as ex:
        failed=[r for r in ex.map(safely,jobs) if r]
    if failed:sys.exit('Errors '+str(failed))

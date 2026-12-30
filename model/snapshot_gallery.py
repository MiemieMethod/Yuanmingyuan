"""Generate guide photographs and yaw-calibrated views from a fixed, previously checked world."""
import os,sys,time,json,functools,math,re
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import numpy as np
import gallery,compose
from stage import CACHE,ROOT,W,L
from gallery import check,read
from view import render
from anvil import LOW
from blockstates import NAME
n=CACHE.name.removeprefix('stage')
base=ROOT/'tmp'
# Only frozen inputs pass through this process.
compose.load_region=functools.lru_cache(88)(compose.load_region)
def first(p,pano=False):
    ang=math.radians(p['yaw'])
    tilt=math.radians(p.get('pitch',0))
    d=math.cos(tilt)
    eye=[p['x']+.5,p['y']+1.62,p['z']+.5]
    delta=[-math.sin(ang)*d,-math.sin(tilt),math.cos(ang)*d]
    idx=p['no']+400
    target=[round(a+b*18,5)for a,b in zip(eye,delta)]if not pano else [*eye[:2],eye[2]+1]
    r=520
    x,z=p['x'],p['z']
    if 2090<x<3470 and 565<z<2200:r=1140
    if 3540<x<4860 and 760<z<1890:r=890
    if p['no']in (14,26,84,95):r=650
    return dict(no=p['no'],name=p['name'],index=idx,eye=eye,target=target,
        file=f'{idx:03}.webp',yaw=p['yaw'],pitch=p.get('pitch',0),caption='从游览落脚点按入园朝向平视' if not p.get('pitch')else '从游览落脚点按传送后的朝向眺望',fov=92,radius=r)
def prepare(mode):
    src=base/('scout'+n)
    pts=read(base/('edition'+n)/'visits.json')
    if mode in ('pano','player'):
        allrows=[first(q,mode=='pano')for q in pts]
        return (allrows,[])
    main=read(src/'views.json')
    alt=read(src/'alternates.json')
    edits=ROOT/'notes'/('frame'+n+'.json')
    changes=read(edits) if edits.exists()else {}
    for r in main+alt:
        i=r['index']
        if str(i) in changes:
            q=changes[str(i)]
            assert r['no']==q['no'],(i,r,q)
            r.update(q)
    alt=[v for v in alt if not v.get('hide')]
    if mode=='full':
        alt.extend(first(p)for p in pts if p['no']>105)
    return main,alt
def task(r,dst,width,ss,mode):
    check()
    t=time.monotonic()
    x,y,z=[math.floor(f)for f in r['eye']]
    if 0<=x<W and 0<=z<L and 0<y-LOW<144:
        id=compose.load_region(x//512,z//512)[z%512,y-LOW,x%512]
        if id:print('检查眼位',r['index'],NAME[id],(x,y,z),flush=True)
    if mode=='pano':
        render(dst/r['file'],r['eye'],r['target'],w=width,h=width//2,ortho=-1,ss=ss,
          radius=r['radius'],threads=int(os.environ.get('RAY_THREADS',8)))
    else:
        gallery.task(r,dst,width,ss)
    return r['index'],round(time.monotonic()-t,1)
def run(dst,width,ss,mode,ids):
    assert mode in ('guide','full','pano','player')
    dst.mkdir(exist_ok=True,parents=True)
    main,alt=prepare(mode);allrows=main+alt
    assert len({r['file']for r in allrows})==len(allrows)
    for name,a in [('views',main),('alternates',alt)]:
        (dst/(name+'.json')).write_text(json.dumps(a,ensure_ascii=False,indent=1),'utf8')
    if ids:
        allrows=[r for r in allrows if r['index']in ids]
        assert len(allrows)==len(set(ids)),ids
    start=time.monotonic()
    with ThreadPoolExecutor(int(os.getenv('RENDER_JOBS','5')))as ex:
        jobs=[ex.submit(task,r,dst,width,ss,mode)for r in allrows]
        try:
            for j,f in enumerate(as_completed(jobs),1):
                i,t=f.result()
                if j%5==1 or len(jobs)<24 or j==len(jobs):print(j,len(jobs),i,t,round(time.monotonic()-start,1),flush=True)
        except BaseException:
            for f in jobs:f.cancel()
            raise
if __name__=='__main__':
    check()
    _,label,width,ss,mode,*ids=sys.argv
    assert re.fullmatch(r'[a-z]+',label)
    run(base/(label+n),int(width),int(ss),mode,list(map(int,ids)))

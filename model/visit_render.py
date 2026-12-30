"""Render physical views for registered, built loci. No interpretation of scans in these images."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys,os,time,math,json
from stage import CACHE,ROOT,W,L
from snapshot_gallery import first
from view import render
from compose import check
from evidence import readfile
def picture(q,folder,pixels,ss,threads,skip=False):
    check()
    u,y,v,yaw,pitch=q['place']
    spec=first(dict(no=q['id'],x=u,y=y,z=v,yaw=yaw,pitch=pitch,name=q['name']))
    x,z=q['xz']
    radius=max(192,math.ceil(q['view'][1]*2+90))
    if pixels>=800:radius=max(308,radius)
    if q['kind']in ('土山','园地','桥梁','舟船','水工')or (q['water']and q['view'][1]>=23):
        radius=max(radius,510 if pixels>=800 else 265)
    name=folder/f"{q['id']:04}.webp"
    if skip and name.is_file() and name.stat().st_size>96:return
    render(name,spec['eye'],spec['target'],w=pixels,h=round(pixels*.625),ss=ss,radius=radius,threads=threads,fov=92)
def main(label,pixels,ss,ids):
    n=CACHE.name.removeprefix('stage')
    src=ROOT/'tmp'/('audit'+n)/'register.json'
    out=ROOT/'tmp'/(label+n)
    out.mkdir(exist_ok=True)
    rows=readfile(src)
    selected=[q for q in rows if q.get('place') and (not ids or q['id'] in ids)]
    start=time.monotonic()
    with ThreadPoolExecutor(int(os.getenv('RENDER_JOBS','6')))as pool:
        jobs={pool.submit(picture,q,out,pixels,ss,int(os.getenv('RAY_THREADS','5')),os.getenv('YMY_REUSE')=='1'):q for q in selected}
        try:
            for i,fut in enumerate(as_completed(jobs),1):
                check()
                fut.result()
                if i%35==1 or i==len(jobs):print(i,len(jobs),jobs[fut]['id'],round(time.monotonic()-start,1),flush=True)
        except BaseException:
            for fut in jobs:fut.cancel()
            raise
if __name__=='__main__':
    main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),set(map(int,sys.argv[4:])))

"""Render location-specific views using the same block cache as the packaged Java world."""
import os,sys,json,time,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import numpy as np
from stage import ROOT,CACHE,ZONES,W,L
from view import render
from compose import check,region_box
from anvil import LOW
from blockstates import NAME
import tour
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def cameras(alt=False):
    table={}
    for area in ZONES:
        f=ROOT/'notes'/(area+('.alternate.json'if alt else '.cameras.json'))
        if not f.exists()and alt:continue
        for row in read(f):
            key=row['no']
            if key in table and not alt:raise ValueError((area,key))
            table[key]=row
    if not alt:assert set(table)==set(range(1,106)),sorted(set(range(1,106))-table.keys())
    oc=ROOT/'notes'/'camera-edits.json'
    if oc.is_file()and not alt:
        for row in read(oc):
            table[row['no']].update(row)
    return table
def alternate():
    out=[]
    for area in (*ZONES,'enclosure','detail','copper'):
        p=ROOT/'notes'/(area+'.alternate.json')
        if p.exists():
            for r in read(p):out.append(dict(r,owner=area))
    return {201+i:r for i,r in enumerate(out)}
def prepare(dst,alt=False):
    c=alternate()if alt else cameras()
    places=tour.prepare()
    compiled=[];errors=[]
    for key,row in sorted(c.items()):
        n=row['no'];r=places[n-1]
        eye=np.array(row['eye'],dtype='d')
        look=np.array(row['target'],dtype='d')
        x,y,z=np.floor(eye).astype(int)
        assert eye.shape==look.shape==(3,)and row['caption'].strip()
        fov=row['fov']
        # 室内仰看整幅天棚与近距离框景可用较宽视角，主景仍按常规镜头取景。
        assert 22<=fov<=(115 if alt else 102),(key,n,row)
        assert 0<=look[0]<W and 0<=look[2]<L
        d=np.linalg.norm(eye-look)
        assert d>.25 and math.isfinite(d) and np.linalg.norm((look-eye)[[0,2]])>.01,(key,n,row)
        normal=268 if alt and d<60 else 390
        far={57:915,65:812,11:556,42:580,49:665,50:565,54:540,56:685,64:620,83:570,103:570,86:520}
        start=far.get(n,normal)if not alt or d>96 else normal
        radius=int(row.get('radius',math.ceil(max(start,max(abs(eye-look))*1.42,d*1.42))))
        if np.linalg.norm(look[[0,2]]-np.array([r['x'],r['z']]))>290:errors.append((n,'目标较远'))
        if y<192 and 0<=x<W and 0<=z<L:
            a=region_box(x,z,x+1,z+1)
            if a[0,y-LOW,0]:errors.append((key,n,'机位被挡',NAME[a[0,y-LOW,0]]))
        compiled.append(dict(no=n,file=f'{key:03}.webp',index=key,name=r['name'],eye=row['eye'],target=row['target'],caption=row['caption'],fov=fov,
                             radius=radius,**{key:row[key]for key in ['sun','fog','night']if key in row}))
    print('检查',len(compiled),errors,flush=True)
    (dst/('alternates.json'if alt else 'views.json')).write_text(json.dumps(compiled,ensure_ascii=False,indent=1),encoding='utf8')
    return compiled
def task(q,dst,width,ss):
    check()
    st=time.perf_counter()
    kw={k:q[k]for k in ['fov','radius','sun','fog','night']if k in q}
    name=q['file']
    render(dst/name,q['eye'],q['target'],w=width,h=round(width*.625),ss=ss,threads=int(os.environ.get("RAY_THREADS","10")),**kw)
    return name,round(time.perf_counter()-st,2)
def run(dst,width,ss,numbers):
    dst.mkdir(exist_ok=True,parents=True)
    mode=os.getenv('GALLERY_MODE','main')
    rows=[]
    if mode!='alt':rows+=prepare(dst)
    if mode!='main':rows+=prepare(dst,True)
    if numbers:rows=[r for r in rows if r['index']in numbers]
    st=time.perf_counter()
    with ThreadPoolExecutor(int(os.environ.get('RENDER_JOBS','4'))) as pool:
        jobs=[pool.submit(task,r,dst,width,ss)for r in rows]
        try:
            for j,f in enumerate(as_completed(jobs),1):
                name,sec=f.result()
                if len(rows)<20 or j%10==1 or j==len(rows):
                    print(j,name,sec,round(time.perf_counter()-st,2),flush=True)
        except BaseException:
            for f in jobs:f.cancel()
            raise
if __name__=='__main__':
    run(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),list(map(int,sys.argv[4:])))

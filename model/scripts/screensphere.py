"""原版二十机位中的御座和御道。以玩家站姿眼高为球心，正北在图像中心。"""
from screeneyes import *
from view import render
from PIL import Image
import os,displaymesh
def readj(f):return json.loads(f.read_text('utf-8-sig'))
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
limits=dict(hunt=15,spires=12,cascade=12,screen=19)
def run():
    src=readj(work/'sightlines.json')
    assert readj(work/'programzip.json')['stations']==src
    dst=work/'sphere';dst.mkdir(exist_ok=True)
    masks={};counts={};spec=[]
    for name,lim in limits.items():
        audit=work.parent/name
        doc=readj(audit/'zip.json');assert doc==readj(audit/'world.json')
        f=tab/(name+'.json');assert digest(f)==doc['datahash']
        d=readj(f);assert len(d['rows'])==doc['detail']['total']
        masks[name]=np.array([a[1]<lim for a in d['rows']])
        counts[name]=int((~masks[name]).sum())
    fn=displaymesh.mesh
    for i,s in enumerate(['seat','front']):
        t=next(q for q in src if q['key']==s)
        e=t['eye'];target=[e[0],e[1],e[2]-1]
        w=[6144,5120][i]
        for k in ['day','dry','dusk']:
            check()
            def choose(f,*args):
                a=fn(f,*args)
                return a[masks[f.stem]]if k=='dry' and f.stem in masks else a
            displaymesh.mesh=choose
            file=dst/(s+'-'+k+'.webp')
            dark=k=='dusk';sun=(-.373,.795,.635)if i==0 else (.51,.732,-.675)
            render(file,e,target,w=w,h=w//2,ortho=-1,ss=2,radius=271,threads=11,sun=(-.829,.286,-.449)if dark else sun,
                   fog=.00053 if dark else .00029,night=.768 if dark else .045,folder=CACHE/'lettergrid')
            with Image.open(file)as im:assert im.size==(w,w//2)
            print(s,k,w,file.stat().st_size,flush=True)
            spec.append(dict(key=s,mode=k,eye=e,width=w,name=file.name,sha=digest(file)))
        a=np.asarray(Image.open(dst/(s+'-day.webp')),dtype='i2')
        y=np.asarray(Image.open(dst/(s+'-dry.webp')),dtype='i2')
        delta=np.max(abs(a-y),axis=-1)
        assert int((delta>28).sum())>10000
        print('DIFF',s,[(delta[:,j*w//8:(j+1)*w//8]>28).sum().item()for j in range(8)],flush=True)
    displaymesh.mesh=fn
    save(work/'sphere.json',dict(frames=spec,counts=counts))
    print('PASS Screen spheres',counts)
if __name__=='__main__':run()

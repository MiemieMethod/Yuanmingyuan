"""Write independently editable Archivox Site units from the exact same block field used by Anvil."""
import json, sys, struct, math, zlib
from pathlib import Path
import numpy as np
from stage import W,L,CACHE,ROOT,arrays,slug,data
from anvil import LOW,HIGH,NY
from blockstates import *
SID='fc8f81e8-20a8-40a4-851e-3b945fe5165b'
BASE=np.zeros(NY,'u2')
BASE[:61-LOW]=STONE
BASE[61-LOW:63-LOW]=DIRT
BASE[63-LOW]=GRASS
def jsonout(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,default=int,separators=(',',':')),encoding='utf8')
def unit_name(x,z,w,d,dots):
    sx=x+w//2
    sz=z+d//2
    p=sorted(((a-sx)**2+(c-sz)**2,n)for n,a,y,c,*_ in dots if (x<=a<x+w and z<=c<z+d))
    if p:
        candidates=[]
        for _,n in p:
            title=n.split('·')[0].rstrip()
            if not title:continue
            if any(title.startswith(old) for old in candidates):continue
            candidates=[old for old in candidates if not old.startswith(title)]
            if len(candidates)<2:candidates.append(title)
        return ' · '.join(candidates)
    u,v=sx/4+64,sz/4+288
    if u>1340 or (v>930 and u>1140):return '东郊水木'
    if (v>930 and u<300)or(v>1202 and u<600):return '西郊田野'
    if v>1225:return '南郊河岸'
    if v>800 and u>600 and u<1150:return '绮春园湖山'
    if u>912:
        if v<485:return '西洋楼园垣'
        return '长春园水木'
    if v>1055:return '扇面湖'
    if u>602 and v>473:return '福海'
    if v<395:return '北远田畴'
    if u<216 and v>620:return '山高水长校场'
    if v>875:return '宫门内外'
    if v>648:return '九洲水岸'
    return '圆明园山水'
def difference(a):
    """Flat terrain has grass at 63 and no air cuts below ground in the Site base."""
    arr=a.copy()
    for j,v in enumerate(BASE[:64-LOW]):
        q=arr[:,j,:]
        q[q==v]=0
    return arr
def gmvruns(a):
    # Rows extend only along X. Never merge across a row or palette entry.
    z,y,x=np.nonzero((a!=0)&(np.concatenate((np.ones_like(a[:,:,:1],bool),a[:,:,1:]!=a[:,:,:-1]),axis=2)))
    final=np.nonzero((a!=0)&np.concatenate((a[:,:,1:]!=a[:,:,:-1],np.ones_like(a[:,:,:1],bool)),axis=2))[2]
    states=a[z,y,x]
    palette,indices=np.unique(states,return_inverse=True)
    run=np.zeros((x.size,6),'<u2')
    run[:,0]=x;run[:,1]=y;run[:,2]=z
    run[:,3]=final-x+1
    run[:,4]=indices
    run[:,5]=np.where(y<68-LOW,0,np.where(y==68-LOW,1,np.where(LEAVES[states]|PLANT[states],3,2)))
    return ['minecraft:'+string(int(i),True) for i in palette],run
def table(values):
    seq=[struct.pack('<H',len(values))]
    for s in values:
        b=s.encode('utf-8')
        seq.append(struct.pack('<H',len(b)))
        seq.append(b)
    return b''.join(seq)
def unit(folder,code,name,x,z,a,meta_source=None):
    length,h,width=a.shape
    pal,runs=gmvruns(a)
    cells=int(runs[:,3].sum())
    if cells==0:return None
    assert cells==np.count_nonzero(a) and cells<=10_000_000,(cells,code)
    parts=['山体与水系','庭地与铺装','殿宇与园景','草木']
    header=b'GMV1'+table(pal)+table(parts)+struct.pack('<I',len(runs))
    comp=zlib.compressobj(5,zlib.DEFLATED,31)
    out=comp.compress(header)+comp.compress(runs.tobytes())+comp.flush()
    outfile=folder/(code+'.gmv.gz')
    outfile.write_bytes(out)
    meta=dict(id=code,projectId='yuanmingyuan-'+code,kind='landscape' if name.endswith(('水岸','水木','湖山','山水','校场','田畴','园垣','福海'))else'building',
              name=name,origin=[x,LOW,z],territory=[dict(min=[x,LOW,z],max=[x+width-1,HIGH,z+length-1])],air='keep')
    if meta_source:
        meta=meta_source
        assert meta['origin']==[x,LOW,z] and meta['territory'][0]['max']==[x+width-1,LOW+h-1,z+length-1]
    probes=[[int(r[0]),int(r[1]),int(r[2]),pal[r[4]]]for r in runs[np.linspace(0,len(runs)-1,min(20,len(runs)),dtype=int)]]
    # Include an actual high architectural point even on very dense platform plots.
    candidates=np.flatnonzero((runs[:,5]==2)&(runs[:,1]>=24))
    if len(candidates):
        for j,k in enumerate([len(candidates)//3,2*len(candidates)//3]):
            r=runs[candidates[k]]
            probes[6+j]=[int(r[0]),int(r[1]),int(r[2]),pal[r[4]]]
    from hashlib import sha256
    info=dict(cells=cells,runs=len(runs),bytes=len(out),digest=sha256(out).hexdigest(),probes=probes)
    return meta,info
def parts_for_region(folder,rx,rz,region,dots):
    records=[]
    # Prefer self-contained 512-cell districts. Divide dense ones along 16-cell chunk edges.
    def portion(x,z,w,l,arr,code,depth):
        count=int(np.count_nonzero(arr))
        if not count:return
        if count>875_000 and depth<4:
            split_first=w>=l
            n=(w if split_first else l)//2
            for k in range(2):
                if split_first:portion(x+n*k,z,n,l,arr[:,:,k*n:(k+1)*n],code+str(k),depth+1)
                else:portion(x,z+n*k,w,n,arr[k*n:(k+1)*n,:,:],code+str(k),depth+1)
            return
        name=f'{chr(65+rz)}{rx+1:02}'+(f'·{code[4:]}'if depth else '')+'  '+unit_name(x,z,w,l,dots)
        v=unit(folder,code,name,x,z,arr)
        if v:records.append(v)
    portion(rx*512,rz*512,512,512,difference(region),f'g{rz}{rx:02}',0)
    return records
def save_index(folder,records):
    info={u['id']:d for u,d in records}
    plan=dict(format='voxel-site',version=1,id=SID,terrain=dict(base=dict(kind='flat',preset='raised63'),ops=[]),style=dict(floorElevations=[66,69,70,71]),parcels=[],units=[u for u,d in records],instances=[],ports=[],links=[],keepouts=[],kits=[],checklist=[])
    jsonout(folder/'site.json',plan);jsonout(folder/'units.json',info)
    print('SITE',len(records),sum(e['cells']for _,e in records),'cells, compressed uploads',sum(e['bytes']for _,e in records),'bytes, plan',(folder/'site.json').stat().st_size,'bytes',flush=True)
def test():
    folder=CACHE/'site_test'
    folder.mkdir(exist_ok=True)
    # Smallest independently verifiable example is a real, unscaled subregion of the northern garden.
    a=np.broadcast_to(BASE[None,:,None],(512,NY,512)).copy()
    a[:,64-LOW:68-LOW,:]=DIRT
    a[:,68-LOW,:]=GRASS
    dots=[]
    for name in ['enclosure','north']:
        x,y,z,i=arrays(name)
        mask=(x<512)&(z<512)
        a[z[mask],y[mask]-LOW,x[mask]]=i[mask]
        dots+=data(name)['marks']
    records=parts_for_region(folder,0,0,a,dots)
    save_index(folder,records)
if __name__=='__main__':test()

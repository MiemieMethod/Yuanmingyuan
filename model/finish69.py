"""在全园土方、建筑和小品落定以后按实形修床、铺瓦、补梁。"""
import numpy as np,hashlib,json
from pathlib import Path
import roof69,bottom69,eaves69,lattice69
def apply(A,LOW,CACHE,check):
    check()
    cache=Path(CACHE)
    blocks=[]
    def record(z,x,y,old,new):
        blocks.append(np.column_stack((x,np.full_like(x,y),z,old,new)).astype('<u2'))
    lake=bottom69.apply(A,LOW,cache,check,record)
    arr=np.concatenate(blocks)
    assert arr.shape==(lake['变更'],5) and np.all(arr[:,3]!=arr[:,4])
    lake.update(verified=len(arr),sha256=hashlib.sha256(arr.tobytes()).hexdigest())
    np.savez_compressed(cache/'bottom69.npz',edits=arr)
    (cache/'bottom69.json').write_text(json.dumps(lake,ensure_ascii=False,indent=1),'utf8')
    check()
    print('水底',lake,flush=True)
    tile=roof69.apply(A,LOW,cache,check)
    print('屋面',tile['verified'],flush=True)
    beam=eaves69.apply(A,LOW,cache,check)
    print('檐下',beam['verified'],flush=True)
    lattice=lattice69.apply(A,LOW,cache,check)
    print('透棂与披檐',lattice['verified'],flush=True)
    layers=['bottom69','roof69','eaves69','lattice69']
    report={};keys=[]
    for name in layers:
        meta=json.loads((cache/(name+'.json')).read_bytes())
        with np.load(cache/(name+'.npz'),allow_pickle=False)as f:
            edits=f['edits']
        assert edits.dtype==np.uint16 and len(edits)==meta['verified'] and hashlib.sha256(edits.tobytes()).hexdigest()==meta['sha256'],name
        x,y,z,old,new=edits.T
        assert np.all(old!=new)and np.all(A[z,y-LOW,x]==new)
        keys.append((z.astype('i8')*144+y-LOW)*5632+x)
        report[name]=dict(cells=len(old),sha256=meta['sha256'])
    idx=np.concatenate(keys)
    assert len(idx)==len(np.unique(idx))
    (cache/'finish69.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    return {name:r['cells']for name,r in report.items()}

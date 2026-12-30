"""Exact area diff of two snapshots. Verifies every grid file and writes changed bounds."""
from pathlib import Path
import os,sys,zlib,hashlib,numpy as np,json,collections
from compose import LOW,check
from blockstates import NAME,string
from stage import W,L,CACHE
def changes(p,q):
    diffs=[];rows=[];total=0
    for z in range(L//512):
        for x in range(W//512):
            check()
            name=f'{x}-{z}.deflate'
            a=(p/name).read_bytes();b=(q/name).read_bytes()
            if a==b:continue
            A,B=[np.frombuffer(zlib.decompress(t),'<u2').reshape(512,-1,512) for t in (a,b)]
            k,y,i=np.nonzero(A!=B)
            total+=len(i)
            if len(i)==0:continue
            summary=collections.Counter((string(int(v)),string(int(w)))for v,w in zip(A[k,y,i],B[k,y,i]))
            coords=np.stack((i+x*512,y+LOW,k+z*512),axis=1)
            diffs.append(dict(tile=[x,z],count=len(i),min=coords.min(axis=0).tolist(),max=coords.max(axis=0).tolist(),loci=coords.tolist() if len(i)<=250 else None,materials=[[*r,c]for r,c in summary.most_common(30)]))
    return dict(diffs=diffs,count=total,sameVisits=(p/'visits.json').read_bytes()==(q/'visits.json').read_bytes(),sameLabels=(p/'plaques.json').read_bytes()==(q/'plaques.json').read_bytes())
if __name__=='__main__':
    old=CACHE.with_name('stage'+sys.argv[1])
    data=changes(old/'grid',CACHE/'grid')
    print('grid',data['count'],'labels',data['sameLabels'],'visits',data['sameVisits'],'tiles',len(data['diffs']))
    for r in data['diffs'][:15]:
        print(r['tile'],r['count'],r['min'],r['max'],r['materials'][:3])
    (CACHE/'diff.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')

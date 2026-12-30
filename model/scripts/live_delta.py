"""Replay a verified Studio difference through GMV1. Raw spellings come from site.sample."""
from live19 import L,O,guard,read,write,update,sid,alias
import sys
def main(n,unit,title):
    guard()
    orig=read(L/('studio%d.json'%(n-1)))
    stage=read(O/('%d 总装布局.json'%n))
    observed=read(L/('sum%d.json'%n))
    p=read(O/(str(n)+' '+title+'原态与增修.json'))
    delta=p['cells']
    vols={t['id']:t for t in stage['plan']['units']}
    assert stage['siteRev']==n and orig['stage']['siteRev']==n-1 and stage['plan']==orig['stage']['plan']
    assert set(vols)==set(observed)==set(stage['units'])==set(orig['stage']['units'])
    assert unit in vols and len(vols)==len(orig['series'])
    total=sum(u['cells'] for u in orig['series'])+sum((b!='air')-(a!='air')for _,_,_,a,b in delta)
    for u in orig['series']:
        guard()
        k=u['id'];o=observed[k]
        assert not o['drift'] and stage['units'][k]==orig['stage']['units'][k]+(k==unit)
        if k==unit:
            assert len(delta)==len({tuple(d[:3])for d in delta})
            update(u,vols[k],o,delta,'s'+str(n))
        assert u['cells']==o['count'] and o['materials']==u['materials'],k
        print(k,o['count'],len(o['materials']),u['digest'],flush=True)
    assert total==sum(u['cells'] for u in orig['series'])
    write(L/('studio%d.json'%n),{'stage':stage,'series':orig['series']})
    print('Verified',len(vols),'projects',len(delta),'changes',total,'cells')
if __name__=='__main__':main(int(sys.argv[1]),sys.argv[2],sys.argv[3])

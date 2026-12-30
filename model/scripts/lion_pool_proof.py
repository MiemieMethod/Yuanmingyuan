"""Independently composed, one-to-one comparison for the two excavated waterlines."""
import json,hashlib,shutil,os,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'.')
from compose import check,region_box,LOW
from blockstates import sid,WATER,NAME
from collections import Counter
old,new=Path('tmp/stage18'),Path('tmp/stage182')
def sha(f):
    with f.open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(f):return json.loads(f.read_text('utf-8-sig'))
def subset(root):
    s=np.load(root/'changchun.npz')
    return tuple(s[k]for k in ('x','y','z','i'))
def main(install=False):
    check()
    assert os.environ['YMY_BUILD']=='stage182'
    folder=old/'grid';other=new/'grid'
    files=sorted(k.name for k in folder.glob('*.deflate'))
    assert len(files)==88 and set(files)==set(k.name for k in other.glob('*.deflate'))
    report={}
    for k in files+['visits.json','plaques.json','model.json','overlap.json']:
        check();v=sha(folder/k)
        assert sha(other/k)==v,k
        report[k]=v
    print('Byte-identical grid and indexes',len(files),len(report)-len(files),flush=True)
    z1,z2=read(folder/'zones.json'),read(other/'zones.json')
    target=next(row for row in z1 if row['key']=='changchun')
    target['count']-=937
    assert z1==z2
    c,d=read(old/'changchun.json'),read(new/'changchun.json')
    assert c.pop('count')-d.pop('count')==937 and c==d
    x,y,z,ids=subset(old)
    mask=(y<=65)&(ids==sid('air'))&(((x>=4856)&(x<=4882)&(z>=853)&(z<=867))|((x>=4938)&(x<=4948)&(z>=786)&(z<=799)))
    assert mask.sum()==937
    assert all(np.array_equal(a[~mask],b)for a,b in zip((x,y,z,ids),subset(new)))
    g=region_box(4850,780,4955,872,other)
    x=x[mask].astype('i4');z=z[mask].astype('i4');y=y[mask].astype('i4')
    mid=g[z-780,y-LOW,x-4850]
    counts=Counter(NAME[i] for i in mid)
    assert set(counts)<={'water','gravel','stone','dirt','sand','clay'} and counts['water']==278,counts
    col=set(zip(x,z));assert len(col)==278
    clear=Counter()
    for X,Z in col:
        values=g[Z-780,:,X-4850]
        assert NAME[values[65-LOW]]=='water' and all(NAME[values[j-LOW]]=='air'for j in (66,67))
        clear.update([3 if NAME[values[68-LOW]]=='air'else 2])
    print('Columns and headroom',len(col),clear,'bed and water',counts)
    proof=dict(zone='changchun',removedAir=int(mask.sum()),sameColumns=len(col),gridCount=len(files),actual=dict(counts),headroom=dict(clear),allHash=report)
    if install:
        f=Path('tmp/beforeFinal18')
        check();f.mkdir()
        names=['changchun.json','changchun.npz','build-sources.zip','sources.json']
        for k in names:shutil.copyfile(old/k,f/k);assert sha(old/k)==sha(f/k)
        check()
        for k in names:shutil.copyfile(new/k,old/k);assert sha(old/k)==sha(new/k)
        shutil.copyfile(folder/'zones.json',f/'zones.json')
        shutil.copyfile(other/'zones.json',folder/'zones.json')
        (Path('tmp/audit18')/'lion-pool.json').write_text(json.dumps(proof,ensure_ascii=False,indent=1),'utf8')
        print('Saved previous intermediate, installed corrected source and retained already verified final volumes.')
if __name__=='__main__':main('install'in sys.argv)

"""大宫门双狮。将原照、试配和实装反读的几何放在同一离线页。"""
from lion import *
import shutil
from PIL import Image
n=CACHE.name[5:]
dest=ROOT/'tmp'/('guide'+n)
ds=dest/'大宫门'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    check()
    ds.mkdir(exist_ok=True,parents=True)
    test=n=='470'
    mesh=rd(work/'shape.json')
    assert len(mesh['rows'])==7355 and mesh['checked']==58840
    refs=rd(reference/'refs.json')
    cal=rd(work/'compare.json')
    assert cal['count']==7355 and len(cal['proof'])==7
    scenes=rd(reference/'scenes.json')
    spots=rd(reference/'spots.json')
    if test:
        from lionphotos import frames
        root=work/'quick'
        t=rd(ROOT.parent/'R58'/'palace'/'route.json')
        from walkshape import Walkable
        raw=load_region(2,5,CACHE/'lettergrid')
        w=Walkable(raw[92:160,60-LOW:110-LOW,242:304],1266,2652,60)
        path=w.line([tuple(q)for q in t['waypoints']])
        assert len(path)==169 and w.reverse(path)
        walk=dict(name=t['name'],steps=t['steps'],note='局部试装',tips=[t['forward'],t['reverse']],paths=[path])
    else:
        frames=rd(work/'scenes.json');root=work/'scene'
        walk=rd(work.parent/'walk-all.json')[425]
        assert walk['no']==426 and walk['ids']==[2,1]
        assert mesh['sha']==rd(work/'world.json')['detail']['sha']
        assert rd(work/'program.json')==rd(work/'playzip.json')
        assert rd(work/'zip.json')==rd(work/'world.json')
    def photo(p,name=None):
        check()
        target=ds/(name or p.name)
        shutil.copyfile(p,target)
        assert sha(p)==sha(target)
        with Image.open(target) as im:
            im.load()
            return list(im.size)
    for a in refs:
        p=reference/(a['key']+'.png')
        assert sha(p)==a['hash'] and photo(p)==a['size']
        a.pop('path')
    assert photo(work/'east.webp','overlay.webp')==cal['image']
    index={t[0]:t[1:]for t in frames}
    shots=[]
    assert set(index)==set(scenes) and len(scenes)==26
    for k,(part,title,note,tag)in scenes.items():
        assert tag in [q[0]for q in spots]
        assert photo(root/(k+'.webp'))==([600,400]if test else[1620,1080])
        shots.append(dict(key=k,part=part,title=title,note=note,cmd=tag,cam=index[k]))
    route={k:walk[k]for k in ('name','steps','note','tips')}
    route['path']=walk['paths'][0]
    data=dict(mesh=mesh,refs=refs,cal=cal,shots=shots,spots=spots,walk=route)
    (ds/'存档.js').write_text('window.lionData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n','utf8')
    src=ROOT/'web'
    mainfile=dest/'大宫门.html'
    shutil.copyfile(src/'lion.html',mainfile)
    for a,b in [('lion.css','宫墙.css'),('lion.js','双狮.js'),('feather-gl.js','光影.js'),('feather-soft.js','投影.js')]:
        shutil.copyfile(src/a,ds/b)
    entries={p.relative_to(dest).as_posix():sha(p)for p in [mainfile,*sorted(ds.glob('*'))]}
    assert len(entries)==45,len(entries)
    save(work/'assets.json',entries)
    print('PASS gate guide',len(entries),len(shots),len(refs),sha(ds/'存档.js'),walk['steps'])
if __name__=='__main__':main()

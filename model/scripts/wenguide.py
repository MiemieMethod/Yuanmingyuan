"""文源阁离线导览。从压缩包读回的几何、原书尺数、逐架通路、重合点与实拍机位。"""
from wen import *
from PIL import Image
import shutil
n=CACHE.name[5:]
dest=ROOT/'tmp'/('guide'+n)
ds=dest/'文源阁'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
books={0:'《深藏记忆遗产中的圆明园　样式房图档研究》第一册',2:'《深藏记忆遗产中的圆明园　样式房图档研究》第三册',5:'《乾隆御品圆明园》',6:'《名家眼中的圆明园》',152:'《圆明园的故事》',571:'《谁收藏了圆明园》'}
def main():
    check()
    ds.mkdir(exist_ok=True,parents=True)
    test=n=='460'
    mesh=rd(wdir/'shape.json')
    assert len(mesh['rows'])==9441 and mesh['checked']==42848
    refs=rd(reference/'refs.json')
    sources=rd(wdir/'sources.json')
    images=rd(reference/'scenes.json')
    if test:
        import wenphotos,wenmap
        raw=load_region(2,1,CACHE/'lettergrid')
        at=lambda x,y,z:NAME[int(raw[z%512,y-LOW,x%512])]
        cameras=wenphotos.frames
        walk=dict(no=373,name='从碑亭入阁试走',steps=248,note='试装',tips=['过前廊','过西梯'])
        maps=[q for q,art in wenmap.sheets(at,3430)]
        folder=wdir/'quick'
    else:
        cameras=rd(wdir/'scenes.json')
        walk=rd(wdir.parent/'walk-all.json')[372]
        assert walk['no']==373 and walk['ids']==[339,1311]
        assert rd(wdir/'maps.json')==rd(wdir/'maps-zip.json')
        maps=rd(wdir/'maps.json')['items']
        assert mesh['sha']==rd(wdir/'world.json')['detail']['sha']
        assert rd(wdir/'world.json')==rd(wdir/'zip.json') and rd(wdir/'program.json')==rd(wdir/'playzip.json')
        folder=wdir/'scene'
    def photo(p):
        check()
        target=ds/p.name
        shutil.copyfile(p,target)
        assert sha(p)==sha(target)
        with Image.open(target)as im:
            im.load()
            return list(im.size)
    assert len(refs)==14 and len(cameras)==len(images)==34
    for a in refs:
        key=a['key'];p=reference/(key+'.webp')
        assert sha(p)==a['hash']
        a.update(book=books[a['ref']],size=photo(p))
    for k in ['cover','stamp']:photo(reference/(k+'.png'))
    for r in maps:
        assert photo(wdir/('map-'+r['key']+'.png'))==[768,768]
        r.pop('command')
    shots=[]
    for (key,part,title,note,cmd),cam in zip(images,cameras):
        assert key==cam[0],cam
        size=photo(folder/(key+'.webp'))
        assert size==([675,450]if test else[1620,1080]),(key,size)
        shots.append(dict(key=key,part=part,title=title,note=note,cmd=cmd,cam=cam[1:]))
    ink=rd(reference/'marks.json')
    for r in ink['refs']:assert sha(reference/(r['key']+'.png'))==r['sha']
    data=dict(mesh=mesh,source=sources,refs=refs,marks=ink,maps=maps,shots=shots,
       walk={k:walk[k]for k in ('name','steps','tips','note')})
    (ds/'存档.js').write_text('window.wenData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n','utf8')
    src=ROOT/'web'
    mainfile=dest/'文源阁.html'
    shutil.copyfile(src/'wen.html',mainfile)
    for f,out in [('wen.css','纸.css'),('wen.js','阅书.js'),('feather-gl.js','光影.js'),('feather-soft.js','投影.js')]:
        shutil.copyfile(src/f,ds/out)
    entries={p.relative_to(dest).as_posix():sha(p)for p in [mainfile,*sorted(ds.glob('*'))]}
    assert len(entries)==61,len(entries)
    save(wdir/'assets.json',entries)
    print('PASS Wen guide',len(entries),len(shots),len(refs),sha(ds/'存档.js'),walk['steps'])
if __name__=='__main__':main()

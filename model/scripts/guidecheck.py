"""Audit every local pointer and compare all in-game arrivals to the released data pack."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote,urlsplit
import json,sys,collections,re,os
from PIL import Image
import base64,io
root=Path(__file__).resolve().parents[1]
tmp=root/'tmp'
def check():
    if (root/'PAUSE').exists():raise InterruptedError()
def photo(p):
    check()
    with Image.open(p)as im:
        im.load()
        assert im.width*5==im.height*8 and im.width>=1200,(p,im.size)
        assert len(im.getbands())>=3
        assert max((x-y for y,x in im.getextrema()[:3]))>20,p
        return im.size
def run(n):
    path=tmp/('guide'+n)
    dump=tmp/('edition'+n)
    place=dump/'圆明三园·复原游览/datapacks/three_gardens/data/ymy/functions'
    guide=json.loads((path/'舆图.js').read_text('utf8').strip().removeprefix('window.GARDEN=')[:-1])
    places=guide['pts'];works=guide['works']
    names=set();seencmd=set();refs=collections.Counter()
    for i,b in enumerate(works):
        check()
        assert b['no']==i
        url=urlsplit(b['href'])
        assert url.scheme=='file' and not url.query and not url.fragment and '/references/' in url.path and not url.netloc,b
        p=Path(unquote(url.path[1:]))
        assert p==Path('references').resolve()/b['file'] and p.stat().st_size==b['size'],p
    assert len(works)==1441
    def test(r):
        i,page,note=r
        q=works[i]
        assert 0<=page<=q['pages'] and not(i==152 and page>=227)and note.strip(),(r,q)
        refs[i]+=1
    def fn(cmd):
        assert re.fullmatch('/function ymy:[a-z0-9_/]+',cmd),cmd
        p=place/(cmd.split(':',1)[1]+'.mcfunction')
        assert p.is_file()
        seencmd.add(cmd)
        return p.read_text('utf8')
    for i,q in enumerate(places,1):
        check()
        assert q['no']==i and q['photos'],q
        assert fn(q['cmd']).splitlines()[0]==q['tp'][1:]
        for v in q['photos']:
            file=v['file']
            assert file not in names and Path(file).name==file and file.endswith('.webp')
            names.add(file)
        for r in q['refs']+q.get('variant',{}).get('refs',[]):test(r)
    for r in guide['routes']:
        check()
        for k in ('cmd','map','light'):fn(r[k])
        if r.get('branch'):
            for key in ('landing','launch'):
                if key+'Cmd' in r:assert fn(r[key+'Cmd']).splitlines()[0]==r[key+'Tp']
            assert r['landing']['canLand']==('landingCmd'in r)
            assert bool(r.get('launch'))==('launchCmd'in r)
            if r.get('fork'):assert guide['routes'][r['fork']-1]['name']==r['parent']
    assert len(guide['routes'])==14+len(json.loads((tmp/('audit'+n)/'shortlegs.json').read_text('utf8'))['routes'])
    objects=guide['objects']
    assert len(objects)>900
    located={};c0=sum(refs.values())
    for i,v in enumerate(objects,1):
        check()
        assert v['id']==i and v['id'] in places[v['parent']-1]['near']
        assert v['name'] in fn(v['info'])
        for ref in v['refs']:test(ref)
        if 'place' in v:
            assert v['status'] in ('已建','概括')
            assert fn(v['cmd']).splitlines()[0]==v['tp'][1:]
            assert v['photo']==f'{i:04}.webp'
            located[v['photo']]=v
        else:
            assert v['status'] in ('留白','异期') and not(v.keys()&{'photo','cmd','tp'})
    plate=guide['plate']
    assert plate==json.loads((root/'data/图2-2B-1.json').read_text('utf8'))
    assert [f['key'] for f in plate]==list(range(1,130))
    assert works[4]['pages']>=170
    assert '/function ymy:chart'in fn('/function ymy:menu') and '2-2B-1'in fn('/function ymy:chart')
    for f in plate:
        station=places[f['station']-1]
        assert station['no']==f['station'] and station['cmd']==f"/function ymy:s{f['station']:03d}",f
        cross=fn(f"/function ymy:chart/n{f['key']:03d}")
        assert f['name'] in cross and station['cmd'] in cross
        assert f['name'] and len(set(f['ids']))==len(f['ids'])>0
        for i in f['ids']:
            item=objects[i-1]
            assert i==item['id'] and item['photo'] in located
            assert item['cmd']==f'/function ymy:geo/g{i:04d}'
            assert item['cmd'] in cross and item['info'] in cross and item['name'] in cross
    detailCount=sum(refs.values())-c0
    copper=guide['copper']
    assert [c['key'] for c in copper]==list(range(1,21))
    assert '/function ymy:copper' in fn('/function ymy:chart')
    assert '铜版' in fn('/function ymy:copper')
    if 'function ymy:zodiac' in fn('/function ymy:menu'):
        zlines=fn('/function ymy:zodiac')
        assert '/function ymy:geo/g0788' in zlines
        def jets(t):
            seq=[q for q in fn('/function ymy:zodiac/'+t).splitlines() if ' run particle ' in q]
            assert seq and all('minecraft:dust' in q and q.endswith(' force @s') for q in seq)
            return seq
        paths=[]
        for i in range(1,13):
            code='h%02d'%i
            assert '/function ymy:zodiac/'+code in zlines
            paths.extend(jets(code))
        assert paths==jets('all') and len(set(paths))==len(paths)==588
        assert all('ymy:zodiac' in fn('/function ymy:copper/n%d'%k)for k in range(10,14))
    occurrences=set()
    ink=tmp/('stage'+n)/'tablets/copper.json'
    if ink.exists():
        pictures=json.loads(ink.read_text('utf8'))
        assert '西洋楼铜版' in fn('/function ymy:scroll')
        assert len(list((path/'铜版展卷').glob('*.png')))==20
        assert 'cu-print' in (path/'atlas.js').read_text('utf8')
    for c in copper:
        k=c['key']
        if ink.exists():
            d=pictures['plates'][k-1]
            assert d['title']==c['title'] and d['no']==k
            assert '/function ymy:'+d['action'] in fn('/function ymy:'+d['arrival'])
            assert fn('/function ymy:'+d['action']).count('run item replace entity ')==45
            img=path/'铜版展卷'/d['file']
            assert img.read_bytes()==(tmp/'copper30'/d['file']).read_bytes()
            with Image.open(img) as im:
                im.load()
                assert im.size==(1152,640)
        assert c['file'] in names
        assert sum(im['file']==c['file'] and im['caption']==c['caption']for im in places[c['no']-1]['photos'])==1
        lines=fn(f'/function ymy:copper/n{k:02d}')
        assert c['title']in lines and c['caption'].split('　',1)[-1]in lines
        for i in c['ids']:
            g=objects[i-1]
            assert g['cmd']in lines and g['info']in lines
        for i,p,why in c['refs']:
            assert (i,p)not in occurrences and 155<=i<=202 and 0<=p<=works[i]['pages'] and why
            test([i,p,why])
            occurrences.add((i,p))
    assert occurrences=={(i,0)for i in range(155,199)}|{(i,p+int(i<201)*3)for i in range(199,203)for p in range(1,21)}
    assert set(located)=={x.name for x in (path/'地物').glob('*.webp')}
    assert set(q['pano'] for q in places)=={p.name for p in (path/'全景').glob('*.js')}
    def examine(f):
        check()
        buf=(path/'地物'/f).read_bytes()
        assert buf==(tmp/('landmark'+n)/f).read_bytes()
        with Image.open(io.BytesIO(buf))as im:
            im.load()
            assert im.width*5==im.height*8 and im.width>=800
            assert max(b-a for a,b in im.getextrema()[:3])>15,f
            return im.size
    def sphere(p):
        check()
        file=path/'全景'/p['pano']
        m=re.fullmatch(r'window\.ymyPanorama\((\d+),"data:image/webp;base64,([a-zA-Z0-9+/=]+)"\);',file.read_text('ascii').strip())
        assert m and int(m.group(1))==p['no']
        buf=base64.b64decode(m.group(2),validate=True)
        assert buf==(tmp/('pano'+n)/(file.stem+'.webp')).read_bytes()
        with Image.open(io.BytesIO(buf))as im:
            im.load()
            assert im.width==2*im.height and im.width>=2400
            return im.size
    with ThreadPoolExecutor(5)as pool:
        geoSizes=collections.Counter(pool.map(examine,sorted(located)))
        equi=collections.Counter(pool.map(sphere,places))
    assert names==set(v.name for v in (path/'图册').glob('*.webp'))
    assert len(names)==guide['images']
    sizes={}
    for f in (path/'底图').iterdir():
        with Image.open(f)as im:
            im.load()
            sizes[f.name]=im.size
            if f.suffix=='.webp':assert im.size==(guide['w'],guide['h'])
    assert len(sizes)==4
    with ThreadPoolExecutor(6)as pool:
        resolutions=collections.Counter(pool.map(photo,[path/'图册'/name for name in sorted(names)]))
    report=dict(places=len(places),sources=len(works),cited=len(refs),refs=sum(refs.values()),photos=len(names),
         resolution={str(t):c for t,c in resolutions.items()},images=sizes,functions=len(seencmd),routes=len(guide['routes']),
         panoramas=len(places),plateKeys=len(plate),plateLinks=sum(len(t['ids']) for t in plate),objects=len(objects),detailPhotos=len(located),detailCitations=detailCount,
         copperViews=len(copper),copperCitations=len(occurrences),
         panoramaSize={str(t):c for t,c in equi.items()},detailSize={str(t):c for t,c in geoSizes.items()})
    check()
    if 'mural'in guide:
        m=guide['mural']
        folder=tmp/('map'+n)
        for view in m['views']:
            assert (path/view).read_bytes()==(folder/Path(view).name).read_bytes()
        for stop in m['stops']:
            key=stop['cmd'].split(':')[1]
            real=(dump/'圆明三园·复原游览/datapacks/three_gardens/data/ymy/functions'/(key+'.mcfunction')).read_text('utf8').splitlines()
            assert '/'+real[0]==stop['tp']
        assert len(m['views'])==5 and len(m['stops'])==3 and len(m['anchors'])==12
        assert all(0<q['u']<1 and 0<q['v']<1 and guide['objects'][q['id']-1].get('photo') for q in m['anchors'])
        report.update(wallViews=len(m['views']),wallStops=len(m['stops']),wallAnchors=len(m['anchors']))
    (dump/'guidecheck.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    print(report)
if __name__=='__main__':run(sys.argv[1])

"""Standalone local visitor's map. The archive pointers never replicate a reference scan."""
import json,sys,csv,re,shutil,math,os,hashlib
from pathlib import Path
from collections import Counter
from stage import ROOT,W,L,CACHE
from compose import check
import tour,evidence
rd=evidence.readfile
def source_catalogue(lib):
    with (Path(__file__).resolve().parent/'atlas/卷册校验.csv').open(encoding='utf-8-sig')as f:
        fields=list(csv.DictReader(f))
    assert len(fields)==len(lib)==1441
    for item,s in zip(lib,fields):
        item.update(kind=s['组别'],sha=s['SHA-256'],size=int(s['文件字节']),err=int(s['有异常的页数']or 0))
        assert len(item['sha'])==64
def imagekey(r):return r.get('file',f"{r['no']:03}.webp")

def details(checkdir,dest,fun,pts,works):
    """Only link a picture to a feature if the datapack reaches this same camera."""
    from base64 import b64encode
    n=CACHE.name.removeprefix('stage')
    entries=rd(checkdir/'register.json')
    folder=ROOT/'tmp'/('landmark'+n)
    out=dest/'地物'
    out.mkdir(exist_ok=True)
    pano=ROOT/'tmp'/('pano'+n)
    around=dest/'全景'
    around.mkdir(exist_ok=True)
    assert len(entries)>900
    for i,q in enumerate(entries,1):
        check()
        assert q['id']==i
        for ref in q['refs']:evidence.checkref(ref,works)
        parent=pts[q['parent']-1]
        parent.setdefault('near',[]).append(i)
        q['info']=f'/function ymy:geo/r{i:04d}'
        assert (fun/f'geo/r{i:04d}.mcfunction').is_file()
        if 'place' in q:
            x,y,z,yaw,pitch=q['place']
            q['tp']=f'/tp @s {x+.5} {y} {z+.5} {yaw} {pitch}'
            q['cmd']=f'/function ymy:geo/g{i:04d}'
            steps=(fun/f'geo/g{i:04d}.mcfunction').read_text('utf-8').splitlines()
            assert steps[0]==q['tp'][1:] and q['name'] in steps[1] and q['status'] in ('已建','概括'),q
            src=folder/f'{i:04d}.webp'
            assert src.read_bytes()[:4]==b'RIFF'
            shutil.copyfile(src,out/src.name)
            q['photo']=src.name
        else:
            assert q['status'] in ('留白','异期') and not(fun/f'geo/g{i:04d}.mcfunction').exists()
        for key in ('view','gap','pad','axis','order','water','area','framed'):q.pop(key,None)
    # Avoid fetch and local cross-origin access on file:/// pages. Load at most the
    # requested panorama as an ordinary local script with a fixed numeric identifier.
    table=rd(pano/'views.json')
    assert len(table)==len(pts)
    for p,q in zip(pts,table):
        check()
        assert q['no']==p['no'] and q['name']==p['name']
        assert q['eye']==[p['x']+.5,p['y']+1.62,p['z']+.5]
        assert q['yaw']==p['yaw'] and q['pitch']==p.get('pitch',0)
        buf=(pano/q['file']).read_bytes()
        assert buf[:4]==b'RIFF' and buf[8:12]==b'WEBP'
        name=f"{q['index']:03}.js"
        data='window.ymyPanorama('+str(q['no'])+',"data:image/webp;base64,'+b64encode(buf).decode('ascii')+'");\n'
        (around/name).write_text(data,encoding='ascii')
        p['pano']=name
    return entries

def generate(path,dest,maps,photos,checkdir,demo=False):
    check()
    for name in ('底图','图册'):
        (dest/name).mkdir(parents=True,exist_ok=True)
    if demo:
        pts=tour.prepare()
        tour.guide(pts,path)
        cards,works=evidence.save(path/'文献依据',pts)
    else:
        pts=rd(path/'visits.json')
        cards={int(n):v for n,v in rd(path/'文献依据'/'cards.json').items()}
        assert all(n in cards for n in range(1,106))
        works=evidence.library()
        assert all(cards[n]['title']==pts[n-1]['name']and cards[n]['yaw']==pts[n-1]['yaw'] for n in cards)
        assert [p['no']for p in pts]==list(range(1,len(pts)+1))
        # The released world is authoritative. Verify each teleport against that world's functions below.
    source_catalogue(works)
    for name in ('林木','形胜'):
        for ext in ['.webp','.jpg']:shutil.copyfile(maps/(name+ext),dest/'底图'/(name+ext))
    views=rd(photos/'views.json')
    if (photos/'alternates.json').is_file():views+=rd(photos/'alternates.json')
    assert len(set(imagekey(r)for r in views))==len(views)
    counts=Counter()
    for r in views:
        check()
        name=imagekey(r)
        n=r['no']
        assert re.fullmatch(r'[a-zA-Z0-9_.-]+\.webp',name)
        assert 1<=n<=len(pts)and r['name']==pts[n-1]['name'],(r,n)
        assert r['caption']
        src=photos/name
        assert src.read_bytes()[:4]==b'RIFF',src
        shutil.copyfile(src,dest/'图册'/name)
        counts[n]+=1
        pts[n-1].setdefault('photos',[]).append(dict(file=name,caption=r['caption'],eye=r['eye'],target=r['target'],fov=r['fov']))
    assert all(counts[n]for n in range(1,106))
    by_name={r['name']:r for r in pts}
    walk=rd(ROOT/'tmp'/('audit'+CACHE.name.removeprefix('stage'))/'paths.json')
    assert set(by_name)=={r for section in walk for r in section['names']}
    for section in walk:
        for name in section['names']:by_name[name]['island']=section['section']!=1
    for p in pts:
        if p['no']in cards:p.update(cards[p['no']])
        if p.get('parent'):
            assert p['parent']<=105
            pts[p['parent']-1].setdefault('extras',[]).append(p['no'])
        p['cmd']=f"/function ymy:s{p['no']:03}"
        p['tp']=f"/tp @s {p['x']+.5} {p['y']} {p['z']+.5} {p['yaw']} {p.get('pitch',0)}"
        assert 0<p['x']<W and 0<p['z']<L
    forty=sorted([[s['variant']['view'],s['no']]for s in pts if 'variant'in s])
    assert [n for n,i in forty]==list(range(1,41))
    water=rd(checkdir/'boatcheck.json')
    assert water['ok']and water['strict'] and water['published_checked']
    routes=rd(ROOT/'notes/boat.json')
    landings=rd(ROOT/'notes/embark.json')
    assert len(routes)==len(water['routes'])==len(landings)==6
    for j,(r,t,p) in enumerate(zip(routes,water['routes'],landings),1):
        assert r['name']==p['name']==t['name'] and t['passed']
        assert t['embark']['checked']==p,(t['embark']['checked'],p)
        r.update(no=j,land=p,length=round(t['length']),depth=t['depth'],width=t['width_surface']['width'],cmd=f'/function ymy:boat/d{j}',map=f'/function ymy:maps/m{j+111:03}')
    links=rd(ROOT/'notes/connectors.json')
    linksreport=rd(checkdir/'connectorcheck.json')
    assert linksreport['ok'] and len(links)==len(linksreport['routes'])==8
    for j,(q,t)in enumerate(zip(links,linksreport['routes']),1):
        assert q['name']==t['name'] and t['passed']and len(q['points'])==t['points']
        m=t['minimum']
        q.update(no=j+6,leg=j,transit=True,length=round(t['length']),radius=m['radius'],
            reserve=m['reserve'],bottleneck=m['limit'],shallow=t['shallow_segments'],
            cmd=f'/function ymy:boat/c{j}',map=f'/function ymy:maps/m{j+117:03}')
    from shore import load as nearshore
    local=nearshore(checkdir,routes,links)
    for j,q in enumerate(routes+links+local,1):
        q['light']=f'/function ymy:boat/light{j:02}'
    if not demo:
        from anvil import WORLD
        fun=path/WORLD/'datapacks/three_gardens/data/ymy/functions'
        for v in pts+routes:
            name=v['cmd'].split(':',1)[1]+'.mcfunction'
            first=(fun/name).read_text('utf-8').splitlines()[0]
            if 'tp'in v:assert first==v['tp'][1:],(first,v)
        for v in routes+links+local:
            for key in ['map','cmd','light']:assert (fun/(v[key].split(':',1)[1]+'.mcfunction')).is_file()
        for v in local:
            for k in ('landing','launch'):
                if k+'Cmd' in v:
                    first=(fun/(v[k+'Cmd'].split(':',1)[1]+'.mcfunction')).read_text('utf-8').splitlines()[0]
                    assert first==v[k+'Tp']
    objects=details(checkdir,dest,fun,pts,works) if not demo else []
    copper=rd(ROOT/'notes/copper.alternate.json')
    assert [v['key'] for v in copper]==list(range(1,21))
    for v in copper:
        pic=[im for im in pts[v['no']-1]['photos'] if im['caption']==v['caption']]
        assert len(pic)==1 and pic[0]['eye']==v['eye'] and pic[0]['target']==v['target'],v
        v['file']=pic[0]['file']
        for ref in v['refs']:evidence.checkref(ref,works)
        if not demo:
            assert all(objects[t-1]['place'] for t in v['ids']) and (fun/f"copper/n{v['key']:02d}.mcfunction").is_file()
    plate=rd(ROOT/'data/图2-2B-1.json')
    assert [e['key'] for e in plate]==list(range(1,130))
    if not demo:
        for e in plate:
            assert e['zone']==('圆明园' if e['key']<68 else '长春园' if e['key']<99 else '绮春园')
            assert pts[e['station']-1]['no']==e['station']
            assert e['ids'] and all(objects[i-1]['id']==i and objects[i-1]['place'] for i in e['ids']),e
    metrics=rd(CACHE/'grid/model.json')
    data=dict(w=W,h=L,pts=pts,plate=plate,copper=copper,forty=[i for n,i in forty],routes=routes+links+local,works=works,
              images=len(views),objects=objects,tree=metrics['treeCount'],sources=len(works),layout=151)
    if not demo and (fun/'zodiac/h01.mcfunction').exists():
        from jetguide import attach
        attach(data,fun)
    if not demo and (fun/'daguan.mcfunction').exists():
        from mural_guide import attach as attach_picture
        attach_picture(data,fun,maps,dest,path)
    js='window.GARDEN='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('\u2028','\\u2028').replace('\u2029','\\u2029')+';\n'
    (dest/'舆图.js').write_text(js,encoding='utf-8')
    for name in ['三园漫游.html','atlas.js','atlas.css','around.js']:
        shutil.copyfile(ROOT/'web'/name,dest/name)
    print('导览完成',len(pts),'景点',len(views),'图',len(cards),'条景证',len(forty),'个异本对应',len(works),'份档案')
if __name__=='__main__':
    n=sys.argv[1];tmp=ROOT/'tmp'
    assert CACHE.name=='stage'+n, CACHE
    generate(tmp/('edition'+n),tmp/('guide'+n),tmp/('map'+n),tmp/(sys.argv[2]+n),tmp/(sys.argv[3]+n),'demo'in sys.argv)

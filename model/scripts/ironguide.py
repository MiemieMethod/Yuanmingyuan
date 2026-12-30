"""由已验证的实存模型产生可离线打开的门扇对读页。"""
from ironwork import *
from PIL import Image
import shutil
base=ROOT/'web'
dest=ROOT/'tmp'/('guide'+n)
assets=dest/'铁花门'
def get(f):return json.loads(f.read_text('utf-8-sig'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def make():
    assets.mkdir(exist_ok=True)
    g=get(model)
    stats=get(work/'save-zip.json')
    drive=get(work/'play-zip.json')
    clear=get(work/'转动净空.json')
    sheet=get(work/'图版.json')
    control=get(work/'开合推演.json')
    join=get(work/'门框扫掠.json')
    way=get(work/'五路.json')
    assert stats==get(work/'save.json')and drive==get(work/'play.json')
    assert len(way)==5 and control['sha']==drive['sha'] and join['contacts']==2888
    assert len(g['rows'])==stats['parts']==934 and g['rows']==design()
    layers=[[]for _ in range(8)]
    # 按长轴两端和上下外梃中心作统一配准。两扇保留实际中缝，不单扇移动。
    def project(p):
        x,y,z=p
        return [round(200-(z-648.5)*(171/2.359),4),round(613-(y-69-.107)*571/7.786,4)]
    import shapely
    for side,k,m,p,s,q in g['rows']:
        if side==2:continue
        verts=ship.corner(p,s,q)+g['anchors'][side]
        plane=[project(v)for v in verts]
        hull=shapely.MultiPoint(plane).convex_hull
        assert hull.area>0 and len(hull.exterior.coords)==5
        layers[k].append([side,list(hull.exterior.coords)[:-1]])
    assert [len(l) for l in layers]==list(stats['layers'].values())[:-1]
    controls=[]
    for a in drive['poses']:
        pts=corners(g['rows'],a)
        ends=pts[0,:,:,2].max(),pts[1,:,:,2].min()
        delta=ends[1]-ends[0]
        assert delta>0
        lo,hi=pts[:,:,:,0].min(),pts[:,:,:,0].max()
        controls.append([a,round(float(delta),5),round(float(lo),5),round(float(hi),5)])
    assert len(controls)==17 and controls[-1][1]==4.567
    data=dict(groups=g['layers'],colors=g['colors'],layers=layers,stats=stats,drive=drive,stops=controls,clear=clear['worst'],
        sheet=sheet,ways=way,angles=get(work/'angles.json'),contacts=join['contacts'])
    catalog={}
    def take(f,size=None):
        check();p=work/'photos'/f
        with Image.open(p)as im:
            im.load()
            if size:assert im.size==size,(p,im.size)
            else:assert im.width>=390
        shutil.copyfile(p,assets/f)
        h=sha(p);assert sha(assets/f)==h
        assert h not in catalog.values(),f
        catalog[f]=h
    for k in data['angles']:
        for i in range(17):take(f'{k}{i}.webp',(912,1254) if k=='p' else (1536,960))
    for i in range(len(sheet['sheet'])):
        take(f'铜{i}.webp');take(f'景{i}.webp',(1540,1000))
    take('区位.webp',(1980,1386))
    assert len(catalog)==91
    (work/'画面校验.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=1),'utf8')
    (work/'闭扇套准.json').write_text(json.dumps({'projection':['200 − (z − 648.5) × 171 / 2.359','613 − (y − 69.107) × 571 / 7.786'],'layers':layers,'stops':controls},ensure_ascii=False),'utf8')
    body=(base/'养雀笼铁花门.html').read_text('utf8')
    for key,v in {'GATE':json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),'LOGIC':(base/'gate.js').read_text('utf8')}.items():
        assert body.count('__'+key+'__')==1
        body=body.replace('__'+key+'__',v)
    (dest/'养雀笼铁花门.html').write_text(body,'utf8')
    (work/'viewer-check.js').write_text(body.split('<script>')[1].split('</script>')[0],'utf8')
    p=dest/'三园漫游.html';h=p.read_text('utf8')
    if '养雀笼铁花门.html'not in h:
        key='<a class="on-foot" href="三园步行.html">步行</a>'
        assert h.count(key)==1
        p.write_text(h.replace(key,key+' <a class="on-foot" href="养雀笼铁花门.html">铁花门</a>'),'utf8')
    p=dest/'atlas.js';js=p.read_text('utf8')
    if 'function gateLink('not in js:
        link="""function gateLink(n){
 if(+n!==75)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="养雀笼铁花门.html"><span>养雀笼</span><b>对读两面铜版，看铁花门开合</b><span>打开 ↗</span></a>'
}
"""
        key='function craneLink(n){'
        assert js.count(key)==1
        js=js.replace(key,link+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{craneLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{gateLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{gateLink(')==2 and js.count('养雀笼铁花门.html')==1
    print('PASS gate guide',len(catalog),len(body),len(layers),sum(t['steps']for t in way),stats['proofSha'])
if __name__=='__main__':make()

"""离线舟路、七段目测和证据复核。"""
from moonstone import *
from PIL import Image
import shutil
n=CACHE.name[5:]
source=ROOT/'web'
guidedir=ROOT/'tmp'/('guide'+n)
dst=guidedir/'三潭印月'
def read(f):return json.loads(f.read_text('utf-8-sig'))
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def make():
    check()
    geo=read(model);stone=read(work/'zip.json');paper=read(work/'读图.json')
    raw=read(work/'塔身搭接.json')
    assert geo==repeat() and stone==read(work/'world.json') and stone['proof']==digest(lattice)
    assert raw['origins']==origins
    water=read(work/'water-zip.json');glides=read(work/'glides.json')
    assert water==read(work/'water.json')
    acts=read(work/'fixed.json')
    data=dict(scan=geo['source'],shape=raw['shape'],paper=paper,glides=glides,tracks=water['tracks'],routes=[{k:s['main'][k]for k in ('length','width','minAir')}for s in water['proof']])
    files={}
    def copy(path,key,size=None):
        check()
        with Image.open(path)as im:
            if size is not None:assert im.size==tuple(size),(im.size,size,key)
            assert im.width>120
            im.verify()
        to=dst/key
        to.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(path,to)
        assert digest(path)==digest(to) and key not in files,key
        files[key]=digest(to)
    for s,w,proof in zip(water['tracks'],glides,water['proof']):
        assert w[0]['progress']==0
        assert len(w)==len(set(v['file']for v in w)) and all(b['progress']>a['progress']for a,b in zip(w,w[1:]))
        pts=[*s['launch']['run'][:-1],*s['points'],*s['landing']['approach'][1:]]
        assert abs(sum(math.dist(a,b)for a,b in zip(pts,pts[1:]))-w[-1]['progress'])<.0001
        assert len([t for t in w if t['label']])==len(s['stops'])+2
        assert len([t for t in w if t['turn']])==len(s['turn'])
        for v in w:
            k=v['seg']
            a,b=np.array(pts[k]),np.array(pts[min(len(pts)-1,k+1)])
            p=np.array(v['eye'])-[0,1.24,0]
            assert abs(math.dist(p,a)+math.dist(p,b)-math.dist(a,b))<1e-4
            if v['back']:assert v['move']==90. and v['look']==270. and s['no']==2
            for mode in ('day','night'):
                key=mode+'/'+v['file'];copy(work/'views'/key,key,(1080,650))
        key='航图'+str(s['no'])+'.png'
        copy(work/'charts'/key,key)
    for key,name,t,opt in acts:
        ext=key+'.webp';sz=(opt.get('w',1440),opt.get('h',900))
        copy(work/'views'/ext,ext,sz)
        for prefix in ['old','site']:
            before=work/'views'/prefix/ext
            if before.exists():copy(before,prefix+'/'+ext,sz)
    for key,crop in paper['crops'].items():
        label='paper/'+key+'.png'
        copy(work/label,label,crop['dims'])
        assert files[label]==crop['sha']
    assert [len(q) for q in glides]==[62,108 if int(n)>=63 else 107,91]
    assert len(files)==44+2*sum(map(len,glides)),(len(files),len(acts))
    assert set(files)==set(p.relative_to(dst).as_posix()for p in dst.rglob('*')if p.is_file())
    (work/'图件校验.json').write_text(json.dumps(files,ensure_ascii=False,indent=1),'utf8')
    body=(source/'三潭印月.html').read_text('utf8')
    for k,v in [('__MOONS__',json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('</','<\\/')),('__LOGIC__',(source/'moons.js').read_text('utf8'))]:
        assert body.count(k)==1
        body=body.replace(k,v)
    (guidedir/'三潭印月.html').write_text(body,'utf8')
    (work/'viewer-check.js').write_text(body.split('<script>')[1].split('</script>')[0],'utf8')
    p=guidedir/'三园漫游.html';page=p.read_text('utf8')
    if '三潭印月.html'not in page:
        key='<a class="on-foot" href="三园步行.html">步行</a>'
        assert page.count(key)==1
        p.write_text(page.replace(key,key+' <a class="on-foot" href="三潭印月.html">三潭舟行</a>'),'utf8')
    p=guidedir/'atlas.js';js=p.read_text('utf8')
    if 'function moonsLink('not in js:
        link="""function moonsLink(n){
 if(+n!==46)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="三潭印月.html"><span>三潭印月</span><b>乘舟穿三塔，入二仙洞，过涌金桥</b><span>打开 ↗</span></a>'
}
"""
        key='function gateLink(n){'
        assert js.count(key)==1
        js=js.replace(key,link+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{gateLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{moonsLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{moonsLink(')==2 and js.count('三潭印月.html')==1
    print('PASS moon guide',len(files),sum(map(len,glides)),len(paper['crops']),len(acts))
if __name__=='__main__':make()

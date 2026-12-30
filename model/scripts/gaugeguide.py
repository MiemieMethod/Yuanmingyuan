"""离线原样和区块对读。所有图像均为工程内局部，不调用网络服务。"""
from gauge44 import *
from PIL import Image
import shutil,csv
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(test=False):
    check()
    dest=tmp/(('inspect'if test else'guide')+n)
    ds=dest/'戏场复尺'
    ds.mkdir(exist_ok=True,parents=True)
    new=readj(here/('world.json'if test else'zip.json'))
    assert new==readj(here/'world.json')
    old=readj(srcdir/'before.json')
    files={}
    def add(f):
        dst=ds/f.name
        shutil.copyfile(f,dst)
        assert sha(dst)==sha(f)
        with Image.open(dst)as pic:
            size=pic.size;pic.verify()
        files[f.name]=[size[0],size[1],sha(dst)]
    for f in sorted(srcdir.glob('*.webp')):add(f)
    assert len(files)==14
    routes=readj(audit/'walk-all.json')
    sheet=[]
    for idx,a in enumerate(new['areas']):
        a['before']=old['areas'][idx]
        assert a['oldHash']==a['before']['source']['sha256']
        assert len(a['read']['pins'])==len(a['before']['pins'])
        r=routes[a['walk']-1]
        a['track']=dict(no=r['no'],name=r['name'],tips=r['tips'],steps=r['steps'],path=r['paths'][0])
        for j,t in enumerate(['before','read']):
            b=a[t]
            for k in (0,1):add(here/(a['key']+'-'+str(j)+'-'+str(k)+'.webp'))
            for x,y,z,mat in b['pins']:
                sheet.append([a['name'],['第三十三版','本版'][j],x,y,z,mat,b['source']['sha256']])
        for i in a['view']:add(work/'scene'/('s'+str(i)+'-java.webp'))
    assert len(sheet)==70 and len(files)==32
    with (here/'柱线与台心.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['戏场','版本','X','Y','Z','方块','局部方块摘要']);w.writerows(sheet)
    samples=readj(srcdir/'readings.json')
    for r in samples:
        length=abs(r['reference'][1]-r['reference'][0])
        avg=np.mean([abs(s-t)for s,t in r['oppositePillars']])
        assert abs(r['units']*avg/length-r['blocks'])<.001
    new.update(assets=files,readings=samples,prev=old['sha256'])
    (ds/'核尺.js').write_text('const GAUGE='+json.dumps(new,ensure_ascii=False,separators=(',',':'))+';\n','utf8')
    save(here/'assets.json',files)
    shutil.copyfile(ROOT/'web/gauge.html',dest/'戏场复尺.html')
    shutil.copyfile(ROOT/'web/gauge.js',ds/'图版.js')
    if not test:
        p=dest/'三园漫游.html'
        txt=p.read_text('utf8')
        if '戏场复尺.html'not in txt:
            k='<a class="on-foot" href="三园戏台.html">三园戏台</a>'
            assert txt.count(k)==1
            p.write_text(txt.replace(k,k+' <a class="on-foot" href="戏场复尺.html">戏场复尺</a>'),'utf8')
        p=dest/'三园戏台.html'
        txt=p.read_text('utf8')
        if '戏场复尺.html'not in txt:
            k='<footer><span>'
            assert txt.count(k)==1
            p.write_text(txt.replace(k,'<footer><a href="戏场复尺.html" style="white-space:nowrap">三处复尺 ↗</a><span>'),'utf8')
        p=dest/'atlas.js';js=p.read_text('utf8')
        if 'function stageGauge(n)'not in js:
            patch="""function stageGauge(n){
 const s=[26,66,100].indexOf(+n);
 if(s<0)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="戏场复尺.html#'+['a','b','c'][s]+'"><span>戏场复尺</span><b>'+['扮戏楼相向檐柱 · 六格','神心妙达前檐至台口 · 十六格','展诗应律殿心至台心 · 三十四格'][s]+'</b><span>对照原样 ↗</span></a>'
}
"""
            key='function playhouseLink(n){'
            assert js.count(key)==1
            js=js.replace(key,patch+key)
            for nm in ['q.parent','p.no']:
                k='$'+'{playhouseLink('+nm+')}'
                assert js.count(k)==1
                js=js.replace(k,k+'\n '+'$'+'{stageGauge('+nm+')}')
            p.write_text(js,'utf8')
    print('PASS Gauge guide',len(files),len(sheet),new['steps'],sha(ds/'核尺.js'))
if __name__=='__main__':build('--test' in sys.argv)
